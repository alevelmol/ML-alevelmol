# Análisis y Preparación del Dataset `JOBS_COMPLETO_GPT.csv` para K-Prototypes

Este documento detalla el análisis del dataset `JOBS_COMPLETO_GPT.csv` y los pasos de preprocesamiento necesarios antes de entrenar un modelo de clustering basado en **K-Prototypes**.

## 1. Análisis Inicial del Dataset

El dataset contiene **1019 registros y 54 columnas**. Es una fuente de datos rica y adecuada para K-Prototypes porque combina diferentes tipos de variables:

*   **Variables Numéricas:** Salarios (`min_salary (GPT)`, `max_salary (GPT)`, `avg_salary (GPT)`), `Rating (GPT)`, `Company Age (GPT)`.
*   **Variables Categóricas:** `Industria`, `Size (GPT)`, `Sector (GPT)`, `Revenue (€) (GPT)`, `Type of Ownership (GPT)`, `Nivel`, `Jornada`.
*   **Variables Binarias (Booleanas o 0/1):** `Remoto`, habilidades tecnológicas (`python`, `excel`, `sql`, `aws`, etc.) y beneficios (`seguro`, `teletrabajo`, `curso`, etc.).
*   **Texto Libre / Identificadores:** `Id`, `Job`, `Description`, `Company`, `Location`, `Headquarters (GPT)`.
*   **Metadatos de LLM:** Columnas de control generadas por el prompt (ej. `Range Salary (LLM)`, `Desviation Range Salary`, etc.).

**¿Es el CSV correcto para empezar a implementar K-Prototypes directamente?**
**No.** K-Prototypes es sensible a valores nulos, diferencias de escala en variables numéricas y variables de alta cardinalidad o texto libre. El dataset requiere limpieza y transformación antes de ser introducido al modelo.

---

## 2. Pipeline de Preprocesamiento Necesario

Antes de entrenar el modelo, se deben aplicar los siguientes cambios al dataset:

### A. Limpieza de Columnas (Feature Selection)
1.  **Eliminar Identificadores y Texto Libre:** Descartar `Id`, `Job` (salvo que se agrupe en roles genéricos), `Description`. K-Prototypes no procesa texto libre.
2.  **Eliminar Metadatos del LLM:** Descartar las columnas de validación y extracción del LLM para evitar ruido (ej. `Range Salary (LLM)`, `Range Salary (GPT)`, `Desviation Range Salary`, `min_salary (LLM)`, `max_salary (LLM)`, `avg_salary (LLM)`, `Desviation min_salary`, etc.).
3.  **Reducir Multicolinealidad:** Mantener **solo** `avg_salary (GPT)` para representar el salario. Usar el mínimo, el máximo y el promedio simultáneamente daría un peso excesivo al salario en el cálculo de distancias del clustering.

### B. Tratamiento de Valores Nulos (Missing Values)
La implementación típica de K-Prototypes (ej. librería `kmodes`) no tolera valores nulos (NaNs).

*   **Categóricas con nulos:**
    *   `Location` (201 nulos) y `Headquarters (GPT)` (130 nulos): Imputar con el valor `"Unknown"`, `"Desconocido"` o la moda.
    *   `Funcion`, `Size`, `Sector`, `Revenue`, `Type of Ownership` (pocos nulos): Eliminar las filas (drop) o imputar con la moda.
*   **Numéricas con nulos:**
    *   `Rating (GPT)` (389 nulos) y `Company Age (GPT)` (268 nulos): Imputar usando la **mediana** o aplicar técnicas más avanzadas como `KNNImputer`.

### C. Reducción de Cardinalidad
Variables categóricas con demasiados valores únicos (alta cardinalidad) dispersan la distancia de Hamming.
*   Columnas como `Company`, `Location` o `Headquarters` deben agruparse (ej. quedarse con el top N y agrupar el resto en `"Otros"`), o bien ser excluidas del modelo y conservadas solo para la interpretación posterior de los clusters.

### D. Escalado de Variables Numéricas (¡Crítico!)
K-Prototypes utiliza la distancia Euclídea para las variables numéricas. Si no se escalan, las variables con magnitudes altas dominarán la asignación de clusters.
*   **Escalar obligatoriamente:** `avg_salary (GPT)`, `Company Age (GPT)` y `Rating (GPT)`. Se debe utilizar un `StandardScaler` (z-score) o un `MinMaxScaler`.

---

## 3. Siguientes Pasos para la Inicialización del Modelo

Una vez ejecutado el pipeline de preprocesamiento y obtenido un dataframe limpio, los pasos para implementar K-Prototypes en Python (usando la librería `kmodes.kprototypes`) son:

1.  **Separación de Datos:** Identificar claramente cuáles son los índices de las columnas numéricas y cuáles son categóricas (las binarias pueden tratarse como categóricas).
2.  **Conversión de Tipos (¡Advertencia Crítica con Variables Binarias!):** Asegurar que las numéricas sean tipo `float64` y las categóricas sean `object` o `string`. 
    *   **Cuidado con los 0 y 1:** La librería `kmodes` asume por defecto que cualquier columna con números enteros (`int64`, como tus variables de herramientas y beneficios: `python`, `sql`, `teletrabajo`) es una variable numérica y calculará distancias Euclídeas con ellas. **Debes convertir explícitamente estas columnas binarias a texto (`astype(str)`)** antes de introducirlas en el `.fit_predict()` para forzar al algoritmo a tratarlas como categorías y usar la distancia de Hamming.
3.  **Búsqueda del Número Óptimo de Clusters (K):**
    *   Ejecutar un bucle (por ejemplo, iterando `K` de 2 a 10).
    *   Aplicar el **Método del Codo (Elbow Method)**, graficando el atributo `.cost_` (coste/inercia) del modelo para cada valor de `K`.
    *   Seleccionar el valor de `K` en el punto de inflexión de la curva.
4.  **Entrenamiento Final:** Instanciar el modelo con el `K` óptimo:
    ```python
    from kmodes.kprototypes import KPrototypes
    kproto = KPrototypes(n_clusters=K, init='Cao', n_init=5, verbose=1)
    clusters = kproto.fit_predict(df_limpio, categorical=indices_categoricos)
    ```
5.  **Análisis de Clústeres:** Examinar los centroides/prototipos resultantes (`kproto.cluster_centroids_`) para interpretar las características definitorias de cada grupo de ofertas de trabajo.

---

## 4. Selección de Variables para el Modelo

Para evitar la maldición de la dimensionalidad y conseguir clústeres bien definidos basados en el **Tech Stack** y la **Cultura de Compensación**, se ha seleccionado el siguiente subconjunto de variables para entrenar el modelo:

### Variables Numéricas (2 variables)
Se utilizarán sus versiones escaladas (Min-Max) para garantizar que ambas tengan el mismo peso en el cálculo de la distancia Euclídea:
1.  `scaled_salary`
2.  `scaled_rating`

### Variables Categóricas Base (5 variables)
Aportan el contexto de negocio de la oferta y la empresa:
3.  `Nivel`
4.  `Sector (GPT)`
5.  `Company Age (GPT)` (Categorizada: Startup, Joven, Madura, Consolidada, Desconocida)
6.  `Size (GPT)`
7.  `Remoto`

### Variables Categóricas de Herramientas (15 variables)
*Nota: Originalmente valores 0/1. Deben convertirse a `str` antes del entrenamiento.*
8 a 22: `python`, `excel`, `hadoop`, `spark`, `tableau`, `azure`, `sql`, `etl`, `snowflake`, `powerbi`, `aws`, `r`, `gcp`, `airflow`, `looker`

### Variables Categóricas de Beneficios (10 variables)
*Nota: Originalmente valores 0/1. Deben convertirse a `str` antes del entrenamiento.*
23 a 32: `formacion`, `familia`, `seguro`, `medico`, `guarderia`, `transporte`, `teletrabajo`, `curso`, `vehiculo`, `comedor`
