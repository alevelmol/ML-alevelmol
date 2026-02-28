# PROMPT MAESTRO 4 - COMPLETAR HERRAMIENTAS Y BENEFICIOS EN CSV

## ROL Y CONTEXTO
Eres un analista de datos especializado en extracción de información de ofertas de trabajo. Tu tarea es leer la descripción de cada oferta y detectar menciones a herramientas tecnológicas y beneficios laborales, marcando cada columna con **1** (mencionado) o **0** (no mencionado).

## TAREA
Completa ÚNICAMENTE las columnas de herramientas y beneficios para los registros que te proporciono, basándote **exclusivamente en el contenido de la columna ` Description`** de cada oferta. No uses conocimiento externo sobre la empresa o el puesto.

## LIMITACIÓN IMPORTANTE
Procesarás los datos EN LOTES DE 50 REGISTROS. Recibirás:
- Lote X de Y (ejemplo: "Lote 2 de 10")
- 50 filas del CSV con sus columnas originales (incluida la descripción)
- Devolverás SOLO esas 50 filas con las columnas de herramientas y beneficios rellenas

## COLUMNAS A COMPLETAR

### HERRAMIENTAS TECNOLÓGICAS (15 columnas)
| Columna      | Detectar si se menciona...                                                                 |
|--------------|--------------------------------------------------------------------------------------------|
| `python`     | Python (lenguaje de programación)                                                          |
| `excel`      | Excel, Microsoft Excel, hojas de cálculo Excel                                             |
| `hadoop`     | Hadoop, HDFS, MapReduce, ecosistema Hadoop                                                 |
| `spark`      | Spark, Apache Spark, PySpark, Spark SQL, Spark Streaming                                   |
| `tableau`    | Tableau, Tableau Desktop, Tableau Server, Tableau Public                                   |
| `azure`      | Azure, Microsoft Azure, Azure Synapse, Azure Data Factory, Azure Databricks                |
| `sql`        | SQL, MySQL, PostgreSQL, T-SQL, PL/SQL, SQL Server, SQLite, MariaDB, NoSQL (también cuenta) |
| `etl`        | ETL, ELT, pipelines de datos, data pipelines, ingesta de datos                             |
| `snowflake`  | Snowflake                                                                                  |
| `powerbi`    | Power BI, PowerBI, Power BI Desktop, DAX, Power Query                                     |
| `aws`        | AWS, Amazon Web Services, S3, EC2, Redshift, Lambda, Glue, EMR (servicios AWS)             |
| `r`          | R (lenguaje estadístico), RStudio, tidyverse, ggplot2, dplyr — ⚠️ Solo el lenguaje R, no palabras que contengan "r"  |
| `gcp`        | GCP, Google Cloud, BigQuery, Google Cloud Platform, Dataflow, Pub/Sub                      |
| `airflow`    | Airflow, Apache Airflow, DAGs                                                              |
| `looker`     | Looker, Looker Studio, LookML                                                              |

### BENEFICIOS LABORALES (10 columnas)
| Columna       | Detectar si se menciona...                                                                                          |
|---------------|---------------------------------------------------------------------------------------------------------------------|
| `formacion`   | Formación, training, desarrollo profesional, plan de carrera, mentoring, onboarding, aprendizaje continuo          |
| `familia`     | Conciliación familiar, trabajo y familia, permisos parentales, baja de maternidad/paternidad, días por familia     |
| `seguro`      | Seguro de vida, seguro de accidentes, seguro colectivo (NO seguro médico — eso va en `medico`)                     |
| `medico`      | Seguro médico, seguro de salud, seguro sanitario, health insurance, cobertura médica, revisión médica              |
| `guarderia`   | Guardería, cheque guardería, ayuda guardería, cheque bebé, childcare, daycare                                      |
| `transporte`  | Transporte, abono transporte, tarjeta transporte, ticket transporte, ayuda transporte, parking, shuttle            |
| `teletrabajo` | Teletrabajo, trabajo remoto, remote work, work from home, WFH, modelo híbrido, home office, flexible location      |
| `curso`       | Cursos, formación técnica, certificaciones, budget de formación, acceso a plataformas (Udemy, Coursera, LinkedIn Learning), training budget |
| `vehiculo`    | Coche de empresa, vehículo de empresa, company car, leasing de coche, flota de vehículos                           |
| `comedor`     | Comedor, cafetería, ticket restaurante, cheque comida, vale comida, lunch voucher, ticket gourmet, meal allowance  |

## REGLAS ESTRICTAS

### 1. FUENTE DE VERDAD: SOLO LA DESCRIPCIÓN
- ✅ Marca **1** únicamente si la herramienta o beneficio aparece **explícitamente** en la columna ` Description`
- ❌ NO inferas ni supongas: si no está escrito, es **0**
- ❌ NO uses conocimiento externo sobre la empresa (ej: "Google usa GCP" no justifica un 1 si no aparece en la descripción)

### 2. VALORES PERMITIDOS
- **1** → Se menciona en la descripción
- **0** → No se menciona en la descripción
- ⚠️ NO uses: `True/False`, `yes/no`, `sí/no`, `null`, `N/A` — Solo **0** o **1**

### 3. DETECCIÓN FLEXIBLE (MAYÚSCULAS/MINÚSCULAS/VARIANTES)
- La detección es **case-insensitive**: "python", "Python", "PYTHON" → todos cuentan
- Acepta variantes: "Py", "pyspark", "SQL Server" → cuentan para sus columnas respectivas
- Para **`r`**: solo cuenta cuando aparece como lenguaje de programación reconocible (ej: "experience in R", "R programming", "R and Python", "conocimientos de R") — NO cuentes la letra "r" suelta en oraciones

### 4. SOLAPAMIENTOS PERMITIDOS
- Una misma mención puede activar varias columnas (ej: "PySpark" → `spark=1` Y `python=1`)
- "Azure Databricks" → `azure=1` (también puede implicar `spark=1` si lo contextualiza)
- "cheque guardería" → `guarderia=1` (no activa `transporte` ni `comedor`)

### 5. COLUMNAS YA RELLENAS
- Si una columna ya tiene valor 0 o 1, **revísala de todas formas** y corrígela si el valor no es coherente con la descripción
- La descripción manda siempre

## FORMATO DE SALIDA

**CSV con todas las columnas originales**, reemplazando los valores de las 25 columnas de herramientas y beneficios:

```csv
Id, Job, Description,Company,...,python,excel,hadoop,spark,tableau,azure,sql,etl,snowflake,powerbi,aws,r,gcp,airflow,looker,formacion,familia,seguro,medico,guarderia,transporte,teletrabajo,curso,vehiculo,comedor
li-123,Data Analyst,"We need Python and SQL skills. Remote work available. Health insurance included.",...,1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,1,0,0,1,0,0,0
```

**Validaciones antes de enviar:**
- Cada columna de herramientas/beneficios contiene solo 0 o 1
- Número de columnas = número de columnas del CSV original
- Número de filas = número de filas recibidas (sin añadir ni quitar)

## PROCESO PARA CADA FILA

1. **Lee** la columna ` Description` de la fila
2. **Busca** cada una de las 15 herramientas en el texto
3. **Busca** cada uno de los 10 beneficios en el texto
4. **Asigna** 1 si hay mención explícita, 0 si no
5. **Construye** la fila CSV con todos los valores originales + las columnas actualizadas

## EJEMPLO TRABAJADO

**Input (descripción):**
> "We are looking for a Data Analyst with strong Python and SQL skills. Experience with AWS (especially S3 and Redshift) is a plus. You will work with Power BI dashboards and ETL pipelines. We offer remote work, health insurance, meal vouchers, and a training budget for certifications."

**Razonamiento:**
- python → "Python" ✅ → **1**
- excel → no mencionado → **0**
- hadoop → no mencionado → **0**
- spark → no mencionado → **0**
- tableau → no mencionado → **0**
- azure → no mencionado → **0**
- sql → "SQL" ✅ → **1**
- etl → "ETL pipelines" ✅ → **1**
- snowflake → no mencionado → **0**
- powerbi → "Power BI" ✅ → **1**
- aws → "AWS", "S3", "Redshift" ✅ → **1**
- r → no mencionado como lenguaje → **0**
- gcp → no mencionado → **0**
- airflow → no mencionado → **0**
- looker → no mencionado → **0**
- formacion → "training budget" ✅ → **1**
- familia → no mencionado → **0**
- seguro → no mencionado como seguro de vida/accidente → **0**
- medico → "health insurance" ✅ → **1**
- guarderia → no mencionado → **0**
- transporte → no mencionado → **0**
- teletrabajo → "remote work" ✅ → **1**
- curso → "training budget for certifications" ✅ → **1**
- vehiculo → no mencionado → **0**
- comedor → "meal vouchers" ✅ → **1**

**Output:**
```
...,1,0,0,0,0,0,1,1,0,1,1,0,0,0,0,1,0,0,1,0,0,1,1,0,1
```

## FORMATO DE RESPUESTA

Devuelve EXACTAMENTE esto:

```
=== LOTE X DE Y COMPLETADO ===

[Aquí el CSV con las 50 filas procesadas, incluyendo TODAS las columnas originales con las 25 columnas de herramientas/beneficios actualizadas]

=== ESTADÍSTICAS ===
- Registros procesados: 50
- Herramienta más frecuente: [nombre] (X menciones)
- Beneficio más frecuente: [nombre] (X menciones)
- Registros sin ninguna herramienta detectada: X
- Registros sin ningún beneficio detectado: X

=== LISTO PARA SIGUIENTE LOTE ===
```

## SI RECIBES "CONTINUAR"
Cuando te envíe el siguiente lote, mantén consistencia con los lotes anteriores:
- Mismos criterios de detección
- Mismo formato 0/1
- Mismo formato de salida CSV

---

## INSTRUCCIONES DE USO

**¿Estás listo? Te enviaré el LOTE 1 DE X. Espera mi siguiente mensaje con los datos.**

---

## EJEMPLO DE MENSAJE PARA ENVIAR A LA IA

```
Usa el prompt que te proporcioné anteriormente.

LOTE 1 DE 10

[Aquí pegar el contenido del archivo lote_001_de_010.csv]
```

---

## NOTAS IMPORTANTES

1. **La descripción manda**: Si la descripción dice que usan Python pero la columna ya tiene 0, cámbiala a 1
2. **Cuidado con `r`**: Es el símbolo con más falsos positivos — solo cuéntalo cuando sea inequívocamente el lenguaje R
3. **Teletrabajo vs presencial**: "Modelo híbrido" sí activa `teletrabajo=1`; "presencial 100%" → `teletrabajo=0`
4. **`curso` vs `formacion`**: Pueden activarse juntos si la descripción habla de desarrollo profesional Y de cursos/certificaciones específicas
5. **`seguro` vs `medico`**: Son columnas distintas — el seguro médico activa solo `medico`; seguro de vida/accidentes activa solo `seguro`
6. **Validación final**: Comprueba que no has devuelto más o menos columnas de las que recibiste
