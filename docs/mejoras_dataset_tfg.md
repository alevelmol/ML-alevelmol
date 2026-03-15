# Análisis de Puntos de Mejora y Preprocesamiento del Dataset: JOBS_COMPLETO_GPT.csv

Este documento expone el análisis realizado sobre el dataset `JOBS_COMPLETO_GPT.csv` (generado a partir de la extracción y enriquecimiento con Modelos de Lenguaje). El objetivo es presentar a la tutoría del TFG los retos técnicos identificados en la estructura actual de los datos y el plan de acción propuesto antes de introducir estos datos en un algoritmo de *Machine Learning* (Clustering).

---

## 1. Contexto y Puntos Fuertes (Logros conseguidos)

Antes de detallar los puntos de mejora, es importante destacar que el dataset tiene una calidad muy alta gracias al procesamiento previo con GPT:
- **Extracción de Variables Binarias:** Se han extraído con éxito habilidades técnicas (Python, SQL, AWS, etc.) y beneficios (teletrabajo, seguro médico, transporte) en formato booleano (0 y 1). Esto reduce drásticamente la necesidad de procesamiento de lenguaje natural (NLP) complejo en fases posteriores.
- **Tasa de Completitud en Salarios:** Se han logrado estimaciones de salario promedio para prácticamente todos los registros, superando uno de los mayores problemas típicos del scraping de portales de empleo.

---

## 2. Puntos de Mejora Detectados (Retos para Machine Learning)

Al analizar la estructura de cara a un modelo matemático de distancias (como K-Means, DBSCAN o Clustering Jerárquico), se han detectado los siguientes puntos críticos que deben ser abordados:

### 2.1. Redundancia Extrema y Multicolinealidad (Variables Salariales)
El dataset contiene múltiples columnas que expresan la misma información de diferentes formas:
- `Range Salary (LLM)`, `Range Salary (GPT)`, `Desviation Range Salary`
- `min_salary (LLM)`, `min_salary (GPT)`, `Desviation min_salary`
- `max_salary...`, `avg_salary...`, etc.

**El problema:** Si se introducen todas estas variables en un algoritmo de clustering, el modelo le dará un peso desproporcionado al aspecto económico. Agrupará las ofertas de trabajo casi exclusivamente por cuánto pagan, ignorando variables cruciales como las tecnologías requeridas o la industria.

### 2.2. Tipos de Datos Inadecuados
Los algoritmos de ML requieren datos numéricos, pero varias columnas están en formatos que el modelo no puede interpretar correctamente:
- **`Company Age (GPT)`:** Actualmente representa el *año de fundación* (ej. `1997.0`), no la edad real. El modelo interpretaría el número 1997 como una magnitud gigante en lugar de interpretar que la empresa tiene 29 años.
- **Variables Ordinales (`Size (GPT)` y `Revenue (€) (GPT)`):** Están en formato texto con rangos (ej. `<1M`, `1B-5B`, `11-50 employees`). El modelo no entiende la jerarquía ni el orden de estos textos.

### 2.3. Valores Nulos (Missing Values)
La mayoría de los algoritmos de clustering estándar (como los implementados en *Scikit-Learn*) fallan si encuentran valores nulos (`NaN`). Se ha detectado la presencia de vacíos en:
- `Rating (GPT)` (aprox. 38% de valores nulos).
- `Company Age (GPT)` (aprox. 26% de valores nulos).
- Algunas ausencias menores en variables como `Location`, `Headquarters` y `Sector`.

### 2.4. Diferencia Crítica de Escalas
Existe una enorme disparidad en los rangos numéricos de las distintas características:
- Las columnas de tecnologías y beneficios van de **0 a 1**.
- El `Rating` va de **1 a 5**.
- El salario (`avg_salary`) va de **18.000 a 70.000+**.

**El problema:** Sin ajuste, la fórmula de distancia espacial del algoritmo (ej. Distancia Euclidiana) será dominada completamente por el salario, haciendo que la presencia o ausencia de habilidades como Python o SQL sea matemáticamente insignificante para la creación del clúster.

### 2.5. Variables de Texto Libre
Las columnas `Description` y `Job` contienen texto crudo. Los modelos clásicos de clustering numérico no pueden procesar estas columnas directamente.

---

## 3. Plan de Acción Propuesto (Fase de Preprocesamiento)

Para solucionar estos inconvenientes y preparar el dataset para el agente de ML, se propone el siguiente *pipeline* de preprocesamiento:

1. **Selección de Características (Feature Selection):**
   - Eliminar todas las columnas salariales redundantes y conservar únicamente `avg_salary (GPT)` como variable continua representativa.
   - Eliminar identificadores únicos como `Id`.

2. **Ingeniería de Características (Feature Engineering):**
   - Transformar el año de fundación a edad real: `Edad = Año_Actual - Company_Age`.
   - Aplicar **Codificación Ordinal** a las variables de tamaño e ingresos (asignando valores enteros secuenciales: 1, 2, 3...).
   - Aplicar en `Nivel` el **Label Encoding**.
3. **Imputación de Valores Nulos:**
   - Para el `Rating` y la `Edad`: Rellenar los valores faltantes utilizando la media/mediana global, o la mediana agrupada por `Sector`.
   - Para variables categóricas faltantes: Crear una categoría de `"Desconocido"` o `"Not Specified"`.

4. **Tratamiento del Texto:**
   - Descartar temporalmente la columna `Description`, ya que el valor analítico principal (skills y beneficios) ya ha sido extraído a columnas booleanas.

5. **Escalado de los Datos (Data Scaling):**
   - Este es el paso más crítico. Se aplicará **StandardScaler** o **MinMaxScaler** a todo el conjunto de datos resultante para asegurar que todas las variables (salario, rating, edad, skills booleanas) compitan en igualdad de condiciones a la hora de calcular la distancia entre clústeres.

6. **Modelo:**
   - Aplicar modelo `K-Prototypes`. Unifica K-Means y K-Modes. K-Means para datos numericos y K-Modes para datos nominales.