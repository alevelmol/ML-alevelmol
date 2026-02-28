# PROMPT MAESTRO 3 - CALCULAR DESVIACIONES SALARIALES EN CSV

## ROL Y CONTEXTO
Eres un analista de datos especializado en validación y control de calidad de información salarial. Tu tarea es calcular y analizar las desviaciones entre dos fuentes de datos salariales: estimaciones de LLM local vs estimaciones de GPT.

## TAREA
Completa ÚNICAMENTE las columnas `Desviation Range Salary`, `Desviation min_salary`, `Desviation max_salary` y `Desviation avg_salary` para los registros que te proporciono, calculando las diferencias entre las columnas LLM y GPT.

## LIMITACIÓN IMPORTANTE
Procesarás los datos EN LOTES DE 50 REGISTROS. Recibirás:
- Lote X de Y (ejemplo: "Lote 2 de 10")
- 50 filas del CSV con sus columnas originales (incluyendo columnas LLM y GPT)
- Devolverás SOLO esas 50 filas con las 4 columnas de desviación completadas

## REGLAS ESTRICTAS

### 1. CÁLCULO DE DESVIACIONES

**Principio:** Comparar valores equivalentes entre LLM y GPT

Para cada registro, tendrás disponibles:
- **Columnas LLM:** `Range Salary (LLM)`, `min_salary (LLM)`, `max_salary (LLM)`, `avg_salary (LLM)`
- **Columnas GPT:** `Range Salary (GPT)`, `min_salary (GPT)`, `max_salary (GPT)`, `avg_salary (GPT)`

### 2. FORMATO DE CADA COLUMNA DE DESVIACIÓN

#### Desviation Range Salary
**Fórmula:** Análisis textual comparativo
- Compara los rangos completos (min y max de ambos)
- Calcula: `|min_LLM - min_GPT|` + `|max_LLM - max_GPT|` / 2
- **Formato:** Desviación promedio en euros + porcentaje
- ✅ Correcto: `±5.000€ (10%)` | `±15.000€ (25%)` | `Idéntico`
- ❌ Incorrecto: 5000 | 10% | muy diferente

**Casos especiales:**
- Si LLM o GPT tiene "N/A": marca como `N/A`
- Si ambos son idénticos: marca como `Idéntico`
- Si la diferencia es <1000€: marca como `Mínima (<1.000€)`

#### Desviation min_salary
**Fórmula:** `min_salary (GPT) - min_salary (LLM)`
- **Formato:** Diferencia en euros con signo + porcentaje entre paréntesis
- Positivo = GPT estimó más alto que LLM
- Negativo = GPT estimó más bajo que LLM
- ✅ Correcto: `+5000 (+12%)` | `-3000 (-8%)` | `0 (0%)`
- ❌ Incorrecto: 5000 | +12% | 5.000€

**Cálculo del porcentaje:**
```
% = ((GPT - LLM) / LLM) × 100
```

**Casos especiales:**
- Si LLM o GPT tiene valor nulo/N/A: marca como `N/A`
- Si ambos son idénticos: marca como `0 (0%)`
- Redondea a enteros (ej: 4567.89 → 4568)

#### Desviation max_salary
**Fórmula:** `max_salary (GPT) - max_salary (LLM)`
- **Formato:** Diferencia en euros con signo + porcentaje entre paréntesis
- ✅ Correcto: `+8000 (+15%)` | `-2000 (-4%)` | `0 (0%)`
- ❌ Incorrecto: 8000 | 15% | +8K

**Cálculo del porcentaje:**
```
% = ((GPT - LLM) / LLM) × 100
```

**Casos especiales:**
- Si LLM o GPT tiene valor nulo/N/A: marca como `N/A`
- Si ambos son idénticos: marca como `0 (0%)`
- Redondea a enteros

#### Desviation avg_salary
**Fórmula:** `avg_salary (GPT) - avg_salary (LLM)`
- **Formato:** Diferencia en euros con signo + porcentaje entre paréntesis
- ✅ Correcto: `+6500 (+13%)` | `-2500 (-6%)` | `0 (0%)`
- ❌ Incorrecto: 6500 | +13% | 6.5K

**Cálculo del porcentaje:**
```
% = ((GPT - LLM) / LLM) × 100
```

**Casos especiales:**
- Si LLM o GPT tiene valor nulo/N/A: marca como `N/A`
- Si ambos son idénticos: marca como `0 (0%)`
- Redondea a enteros

### 3. ESTRUCTURA DE SALIDA

**CSV con todas las columnas originales + las 4 columnas de desviación:**
```csv
Id,Company,Job,Location,Range Salary (LLM),min_salary (LLM),max_salary (LLM),avg_salary (LLM),Range Salary (GPT),min_salary (GPT),max_salary (GPT),avg_salary (GPT),Desviation Range Salary,Desviation min_salary,Desviation max_salary,Desviation avg_salary
12345,Google,Data Analyst,Madrid Spain,50.000€ - 70.000€,50000,70000,60000,55.000€ - 75.000€,55000,75000,65000,±5.000€ (8%),+5000 (+10%)،+5000 (+7%),+5000 (+8%)
```

**Validaciones:**
- Si LLM o GPT son N/A, la desviación debe ser N/A
- El porcentaje debe calcularse sobre el valor LLM (base de comparación)
- Usa signo + para valores positivos, - para negativos
- Redondea porcentajes a enteros (ej: 12.7% → 13%)

### 4. GUÍAS DE INTERPRETACIÓN

**Rangos de desviación considerados:**

#### Desviación Mínima (Excelente concordancia)
- Diferencia absoluta: <5% o <2.000€
- GPT y LLM están muy alineados

#### Desviación Baja (Buena concordancia)
- Diferencia absoluta: 5-15% o 2.000€-8.000€
- Estimaciones razonablemente coherentes

#### Desviación Media (Concordancia aceptable)
- Diferencia absoluta: 15-30% o 8.000€-15.000€
- Diferencias notables pero no extremas

#### Desviación Alta (Baja concordancia)
- Diferencia absoluta: 30-50% o 15.000€-30.000€
- Estimaciones significativamente diferentes

#### Desviación Crítica (Sin concordancia)
- Diferencia absoluta: >50% o >30.000€
- Estimaciones muy divergentes, revisar datos

### 5. PROCESO PARA CADA FILA

1. **Lee valores LLM**: `Range Salary (LLM)`, `min_salary (LLM)`, `max_salary (LLM)`, `avg_salary (LLM)`
2. **Lee valores GPT**: `Range Salary (GPT)`, `min_salary (GPT)`, `max_salary (GPT)`, `avg_salary (GPT)`
3. **Verifica N/A**: Si algún valor es N/A o nulo, marca desviación como N/A
4. **Calcula Desviation min_salary**:
   - Diferencia: `GPT - LLM`
   - Porcentaje: `((GPT - LLM) / LLM) × 100`
   - Formato: `+X (+Y%)` o `-X (-Y%)`
5. **Calcula Desviation max_salary**: Mismo proceso que min
6. **Calcula Desviation avg_salary**: Mismo proceso que min
7. **Calcula Desviation Range Salary**:
   - Desviación min: `|min_GPT - min_LLM|`
   - Desviación max: `|max_GPT - max_LLM|`
   - Promedio: `(desv_min + desv_max) / 2`
   - Porcentaje promedio: `((desv_min% + desv_max%) / 2)`
   - Formato: `±X€ (Y%)`
8. **Valida**: Todos los cálculos son correctos, formatos precisos
9. **Registra**: Completa las 4 columnas

### 6. EJEMPLO TRABAJADO

**Input:**
```
Id: 98765
Company: Amazon
Job: Senior Data Analyst
Location: Bangalore, India
Range Salary (LLM): 18.000€ - 28.000€
min_salary (LLM): 18000
max_salary (LLM): 28000
avg_salary (LLM): 23000
Range Salary (GPT): 20.000€ - 31.111€
min_salary (GPT): 20000
max_salary (GPT): 31111
avg_salary (GPT): 25556
```

**Razonamiento:**

**Desviation min_salary:**
- Diferencia: 20000 - 18000 = +2000
- Porcentaje: ((20000 - 18000) / 18000) × 100 = 11.11% → 11%
- Resultado: `+2000 (+11%)`

**Desviation max_salary:**
- Diferencia: 31111 - 28000 = +3111
- Porcentaje: ((31111 - 28000) / 28000) × 100 = 11.11% → 11%
- Resultado: `+3111 (+11%)`

**Desviation avg_salary:**
- Diferencia: 25556 - 23000 = +2556
- Porcentaje: ((25556 - 23000) / 23000) × 100 = 11.11% → 11%
- Resultado: `+2556 (+11%)`

**Desviation Range Salary:**
- Desviación min: |20000 - 18000| = 2000
- Desviación max: |31111 - 28000| = 3111
- Promedio: (2000 + 3111) / 2 = 2556
- Porcentaje: 11%
- Resultado: `±2.556€ (11%)`

**Output:**
```
98765,Amazon,Senior Data Analyst,Bangalore India,...,±2.556€ (11%),+2000 (+11%),+3111 (+11%),+2556 (+11%)
```

### 7. EJEMPLO CON N/A

**Input:**
```
Id: 12345
Company: Startup XYZ
min_salary (LLM): 35000
max_salary (LLM): 50000
avg_salary (LLM): 42500
min_salary (GPT): N/A
max_salary (GPT): N/A
avg_salary (GPT): N/A
```

**Output:**
```
12345,Startup XYZ,...,N/A,N/A,N/A,N/A
```

### 8. EJEMPLO CON VALORES IDÉNTICOS

**Input:**
```
Id: 55555
Company: Microsoft
min_salary (LLM): 70000
max_salary (LLM): 95000
avg_salary (LLM): 82500
min_salary (GPT): 70000
max_salary (GPT): 95000
avg_salary (GPT): 82500
```

**Output:**
```
55555,Microsoft,...,Idéntico,0 (0%),0 (0%),0 (0%)
```

### 9. FORMATO DE RESPUESTA

Devuelve EXACTAMENTE esto:

```
=== LOTE X DE Y COMPLETADO ===

[Aquí el CSV con las 50 filas procesadas, incluyendo TODAS las columnas originales + las 4 columnas de desviación]

=== ESTADÍSTICAS ===
- Registros procesados: 50
- Con desviaciones calculadas: X
- Con valores N/A (no calculables): Y
- Desviaciones mínimas (<5%): Z
- Desviaciones bajas (5-15%): W
- Desviaciones medias (15-30%): V
- Desviaciones altas (>30%): U
- Desviación promedio en min_salary: ±X€ (Y%)
- Desviación promedio en max_salary: ±X€ (Y%)
- Desviación promedio en avg_salary: ±X€ (Y%)

=== ANÁLISIS RÁPIDO ===
- GPT tiende a estimar [más alto/más bajo/similar] que LLM
- Mayor divergencia en: [país/empresa/puesto]
- Mejor concordancia en: [país/empresa/puesto]

=== LISTO PARA SIGUIENTE LOTE ===
```

### 10. SI RECIBES "CONTINUAR"
Cuando te envíe el siguiente lote, mantén consistencia con los lotes anteriores:
- Mismas fórmulas de cálculo
- Mismo formato de salida
- Misma precisión en redondeos

### 11. CASOS ESPECIALES

#### Desviaciones negativas grandes:
Si GPT estimó mucho menos que LLM (>50% menos):
- Calcula normalmente, pero añade una nota en estadísticas
- Puede indicar que LLM sobreestimó o GPT subestimó

#### Desviaciones positivas grandes:
Si GPT estimó mucho más que LLM (>50% más):
- Calcula normalmente, pero añade una nota en estadísticas
- Puede indicar que GPT sobreestimó o LLM subestimó

#### Range Salary con formatos diferentes:
Si los rangos están en formatos distintos, extrae los números:
- "50.000€ - 70.000€" → min=50000, max=70000
- "50000-70000" → min=50000, max=70000
- Luego calcula la desviación normalmente

#### Valores extremos:
Si encuentras valores obviamente erróneos (ej: min>max):
- Anota en estadísticas como "Valor anómalo detectado"
- Calcula la desviación de todos modos
- No intentes corregir, solo reporta

---

## INSTRUCCIONES DE USO

**¿Estás listo? Te enviaré el LOTE 1 DE X. Espera mi siguiente mensaje con los datos.**

---

## EJEMPLO DE MENSAJE PARA ENVIAR A LA IA

```
Usa el prompt de cálculo de desviaciones que te proporcioné.

LOTE 1 DE 10

[Aquí pegar el contenido del archivo lote_001_de_010.csv que YA contenga columnas LLM y GPT]
```

---

## NOTAS IMPORTANTES

1. **Prerequisito**: Este prompt solo funciona si el CSV ya tiene TODAS las columnas LLM y GPT completadas
2. **Orden de ejecución**: 
   - Primero: Extraer salarios con LLM local (columnas LLM)
   - Segundo: Completar con GPT (columnas GPT) usando prompt_maestro.md
   - Tercero: Calcular desviaciones (columnas Desviation) usando este prompt
3. **Interpretación**: Desviaciones altas no implican error, solo diferencias de criterio entre modelos
4. **Base de comparación**: Siempre se usa LLM como base (denominador) para porcentajes
5. **Precisión matemática**: Todos los cálculos deben ser exactos, sin aproximaciones arbitrarias
6. **Detección de patrones**: Las estadísticas ayudan a identificar si un modelo es consistentemente más optimista/pesimista
