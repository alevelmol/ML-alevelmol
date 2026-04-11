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
Estos archivos HTML son la salida interactiva de `pyLDAvis`, una de las formas más útiles de inspeccionar visualmente un modelo LDA. No solo muestran los tópicos, sino también cómo se relacionan entre sí y qué palabras los definen con más claridad.

El visor se divide en dos zonas principales:
- **Panel izquierdo (Intertopic Distance Map):** cada burbuja representa un tópico.
- **Panel derecho (Top Relevant Terms):** muestra las palabras más representativas del tópico seleccionado.

#### Panel izquierdo: distancia entre tópicos
La parte izquierda responde a la pregunta de si el modelo ha encontrado grupos realmente distintos o si, por el contrario, está separando artificialmente términos muy parecidos.
- **Cada burbuja** es un tópico del modelo.
- **El tamaño de la burbuja** indica cuánto peso tiene ese tópico dentro del corpus.
- **La distancia entre burbujas** refleja similitud semántica: tópicos cercanos comparten vocabulario o contexto.
- **La superposición parcial** entre burbujas sugiere que hay descripciones que mezclan varios perfiles, algo habitual en ofertas con beneficios o herramientas combinadas.

En este proyecto, cuando el HTML muestra solo **2 tópicos**, la lectura es directa: el corpus se está organizando en dos grandes bloques de significado. Si las burbujas aparecen separadas, el modelo ha distinguido bien esos bloques; si están más próximas o solapadas, significa que hay una frontera difusa entre ellos.

#### Panel derecho: términos más relevantes
La parte derecha permite entender qué palabras justifican cada tópico.
- **Barras rojas:** peso de la palabra dentro del tópico elegido.
- **Barras azules:** frecuencia global de esa misma palabra en todo el corpus.
- **Cuanto más diferencial es una barra roja respecto a la azul, más exclusiva es esa palabra del tópico.**

Esto es importante porque una palabra muy frecuente en todo el dataset no siempre define bien un tópico. Por ejemplo, en beneficios, palabras como `remote`, `training` o `flexible` pueden aparecer mucho, pero no necesariamente describen por sí solas un perfil único si también están distribuidas entre varios tópicos.

#### Qué revela el HTML de beneficios
El archivo `pyldavis_beneficios.html` refleja, a nivel interpretativo, dos agrupaciones bastante claras:
- **Tópico orientado a formación y flexibilidad:** aparecen términos como `education`, `training`, `learning`, `remote`, `hybrid`, `remoto`, `teletrabajo`, `flexibility`, `desarrollo profesional` o `career development`.
- **Tópico orientado a compensación y bienestar:** aparecen términos como `dental`, `medical`, `health`, `401k`, `bonuses`, `bonus`, `gym`, `fitness`, `pension plan`, `vacation` o `wellness`.

La lectura práctica es que el modelo está separando los beneficios en dos ejes dominantes: uno ligado al desarrollo profesional y a la modalidad de trabajo, y otro ligado a retribución, salud y perks corporativos. Esta separación encaja con el comportamiento esperado en ofertas del mercado laboral, donde los beneficios suelen agruparse en esas dos grandes familias.

#### Parámetro λ (Lambda)
El panel derecho permite ajustar λ, que controla el equilibrio entre palabras:
- **Más exclusivas del tópico** cuando λ es bajo.
- **Más frecuentes en todo el corpus** cuando λ es alto.

En la práctica:
- Un λ bajo sirve para poner nombre al tópico con palabras muy distintivas.
- Un λ alto sirve para ver el vocabulario más común asociado a ese tópico.

#### Utilidad analítica del HTML
Este HTML es especialmente valioso porque complementa los gráficos estáticos:
- Ayuda a validar si el número de tópicos elegido tiene sentido.
- Permite detectar solapamientos entre tópicos demasiado parecidos.
- Facilita la interpretación manual del modelo antes de presentar resultados.
- Sirve para justificar, con evidencia visual, por qué ciertas ofertas se agrupan juntas.

En resumen, `pyldavis_beneficios.html` no solo muestra palabras sueltas: permite ver la estructura interna del modelo, qué tópicos dominan el corpus y qué vocabulario los define con mayor precisión.

---

## 5. Mejoras al Algoritmo LDA (Correcciones y Optimizaciones)

Tras un análisis detallado del pipeline completo, se identificaron cuatro problemas en la implementación original del algoritmo LDA y se aplicaron las correcciones correspondientes.

### 5.1 Bug crítico: herramientas con caracteres especiales nunca detectadas

**Problema:** La función `limpiar_texto` aplicaba un regex agresivo (`[^a-záéíóúñ\s]`) que eliminaba todos los caracteres no alfabéticos del texto **antes** de pasarlo al tokenizador. Esto provocaba que herramientas como `c#`, `c++`, `docker-compose`, `scikit-learn` o `gitlab-ci` llegaran al tokenizador ya mutiladas (`c`, `c`, `dockercompose`...) y nunca coincidieran con las entradas del diccionario `herramientas_tech`.

**Corrección aplicada:** Se creó una variable separada `descripciones_para_tools` que solo aplica `str.lower()` (sin limpiar caracteres especiales) y se usa exclusivamente para el vectorizador de herramientas. Además, se corrigió el regex del `custom_tokenizer` para que capture patrones técnicos completos:

```python
# Antes (roto):
words = re.findall(r'\b\w+(?:-\w+)*\b', text)   # no captura c# ni c++

# Después (corregido):
words = re.findall(r'[a-zA-Z][a-zA-Z0-9#\+\-\.]*', text)  # captura c#, c++, docker-compose, etc.
```

**Impacto:** Herramientas populares en el mercado como `c#`, `c++`, `scikit-learn`, `gitlab-ci` o `docker-compose` ahora son detectadas y contribuyen correctamente a los tópicos.

### 5.2 Sesgo estructural hacia 2 tópicos en la función de evaluación

**Problema:** La penalización por superposición de palabras entre tópicos usaba el conteo absoluto de palabras compartidas:

```python
score_final = avg_coherencia - (overlap * 0.5)
```

Con esta fórmula, al evaluar un modelo de N tópicos hay `N*(N-1)/2` pares posibles. Un modelo de 8 tópicos puede acumular hasta 28 veces más overlap que uno de 2 tópicos aunque el overlap *por par* sea idéntico. Esto creaba un sesgo matemático que casi siempre favorecía el mínimo posible (2 tópicos), independientemente de la estructura real de los datos.

**Corrección aplicada:** La penalización se normaliza dividiendo el overlap total entre el número de pares de tópicos, obteniendo el overlap *promedio por par*:

```python
n_pairs = max(n_topics * (n_topics - 1) / 2, 1)
avg_overlap_per_par = overlap / n_pairs
score_final = avg_coherencia - (avg_overlap_per_par * 0.5)
```

**Impacto:** La selección del número óptimo de tópicos es ahora justa e independiente de cuántos tópicos se estén comparando. Si los datos tienen estructura real para 4 o 5 tópicos distintos, el algoritmo ahora puede detectarlo.

### 5.3 Convergencia prematura del modelo LDA

**Problema:** El parámetro `max_iter=20` es insuficiente para que el algoritmo LDA con `learning_method='online'` converja correctamente. Los modelos con más tópicos (6, 7, 8...) requieren más iteraciones para estabilizarse. Al evaluarlos con un modelo sub-convergido, sus scores aparecían artificialmente bajos, reforzando indirectamente el sesgo hacia menos tópicos descrito en el punto anterior.

**Corrección aplicada:** Se aumentó a `max_iter=50`, que garantiza convergencia práctica para el tamaño de corpus de este proyecto sin un coste computacional excesivo.

**Impacto:** Los modelos con muchos tópicos se evalúan en igualdad de condiciones, con sus representaciones reales y no con estados intermedios del entrenamiento.

### 5.4 Vocabulario ruidoso por `min_df=1`

**Problema:** El parámetro `min_df=1` en el `CountVectorizer` incluía en el vocabulario términos que aparecen en un único documento. En términos de herramientas técnicas, esto puede añadir ruido al modelo LDA (errores tipográficos, acrónimos únicos, etc.) sin aportar información estadísticamente relevante.

**Corrección aplicada:** Se cambió a `min_df=2`, de forma que solo se incluyen términos que aparecen en al menos 2 documentos distintos, asegurando que tienen relevancia estadística en el corpus.

**Impacto:** Vocabulario más limpio y representativo, lo que mejora la calidad de los pesos aprendidos por LDA.

### Resumen de cambios

| Aspecto | Antes | Después |
|---|---|---|
| Detección de `c#`, `c++`, `docker-compose` | No detectadas (bug) | Detectadas correctamente |
| Penalización de overlap | Absoluta (`overlap * 0.5`) | Normalizada por pares (`avg_overlap/par * 0.5`) |
| Iteraciones LDA | `max_iter=20` | `max_iter=50` |
| Umbral de vocabulario | `min_df=1` | `min_df=2` |
