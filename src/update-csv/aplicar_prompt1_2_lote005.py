"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 5 de 21.
Estimaciones manuales de salarios + info de empresa para 50 registros.
"""

import pandas as pd
import os


def format_range_salary(min_sal, max_sal):
    """Formatea el rango salarial: 45.000€ - 65.000€"""
    if min_sal == "N/A" or max_sal == "N/A":
        return "N/A"
    return f"{min_sal:,.0f}€ - {max_sal:,.0f}€".replace(",", ".")


# ── Datos estimados para cada registro (índice 0-49) ──────────────────────────
# Formato: (company_age, headquarters, size, sector, revenue, ownership, rating,
#           min_salary, max_salary)

ESTIMACIONES = {
    # 0: Improving Logistics & Consulting SL - Ingeniero/a ciencia de datos / Power BI
    # Almusafes, Valencia, Spain | fulltime | not applicable
    # Empresa española logística con 20+ años. Descripción indica banda 26-40K.
    # Data engineer/BI role en Valencia, empresa mediana de logística.
    0: ("N/A", "Almusafes, Spain", "51-200 employees",
        "Transportation & Logistics", "1M-10M", "Private Company", "N/A",
        28000, 42000),

    # 1: HP - Data Analyst Intern - Barcelona, Spain | fulltime | internship
    # HP Inc (Hewlett-Packard). Gran empresa tecnológica americana. Fundada 1939.
    # Internship en Barcelona. Descripción menciona part-time/full-time 6-12 meses.
    1: (1939, "Palo Alto, USA", "10001+ employees",
        "Information Technology", "10B+", "Public Company", 3.9,
        10000, 16000),

    # 2: dentsu - Data & Analytics Strategist - Barcelona, Spain | other | not applicable
    # Grupo publicitario japonés. Omega CRM/Merkle es su filial CRM/data.
    # Puesto senior estratégico (5+ años exp, líder de BAs). Barcelona.
    2: (1901, "Tokyo, Japan", "10001+ employees",
        "Media & Entertainment", "10B+", "Public Company", 3.6,
        50000, 70000),

    # 3: Infortec Consultores - Analista BI 100% teletrabajo - Madrid, Spain | fulltime
    # Consultora IT pequeña española. Oracle, Databricks, StarRocks, Pentaho, MicroStrategy.
    # 100% remoto. Nivel no especificado pero perfil técnico sólido.
    3: ("N/A", "Madrid, Spain", "51-200 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        32000, 45000),

    # 4: Inetum - Data Analytics + BI - Bilbao, Spain | fulltime | mid-senior level
    # Ex-Gfi Informatique. Gran consultora IT francesa. ~27K empleados. PE-backed.
    # Mid-senior en Bilbao. Power BI, Python, R, SQL, Azure DevOps.
    4: (1970, "Boulogne-Billancourt, France", "10001+ employees",
        "Information Technology", "1B-5B", "Private Company", 3.5,
        38000, 52000),

    # 5: Morningstar - Multilingual Data Analyst Intern - Madrid, Spain | fulltime | internship
    # Empresa americana de datos financieros/research. Fundada 1984. Chicago.
    # Internship en Madrid. 4 días en oficina.
    5: (1984, "Chicago, USA", "5001-10000 employees",
        "Finance & Banking", "1B-5B", "Public Company", 4.0,
        12000, 18000),

    # 6: Logicalis Spain - Senior Data Analyst (Power BI) - Madrid, Spain | fulltime | mid-senior
    # Consistente lotes 1 (idx 3,27,33): 1997, London, 5001-10000, IT, 1B-5B, Sub, 3.5
    # Senior DA Power BI en Madrid. Lote 1 idx 27 senior DA=38-52K.
    6: (1997, "London, UK", "5001-10000 employees",
        "Information Technology", "1B-5B", "Subsidiary", 3.5,
        40000, 55000),

    # 7: GamblingCareers.com (Product Madness/Aristocrat) - Product Analyst - Barcelona | entry level | remote
    # Product Madness es la empresa real (subsidiaria de Aristocrat, Australia).
    # Entry level product analyst. Barcelona. SQL, Excel, Python/R, Looker/Tableau/Power BI.
    7: (2007, "London, UK", "501-1000 employees",
        "Media & Entertainment", "100M-500M", "Subsidiary", 3.6,
        28000, 38000),

    # 8: dLocal - Operations Response Data Analyst - sin ubicación | fulltime | remote
    # Consistente lotes 1 (idx 18,26): 2016, Montevideo, 501-1000, Finance, 100M-500M, Public, 3.8
    # Ops analyst remoto. Excel, Jira. Lote 1 rango 32-45K.
    8: (2016, "Montevideo, Uruguay", "501-1000 employees",
        "Finance & Banking", "100M-500M", "Public Company", 3.8,
        35000, 48000),

    # 9: VidaCaixa - DATA ANALYST - Barcelona, Spain | fulltime | entry level
    # Consistente lote 1 (idx 36): 1904, Barcelona, 1001-5000, Finance, 1B-5B, Sub, 3.7
    # Entry level DA. Lote 1 DA=30-40K. Entry algo menor pero pide experiencia SQL/QlikSense.
    9: (1904, "Barcelona, Spain", "1001-5000 employees",
        "Finance & Banking", "1B-5B", "Subsidiary", 3.7,
        28000, 38000),

    # 10: Biobanco Hospital Sant Joan de Déu Barcelona - Data Analyst - Esplugues, Barcelona | entry
    # Hospital fundado 1867. Biobanco es unidad de investigación. Sector salud/non-profit.
    # Entry level. R, Python, SQL, Tableau/Power BI, AWS/Azure.
    10: (1867, "Esplugues de Llobregat, Spain", "51-200 employees",
         "Healthcare", "10M-50M", "Non-Profit", "N/A",
         25000, 35000),

    # 11: Plexus Tech - Lead Data Analyst - Madrid, Spain | fulltime | executive
    # Consistente lotes 1-4: 2010, A Coruña, 201-500, IT, 10M-50M, Private, 3.4
    # Lead/executive nivel → +60% base. Lotes previos mid=30-40K, senior=34-46K.
    11: (2010, "A Coruña, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.4,
         48000, 65000),

    # 12: Vortech PCI Group - Data Analyst - Barcelona, Spain | fulltime | mid-senior level
    # Pequeña consultora IT en Barcelona. No muy conocida.
    # Mid-senior DA en Barcelona.
    12: ("N/A", "Barcelona, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         35000, 48000),

    # 13: Plexus Tech - Data Modeler / SQL - Madrid, Spain | fulltime | mid-senior level
    # Consistente: 2010, A Coruña, 201-500, IT, 10M-50M, Private, 3.4
    # Mid-senior data modeler/SQL. Similar a lote 3 idx 25 (34-46K).
    13: (2010, "A Coruña, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.4,
         35000, 48000),

    # 14: CINTECX - Contrato indefinido vinculado á liña de investigación - Vigo, Spain | entry
    # Centro de investigación de la Universidad de Vigo. Pequeño. Sector público/educación.
    # Entry level, investigación en Vigo (bajo coste de vida).
    14: ("N/A", "Vigo, Spain", "11-50 employees",
         "Education", "<1M", "Government", "N/A",
         22000, 30000),

    # 15: Escoles Garbí Pere Vergés - Perfil base de datos (talent pool) - Barcelona | not applicable
    # Red de escuelas en Barcelona. Fundada ~1971. Non-profit educativo.
    # Posición genérica de talent pool. Estimación base de educación en Barcelona.
    15: (1971, "Barcelona, Spain", "201-500 employees",
         "Education", "10M-50M", "Non-Profit", "N/A",
         24000, 32000),

    # 16: Prodware - Data Analyst - Madrid, Spain | fulltime | mid-senior level
    # Integrador IT europeo francés. Fundado 1989. Cotiza en Euronext. ~1300 empleados.
    # Mid-senior DA en Madrid.
    16: (1989, "Paris, France", "1001-5000 employees",
         "Information Technology", "100M-500M", "Public Company", 3.4,
         35000, 48000),

    # 17: Criteo - Data Analyst Intern - Business Ops Data Enablement - Barcelona | internship
    # Consistente lotes 1,3,4: 2005, Paris, 1001-5000, IT, 1B-5B, Public, 3.9
    # Internship en Barcelona. Mismo rango que lotes previos.
    17: (2005, "Paris, France", "1001-5000 employees",
         "Information Technology", "1B-5B", "Public Company", 3.9,
         12000, 18000),

    # 18: Adroit People Limited (UK) - Data Engineer - sin ubicación | fulltime | remote | mid-senior
    # Agencia de recruiting/staffing UK. Pequeña. Colocando DE remoto.
    # Mid-senior DE remoto. Salario basado en mercado EU/UK.
    18: ("N/A", "London, UK", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         45000, 65000),

    # 19: NTT DATA Europe & Latam - DATA SCIENTIST / SENIOR DATA SCIENTIST - Sevilla | mid-senior
    # Consistente lotes 2-4: 1988, Tokyo, 10001+, IT, 10B+, Subsidiary, 3.6
    # Senior DS en Sevilla. DS > DA. Sevilla algo menos que Madrid.
    # Lote 4 idx 12 mid-senior consultant=35-48K. Senior DS debería ser mayor.
    19: (1988, "Tokyo, Japan", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.6,
         38000, 55000),

    # 20: Exportadora Data Base S.A. - Data Engineer PySpark (Remoto) - sin ubicación | mid-senior
    # Empresa poco conocida. Nombre sugiere española/latinoamericana. IT Services.
    # Mid-senior DE con PySpark, remoto.
    20: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         35000, 50000),

    # 21: Veltech AI - Data Engineer - Viladecans, Spain | fulltime | associate
    # Pequeña startup de IA cerca de Barcelona. Associate level.
    21: ("N/A", "Barcelona, Spain", "11-50 employees",
         "Information Technology", "<1M", "Startup", "N/A",
         26000, 35000),

    # ── USA-BASED JOBS (22-49) ──
    # Conversión USD → EUR: ×0.92

    # 22: Air Apps - Data Analyst - San Francisco, CA | fulltime | mid-senior level
    # Pequeña empresa de apps móviles en SF. Mid-senior DA.
    # SF mid-senior DA: ~$90K-$120K → 83K-110K€
    22: ("N/A", "San Francisco, USA", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         83000, 110000),

    # 23: Corner Alliance - Economic Data Analyst - Washington, DC | fulltime | remote | mid-senior
    # Pequeña consultora de gobierno en DC. Fundada ~2002.
    # DC mid-senior DA: ~$80K-$110K → 74K-101K€
    23: ("N/A", "Washington, USA", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         74000, 101000),

    # 24: Publicis Groupe - Analyst, Data and Analysis - Boston, MA | fulltime | not applicable
    # Grupo publicitario global francés. Fundado 1926. ~100K empleados. Revenue €13B+.
    # Analyst en Boston (nivel mid). ~$65K-$90K → 60K-83K€
    24: (1926, "Paris, France", "10001+ employees",
         "Media & Entertainment", "10B+", "Public Company", 3.8,
         60000, 83000),

    # 25: Diligente Technologies - Data Analyst - San Francisco, CA | contract | mid-senior
    # Firma de staffing colocando DA en SF. Contrato.
    # SF contract mid-senior: ~$85K-$115K → 78K-106K€
    25: ("N/A", "San Francisco, USA", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         78000, 106000),

    # 26: Tandym Group - Report SQL Analyst - Chattanooga | fulltime | mid-senior
    # Firma de staffing USA. Colocando SQL analyst en Chattanooga (bajo coste).
    # ~$65K-$85K → 60K-78K€
    26: ("N/A", "New York, USA", "201-500 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         60000, 78000),

    # 27: Robert Half - Data Analyst - Atlanta, GA | fulltime | mid-senior level
    # Gran empresa de staffing americana. Fundada 1948. Cotiza en NYSE. ~16K empleados.
    # Colocando DA en Atlanta. ~$70K-$95K → 64K-87K€
    27: (1948, "Menlo Park, USA", "10001+ employees",
         "Consulting & Professional Services", "5B-10B", "Public Company", 3.7,
         64000, 87000),

    # 28: Aperia - Data Analyst Merchant Solutions - Alpharetta, GA | fulltime | mid-senior
    # Empresa pequeña/mediana en área Atlanta. Soluciones merchant.
    # Alpharetta mid-senior DA: ~$70K-$90K → 64K-83K€
    28: ("N/A", "Alpharetta, USA", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         64000, 83000),

    # 29: Golden Technology - Senior Data Analyst - Cincinnati, OH | fulltime | mid-senior
    # Pequeña empresa de software en Cincinnati. Bajo coste de vida.
    # Senior DA: ~$80K-$105K → 74K-97K€
    29: ("N/A", "Cincinnati, USA", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         74000, 97000),

    # 30: Proven Recruiting - IT Data Analyst - Houston, TX | fulltime | mid-senior
    # Firma de recruiting en San Diego. Colocando DA en Houston.
    # Houston mid-senior: ~$70K-$95K → 64K-87K€
    30: (2007, "San Diego, USA", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", 3.8,
         64000, 87000),

    # 31: Tech Mahindra - Product Analyst - sin ubicación | fulltime | associate
    # Gran empresa IT india. Parte del grupo Mahindra. ~150K empleados. Cotiza en BSE.
    # Associate product analyst (probablemente USA). ~$55K-$75K → 51K-69K€
    31: (1986, "Pune, India", "10001+ employees",
         "Information Technology", "5B-10B", "Public Company", 3.4,
         51000, 69000),

    # 32: Sand Cherry - Data Validation Analyst - sin ubicación | contract | remote | associate
    # Consultora pequeña/mediana de Colorado. Contract, remote.
    # Associate validation analyst: ~$50K-$70K → 46K-64K€
    32: ("N/A", "Denver, USA", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         46000, 64000),

    # 33: University of Utah Health Research - Business Data Analyst - SLC, UT | entry
    # Universidad pública USA, fundada 1850. Gran sistema de salud. Sector público.
    # SLC entry DA: ~$50K-$65K → 46K-60K€
    33: (1850, "Salt Lake City, USA", "10001+ employees",
         "Healthcare", "5B-10B", "Government", 3.8,
         46000, 60000),

    # 34: TD - Business Insights Analyst II (US) - New York, NY | fulltime | mid-senior
    # TD Bank (Toronto-Dominion). Gran banco canadiense. Fundado 1955.
    # NYC mid-senior finance: ~$85K-$115K → 78K-106K€
    34: (1955, "Toronto, Canada", "10001+ employees",
         "Finance & Banking", "10B+", "Public Company", 3.8,
         78000, 106000),

    # 35: Coda Search│Staffing - Equity Data Analyst Trading Firm - NYC | associate
    # Firma de recruiting de nicho financiero en NYC. Colocando en trading firm.
    # NYC finance/trading associate: ~$80K-$110K → 74K-101K€ (premium finanzas)
    35: ("N/A", "New York, USA", "11-50 employees",
         "Finance & Banking", "1M-10M", "Private Company", "N/A",
         74000, 101000),

    # 36: Chime - Data Analyst, Lending - San Francisco, CA | fulltime | remote | entry
    # Neobank/fintech unicornio USA. Fundado 2012 en SF. ~1500 empleados.
    # Entry DA en SF fintech (remote). ~$75K-$100K → 69K-92K€ (premium fintech)
    36: (2012, "San Francisco, USA", "1001-5000 employees",
         "Finance & Banking", "500M-1B", "Private Company", 4.0,
         69000, 92000),

    # 37: East West Bank - Data Analyst - Pasadena, CA | fulltime | entry level
    # Banco regional USA. Fundado 1973 en Pasadena. ~3K empleados.
    # Entry DA en SoCal: ~$55K-$75K → 51K-69K€
    37: (1973, "Pasadena, USA", "1001-5000 employees",
         "Finance & Banking", "1B-5B", "Public Company", 3.5,
         51000, 69000),

    # 38: PitchBook - Data Analyst - New York, NY | fulltime | remote | mid-senior
    # Empresa de datos financieros (VC/PE). Subsidiaria de Morningstar. Fundada 2007.
    # NYC mid-senior DA: ~$80K-$110K → 74K-101K€
    38: (2007, "Seattle, USA", "1001-5000 employees",
         "Finance & Banking", "100M-500M", "Subsidiary", 4.0,
         74000, 101000),

    # 39: PrudentRx - Data Analyst - Tampa, FL | fulltime | remote | entry
    # Empresa de patient assistance/pharma benefits. Pequeña.
    # Tampa entry DA: ~$50K-$65K → 46K-60K€
    39: ("N/A", "Tampa, USA", "51-200 employees",
         "Healthcare", "10M-50M", "Private Company", "N/A",
         46000, 60000),

    # 40: EP Wealth Advisors - Data Analyst Remote - sin ubicación | fulltime | remote | mid-senior
    # Gestora de patrimonio USA. ~300 empleados. AUM ~$25B. Fundada ~1999.
    # Mid-senior DA finanzas, remoto: ~$75K-$100K → 69K-92K€
    40: (1999, "Torrance, USA", "201-500 employees",
         "Finance & Banking", "100M-500M", "Private Company", 3.5,
         69000, 92000),

    # 41: Beacon Hill - Data Analyst Power BI - Indianapolis, IN | fulltime | mid-senior
    # Gran empresa de staffing USA. Fundada ~2000 en Boston.
    # Colocando DA en Indianapolis (bajo coste): ~$65K-$85K → 60K-78K€
    41: (2000, "Boston, USA", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.6,
         60000, 78000),

    # 42: Raptive - Data Analyst - sin ubicación | fulltime | associate
    # Empresa de ad tech/digital media (ex CafeMedia/AdThrive). LA. ~300 empleados.
    # Associate DA: ~$60K-$80K → 55K-74K€
    42: (2010, "Los Angeles, USA", "201-500 employees",
         "Media & Entertainment", "100M-500M", "Private Company", 3.8,
         55000, 74000),

    # 43: Plymouth Rock Assurance - Senior Digital Data Analyst - Boston, MA | not applicable
    # Aseguradora auto USA. Fundada 1982 en Boston. ~2000 empleados.
    # Senior DA en Boston: ~$80K-$110K → 74K-101K€
    43: (1982, "Boston, USA", "1001-5000 employees",
         "Finance & Banking", "500M-1B", "Private Company", 3.5,
         74000, 101000),

    # 44: Safe-Guard Products International - Data Analyst - Atlanta, GA | entry
    # Empresa de productos F&I para automoción. Fundada 1992. Atlanta.
    # Entry DA en Atlanta: ~$50K-$65K → 46K-60K€
    44: (1992, "Atlanta, USA", "501-1000 employees",
         "Finance & Banking", "100M-500M", "Private Company", 3.4,
         46000, 60000),

    # 45: FanDuel - Analyst - New York, NY | fulltime | mid-senior level
    # Gran empresa de apuestas deportivas. Subsidiaria de Flutter (Irlanda). ~4K empleados.
    # NYC mid-senior analyst, gambling/tech premium: ~$85K-$115K → 78K-106K€
    45: (2009, "New York, USA", "1001-5000 employees",
         "Media & Entertainment", "1B-5B", "Subsidiary", 4.0,
         78000, 106000),

    # 46: Jiffy.com - Data Analyst - Irvine, CA | fulltime | remote | mid-senior
    # Pequeña empresa IT. Irvine, CA. Remote.
    # SoCal mid-senior DA remoteo: ~$70K-$95K → 64K-87K€
    46: ("N/A", "Irvine, USA", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         64000, 87000),

    # 47: Vertiv - Junior Data Analyst - Westerville, OH | fulltime | entry level
    # Ex-Emerson Network Power. Gran empresa de infraestructura IT. Cotiza NYSE.
    # Junior DA en Ohio: ~$50K-$65K → 46K-60K€
    47: (2016, "Westerville, USA", "10001+ employees",
         "Manufacturing", "5B-10B", "Public Company", 3.5,
         46000, 60000),

    # 48: Kforce Inc - Data Analyst - St Louis, MO | contract | associate
    # Gran empresa de staffing USA. Fundada 1962. Cotiza en NYSE. ~8K empleados.
    # Colocando DA en St Louis, contract: ~$55K-$75K → 51K-69K€
    48: (1962, "Tampa, USA", "5001-10000 employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.6,
         51000, 69000),

    # 49: Kanz - Data Analyst - New York, NY | fulltime | entry level
    # Startup pequeña tech en NYC. Poco conocida.
    # NYC entry DA: ~$60K-$80K → 55K-74K€
    49: ("N/A", "New York, USA", "11-50 employees",
         "Information Technology", "<1M", "Startup", "N/A",
         55000, 74000),
}


def aplicar_lote_005():
    archivo = "lotes_gpt/lote_005_de_021.csv"
    print(f"📖 Leyendo {archivo}...")
    df = pd.read_csv(archivo)

    total = len(df)
    print(f"📊 Total registros: {total}")

    empresas_conocidas = 0
    empresas_na = 0

    for idx, est in ESTIMACIONES.items():
        (age, hq, size, sector, revenue, ownership, rating,
         min_sal, max_sal) = est

        avg_sal = (min_sal + max_sal) // 2
        range_str = format_range_salary(min_sal, max_sal)

        # Columnas de empresa
        df.at[idx, "Company Age (GPT)"] = age
        df.at[idx, "Headquarters (GPT)"] = hq
        df.at[idx, "Size (GPT)"] = size
        df.at[idx, "Sector (GPT)"] = sector
        df.at[idx, "Revenue (€) (GPT)"] = revenue
        df.at[idx, "Type of Ownership (GPT)"] = ownership
        df.at[idx, "Rating (GPT)"] = rating

        # Columnas de salario
        df.at[idx, "Range Salary (GPT)"] = range_str
        df.at[idx, "min_salary (GPT)"] = min_sal
        df.at[idx, "max_salary (GPT)"] = max_sal
        df.at[idx, "avg_salary (GPT)"] = avg_sal

        # Estadísticas
        if rating != "N/A":
            empresas_conocidas += 1
        if any(v == "N/A" for v in [age, hq, rating]):
            empresas_na += 1

    # ── Estadísticas ──
    print("\n" + "=" * 60)
    print("=== LOTE 5 DE 21 COMPLETADO ===")
    print("=" * 60)
    print(f"  Registros procesados: {total}")
    print(f"  Empresas conocidas (con rating): {empresas_conocidas}")
    print(f"  Empresas con algún N/A: {empresas_na}")

    # Conversiones de divisa (records 22-49 son USA)
    conversiones_usd = sum(1 for idx in range(22, 50) if idx in ESTIMACIONES)
    print(f"  Conversiones USD→EUR aplicadas: {conversiones_usd}")

    # Validar min < avg < max
    errores = 0
    for idx in range(total):
        min_v = df.at[idx, "min_salary (GPT)"]
        max_v = df.at[idx, "max_salary (GPT)"]
        avg_v = df.at[idx, "avg_salary (GPT)"]
        if pd.notna(min_v) and pd.notna(max_v) and pd.notna(avg_v):
            if not (min_v < avg_v <= max_v):
                errores += 1
                print(f"  ⚠️ Error validación fila {idx}: min={min_v}, avg={avg_v}, max={max_v}")

    if errores == 0:
        print("  ✅ Todas las validaciones min < avg < max pasaron")

    # Sectores identificados
    sectores = df["Sector (GPT)"].dropna().unique()
    print(f"  Sectores: {', '.join(sectores)}")

    # Rango salarial promedio
    avg_min = df["min_salary (GPT)"].mean()
    avg_max = df["max_salary (GPT)"].mean()
    print(f"  Rango salarial promedio: {avg_min:,.0f}€ - {avg_max:,.0f}€")

    # Guardar
    df.to_csv(archivo, index=False)
    print(f"\n💾 Guardado en: {archivo}")

    return df


if __name__ == "__main__":
    aplicar_lote_005()
