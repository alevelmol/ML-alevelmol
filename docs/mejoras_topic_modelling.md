# Mejoras en el Análisis de Topic Modelling (LDA)

Este documento detalla las modificaciones recientes aplicadas al script `src/update-csv/topic_modelling.py`, con el objetivo de mejorar la extracción de tópicos (tanto de herramientas como de beneficios) para que reflejen agrupaciones con mayor **sentido y coherencia en el mercado laboral**.

## 1. Búsqueda Dinámica del Número Óptimo de Tópicos

Anteriormente, el modelo LDA (Latent Dirichlet Allocation) tenía un número fijo de tópicos predefinido (por ejemplo, 5 para herramientas y 4 para beneficios). Esto forzaba al algoritmo a dividir o agrupar conceptos de manera artificial si el conjunto de datos no tenía naturalmente esa cantidad de divisiones claras.

**El cambio:**
Se ha implementado un bucle iterativo que entrena múltiples modelos:
- **Para herramientas:** Itera buscando entre 2 y 10 tópicos.
- **Para beneficios:** Itera buscando entre 2 y 8 tópicos.

## 2. Heurística de Evaluación: Coherencia vs. Superposición

Para decidir cuál de todos los modelos generados es el mejor (es decir, cuál tiene más "sentido en el mercado"), se ha diseñado un sistema de puntuación (*score*) basado en dos factores clave:

### A. Coherencia del Tópico (Varianza de Pesos)
Un tópico tiene sentido si está fuertemente definido por unas pocas palabras clave, en lugar de tener muchas palabras con pesos bajos y similares. Se calcula la desviación estándar de los pesos de las top 10 palabras de cada tópico. Una mayor varianza indica que hay términos claramente dominantes (líderes del tópico).

### B. Penalización por Superposición (Overlap Penalty)
Si el modelo elige demasiados tópicos, es común que varios de ellos empiecen a compartir las mismas palabras clave principales (por ejemplo, "Python" y "SQL" dominando en 4 tópicos distintos). En el mercado laboral, queremos identificar perfiles distintos (ej. "Perfil Cloud/Data Engineer" vs. "Perfil Data Analyst tradicional"). 
Se implementó una penalización matemática que cuenta cuántas palabras top se repiten entre los distintos tópicos y resta puntos al *score* final por cada superposición.

**Fórmula de decisión:**
`Score Final = Coherencia Promedio - (Superposición * 0.5)`

El modelo selecciona automáticamente el número de tópicos que maximiza este *score*, garantizando tópicos fuertes y lo más únicos posible.

## 3. Adaptación Dinámica y Mejoras Visuales

Al pasar de un número fijo a un número dinámico de tópicos, se actualizaron los gráficos generados (usando `matplotlib` y `seaborn`) para que se adapten automáticamente al número de tópicos resultante. 
- Se corrigió la lista de colores en los gráficos de barras y de distribución para que coincida con la longitud de tópicos ganadores usando segmentación dinámica de listas (`[:num_topics]`).
- Los ejes X e Y de los Heatmaps y gráficos de distribución ahora generan sus etiquetas (ej. T1, T2, Tn...) en base al número óptimo encontrado por la heurística.
- **Mejora en Gráficos de Distribución:** Para hacer la visualización más intuitiva y fácil de leer, las etiquetas del eje X en los gráficos de barras de distribución promedio de tópicos ahora incluyen los nombres de las 3 palabras principales de cada tópico (ej. `T1\n(sql, excel, drive)`), en lugar de solo mostrar "T1" o "T2". Se ajustaron también los márgenes inferiores de las gráficas para evitar que el texto rotado se corte.

## Conclusión de los Resultados

Gracias a estos cambios, al ejecutar el script con los datos actuales, el algoritmo ha determinado de manera autónoma que la agrupación más coherente y con menos ruido se logra utilizando **2 tópicos** tanto para herramientas como para beneficios. Esto sugiere que, actualmente, las descripciones de las ofertas tienden a dividirse principalmente en dos grandes bloques diferenciados dentro del conjunto de datos analizado.

## 4. Nuevas Visualizaciones Avanzadas (t-SNE, WordCloud, NetworkX, pyLDAvis)

Para complementar los gráficos de barras y mapas de calor básicos, se han integrado cuatro visualizaciones de machine learning mucho más potentes y atractivas para entender los clusters (agrupaciones) de ofertas y palabras clave:

### 4.1 Mapas de Agrupaciones 2D (t-SNE)
> **Archivos generados:** \	sne_herramientas.png\ y \	sne_beneficios.png\

**¿Qué es y cómo se interpreta?**
Es un gráfico de dispersión que reduce la alta dimensionalidad de las ofertas de trabajo a solo 2 dimensiones.
- **Cada punto** representa una oferta de trabajo individual.
- **El color** indica el tópico dominante asignado a esa oferta.
- **La distancia** entre puntos muestra la similitud en las herramientas/beneficios de las ofertas.

**Datos de interés:**
Si se ven islas muy separadas de colores distintos, significa que en el mercado existe una clara frontera entre pedir unas tecnologías u otras. Si los puntos se mezclan mucho, sugiere perfiles más \híbridos\ (Full Stack Data) o donde se exige un cruce de herramientas.

### 4.2 Nubes de Palabras (WordCloud)
> **Archivos generados:** \wordcloud_herramientas.png\ y \wordcloud_beneficios.png\

**¿Qué es y cómo se interpreta?**
Una representación visual donde el tamaño de la palabra es proporcional a la importancia (peso) de esa palabra dentro del tópico.

**Datos de interés:**
Ayuda a poner un nombre conceptual al clúster de un vistazo (ej. si ves grande \SQL
PowerBI
Tableau\, es claramente el clúster de BI). También permite detectar tecnologías dependientes o secundarias.

### 4.3 Grafo de Red (NetworkX)
> **Archivo generado:** \
etwork_herramientas.png\

**¿Qué es y cómo se interpreta?**
Un diagrama relacional de nodos y aristas.
- **Nodos centrales rojas:** Representan los Tópicos (T1, T2...).
- **Nodos azules:** Representan las herramientas.
- **Líneas (Grosor):** Conectan la herramienta con el tópico y el grosor indica el peso estadístico de esa relación.

**Datos de interés:**
Es la mejor gráfica para ilustrar el 'Ecosistema Tecnológico', mostrando rápidamente cómo gravitan ciertas herramientas órbita alrededor de un tópico focal.

### 4.4 Mapa Interactivo (pyLDAvis)
> **Archivos generados:** \graphs/LDA_model/pyldavis_herramientas.html\ y \pyldavis_beneficios.html\

**¿Qué es y cómo se interpreta?**
Un archivo interactivo para el navegador web. Es el estándar actual para comprender modelos LDA.
- **Panel Izquierdo (Intertopic Distance):** Muestra los tópicos como burbujas. El tamaño representa la popularidad de ese perfil en el mercado. La superposición indica perfiles tecnológicos que se piden conjuntamente.
- **Panel Derecho (Términos más Relevantes):** Gráfico de barras dinámico. Al pasar el ratón por una burbuja, muestra qué términos definen exclusivamente a ese tópico (barras rojas) frente a su uso general en el mercado (barras azules).

**Datos de interés:**
Permite ajustar la métrica λ (Lambda). Un valor bajo destaca términos muy *exclusivos* de ese perfil, mientras que un valor alto muestra términos muy *frecuentes* (aunque también se usen en otros perfiles).
