# Plan de Acción: Modelo TF-IDF y Bolsa de Palabras para Extracción de Herramientas

Este documento detalla el plan para crear un modelo TF-IDF (Term Frequency - Inverse Document Frequency) basado en una Bolsa de Palabras (Bag of Words) con el objetivo de extraer las herramientas tecnológicas requeridas en las descripciones de las ofertas de trabajo de nuestro dataset.

## FASE 1: Preparación y Limpieza de los Datos (Preprocesamiento)
El texto crudo de las descripciones suele tener ruido que debe ser eliminado antes de alimentar el modelo.
1. **Carga del Dataset**: Leer el archivo CSV correspondiente utilizando `pandas`.
2. **Selección de la Columna**: Aislar la columna que contiene el texto de la descripción del trabajo.
3. **Limpieza del Texto**:
   - Convertir todo el texto a **minúsculas**.
   - **Eliminar caracteres especiales**, signos de puntuación y números (dejando excepciones relevantes en nuestro dominio, como "c++" o "c#").
   - **Tokenización**: Dividir el texto en palabras individuales.
   - **Eliminación de Stop Words**: Quitar palabras comunes vacías de significado (el, la, de, and, the, of, in...) usando librerías como `nltk` o `spacy`.

## FASE 2: Definición del Enfoque de Extracción
Dado que TF-IDF extraerá las palabras más *características* de cada oferta, muchas de ellas serán responsabilidades o jerga de negocio (ej. "management", "analysis", "team"), no herramientas. Optaremos por el siguiente enfoque:
- **Filtrado por Diccionario**: Pre-definiremos una lista de herramientas tecnológicas conocidas (Python, SQL, Tableau, Power BI, AWS, Azure, Excel, Spark, Hadoop, etc.). El modelo TF-IDF se usará para evaluar cuáles de estas herramientas predefinidas son las más relevantes o están presentes en cada oferta.

## FASE 3: Construcción del Modelo TF-IDF
Utilizaremos `scikit-learn` para vectorizar el texto.
1. **Configuración del `TfidfVectorizer`**:
   - `ngram_range=(1, 2)`: Para capturar palabras sueltas ("python") y bigramas ("power bi", "machine learning").
   - `max_df`: (Ej. 0.85) Para ignorar términos que aparecen en más del 85% de las ofertas, ya que son demasiado comunes y no aportan valor discriminatorio.
   - `min_df`: (Ej. 0.01 o 5) Para ignorar términos que aparecen en muy pocas ofertas, reduciendo el ruido o faltas de ortografía.
   - `vocabulary`: Le pasaremos nuestro diccionario de herramientas predefinido.
2. **Ajuste y Transformación**: Pasaremos la columna de texto limpio por el vectorizador (`fit_transform`) para crear la matriz TF-IDF. Cada fila representará una oferta de trabajo y cada columna una herramienta de nuestro vocabulario, con su peso asignado.

## FASE 4: Extracción y Enriquecimiento del Dataset
1. **Obtener las Herramientas**: Para cada fila (oferta de trabajo), identificaremos aquellas herramientas (columnas) que tengan un peso TF-IDF mayor a `0`.
2. **Formateo**: Agruparemos estas herramientas extraídas en una lista o en un string separado por comas (ej: `"python, sql, aws"`).
3. **Guardado**: Crearemos una nueva columna en el DataFrame original (ej: `herramientas_tfidf`) con estos valores y exportaremos el resultado a un nuevo archivo CSV.

## FASE 5: Evaluación y Refinamiento
1. Revisaremos manualmente una muestra representativa de filas para verificar si las herramientas extraídas son correctas y tienen sentido.
2. Si detectamos "falsos positivos" o ruido, ajustaremos nuestro vocabulario o las reglas de limpieza y volveremos a ejecutar el pipeline.
