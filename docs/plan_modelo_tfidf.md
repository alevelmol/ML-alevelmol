# Implementación: Modelo TF-IDF y Bolsa de Palabras para Extracción y Corrección de Herramientas

Este documento detalla el pipeline implementado para crear un modelo TF-IDF (Term Frequency - Inverse Document Frequency) basado en una Bolsa de Palabras (Bag of Words) con el objetivo de extraer las herramientas tecnológicas reales en las descripciones de las ofertas y corregir los errores previos del clasificador LLM (ChatGPT).

## FASE 1: Preparación y Limpieza de los Datos (Preprocesamiento)
El texto crudo de las descripciones tenía ruido y múltiples variantes para una misma herramienta.
1. **Carga del Dataset**: Lectura del archivo `JOBS_COMPLETO_REFINADO.csv` y selección dinámica de la columna de descripción identificando cabeceras con posibles espacios.
2. **Homogeneización y Limpieza**:
   - Conversión de todo el texto a **minúsculas**.
   - **Unificación de Variantes**: Se aplicaron reglas de regex para mapear términos comunes (ej. "Amazon Web Services" a "aws", "Power BI" a "powerbi", "Scikit-Learn" a "scikit learn").
   - **Manejo de Caracteres Especiales**: Limpieza de caracteres no alfanuméricos, conservando explícitamente los símbolos `+` y `#` para no perder `c++` ni `c#`.
3. **Tokenización Custom**: Creación de un tokenizador propio que permite la extracción de palabras, descartando stop words (español e inglés) y respetando las excepciones antes mencionadas.

## FASE 2: Definición del Enfoque de Extracción Restringido
Para evitar ruido y falsos positivos, se restringió la bolsa de palabras.
- **Filtrado por Columnas del CSV**: En lugar de un diccionario abierto, la extracción se limitó **únicamente** a las herramientas tecnológicas que ChatGPT había analizado previamente y que ya contaban con una columna categórica 1/0 en el dataset original (ej: python, excel, hadoop, spark, tableau, azure, sql, etl, snowflake, powerbi, aws, r, gcp, airflow, looker).

## FASE 3: Construcción del Modelo TF-IDF
Utilizamos `scikit-learn` para vectorizar el texto.
1. **Configuración del `TfidfVectorizer`**:
   - `ngram_range=(1, 2)`: Para capturar palabras sueltas y bigramas.
   - `max_df=0.85`: Para ignorar términos excesivamente comunes.
   - `min_df=5`: Descarte de ruido y menciones extremadamente raras (mínimo 5 ofertas).
   - `vocabulary`: Nuestro diccionario restringido de herramientas extraído de las presentes en las columnas.
   - `tokenizer`: Uso del tokenizador regular custom.
2. **Ajuste y Transformación**: Vectorización del texto limpio para crear la matriz TF-IDF asignando los pesos de cada herramienta verificada a cada oferta.

## FASE 4: Extracción y Enriquecimiento del Dataset
1. **Obtener las Herramientas**: Para cada fila, aquellas herramientas del vocabulario restringido con un peso TF-IDF mayor a `0.0` fueron consideradas como realmente presentes.
2. **Formateo Base**: Creación de la columna `herramientas_tfidf` separada por comas y exportación al archivo intermedio `JOBS_CON_HERRAMIENTAS_TFIDF.csv`.

## FASE 5: Evaluación de ChatGPT y Corrección Automática
En lugar de únicamente refinar manualmente, se automatizó un proceso de auditoría profunda frente a ChatGPT:
1. **Métricas de Error**: Se automatizó una comparativa de la salida de TF-IDF contra lo reportado en su momento por el LLM en formato binario. Se generaron métricas comprobando una tasa de error global del ~13.56%, y herramientas críticas fallando en más del 20% de las filas (ej. Excel y AWS).
2. **Corrección de Columnas (Overrides)**: Las columnas donde ChatGPT había fallado en la detección, fueron reescritas y corregidas en el dataset con el patrón binario generado desde el parser determinista TF-IDF.
3. **Control de Falsos Escenarios**: Se añadió una columna clave denominada `num_herramientas_falladas_chatgpt` para trazar la confiabilidad previa.
4. **Guardado Final**: Se guardó el resultado robusto en `JOBS_CON_HERRAMIENTAS_CORREGIDAS_TFIDF.csv`. Este fue el Dataframe inyectado posteriormente para entrenar el clústering de K-Prototypes con inputs exactos y libres del sesgo del LLM.

---

## FASE 6: Expansión del Vocabulario y Enriquecimiento del Dataset

Una vez validado el pipeline inicial con las 15 herramientas originales, se amplió el vocabulario para capturar la cobertura tecnológica completa de las ofertas.

### Motivación
Las 15 herramientas de la FASE 2 eran las que ChatGPT había etiquetado previamente. Sin embargo, el mercado de análisis de datos incluye muchas más tecnologías relevantes (librerías de ML, bases de datos, herramientas de ingeniería de datos, plataformas cloud, etc.) que no estaban representadas como columnas en el dataset original.

### Vocabulario Expandido
Se definió `DATA_ANALYSIS_TOOLS`, un diccionario de **74 herramientas** organizadas en 7 categorías:

| Categoría | Herramientas |
|---|---|
| Lenguajes | python, r, sql, scala, java, javascript, html, vba |
| BI / Visualización | tableau, powerbi, looker, excel, qlik, mode, powerpoint |
| Cloud / DW | aws, azure, gcp, snowflake, redshift, bigquery, databricks |
| Ingeniería de datos | spark, hadoop, kafka, airflow, dbt, etl, git, docker, kubernetes, linux, api, hive |
| ML / Ciencia de datos | pandas, numpy, scikit learn, tensorflow, pytorch, matplotlib, seaborn, plotly, spss, sas |
| Bases de datos | mysql, postgresql, mongodb, oracle, json |
| Entornos | jupyter |

### Pipeline de Extracción Expandida
1. **Input**: `JOBS_CON_HERRAMIENTAS_CORREGIDAS_TFIDF.csv` (dataset con las 15 columnas ya corregidas).
2. **TF-IDF con vocabulario ampliado**: Mismo tokenizador y configuración que en FASE 3, pero con el vocabulario de 74 herramientas.
3. **Detección de herramientas nuevas**: Se identificaron las herramientas detectadas que no existían aún como columnas en el dataset (55 herramientas nuevas).
4. **Inserción en posición correcta**: Las nuevas columnas binarias (0/1) se insertaron **inmediatamente después de las 15 columnas de herramientas originales**, no al final, para mantener coherencia estructural.
5. **Output intermedio**: `JOBS_CON_HERRAMIENTAS_TFIDF_EXPANDIDAS.csv` (113 columnas totales).

### Limpieza y Filtrado del Dataset Final
Para evitar columnas con poca representatividad estadística que añadirían ruido al modelo:
- Se eliminaron **herramientas con menos de 10 registros positivos** (<1% de las 1.006 ofertas): cassandra, css, dynamodb, elasticsearch, flink, ggplot, grafana, jenkins, keras, metabase, minitab, powerquery, prefect, redis, rest api, sklearn, stata, superset, teradata, xml (20 herramientas).
- Se eliminaron columnas de **metadata** ya procesada: `herramientas_tfidf`, `num_herramientas_falladas_chatgpt`.

**Output final**: `JOBS_CON_HERRAMIENTAS_TFIDF_LIMPIAS.csv` — **91 columnas**, con **50 herramientas tecnológicas** y **10 beneficios** listos para el modelo.
