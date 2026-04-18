# Ejecución del Modelo K-Prototypes: Paso a Paso

Este documento registra las decisiones y pasos de código implementados en la primera versión del modelo (`src/model/train_kprototype.py`).

## Paso 1: Carga y Selección de Datos
El modelo lee el dataset enriquecido `data/JOBS_CON_HERRAMIENTAS_TFIDF_LIMPIAS.csv`, generado por el pipeline TF-IDF expandido. Selecciona el subconjunto de variables para evitar la maldición de la dimensionalidad:
- **Numéricas (2)**: `scaled_salary`, `scaled_rating`
- **Categóricas Base (5)**: `Nivel`, `Sector (GPT)`, `Company Age (GPT)`, `Size (GPT)`, `Remoto`
- **Herramientas (50)**, organizadas por categoría:
  - *Lenguajes*: `python`, `r`, `sql`, `scala`, `java`, `javascript`, `html`, `vba`
  - *BI / Visualización*: `tableau`, `powerbi`, `looker`, `excel`, `qlik`, `mode`, `powerpoint`
  - *Cloud / DW*: `aws`, `azure`, `gcp`, `snowflake`, `redshift`, `bigquery`, `databricks`
  - *Ingeniería de datos*: `spark`, `hadoop`, `kafka`, `airflow`, `dbt`, `etl`, `git`, `docker`, `kubernetes`, `linux`, `api`, `hive`
  - *ML / Ciencia de datos*: `pandas`, `numpy`, `scikit learn`, `tensorflow`, `pytorch`, `matplotlib`, `seaborn`, `plotly`, `spss`, `sas`
  - *Bases de datos y entornos*: `mysql`, `postgresql`, `mongodb`, `oracle`, `json`, `jupyter`
- **Beneficios (10)**: `formacion`, `familia`, `seguro`, `medico`, `guarderia`, `transporte`, `teletrabajo`, `curso`, `vehiculo`, `comedor`

El script incluye un filtro defensivo que omite automáticamente cualquier columna listada que no esté presente en el CSV, por lo que es robusto a cambios futuros en el dataset.

## Paso 2: Tratamiento de Binarios (0/1)
Para evitar que el algoritmo K-Prototypes procese las habilidades y beneficios (que contienen valores enteros `0` y `1`) como números continuos y estropee el cálculo de distancias euclidianas, se realiza una conversión explícita en el código:
```python
for col in tools_cols + benefits_cols:
    df[col] = df[col].astype(str)
```
Esto fuerza a la librería `kmodes` a utilizar la **distancia de Hamming** (coincidencia de categorías) para estas variables, tal como exige la teoría. La variable `Remoto` (booleana) también se convierte a string de forma preventiva.

## Paso 3: Identificación de Índices Categóricos
El algoritmo K-Prototypes requiere que se le indique explícitamente qué columnas de la matriz deben tratarse como categorías. En el script, se calculan dinámicamente las posiciones (`get_loc()`) de todas las columnas que no son el salario ni el rating, asegurando que se pase el parámetro `categorical=cat_indices` correctamente al modelo.

## Paso 4: Método del Codo (Elbow Method)

Se ha implementado una función `find_optimal_k` para resolver uno de los mayores problemas del clustering: **¿Cómo sabemos en cuántos grupos (K) debemos dividir nuestros datos?** El algoritmo K-Prototypes no sabe cuántos tipos de ofertas de empleo existen en el mercado; nosotros tenemos que decírselo. Para no adivinar este número al azar, utilizamos el **Método del Codo**.

### ¿Qué es el Método del Codo y cómo funciona?

Para entenderlo, primero debemos comprender qué es el **Coste** (también llamado *Inercia* en otros algoritmos como K-Means). 
El coste es una métrica que calcula **cuánto se parecen entre sí los elementos que están dentro del mismo clúster**. Matemáticamente, mide la distancia entre cada oferta de empleo y el "centro" (centroide) de su clúster. 
- Si el coste es **muy alto**, significa que las ofertas dentro de un mismo clúster son muy diferentes entre sí (están muy dispersas).
- Si el coste es **muy bajo**, significa que las ofertas dentro del clúster son prácticamente idénticas (están muy juntas).

**La trampa del Coste:**
Si tienes 1.000 ofertas de empleo y creas 1.000 clústeres (K=1000), cada oferta será su propio clúster. La distancia al centro será cero y el coste será perfecto (0). Pero esto no nos sirve para nada; el objetivo del clustering es resumir la información en unos pocos grupos útiles, no dejarla como estaba.

**El procedimiento del Codo:**
1. El script ejecuta el algoritmo K-Prototypes varias veces, empezando con 2 clústeres (K=2), luego con 3, con 4, y así sucesivamente hasta llegar a un máximo (por ejemplo, K=8 o K=10).
2. Para cada intento, guarda el "Coste" resultante.
3. Finalmente, dibuja una gráfica de líneas donde el eje X es el número de clústeres (K) y el eje Y es el Coste.

### ¿Cómo se lee la gráfica?
A medida que aumentamos el número de clústeres, el coste *siempre* va a bajar. Sin embargo, no baja de forma constante:
- Al pasar de K=2 a K=3 o K=4, veremos una **caída drástica** y en picado en la gráfica. Esto indica que añadir un nuevo clúster está ayudando muchísimo a separar ofertas que eran muy distintas.
- Llega un punto en el que añadir más clústeres (ej. pasar de K=5 a K=6) hace que la línea baje muy poquito. A partir de aquí, el modelo está empezando a separar cosas que en realidad son muy parecidas, sobre-complicando el análisis sin aportar valor real.

**El "Codo":** Ese punto exacto donde la gráfica deja de caer en picado y empieza a aplanarse formando una curva suave, se parece al codo de un brazo humano. **Ese punto de inflexión es el valor óptimo de K**. Nos indica el equilibrio perfecto: hemos creado suficientes clústeres para capturar la diversidad del mercado, pero no tantos como para que la información sea imposible de analizar.

- El script genera automáticamente esta gráfica de validación y la exporta en `docs/codo_kprototypes.png` para que podamos observarla y decidir el K final antes del entrenamiento definitivo.

## Paso 5: Entrenamiento Final, Cálculo de Centroides y Exportación

Una vez determinado el número óptimo de clústeres (K) mediante el método del codo, procedemos al entrenamiento definitivo. El algoritmo K-Prototypes no es un proceso de un solo paso, sino un bucle iterativo que busca la estabilidad matemática. A continuación se detalla cómo el modelo llega a sus conclusiones:

### 1. Inicialización de Centroides (Método 'Cao')
El modelo no empieza colocando los centroides (los "perfiles ideales" de cada grupo) al azar. En nuestro script, instanciamos el modelo con `init='Cao'`. Este método es específico para datos mixtos y funciona así:
*   **Análisis previo:** Antes de agrupar nada, el algoritmo escanea todo el dataset contando las frecuencias de las categorías (ej. cuántas veces aparece `python=1`, cuántas veces el Sector es `Information Technology`).
*   **Colocación inteligente:** Utiliza estas frecuencias, junto con la densidad de las variables numéricas (Salario y Rating), para colocar los K centroides iniciales en las zonas donde hay mayor concentración de ofertas. Esto evita que el modelo cree clústeres vacíos o tarde demasiado en converger.

### 2. Fase de Asignación (Cálculo de Distancias)
Con los centroides provisionales en el mapa, el modelo evalúa cada oferta de empleo individualmente y calcula su "distancia" a cada centroide para decidir a qué grupo pertenece. Como tenemos datos mixtos, utiliza una métrica combinada:
*   **Para el Salario y Rating (Numéricas):** Utiliza la **Distancia Euclidiana** clásica. Mide la diferencia numérica directa.
*   **Para las Herramientas, Beneficios y Atributos (Categóricas/Binarias):** Utiliza la **Distancia de Matching o Hamming**. Básicamente, cuenta cuántos atributos coinciden exactamente. Si la oferta pide `AWS` y el centroide también, la distancia es 0 (están cerca); si no coinciden, la distancia es 1.
*   **Ponderación (Gamma):** El algoritmo suma ambas distancias. Para evitar que las variables numéricas (que pueden tener rangos muy amplios) aplasten a las categóricas, K-Prototypes utiliza un parámetro llamado $\gamma$ (gamma) que equilibra el peso de ambos mundos.
*   Cada oferta se asigna al clúster cuyo centroide le resulte matemáticamente más "cercano".

### 3. Fase de Actualización (Recálculo del Centroide)
Una vez que todas las ofertas han sido asignadas a un grupo provisional, los centroides se han quedado "descentrados". El algoritmo recalcula la posición exacta de cada centroide basándose en las ofertas que acaban de entrar en su grupo:
*   **Para Salario y Rating:** El nuevo centroide adopta la **media aritmética** exacta de todas las ofertas de su grupo.
*   **Para las Categorías y Binarios:** El nuevo centroide adopta la **moda (el valor más frecuente)**. Si el 80% de las ofertas asignadas a este grupo piden `excel`, el centroide se actualiza para exigir `excel`.

### 4. Convergencia
Como los centroides se han movido a una nueva posición (el verdadero centro de sus grupos), las distancias han cambiado. El modelo vuelve al punto 2: recalcula todas las distancias y reasigna las ofertas. 
Este bucle (Asignar $\rightarrow$ Recalcular Centroide $\rightarrow$ Asignar) se repite continuamente. El entrenamiento termina (converge) en el momento exacto en el que **ninguna oferta de empleo cambia de clúster** de una iteración a otra. Se ha alcanzado la estabilidad matemática.

### 5. Asignación y Exportación
Una vez entrenado y estabilizado (`.fit_predict()`):
1. Se extrae la etiqueta final del clúster resultante (`Cluster 0`, `Cluster 1`...) y se asigna como una nueva columna a las filas del **dataset original completo**. De este modo, los salarios y ratings conservan sus valores originales interpretables (en euros o dólares) para el análisis posterior, en lugar de mantener sus versiones escaladas de 0 a 1.
2. El dataset ya etiquetado se exporta a `data/JOBS_CLUSTERED.csv`.
3. El "cerebro" del modelo (el objeto entrenado con la posición final de sus centroides) se serializa mediante `joblib` y se guarda en `models/kprototypes_model.pkl`. Esto permite predecir a qué clúster pertenecería una nueva oferta de empleo en el futuro sin tener que repetir todo este proceso computacional.

## Paso 6: Visualización de Clústeres con Seaborn
Para facilitar la interpretación de los clústeres generados y entender **por qué el modelo agrupó los datos de esta manera**, se ha implementado la función `generate_visualizations()` que utiliza la librería `seaborn` para crear las siguientes gráficas avanzadas en la carpeta `docs/`:

### 1. Distribución de tamaños (`cluster_distribution.png`)
Un gráfico de barras (`countplot`) para visualizar cuántas ofertas de empleo han caído en cada clúster.
* **Cómo leer esta gráfica:** El eje X muestra el número de clúster (0, 1, 2...) y el eje Y muestra la cantidad de ofertas. Si un clúster tiene 800 ofertas y los demás tienen 50, el modelo está desequilibrado. Lo ideal es encontrar grupos con un tamaño lo suficientemente representativo para definir una "tendencia" en el mercado laboral.

### 2. Salario por Clúster (`cluster_salary_boxplot.png`)
Un `boxplot` (diagrama de caja) para observar la mediana, cuartiles y *outliers* del salario en cada grupo.
* **Cómo leer esta gráfica:** 
  - La **línea central** de la caja es la **mediana** del salario (el sueldo "típico" de ese grupo).
  - La **caja** en sí representa el 50% central de las ofertas (donde se concentra la mayoría). Si la caja es muy alargada, hay mucha desigualdad salarial en ese clúster. Si es bajita y compacta, todas las empresas pagan casi lo mismo.
  - Los **puntos sueltos** por encima o por debajo son *outliers* (ofertas excepcionalmente bien o mal pagadas en comparación con el resto de su grupo).

### 3. Rating por Clúster (`cluster_rating_boxplot.png`)
Un diagrama de caja idéntico al anterior, pero evaluando el prestigio medio (Rating) de las empresas de cada clúster.
* **Cómo leer esta gráfica:** Busca diferencias en la mediana. Si el Clúster 1 tiene una caja que oscila entre 4.0 y 4.8, y el Clúster 2 oscila entre 2.5 y 3.2, has descubierto un nicho de empresas "muy valoradas" frente a otro de empresas "poco valoradas".

### 4–9. Heatmaps por Categoría de Herramienta
Con 50 herramientas, un único heatmap sería ilegible. Se generan **6 heatmaps temáticos independientes**, cada uno con su paleta de color propia para facilitar la lectura:

| Archivo | Categoría | Paleta |
|---|---|---|
| `heatmap_lenguajes.png` | Lenguajes de programación | Azul |
| `heatmap_bi_viz.png` | BI y Visualización | Naranja |
| `heatmap_cloud_dw.png` | Cloud y Data Warehouse | Morado |
| `heatmap_ingenieria.png` | Ingeniería de Datos | Verde |
| `heatmap_ml.png` | ML / Ciencia de Datos | Rojo |
| `heatmap_bbdd.png` | Bases de Datos y Entornos | Amarillo-Marrón |

* **Cómo leer estos heatmaps:** Cada celda muestra el porcentaje de ofertas de ese clúster que exigen la herramienta. Los colores más oscuros indican mayor frecuencia.
  - **Ejemplo práctico:** Si en `heatmap_ml.png` el Clúster 2 tiene valores altos en `tensorflow`, `pytorch` y `sklearn`, es el arquetipo **"Data Scientist / ML Engineer"**. Si `heatmap_bi_viz.png` muestra que el Clúster 0 está saturado de `excel` y `powerbi`, es el arquetipo **"Analista de Negocio Tradicional"**.

### 10. Heatmap Global de Herramientas (`cluster_tools_heatmap.png`)
Vista panorámica con las **50 herramientas** en una sola imagen de gran formato. Útil para comparar perfiles completos entre clústeres de un solo vistazo.

### 11. Perfil Holístico - Heatmap Combinado (`cluster_combined_heatmap.png`)
Combina las 50 herramientas tecnológicas con los 10 beneficios sociales. Define la cultura completa de la empresa.
* **Cómo leer esta gráfica:** Permite cruzar stack tecnológico con política de empresa.
  - **Ejemplo práctico:** Puedes descubrir que las empresas que piden tecnologías Cloud de vanguardia (`gcp`, `aws`) suelen tener porcentajes altísimos de `teletrabajo` y `seguro`, mientras que los clústeres enfocados en `excel` suelen ofrecer más `comedor` o `transporte`.

### 12. Segmentación Salario vs Rating (`scatter_salary_rating.png`)
Un gráfico de dispersión (`scatterplot`) que sitúa cada oferta en un eje 2D coloreado por clúster.
* **Cómo leer esta gráfica:** 
  - Eje X = Nota de la empresa. Eje Y = Salario. 
  - Busca "nubes" de colores. Si los puntos verdes están arriba a la izquierda y los morados abajo a la derecha, significa que el modelo ha diferenciado entre **"Empresas tóxicas (baja nota) que pagan mucho para retener talento"** y **"Startups amadas (alta nota) que no pueden permitirse grandes sueldos"**. Si los colores están todos mezclados, significa que la relación salario-rating no fue el factor decisivo para que el algoritmo creara los clústeres.

### 13. Impacto de la Exigencia Técnica (`boxplot_salary_vs_num_tools.png`)
Calcula cuántas herramientas exige cada oferta en total (de 0 a 50) y grafica su relación con el salario, dividido por clúster.
* **Cómo leer esta gráfica:** 
  - Eje X = Número total de herramientas pedidas. Eje Y = Salario. 
  - Observa la tendencia visual: ¿La curva general sube hacia la derecha? Si es así, el mercado laboral premia a los "todoterrenos" (más herramientas = más sueldo). 
  - Observa los colores: Quizás el Clúster 0 siempre pide 6-8 herramientas y paga mucho, mientras que el Clúster 1 se concentra en la parte izquierda (pidiendo solo 1 o 2 herramientas) y paga menos. Esto valida que la exigencia técnica es un pilar fundamental en la segmentación salarial.

## Paso 7: Diagnóstico y Explicabilidad del Modelo (Carpeta `graphs/`)
Es crucial no solo mostrar los resultados, sino explicar **cómo y por qué** el modelo ha llegado a esas conclusiones. Se ha creado el script `analyze_kprototype_model.py` que genera gráficos analíticos en la carpeta `graphs/`:

### 1. Importancia de las Variables (`feature_importance.png`)
Calculada mediante *Permutation Importance* (midiendo cuántas ofertas cambian de clúster si mezclamos aleatoriamente una columna).
* **Cómo leer esta gráfica:** Las barras más largas arriba son las variables que el algoritmo consideró más vitales para separar a las empresas. Si `python`, `Company Age` o `scaled_salary` están arriba, significa que el mercado laboral se segmenta fuertemente por la adopción tecnológica y el tamaño/edad de la empresa. Las variables con 0% de importancia son ruido que el modelo ha ignorado.

### 2. Valores de los Centroides Numéricos (`centroids_numerical.png`)
Muestra el "corazón" matemático de cada clúster.
* **Cómo leer esta gráfica:** Al estar los salarios y ratings escalados (de 0 a 1), podemos compararlos directamente. Si un clúster tiene la barra de `scaled_salary` altísima pero la de `scaled_rating` muy baja, es el clúster del "Sueldo de retención en empresas mal valoradas".

### 3. Pureza de Categorías (`cluster_composition_sector.png` y `_nivel.png`)
Gráficos de barras apiladas al 100% que muestran la composición demográfica interna de cada clúster.
* **Cómo leer esta gráfica:** Si en la gráfica del Sector, la barra del Clúster 1 es de un solo color sólido (ej. "Information Technology"), significa que el modelo ha creado un nicho industrial perfecto. Si las barras tienen muchos colores mezclados a partes iguales, significa que el Sector no fue relevante para la agrupación y el modelo se basó en el salario o las herramientas para formar ese clúster.
