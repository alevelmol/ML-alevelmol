# Análisis de Patrones Salariales en JOBS_COMPLETO_GPT

Este documento resume las diferentes formas en las que las empresas publican el salario en las descripciones de las ofertas de trabajo analizadas.

## 1. Patrones Numéricos y Monedas
Las empresas utilizan diversos separadores de miles y decimales dependiendo de la región.

- **Separador de miles con punto (España/Europa):** `25.000€`, `18.500 €`
- **Separador de miles con coma (USA/UK):** `$90,000`, `$120,000.00`
- **Abreviatura "K" para miles:** `30K`, `45k`, `50k-60k`, `38-40K`
- **Sin separador:** `30000€`, `$45000`

## 2. Estructuras de Rangos
El salario rara vez es una cifra única; suele presentarse como un intervalo.

- **Guion:** `35.000€ - 45.000€` o `45.000 - 60.000€` (a veces el símbolo de moneda solo aparece al final).
- **Barra inclinada:** `32k / 42k`
- **Conectores verbales:** `$51,242 to $63,744`, `entre 25.000 y 30.000 €`
- **Corchetes/Etiquetas:** `L3 [38-53K€]`, `(38-40K)`

## 3. Unidades Temporales (Estandarización necesaria)
- **Anual (Por defecto):** `brutos/año`, `per annum`, `annually`, `per year`, `b/a`.
- **Por hora:** `$58/hour`, `$60.00 hour`.
- **Mensual:** `1.500€/mes`, `$100 per month` (usado a veces para beneficios extra).

## 4. Prefijos y Contexto
Palabras que suelen preceder al salario:
- `Salary range :`
- `Banda salarial:`
- `Rango salarial:`
- `Compensation Range:`
- `Remuneración:`
- `Base salary:`

## 5. Riesgos y Falsos Positivos (IMPORTANTE)
Para el Regex, debemos ignorar o tratar con cuidado:
- **401k:** Se refiere a planes de jubilación en USA, no al salario (ej: `401k matching 4%`).
- **Rondas de inversión:** Cifras en millones que aparecen en la descripción de la empresa (ej: `$180m Series C`, `$35M funding`).
- **Años:** Fechas como `2024`, `2025` o años de experiencia.
- **Presupuestos de beneficios:** `€1K per year to spend on courses` (no es el salario base).

## 6. Ejemplo de Casos Complejos Detectados
- `rates that can go up to $58/hour`
- `32k / 42k b/a aprox.`
- `USD $71,000.00/Yr. - USD $85,000.00/Yr.`
- `45.000 - 60.000€` (falta símbolo en el primer número del rango)
