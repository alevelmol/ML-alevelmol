# Análisis de Versiones de Extracción de Salarios (Regex)

Este documento compara las dos metodologías implementadas para extraer salarios de las descripciones de trabajo y analiza la precisión de las estimaciones realizadas previamente por GPT.

## 1. Comparativa de Metodologías

### Versión 1: Conservadora (`v1_conservative`)
- **Cobertura:** ~7.46% del dataset.
- **Estrategia:** Se enfoca en patrones altamente estructurados donde la moneda suele ir al final (ej: `30.000€`).
- **Restricciones:** 
    - Separadores de rango limitados.
    - Menor variedad de unidades temporales.
    - Sin validación de contexto (palabras clave cercanas).
- **Objetivo:** Minimizar falsos positivos a costa de ignorar muchos salarios válidos pero con formatos complejos.

### Versión 2: Alta Cobertura (`v2_high_coverage`)
- **Cobertura:** ~23.85% del dataset.
- **Estrategia:** 
    - **Flexibilidad de Moneda:** Detecta símbolos/códigos al inicio, medio o final (ej: `$90k`, `USD 100,000`, `30.000 €`).
    - **Unidades Temporales:** Incluye `/hour`, `/month`, `/day`, `b/a`, `annually`, etc.
    - **Validación por Contexto:** Solo acepta el número como salario si hay una "señal fuerte" (símbolo de moneda, sufijo 'K', unidad de tiempo) o si aparecen palabras clave como "salary", "remuneración" o "sueldo" en un radio de 40 caracteres.
- **Objetivo:** Maximizar la recuperación (recall) manteniendo la precisión mediante lógica de negocio y contexto.

## 2. Análisis de Resultados (Regex vs GPT)

Al comparar el `avg_salary_regex` (valor real en el texto) con el `avg_salary (GPT)` (estimación del modelo), observamos varios patrones:

### A. Precisión en Mercado Local (España/Europa)
En ofertas estándar de oficina en España, la desviación suele ser baja (**< 10%**).
- **Ejemplo:** `Analista de Datos – Power BI` (GPT: 17k vs Regex: 18k).
- **Conclusión:** GPT es bueno estimando salarios cuando el rango es "estándar" para la región.

### B. Sesgo Conservador de GPT
GPT tiende a "empujar" los salarios hacia la media del mercado, ignorando si la oferta es particularmente generosa o restrictiva.
- **Ejemplo:** `Junior Business Analyst` (GPT: 28k vs Regex: 40k). Una diferencia del **42%**.
- **Ejemplo:** `Data Analysis Internship` (GPT: 11k vs Regex: 8.4k). GPT sobreestima el pago de las prácticas, quizás asumiendo un mínimo que la empresa no cumple.

### C. Fallos en Conversiones y Freelance
Las mayores discrepancias (**> 100%**) ocurren en tarifas horarias o mercados internacionales.
- **Ejemplo Freelance:** Un pago de `$58/hour` equivale a unos **102.080€** anuales. GPT estimó **42.500€**. Sin embargo este tipo de trabajos son por horas y no estan sujetos a contrato.

## 3. Conclusión para el TFG

Para el análisis estadístico del TFG:
1.  **Prioridad:** Usar siempre el valor del **Regex V2** cuando esté disponible, ya que es el dato contractual explícito.
2.  **Uso de GPT:** Utilizar las estimaciones de GPT solo para el ~76% restante de las ofertas donde no hay salario explícito, reconociendo que existe un sesgo hacia la media del mercado.
3.  **Filtrado:** La Versión 2 ha demostrado ser robusta al filtrar falsos positivos como el "401k" (planes de pensiones USA) que antes inflaban artificialmente los resultados.
