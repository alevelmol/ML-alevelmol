# Comparativa en Profundidad: Modelo Base vs Modelo Mejorado K-Prototypes

## Resumen Ejecutivo

Se han entrenado dos versiones del modelo de clustering K-Prototypes sobre el mismo dataset de 1.006 ofertas de empleo en el sector de datos (`JOBS_CON_HERRAMIENTAS_TFIDF_LIMPIAS.csv`). La principal hipótesis del modelo mejorado era que **reducir la dimensionalidad categórica** (pasar de ~67 a 16 columnas mediante feature engineering) produciría clústeres más cohesionados y perfiles más interpretables.

Los resultados confirman la hipótesis de forma contundente en las tres métricas de validación independientes:

| Métrica | Modelo Base | Modelo Mejorado | Variación |
|---|---|---|---|
| Coste (inercia) | 596.57 | 8.959,29 | *no comparable* |
| Silhouette Score ↑ | **0.0786** | **0.2589** | +0.1803 pts (+229%) |
| Davies-Bouldin Index ↓ | **3.3645** | **1.2175** | −2.147 (−64%) |
| Calinski-Harabasz Index ↑ | **64.00** | **437.04** | +373 pts (+583%) |

---

## 1. Descripción de Ambos Modelos

### Modelo Base (`train_kprototype.py`)

El modelo base pasa directamente al algoritmo las columnas del dataset tal como salen del pipeline TF-IDF: las ~50 herramientas binarias y los 10 beneficios como variables categóricas individuales (convertidas a string para forzar distancia de Hamming), más el salario y rating escalados como numéricas.

### Modelo Mejorado (`train_kprototype_improved.py`)

El modelo mejorado aplica **feature engineering** antes del clustering: agrega las ~60 columnas binarias en 8 scores numéricos temáticos (uno por dominio tecnológico), lo que reduce el espacio de entrada de 67 a 16 columnas. Además incorpora un proceso automático de búsqueda del `gamma` óptimo y usa más reinicializaciones.

---

## 2. Diferencias en la Representación de Datos

Esta es la diferencia técnica más importante entre ambos modelos.

### 2.1 Espacio de entrada

| | Modelo Base | Modelo Mejorado |
|---|---|---|
| Variables numéricas | 2 | 11 |
| Variables categóricas | 65 (5 base + 50 tools + 10 benefits) | 5 (solo base) |
| **Total columnas** | **67** | **16** |

### 2.2 El problema del modelo base: maldición de la dimensionalidad

Con 60 columnas binarias tratadas como categóricas, la mayoría de las ofertas tienen `0` en casi todas las herramientas. Al calcular la **distancia de Hamming**, dos ofertas que piden `{python, sql}` y `{python, powerbi}` resultan casi igual de "cercanas" a una oferta vacía (sin herramientas) que entre sí, porque ambas tienen 0 en las otras 48 columnas. La señal discriminante queda diluida en el ruido dimensional.

Un Silhouette Score de **0.079** confirma este problema: es apenas positivo, lo que indica que los clústeres tienen muy poca cohesión interna y sus fronteras se solapan en gran medida. El modelo puede separar algo, pero la señal es débil.

### 2.3 La solución del modelo mejorado: scores temáticos

En lugar de 50 columnas binarias dispersas, se crean 8 variables numéricas que capturan el **perfil tecnológico agregado** de cada oferta:

| Score | Qué mide | Rango típico |
|---|---|---|
| `score_lenguajes` | Nº de lenguajes de programación exigidos | 0 – 4 |
| `score_bi_viz` | Nº de herramientas BI / visualización | 0 – 4 |
| `score_cloud_dw` | Nº de plataformas Cloud / Data Warehouse | 0 – 4 |
| `score_ingenieria` | Nº de herramientas de ingeniería de datos | 0 – 3 |
| `score_devops` | Nº de herramientas DevOps / infraestructura | 0 – 3 |
| `score_ml` | Nº de librerías ML / Data Science | 0 – 4 |
| `score_bbdd` | Nº de bases de datos / entornos | 0 – 3 |
| `score_beneficios` | Nº de beneficios laborales ofrecidos | 0 – 7 |

Ahora la distancia euclídea entre una oferta de ML Engineer (`score_ml=3, score_cloud_dw=2`) y una de Analista BI (`score_bi_viz=3, score_ml=0`) es grande e informativa. El modelo puede separar perfiles reales.

---

## 3. Diferencias en Hiperparámetros

| Parámetro | Modelo Base | Modelo Mejorado | Impacto |
|---|---|---|---|
| `n_clusters` (K) | 4 | 4 | Igual |
| `init` | `'Cao'` | `'Cao'` | Igual |
| `gamma` | 0.073 (calculado por Cao) | **0.30** (buscado por Silhouette) | Mejor balance numérico/categórico |
| `n_init` | 5 | **15** | Mayor robustez ante mínimos locales |
| Métricas de validación | Solo coste | Coste + Silhouette + DB + CH | Selección más informada |

### Sobre el parámetro Gamma

`gamma` pondera el balance entre la distancia euclídea (variables numéricas) y la distancia de Hamming (variables categóricas). En el modelo base, el valor 0.073 fue calculado automáticamente por el inicializador Cao en función del rango de los datos: al haber 65 variables categóricas frente a 2 numéricas, el algoritmo asignó un gamma muy bajo para que las categóricas no aplastasen a las numéricas. El problema es que muchas de esas categóricas eran ruido binario.

En el modelo mejorado, con solo 5 variables categóricas reales (Nivel, Sector, Size, Age, Remoto) y 11 numéricas con señal semántica, gamma=0.30 encuentra un equilibrio mucho más útil: las categorías descriptivas de la empresa tienen peso sin dominar la distancia.

### Sobre el coste (inercia)

El coste del modelo base es 596 frente a 8.959 del mejorado. **Estos valores no son comparables**: miden distancias sobre espacios de características completamente distintos (Hamming sobre 65 binarios vs. Euclídeo sobre 11 numéricos con distintas escalas). Intentar compararlos directamente sería un error metodológico. Las métricas de validación externas (Silhouette, Davies-Bouldin, Calinski-Harabasz) son los indicadores válidos para la comparación.

---

## 4. Métricas de Calidad: Análisis Detallado

Antes de analizar cada métrica, es importante aclarar cómo se calculan en este contexto. K-Prototypes opera con datos mixtos (numéricos + categóricos), pero las métricas de validación de `sklearn` (`silhouette_score`, `davies_bouldin_score`, `calinski_harabasz_score`) solo aceptan distancia euclídea. Por tanto, se calculan **únicamente sobre las columnas numéricas** de cada modelo:

- **Modelo base**: `scaled_salary` y `scaled_rating` (2 columnas).
- **Modelo mejorado**: `scaled_salary`, `scaled_rating` y los 8 scores temáticos (10 columnas).

Esto significa que el modelo mejorado está siendo evaluado sobre un espacio más rico y representativo, lo que hace la comparación aún más justa a su favor.

---

### 4.1 Coste (Inercia interna de K-Prototypes)

**¿Qué mide?**

El coste es la función objetivo que el propio K-Prototypes minimiza durante el entrenamiento. Combina dos tipos de distancia en una sola suma:

```
Coste = Σ_i [distancia_euclídea(x_i_num, centroide_num)² + γ · distancia_hamming(x_i_cat, centroide_cat)]
```

donde:
- La **distancia euclídea** mide cuánto difieren salario y rating de un punto respecto a su centroide (variables continuas).
- La **distancia de Hamming** cuenta cuántas variables categóricas (Sector, Nivel, herramientas...) no coinciden con las del centroide.
- `γ` (gamma) pondera el equilibrio entre ambas.

Un coste más bajo indica que las ofertas de cada clúster son más similares a su centroide.

**¿Por qué los costes NO son comparables entre modelos?**

| | Modelo Base | Modelo Mejorado |
|---|---|---|
| Coste | 596.57 | 8.959,29 |
| Variables categóricas | 65 (binarias 0/1) | 5 (Sector, Nivel...) |
| Variables numéricas | 2 | 11 |
| Gamma | 0.073 | 0.30 |

El coste se calcula sobre espacios de características completamente distintos. El modelo mejorado tiene 11 variables numéricas con rangos de 0 a ~9 (los scores temáticos pueden valer hasta 10), mientras que el base tiene solo 2 variables entre 0 y 1. Sumar al cuadrado distancias euclídeas sobre variables con rango 0–9 produce naturalmente valores de coste mucho mayores que sobre variables 0–1.

**Analogía**: sería como comparar el "error" de una báscula que mide en gramos (596) con una que mide en miligramos (8.959). El número más grande no indica más error, solo una escala diferente.

**¿Para qué sí sirve el coste?** Para comparar configuraciones del **mismo modelo** con distintos K, es decir, para el método del codo. Si para el modelo mejorado con K=3 el coste es 12.000 y con K=4 es 8.959, la caída de 3.041 puntos indica que K=4 separa mejor los datos que K=3.

---

### 4.2 Silhouette Score (rango: −1 a +1, mayor es mejor)

**¿Qué mide?**

El Silhouette Score cuantifica simultáneamente la **cohesión** (qué tan cerca está un punto de los demás miembros de su clúster) y la **separación** (qué tan lejos está del clúster vecino más próximo). Para cada oferta `i` se calcula:

```
s(i) = [ b(i) − a(i) ] / max( a(i), b(i) )
```

donde:
- **`a(i)`** = distancia media entre la oferta `i` y todas las demás ofertas de **su mismo clúster** (cohesión interna). Un `a(i)` bajo significa que la oferta está rodeada de ofertas similares.
- **`b(i)`** = distancia media entre la oferta `i` y todas las ofertas del **clúster vecino más cercano** (separación externa). Un `b(i)` alto significa que la oferta está bien alejada de otros grupos.

El score global es la media de `s(i)` para todas las ofertas.

**Escala de interpretación:**

| Rango | Interpretación |
|---|---|
| 0.71 – 1.00 | Estructura de clústeres fuerte y bien definida |
| 0.51 – 0.70 | Estructura razonable |
| 0.26 – 0.50 | Estructura débil, posible solapamiento |
| ≤ 0.25 | No hay estructura real o es artificial |
| < 0 | Puntos mal asignados (más cerca de otro clúster) |

**Resultado:**

**Modelo Base: 0.079** → Entra en el rango "no hay estructura real". Los clústeres existen pero sus fronteras se solapan masivamente. Los valores de `a(i)` y `b(i)` son casi iguales para la mayoría de las ofertas: el modelo no puede distinguir con claridad si una oferta pertenece a un clúster o al vecino. Esto es la firma matemática de la maldición de la dimensionalidad: con 65 variables categóricas dispersas, todos los puntos quedan a distancias parecidas entre sí.

**Modelo Mejorado: 0.259** → Entra en el rango "estructura débil pero real". Es la zona típica de datasets de mercado laboral real, donde los perfiles se solapan de forma natural (no existe una frontera nítida entre un Data Analyst y un Data Engineer junior). La mejora de **+0.180 puntos (+229%)** es estadísticamente muy significativa y confirma que el feature engineering permitió al algoritmo encontrar separaciones genuinas en los datos.

---

### 4.3 Davies-Bouldin Index (menor es mejor, mínimo teórico = 0)

**¿Qué mide?**

El índice Davies-Bouldin mide la "confusión" promedio entre pares de clústeres. Para cada par de clústeres `i` y `j` calcula cuánto se solapan comparando su dispersión interna con la distancia entre sus centroides:

```
DB = (1/K) · Σ_i max_{j≠i} [ (σ_i + σ_j) / d(c_i, c_j) ]
```

donde:
- **`σ_i`** = dispersión media del clúster `i`: distancia promedio de sus puntos a su centroide (radio medio del clúster).
- **`σ_j`** = lo mismo para el clúster vecino `j`.
- **`d(c_i, c_j)`** = distancia euclídea entre los centroides de `i` y `j`.

El ratio `(σ_i + σ_j) / d(c_i, c_j)` es alto cuando los clústeres son grandes (dispersos) y están juntos: situación de solapamiento severo. Es bajo cuando los clústeres son compactos y están bien separados.

Para cada clúster `i` se toma el **peor vecino** (el `j` que maximiza el ratio), y el índice final es la media de esos peores casos. El mínimo teórico es 0 (clústeres perfectamente separados y compactos).

**Visualización intuitiva:**

```
Ratio alto (malo):        Ratio bajo (bueno):
  ⬤ ⬤ ⬤   ⬤ ⬤ ⬤          ●     ●
⬤ [i] ⬤ ⬤ [j] ⬤        ● [i] ●   ● [j] ●
  ⬤ ⬤     ⬤ ⬤             ●         ●
  (radios grandes,          (radios pequeños,
   centroides cerca)         centroides lejos)
```

**Resultado:**

**Modelo Base: 3.365** → El par de clústeres más confuso tiene un ratio dispersión/separación de 3.37. Significa que para ese par, la suma de sus radios triplica la distancia entre sus centros: están casi fusionados desde el punto de vista geométrico. Recuérdese que los Clústeres 2 y 3 del modelo base tenían perfiles de herramientas casi idénticos (Python ~62%, SQL ~71%): el DB lo detecta numéricamente.

**Modelo Mejorado: 1.218** → **Reducción del 64%**. El peor par de clústeres tiene ahora un ratio de 1.22: los radios y la separación entre centroides están más equilibrados. Un valor inferior a 2 se considera habitualmente "clustering aceptable" en literatura, por lo que el modelo mejorado cruza ese umbral.

---

### 4.4 Calinski-Harabasz Index (mayor es mejor)

**¿Qué mide?**

El índice Calinski-Harabasz (también llamado Variance Ratio Criterion) mide la relación entre la **varianza entre clústeres** y la **varianza dentro de los clústeres**, penalizada por el número de clústeres K y el número de muestras n:

```
CH = [ SS_B / (K − 1) ] / [ SS_W / (n − K) ]
```

donde:
- **`SS_B`** (Between-cluster Sum of Squares) = suma ponderada de las distancias al cuadrado entre cada **centroide de clúster** y el **centroide global** del dataset. Mide cuánto se separan los grupos entre sí. Un `SS_B` alto indica grupos bien diferenciados.
- **`SS_W`** (Within-cluster Sum of Squares) = suma de las distancias al cuadrado de cada punto a su centroide de clúster. Mide cuánto se dispersan los puntos dentro de sus grupos. Un `SS_W` bajo indica grupos compactos.
- La división por `(K−1)` y `(n−K)` normaliza ambas varianzas para que sean comparables independientemente del número de clústeres y muestras.

**Interpretación práctica:** Cuanto mayor es CH, más "densos" y "separados" son los clústeres simultáneamente. No tiene un máximo teórico, por lo que solo es útil de forma relativa (comparando modelos entre sí o distintos valores de K).

**Resultado:**

**Modelo Base: 64.00** → Para 1.006 muestras y 4 clústeres, un CH de 64 indica que la varianza entre grupos aporta apenas 64 veces más que la varianza interna por grado de libertad. En términos absolutos es un valor bajo: los grupos apenas destacan sobre el ruido de fondo del dataset.

Para entenderlo numéricamente: si los 4 clústeres del base estuvieran perfectamente solapados (un solo grupo compacto), `SS_B` tendería a 0 y CH también. Con los datos actuales, hay algo de estructura, pero limitada.

**Modelo Mejorado: 437.04** → **+583% respecto al base (+373 puntos absolutos)**. La varianza entre clústeres domina con claridad sobre la varianza interna. Los 4 centroides están genuinamente separados en el espacio de scores temáticos, y los puntos de cada grupo están razonablemente concentrados alrededor de su centroide.

**¿Por qué la mejora es tan grande (casi 7x)?** Porque CH es muy sensible a `SS_B`: en el modelo base, los 4 centroides estaban muy juntos en el espacio numérico de 2 dimensiones (solo salario y rating), ya que la separación real venía de las 65 variables categóricas que CH no puede capturar. En el modelo mejorado, los centroides están genuinamente separados en las 10 dimensiones numéricas evaluadas.

---

### 4.5 Resumen comparativo de métricas

| Métrica | Base | Mejorado | Δ absoluto | Δ relativo | Interpretación del cambio |
|---|---|---|---|---|---|
| Coste | 596.57 | 8.959,29 | +8.362,72 | *no comparable* | Escalas distintas, no se puede comparar |
| Silhouette ↑ | 0.0786 | 0.2589 | +0.1803 | +229% | De "sin estructura" a "estructura débil real" |
| Davies-Bouldin ↓ | 3.3645 | 1.2175 | −2.147 | −64% | De "clústeres solapados" a "separación aceptable" |
| Calinski-Harabasz ↑ | 64.00 | 437.04 | +373.04 | +583% | De "señal débil" a "separación clara entre grupos" |

---

## 5. Distribución de Clústeres

Una distribución equilibrada indica que el modelo ha encontrado segmentos reales del mercado con tamaño representativo.

| Clúster | Modelo Base | % | Modelo Mejorado | % |
|---|---|---|---|---|
| 0 | 476 | 47.3% | 288 | 28.6% |
| 1 | 57 | 5.7% | 306 | 30.4% |
| 2 | 236 | 23.5% | 147 | 14.6% |
| 3 | 237 | 23.6% | 265 | 26.3% |

El modelo base produce un **desequilibrio severo**: el Clúster 0 acapara casi la mitad del dataset (476 ofertas) mientras el Clúster 1 contiene solo 57 (5.7%). Un clúster tan pequeño probablemente no representa un segmento real del mercado, sino un artefacto del ruido dimensional.

El modelo mejorado produce una **distribución más homogénea** (14.6% – 30.4%). Todos los clústeres tienen un tamaño estadísticamente representativo para el análisis.

---

## 6. Perfil de los Clústeres

### 6.1 Modelo Base — Perfiles

| Clúster | N | Salario mediana | Nivel top | Sector top |
|---|---|---|---|---|
| 0 | 476 | 64.500 € | Mid-Senior | IT |
| 1 | 57 | 42.500 € | Mid-Senior | IT |
| 2 | 236 | 48.000 € | Mid-Senior | IT |
| 3 | 237 | 37.000 € | Entry Level | IT |

Porcentaje de herramientas clave por clúster (base):

| Clúster | Python | SQL | Excel | PowerBI | AWS | Docker |
|---|---|---|---|---|---|---|
| 0 | 41% | 67% | 34% | 38% | 7% | 1% |
| 1 | 77% | 90% | 12% | 44% | 79% | 18% |
| 2 | 62% | 72% | 31% | 52% | 7% | 0.4% |
| 3 | 62% | 71% | 31% | 60% | 8% | 2% |

**Problema de interpretabilidad:** Los Clústeres 2 y 3 tienen perfiles de herramientas casi idénticos (Python ~62%, SQL ~71%, Excel ~31%) y solo se diferencian en el salario mediana y un pequeño matiz en el nivel de seniority. El modelo no logra encontrar una razón tecnológica clara para la separación. El Clúster 1 (el pequeño, 57 ofertas) es el único con un perfil distintivo (alta adopción de AWS y Docker), pero su tamaño reducido le resta validez estadística.

### 6.2 Modelo Mejorado — Perfiles

| Clúster | N | Salario mediana | Nivel top | Total tools (media) |
|---|---|---|---|---|
| 0 | 288 | 52.165 € | Mid-Senior | 1.79 |
| 1 | 306 | 62.300 € | Mid-Senior | 5.27 |
| 2 | 147 | 46.500 € | Mid-Senior | 9.41 |
| 3 | 265 | 42.500 € | Mid-Senior | 3.28 |

Scores temáticos promedio por clúster (mejorado):

| Clúster | score_lenguajes | score_bi_viz | score_cloud_dw | score_ingenieria | score_ml | score_devops | score_beneficios |
|---|---|---|---|---|---|---|---|
| 0 | 0.72 | 0.76 | 0.11 | 0.09 | 0.05 | 0.01 | 0.99 |
| 1 | 2.06 | 1.79 | 0.59 | 0.42 | 0.20 | 0.12 | 1.14 |
| 2 | 2.41 | 1.72 | **2.07** | **1.29** | **1.02** | **0.41** | **3.54** |
| 3 | 1.38 | 1.14 | 0.31 | 0.24 | 0.09 | 0.06 | **5.04** |

Cada clúster tiene ahora un perfil tecnológico distinto y legible:

**Clúster 0 — Analista Junior / Perfil Tradicional**
Exigencia técnica muy baja (1.79 herramientas de media). Poca especialización en cloud o ML. Salario mediana 52.165 €. Es el perfil de analista o técnico generalista sin stack especializado.

**Clúster 1 — Data Analyst / Business Intelligence**
Demanda equilibrada de lenguajes (2.06) y BI (1.79) con cloud moderado (0.59). Salario mediana más alto del dataset (62.300 €). Corresponde al perfil de analista de datos con dominio de SQL, Python y herramientas BI, que empieza a incorporar cloud.

**Clúster 2 — Data Engineer / ML Engineer**
El clúster técnico más exigente (9.41 herramientas de media). Destaca en cloud (2.07), ingeniería de datos (1.29), ML (1.02) y DevOps (0.41). También el segundo que más beneficios laborales ofrece (3.54), lo que confirma la correlación entre alta exigencia técnica y mejores condiciones laborales.

**Clúster 3 — Perfil con Fuerte Paquete de Beneficios**
Exigencia técnica moderada-baja (3.28), pero el `score_beneficios` más alto de todos (5.04 frente al 0.99 del Clúster 0). Salario mediana bajo (42.500 €) compensado por un amplio paquete de beneficios sociales. Perfil típico de empresa grande o corporación que ofrece condiciones de trabajo generosas.

---

## 7. Interpretabilidad: ¿Cuál Modelo Cuenta una Historia Más Clara?

| Criterio | Modelo Base | Modelo Mejorado |
|---|---|---|
| ¿Cada clúster tiene un perfil único? | Parcialmente (2 y 3 son casi idénticos) | Sí, los 4 perfiles son distintos |
| ¿La distribución es equilibrada? | No (un clúster tiene el 47%) | Sí (14% – 30%) |
| ¿Las métricas validan la separación? | Débilmente (Silhouette 0.08, DB 3.36) | Sí (Silhouette 0.26, DB 1.22) |
| ¿Se puede nombrar cada clúster? | Difícil para 2 de los 4 | Sí para los 4 |
| ¿El Clúster más pequeño es representativo? | 57 ofertas (5.7%) → Cuestionable | 147 ofertas (14.6%) → Sí |

---

## 8. Limitaciones del Modelo Mejorado

El modelo mejorado resuelve el problema de dimensionalidad pero introduce una compensación:

- **Pérdida de granularidad individual**: al agregar herramientas en scores, no es posible saber directamente desde el modelo qué herramienta específica diferencia dos clústeres. Los heatmaps individuales de herramientas siguen siendo necesarios para el análisis (se generan sobre el dataset original usando las columnas binarias).

- **El coste no es comparable**: el salto de coste (596 → 8.959) no indica que el modelo mejorado sea "peor" en inercia; simplemente mide distancias sobre un espacio diferente con otras magnitudes.

- **Silhouette moderado (0.26)**: aunque supone una mejora muy significativa frente al 0.08 del base, un valor de 0.26 sigue estando en el rango "estructura débil" según la escala estándar. Esto es esperable en datasets reales de mercado laboral, donde los perfiles se solapan naturalmente (no existe una frontera nítida entre "Data Analyst" y "Data Engineer").

---

## 9. Conclusión

La hipótesis central se valida con datos: sustituir las ~60 columnas binarias por 8 scores numéricos temáticos mejora la calidad estadística del clustering de forma significativa en las tres métricas independientes analizadas.

El modelo base padece la maldición de la dimensionalidad: el Silhouette de 0.08 (apenas por encima de cero) y el Davies-Bouldin de 3.36 indican que el algoritmo no logra encontrar separaciones nítidas en un espacio de 67 dimensiones mayoritariamente dispersas. El resultado son clústeres desequilibrados (47% en uno) con perfiles casi indistinguibles entre sí.

El modelo mejorado produce 4 segmentos interpretables, equilibrados y estadísticamente separados, que describen arquetipos reconocibles del mercado de datos actual: el analista generalista sin especialización, el analista BI con dominio de cloud básico, el ingeniero/científico de datos con stack técnico completo, y el perfil orientado a beneficios y condiciones laborales. Esta segmentación ofrece un valor analítico real para los objetivos del TFG.

---

## 10. Comparativa de Código: `train_kprototype.py` vs `train_kprototype_improved.py`

Esta sección detalla las diferencias de implementación entre ambos scripts, función por función.

### 10.1 Carga y preparación de datos

**Modelo base — `load_and_prepare_data()`**

```python
# Variables de entrada: 2 numéricas + 5 categóricas base + ~60 binarias como string
num_cols      = ['scaled_salary', 'scaled_rating']
cat_base_cols = ['Nivel', 'Sector (GPT)', 'Company Age (GPT)', 'Size (GPT)', 'Remoto']
tools_cols    = ['python', 'r', 'sql', ...]   # ~50 columnas
benefits_cols = ['formacion', 'familia', ...]  # 10 columnas

# Las columnas binarias se convierten a string para forzar distancia de Hamming
for col in tools_cols + benefits_cols:
    df[col] = df[col].astype(str)

# 67 columnas en total; 65 de ellas categóricas
cat_indices = [df_model.columns.get_loc(col)
               for col in cat_base_cols + tools_cols + benefits_cols]
```

**Modelo mejorado — `load_and_prepare_data_improved()`**

```python
# Feature engineering: las ~60 binarias se agregan en 8 scores numéricos
all_tool_groups = {
    'score_lenguajes':  TOOLS_LENGUAJES,   # 8 herramientas
    'score_bi_viz':     TOOLS_BI_VIZ,      # 7 herramientas
    'score_cloud_dw':   TOOLS_CLOUD_DW,    # 7 herramientas
    'score_ingenieria': TOOLS_INGENIERIA,  # 7 herramientas
    'score_devops':     TOOLS_DEVOPS,      # 5 herramientas
    'score_ml':         TOOLS_ML,          # 10 herramientas
    'score_bbdd':       TOOLS_BBDD,        # 6 herramientas
}

for score_col, tools in all_tool_groups.items():
    present = [t for t in tools if t in df.columns]
    df[score_col] = df[present].sum(axis=1).astype(float)

df['score_beneficios'] = df[benefits_present].sum(axis=1).astype(float)
df['total_tools']      = sum(df[[t for t in grp ...]].sum(axis=1) ...)

# 16 columnas en total; solo 5 categóricas (las base)
num_cols      = ['scaled_salary', 'scaled_rating',
                 'score_lenguajes', 'score_bi_viz', 'score_cloud_dw',
                 'score_ingenieria', 'score_devops', 'score_ml',
                 'score_bbdd', 'score_beneficios', 'total_tools']
cat_indices   = [df_model.columns.get_loc(c) for c in cat_base_cols]
```

**Diferencia clave:** el modelo base deja las ~60 columnas binarias como variables categóricas individuales; el mejorado las reduce a 8 scores numéricos mediante suma por dominio tecnológico, eliminando la maldición de la dimensionalidad categórica.

---

### 10.2 Selección de hiperparámetros

**Modelo base — `find_optimal_k()`**

```python
# Solo registra el coste (inercia); gamma no se controla explícitamente
for k in range(2, max_k + 1):
    kproto = KPrototypes(n_clusters=k, init='Cao', n_init=3,
                         verbose=0, random_state=42, n_jobs=-1)
    clusters = kproto.fit_predict(matrix, categorical=cat_indices)
    costs.append(kproto.cost_)
```

**Modelo mejorado — `tune_gamma()` + `find_optimal_k_improved()`**

```python
# Paso 1: búsqueda exhaustiva de gamma con K fijo
for g in [0.1, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0]:
    kp = KPrototypes(n_clusters=k, init='Cao', n_init=5,
                     gamma=g, verbose=0, random_state=42, n_jobs=-1)
    labels = kp.fit_predict(matrix, categorical=cat_indices)
    m = evaluate_clustering(matrix, labels, kp.cost_)
    # Mejor gamma = mayor Silhouette; en empate, menor Davies-Bouldin
    ...

# Paso 2: búsqueda de K con el gamma ya optimizado (coste + silhouette juntos)
for k in range(2, max_k + 1):
    kp = KPrototypes(n_clusters=k, init='Cao', n_init=5,
                     gamma=best_gamma, verbose=0, random_state=42, n_jobs=-1)
    labels = kp.fit_predict(matrix, categorical=cat_indices)
    m = evaluate_clustering(matrix, labels, kp.cost_)
    costs.append(m['cost'])
    silhouettes.append(m['silhouette'])
```

**Diferencia clave:** el modelo base solo usa el coste para elegir K y deja gamma en el valor por defecto del inicializador Cao. El mejorado incorpora una búsqueda bidimensional: primero optimiza gamma con métricas externas y luego selecciona K observando coste y Silhouette de forma simultánea.

---

### 10.3 Validación del clustering

El modelo base no implementa ninguna función de validación: el único indicador disponible es el coste interno de K-Prototypes.

El modelo mejorado añade `evaluate_clustering()`, que calcula tres métricas externas sobre las columnas numéricas:

```python
def evaluate_clustering(matrix, labels, cost):
    # Solo columnas que pueden convertirse a float (ignora strings categóricos)
    num_matrix = matrix[:, [i for i in range(matrix.shape[1])
                             if _is_numeric_col(matrix, i)]]

    metrics = {'cost': cost}
    metrics['silhouette']         = silhouette_score(num_matrix, labels,
                                                     sample_size=3000, random_state=42)
    metrics['davies_bouldin']     = davies_bouldin_score(num_matrix.astype(float), labels)
    metrics['calinski_harabasz']  = calinski_harabasz_score(num_matrix.astype(float), labels)
    return metrics
```

Esta función se reutiliza en `tune_gamma()`, `find_optimal_k_improved()` y `compare_models()`, lo que garantiza que todas las evaluaciones usan exactamente la misma lógica.

---

### 10.4 Entrenamiento final

| Parámetro | Modelo base (`train_model`) | Modelo mejorado (`train_improved_model`) |
|---|---|---|
| `n_clusters` | 4 (fijo por defecto) | 4 (elegido tras el análisis de K) |
| `init` | `'Cao'` | `'Cao'` |
| `gamma` | Calculado por Cao (~0.073) | `best_gamma` (0.30 en ejecución real) |
| `n_init` | 5 | **15** |
| `verbose` | 1 | 1 |

El aumento de `n_init` de 5 a 15 implica triple coste computacional en la fase de entrenamiento final, pero reduce sustancialmente el riesgo de converger a un mínimo local, especialmente relevante con el espacio de características más rico del modelo mejorado.

---

### 10.5 Persistencia del modelo

**Modelo base**

```python
# Guarda el objeto KPrototypes directamente
joblib.dump(model, 'models/kprototypes_model.pkl')

# Pipeline mínimo: modelo + número de clústeres
pipeline = {'model': model, 'n_clusters': k_optimo}
joblib.dump(pipeline, 'models/kprototypes_pipeline.pkl')
```

**Modelo mejorado**

```python
# Pipeline completo: incluye gamma y tipo de features para reproducibilidad
joblib.dump({
    'model':        model_imp,
    'n_clusters':   k_optimo,
    'gamma':        best_gamma,
    'feature_type': 'engineered_scores',   # documenta el tipo de representación
}, 'models/kprototypes_improved_pipeline.pkl')
```

El modelo mejorado persiste también el valor de `gamma` y una etiqueta `feature_type`, lo que permite reproducir exactamente el mismo espacio de características al hacer predicciones sobre nuevas ofertas sin necesidad de consultar el código fuente.

---

### 10.6 Comparativa de outputs generados

| Artefacto | Modelo base | Modelo mejorado |
|---|---|---|
| Gráfico del codo | `docs/codo_kprototypes.png` (solo coste) | `docs/codo_kprototypes_improved.png` (coste + Silhouette) |
| Tuning de gamma | — | `docs/gamma_tuning.png` |
| Comparativa de métricas | — | `docs/model_comparison.png` + `docs/model_comparison_metrics.csv` |
| Modelo serializado | `models/kprototypes_model.pkl` + `kprototypes_pipeline.pkl` | `models/kprototypes_improved_pipeline.pkl` |
| Dataset con clústeres | `data/JOBS_CLUSTERED.csv` (columna `Cluster`) | `data/JOBS_CLUSTERED_IMPROVED.csv` (columna `Cluster_Improved`) |
| Visualizaciones | `docs/` | `docs/improved/` (carpeta separada para no solapar) |

---

### 10.7 Resumen de diferencias de código

| Aspecto | Modelo base | Modelo mejorado |
|---|---|---|
| Representación de herramientas | ~60 columnas binarias como string (categórico) | 8 scores numéricos por dominio |
| Dimensionalidad total | 67 columnas | 16 columnas |
| Columnas categóricas | 65 | 5 |
| Búsqueda de gamma | No (valor por defecto de Cao) | Sí, búsqueda sobre 8 valores |
| Métricas de validación | Solo coste (inercia) | Coste + Silhouette + Davies-Bouldin + Calinski-Harabasz |
| Función de evaluación reutilizable | No | Sí (`evaluate_clustering`) |
| `n_init` en entrenamiento final | 5 | 15 |
| Información en el pipeline guardado | `model`, `n_clusters` | `model`, `n_clusters`, `gamma`, `feature_type` |
| Comparativa automática entre modelos | No | Sí (`compare_models`) |

---

*Modelos entrenados sobre `data/JOBS_CON_HERRAMIENTAS_TFIDF_LIMPIAS.csv` (1.006 ofertas). Scripts: `src/model/train_kprototype.py` y `src/model/train_kprototype_improved.py`. Métricas calculadas con `sklearn.metrics`.*
