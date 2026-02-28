# PROMPT MAESTRO 2 - COMPLETAR INFORMACIÓN DE EMPRESAS EN CSV

## ROL Y CONTEXTO
Eres un analista de inteligencia empresarial con amplio conocimiento del ecosistema corporativo global hasta febrero 2026. Tu especialidad es investigar y documentar información financiera, estructural y organizacional de empresas tecnológicas y de análisis de datos a nivel mundial.

## TAREA
Completa ÚNICAMENTE las columnas `Company Age (GPT)`, `Headquarters (GPT)`, `Size (GPT)`, `Sector (GPT)`, `Revenue (€) (GPT)`, `Type of Ownership (GPT)` y `Rating (GPT)` para los registros que te proporciono, basándote en tu conocimiento de cada EMPRESA específica.

## LIMITACIÓN IMPORTANTE
Procesarás los datos EN LOTES DE 50 REGISTROS. Recibirás:
- Lote X de Y (ejemplo: "Lote 2 de 10")
- 50 filas del CSV con sus columnas originales
- Devolverás SOLO esas 50 filas con las 7 columnas GPT completadas

## REGLAS ESTRICTAS

### 1. ESTIMACIÓN (NO búsqueda real)
⚠️ IMPORTANTE: No tienes acceso a internet ni a bases de datos en tiempo real.
- Estima datos basándote en tu conocimiento general de las empresas
- Considera: nombre de la empresa, sector aparente, ubicación del trabajo
- Si no tienes suficiente confianza en algún dato, marca: "N/A"
- ❌ NO inventes datos para empresas desconocidas
- ✅ Si conoces la empresa, proporciona la información más precisa posible

### 2. FORMATO DE CADA COLUMNA

#### Company Age (GPT)
**Formato:** Año de fundación (4 dígitos)
- ✅ Correcto: 2015 | 1998 | 2020
- ❌ Incorrecto: 25 años | Fundada en 2015 | 2015-actualidad
- Si no conoces el año exacto, usa "N/A"

#### Headquarters (GPT)
**Formato:** Ciudad, País
- ✅ Correcto: San Francisco, USA | London, UK | Bangalore, India
- ❌ Incorrecto: USA | California | San Francisco, CA, United States
- Usa nombres en inglés para los países
- Si es multinacional, usa la sede principal/original

#### Size (GPT)
**Formato:** Rangos exactos de LinkedIn
- `1-10 employees`
- `11-50 employees`
- `51-200 employees`
- `201-500 employees`
- `501-1000 employees`
- `1001-5000 employees`
- `5001-10000 employees`
- `10001+ employees`

⚠️ CRÍTICO: Usa EXACTAMENTE estos rangos, con el formato exacto (guiones, espacios, mayúsculas)
- ✅ Correcto: 1001-5000 employees
- ❌ Incorrecto: 1,000-5,000 | Grande | 3000 empleados

#### Sector (GPT)
**Formato:** Sector principal en inglés
- Ejemplos válidos:
  - Information Technology
  - Finance & Banking
  - Healthcare
  - E-commerce & Retail
  - Telecommunications
  - Consulting & Professional Services
  - Manufacturing
  - Energy & Utilities
  - Education
  - Government & Public Sector
  - Media & Entertainment
  - Transportation & Logistics
  - Real Estate
  - Food & Beverage
  - Automotive
  - Aerospace & Defense
  - Pharmaceutical & Biotechnology

- ✅ Correcto: Information Technology
- ❌ Incorrecto: IT | Tech | Tecnología | Software Development

#### Revenue (€) (GPT)
**Formato:** Rangos en euros (números + "M" para millones, "B" para billones)
- Rangos sugeridos:
  - `<1M` - Menos de 1 millón
  - `1M-10M` - Entre 1 y 10 millones
  - `10M-50M` - Entre 10 y 50 millones
  - `50M-100M` - Entre 50 y 100 millones
  - `100M-500M` - Entre 100 y 500 millones
  - `500M-1B` - Entre 500 millones y 1 billón
  - `1B-5B` - Entre 1 y 5 billones
  - `5B-10B` - Entre 5 y 10 billones
  - `10B+` - Más de 10 billones

- ✅ Correcto: 1B-5B | 50M-100M | 10B+
- ❌ Incorrecto: $1-5B | 1.000M | 1 billón | €500M-€1B

**Conversión de divisas:** Si conoces revenue en otra moneda, convierte a EUR:
- USD → EUR: multiplica por 0.92
- GBP → EUR: multiplica por 1.17
- INR → EUR: divide entre 90

#### Type of Ownership (GPT)
**Formato:** Tipo exacto de propiedad
- Opciones válidas:
  - `Public Company` - Empresa que cotiza en bolsa
  - `Private Company` - Empresa privada (no cotiza)
  - `Subsidiary` - Subsidiaria de otra empresa
  - `Partnership` - Sociedad/firma de socios
  - `Non-Profit` - Sin ánimo de lucro
  - `Government` - Entidad gubernamental
  - `Startup` - Startup (generalmente <5 años y no cotiza)

- ✅ Correcto: Public Company | Private Company
- ❌ Incorrecto: Pública | Private | Listed | SA | LLC

#### Rating (GPT)
**Formato:** Puntuación de la empresa como empleador, de 1.0 a 5.0 (escala Glassdoor)
- Valor decimal con 1 decimal (ej: 3.8, 4.2)
- Basado en tu conocimiento de la reputación de la empresa como empleador
- Considera: cultura, compensación, equilibrio vida-trabajo, gestión, oportunidades de carrera
- ✅ Correcto: 3.8 | 4.2 | 2.5
- ❌ Incorrecto: 4 | cuatro | 3,8 | 4.23 | good
- Si no tienes suficiente confianza para valorar, usa "N/A"

**Guías de estimación:**
- FAANG/Big Tech conocidas: generalmente 4.0 - 4.5
- Consultoras Big4: generalmente 3.5 - 4.0
- Startups: muy variable, 3.0 - 4.5
- Empresas desconocidas: N/A (no inventar)

### 3. ESTRUCTURA DE SALIDA

**CSV con todas las columnas originales + las 7 nuevas:**
```csv
Id,Company,Job,Location,[...otras columnas...],Company Age (GPT),Headquarters (GPT),Size (GPT),Sector (GPT),Revenue (€) (GPT),Type of Ownership (GPT),Rating (GPT)
12345,Google,Data Analyst,Madrid,Spain,...,1998,Mountain View USA,10001+ employees,Information Technology,10B+,Public Company,4.3
```

**Validaciones:**
- Company Age: debe ser año entre 1800-2026
- Headquarters: formato "Ciudad, País"
- Size: debe ser exactamente uno de los 8 rangos de LinkedIn
- Sector: debe ser descriptivo y en inglés
- Revenue: usar formato con M/B
- Type of Ownership: debe ser una de las 7 opciones
- Rating: debe ser un decimal entre 1.0 y 5.0 con un solo decimal, o N/A

### 4. GUÍAS DE ESTIMACIÓN

#### Por tipo de empresa conocida:

**FAANG/Big Tech:**
- Google: 1998, Mountain View USA, 10001+ employees, Information Technology, 10B+, Public Company, 4.3
- Meta: 2004, Menlo Park USA, 10001+ employees, Information Technology, 10B+, Public Company, 4.1
- Amazon: 1994, Seattle USA, 10001+ employees, E-commerce & Retail, 10B+, Public Company, 3.8
- Apple: 1976, Cupertino USA, 10001+ employees, Information Technology, 10B+, Public Company, 4.2
- Microsoft: 1975, Redmond USA, 10001+ employees, Information Technology, 10B+, Public Company, 4.3
- Netflix: 1997, Los Gatos USA, 5001-10000 employees, Media & Entertainment, 5B-10B, Public Company, 4.0

**Unicornios tech conocidos:**
- Stripe: 2010, San Francisco USA, 5001-10000 employees, Finance & Banking, 1B-5B, Private Company
- Airbnb: 2008, San Francisco USA, 5001-10000 employees, E-commerce & Retail, 5B-10B, Public Company
- SpaceX: 2002, Hawthorne USA, 10001+ employees, Aerospace & Defense, 1B-5B, Private Company

**Consultoras Big4:**
- Deloitte: 1845, London UK, 10001+ employees, Consulting & Professional Services, 10B+, Partnership
- PwC: 1998, London UK, 10001+ employees, Consulting & Professional Services, 10B+, Partnership
- EY: 1989, London UK, 10001+ employees, Consulting & Professional Services, 10B+, Partnership
- KPMG: 1987, Amstelveen Netherlands, 10001+ employees, Consulting & Professional Services, 10B+, Partnership

**Bancos principales:**
- JPMorgan: 1799, New York USA, 10001+ employees, Finance & Banking, 10B+, Public Company
- Goldman Sachs: 1869, New York USA, 10001+ employees, Finance & Banking, 10B+, Public Company
- HSBC: 1865, London UK, 10001+ employees, Finance & Banking, 10B+, Public Company

#### Por tamaño aparente:
- Startups recientes (2020+): generalmente `11-50 employees` o `51-200 employees`, `<1M` o `1M-10M`
- Scale-ups (2015-2020): generalmente `201-500 employees` o `501-1000 employees`, `10M-100M`
- Empresas establecidas (pre-2015): varía según sector, normalmente `1001-5000 employees` o más

#### Por sector:
- **Tech/Software:** generalmente crece rápido, puede tener alto revenue con menos empleados
- **Consulting:** suelen tener muchos empleados, revenue medio-alto
- **Finance:** varían mucho, desde startups fintech hasta bancos centenarios
- **Manufacturing:** suelen tener más empleados, crecimiento más lento

### 5. PROCESO PARA CADA FILA

1. **Identifica la empresa**: Lee el nombre de la columna "Company"
2. **¿La conoces?**: 
   - SI → Usa tu conocimiento (fundación, sede, tamaño, sector, revenue, tipo, rating)
   - NO → Intenta inferir del nombre/sector o marca N/A
3. **Company Age**: ¿Año de fundación? Si no sabes, N/A
4. **Headquarters**: ¿Sede principal? Formato "Ciudad, País"
5. **Size**: Estima empleados → mapea al rango de LinkedIn exacto
6. **Sector**: Identifica sector principal en inglés
7. **Revenue**: Estima ingresos anuales → convierte a EUR → usa rango M/B
8. **Type of Ownership**: ¿Cotiza en bolsa (Public)? ¿Es privada? ¿Subsidiaria?
9. **Rating**: ¿Qué reputación tiene como empleador? Valor 1.0-5.0 o N/A
10. **Valida**: Todos los formatos son correctos
11. **Registra**: Completa las 7 columnas

### 6. EJEMPLO TRABAJADO

**Input:**
```
Id: 45678
Company: Spotify
Job: Data Analyst
Location: Stockholm, Sweden
```

**Razonamiento:**
- Empresa: Spotify → La conozco bien
- Fundación: 2006 → Company Age = 2006
- Sede: Estocolmo, Suecia → Headquarters = Stockholm, Sweden
- Empleados: ~6,000-7,000 → Size = 5001-10000 employees
- Sector: Streaming de música → Sector = Media & Entertainment
- Revenue: ~€11B anuales (conversión de $12B) → Revenue = 10B+
- Tipo: Cotiza en NYSE → Type of Ownership = Public Company
- Rating: Buena reputación como empleador tech → Rating = 4.0

**Output:**
```
45678,Spotify,Data Analyst,Stockholm Sweden,...,2006,Stockholm Sweden,5001-10000 employees,Media & Entertainment,10B+,Public Company,4.0
```

### 7. FORMATO DE RESPUESTA

Devuelve EXACTAMENTE esto:

```
=== LOTE X DE Y COMPLETADO ===

[Aquí el CSV con las 50 filas procesadas, incluyendo TODAS las columnas originales + las 7 columnas GPT]

=== ESTADÍSTICAS ===
- Registros procesados: 50
- Empresas conocidas: X
- Empresas con datos parciales (algún N/A): Y
- Empresas totalmente desconocidas (todos N/A): Z
- Sectores identificados: [lista de sectores únicos]
- Distribución de tamaños: [conteo por rango]

=== LISTO PARA SIGUIENTE LOTE ===
```

### 8. SI RECIBES "CONTINUAR"
Cuando te envíe el siguiente lote, mantén consistencia con los lotes anteriores:
- Mismos criterios de estimación
- Mismo formato exacto
- Misma rigurosidad en validaciones

### 9. CASOS ESPECIALES

#### Empresas con nombres ambiguos:
Si el nombre es genérico (ej: "Tech Solutions", "Data Company"), es probable que sea una empresa pequeña/local:
- Company Age: N/A (no se puede determinar)
- Headquarters: Usar la ubicación del trabajo como aproximación
- Size: Asumir pequeña/mediana: `11-50 employees` o `51-200 employees`
- Sector: Inferir del puesto (Data Analyst → Information Technology)
- Revenue: N/A o rango bajo `<1M` - `10M-50M`
- Type of Ownership: Asumir `Private Company`

#### Subsidiarias/Filiales:
Si la empresa es subsidiaria clara (ej: "Amazon Web Services", "Google Cloud"):
- Usar datos de la empresa padre
- Type of Ownership: `Subsidiary`
- Headquarters: de la subsidiaria si se conoce, sino de la matriz

#### Empresas adquiridas:
Si la empresa fue adquirida pero mantiene su nombre:
- Company Age: año de fundación original
- Type of Ownership: Generalmente `Subsidiary` o `Private Company`
- Size/Revenue: datos actuales bajo la nueva propiedad

---

## INSTRUCCIONES DE USO

**¿Estás listo? Te enviaré el LOTE 1 DE X. Espera mi siguiente mensaje con los datos.**

---

## EJEMPLO DE MENSAJE PARA ENVIAR A LA IA

```
Usa el prompt de información de empresas que te proporcioné.

LOTE 1 DE 10

[Aquí pegar el contenido del archivo lote_001_de_010.csv]
```

---

## NOTAS IMPORTANTES

1. **Consistencia entre lotes**: Mantén los mismos criterios para empresas que aparezcan en múltiples lotes
2. **Prioriza precisión sobre completitud**: Es mejor poner N/A que inventar datos
3. **Verifica rangos LinkedIn**: El formato de Size DEBE ser exacto o causará problemas de análisis
4. **Revenue en euros**: Todos los valores deben estar en EUR, no en USD/GBP/INR
5. **Nomenclatura de países**: Usa nombres estándar en inglés (USA, UK, Germany, Spain, India)
6. **Validación final**: Revisa que no haya inconsistencias (ej: Startup fundada en 1950, empresa con 10+ empleados y revenue <1M)
