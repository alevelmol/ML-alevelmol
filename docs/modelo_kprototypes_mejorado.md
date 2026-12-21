# Modelo K-Prototypes Mejorado: Cambios y Comparativa con el Modelo Base

Este documento explica las diferencias técnicas entre el modelo base (`train_kprototype.py`) y el modelo mejorado (`train_kprototype_improved.py`), y describe cómo ejecutarlo para obtener las gráficas comparativas.

---

## ¿Qué problema resolvemos con el modelo mejorado?

El modelo base funciona correctamente, pero arrastra un problema estructural conocido como **maldición de la dimensionalidad**. Al pasar ~60 columnas binarias individuales de herramientas y beneficios como variables categóricas, el algoritmo K-Prototypes tiene que calcular distancias de Hamming sobre un espacio muy disperso: la mayoría de las ofertas tienen `0` en casi todas las herramientas, por lo que todas parecen "similares" aunque sean perfiles muy distintos.

El modelo mejorado resuelve esto con cuatro cambios concretos.

---

## Mejora 1: Feature Engineering — Scores Temáticos

**El cambio más importante.** En lugar de pasar 50+ columnas binarias al modelo, se agregan en **8 scores numéricos** que resumen el perfil tecnológico de cada oferta:

| Score | Herramientas incluidas |
|---|---|
| `score_lenguajes` | `python`, `r`, `sql`, `scala`, `java`, `javascript`, `html`, `vba` |
| `score_bi_viz` | `tableau`, `powerbi`, `looker`, `excel`, `qlik`, `mode`, `powerpoint` |
| `score_cloud_dw` | `aws`, `azure`, `gcp`, `snowflake`, `redshift`, `bigquery`, `databricks` |
| `score_ingenieria` | `spark`, `hadoop`, `kafka`, `airflow`, `dbt`, `etl`, `hive` |
| `score_devops` | `docker`, `git`, `kubernetes`, `linux`, `api` |
| `score_ml` | `pandas`, `numpy`, `scikit learn`, `tensorflow`, `pytorch`, `matplotlib`, `seaborn`, `plotly`, `spss`, `sas` |
| `score_bbdd` | `mysql`, `postgresql`, `mongodb`, `oracle`, `json`, `jupyter` |
| `score_beneficios` | `formacion`, `familia`, `seguro`, `medico`, `guarderia`, `transporte`, `teletrabajo`, `curso`, `vehiculo`, `comedor` |

Además se añade `total_tools` como suma global de todas las herramientas.

**¿Por qué mejora esto el modelo?**  
Un data scientist senior que pide `tensorflow`, `pytorch` y `sklearn` tiene `score_ml=3`. Una oferta de analista de negocio que solo pide `excel` tiene `score_ml=0`. La **distancia euclídea** entre ambas (`3 vs 0`) es mucho más informativa que comparar 10 columnas de ceros y unos individuales. El algoritmo puede diferenciar perfiles con una señal mucho más limpia.

### Comparativa de dimensiones del espacio de entrada

| | Modelo Base | Modelo Mejorado |
|---|---|---|
| Variables numéricas | 2 (`scaled_salary`, `scaled_rating`) | 11 (2 originales + 8 scores + `total_tools`) |
| Variables categóricas | 5 + 50 herramientas + 10 beneficios = **65** | **5** (solo las categóricas base) |
| Total columnas | **67** | **16** |

---

## Mejora 2: Búsqueda del Gamma Óptimo (Gamma Tuning)

El parámetro `gamma` controla el balance entre la distancia euclídea (variables numéricas) y la distancia de Hamming (variables categóricas). El modelo base usa el valor por defecto implícito de la librería, que no está ajustado a los datos concretos.

El modelo mejorado prueba automáticamente los valores:

```
gamma ∈ [0.1, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0]
```

Para cada valor entrena el modelo con K=4 y mide el **Silhouette Score**. El gamma que maximiza esta métrica es el que se usa en el entrenamiento final.

**Intuición del parámetro:**
- `gamma bajo (< 0.5)` → las variables categóricas (Sector, Nivel...) tienen más peso en la agrupación.
- `gamma alto (> 1.5)` → las variables numéricas (salario, scores de herramientas) dominan la distancia.

El gráfico `docs/gamma_tuning.png` muestra visualmente cómo evoluciona el Silhouette Score y el índice Davies-Bouldin con cada valor de gamma.

---

## Mejora 3: Métricas de Validación Múltiples

El modelo base solo usa el **coste (inercia)** para evaluar la calidad del clustering. El coste siempre baja al aumentar K, por lo que no sirve para comparar modelos directamente. El modelo mejorado añade tres métricas complementarias:

| Métrica | Qué mide | Mejor valor |
|---|---|---|
| **Silhouette Score** | Cohesión interna y separación entre clústeres | Más alto (`↑`) |
| **Davies-Bouldin Index** | Ratio entre dispersión interna y separación entre clústeres | Más bajo (`↓`) |
| **Calinski-Harabasz Index** | Varianza entre clústeres respecto a varianza dentro | Más alto (`↑`) |

Estas métricas permiten una **comparativa objetiva** entre el modelo base y el mejorado (gráfico `docs/model_comparison.png`).

---

## Mejora 4: Mayor Exploración de Inicialización (`n_init=15`)

K-Prototypes con inicialización `Cao` puede converger a un mínimo local dependiendo de cómo se distribuyen los datos. Con `n_init=5` (modelo base) el riesgo es moderado.

El modelo mejorado usa `n_init=15`: entrena el modelo 15 veces con semillas distintas y se queda con el resultado de menor coste. Esto triplica el tiempo de entrenamiento pero garantiza una convergencia más robusta.

---

## Resumen de diferencias

| Aspecto | Modelo Base | Modelo Mejorado |
|---|---|---|
| Script | `train_kprototype.py` | `train_kprototype_improved.py` |
| Espacio de entrada | 67 columnas (50+ binarias como categóricas) | 16 columnas (scores numéricos agregados) |
| Gamma | Por defecto de la librería | Buscado automáticamente sobre 8 valores |
| `n_init` | 5 | 15 |
| Métricas de validación | Solo coste (inercia) | Coste + Silhouette + Davies-Bouldin + Calinski-Harabasz |
| Modelo guardado | `models/kprototypes_model.pkl` | `models/kprototypes_improved_pipeline.pkl` |
| Dataset de salida | `data/JOBS_CLUSTERED.csv` | `data/JOBS_CLUSTERED_IMPROVED.csv` |
| Comparativa automática | No | Sí (`docs/model_comparison.png`) |

---

## Gráficas generadas

Al ejecutar el modelo mejorado se generan los siguientes archivos nuevos en la carpeta `docs/`:

| Archivo | Descripción |
|---|---|
| `gamma_tuning.png` | Silhouette y Davies-Bouldin para cada valor de gamma probado |
| `codo_kprototypes_improved.png` | Coste + Silhouette por K (gráfico doble) |
| `model_comparison.png` | Comparativa de métricas: modelo base vs mejorado |
| `model_comparison_metrics.csv` | Tabla numérica con la comparativa de métricas |

---

## Cómo ejecutar el modelo mejorado

### Prerequisitos

Asegúrate de tener el modelo base ya entrenado. Si no lo tienes, ejecuta primero:

```bash
python src/model/train_kprototype.py
```

Esto genera `models/kprototypes_model.pkl` y `data/JOBS_CLUSTERED.csv`, que el modelo mejorado necesita para la comparativa.

### Ejecución

Desde la **raíz del proyecto** (`ml-glassdoor/`):

```bash
python src/model/train_kprototype_improved.py
```

> Si usas el entorno virtual del proyecto, actívalo antes:
> ```bash
> # Windows
> venv\Scripts\activate
> 
> # Mac / Linux
> source venv/bin/activate
> ```

### ¿Qué ocurre durante la ejecución?

El script ejecuta cuatro fases en orden:

1. **Feature Engineering** — transforma las ~60 columnas binarias en 8 scores temáticos.
2. **Gamma Tuning** — prueba 8 valores de gamma con K=4 e imprime las métricas por pantalla. Guarda `docs/gamma_tuning.png`.
3. **Búsqueda de K óptimo** — aplica el método del codo con el gamma elegido. Guarda `docs/codo_kprototypes_improved.png`.
4. **Entrenamiento final + Comparativa** — entrena con `n_init=15` y genera la comparativa automática con el modelo base. Guarda `docs/model_comparison.png` y `docs/model_comparison_metrics.csv`.

### Ajustar el K final

Por defecto el script usa `k_optimo = 4`. Después de ver el gráfico `codo_kprototypes_improved.png`, si el codo sugiere un K distinto, cambia esta línea al final del script:

```python
# src/model/train_kprototype_improved.py  —  línea ~185
k_optimo = 4   # <-- cambia este valor según el gráfico
```

Y vuelve a ejecutar el script para regenerar el modelo y la comparativa con el K elegido.

---

## Interpretación de los resultados comparativos

El archivo `docs/model_comparison.png` muestra tres gráficos de barras en paralelo:

- **Silhouette más alto en el modelo mejorado** → los clústeres están más cohesionados y bien separados.
- **Davies-Bouldin más bajo en el modelo mejorado** → los grupos son más compactos y están más alejados entre sí.
- **Calinski-Harabasz más alto en el modelo mejorado** → la varianza entre clústeres domina sobre la varianza interna.

Si el modelo mejorado gana en las tres métricas, la hipótesis del feature engineering queda validada: agregar los scores temáticos captura mejor la estructura real del mercado que las columnas binarias dispersas.
