"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 17 de 21.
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
    # 0: Fundació de Recerca Sant Joan de Déu - Data Analyst
    #    Esplugues de Llobregat, Catalonia, Spain. Non-profit research foundation.
    #    Not applicable level. R, Python, SQL, Tableau, Power BI, AWS, Azure.
    #    DA at non-profit research foundation Barcelona area: 32k-42k
    0: (1996, "Barcelona, Spain", "201-500 employees",
        "Healthcare", "10M-50M", "Non-Profit", "N/A",
        32000, 42000),

    # 1: JAKALA Iberia - Analytics Senior Consultant - Adobe Analytics
    #    Madrid, Spain. Italian martech group (400M+ revenue). Mid-senior. Remote.
    #    Senior consultant analytics Madrid at large consulting: 45k-62k
    1: (2000, "Milan, Italy", "1001-5000 employees",
        "Consulting & Professional Services", "100M-500M", "Private Company", 3.6,
        45000, 62000),

    # 2: Entravision Digital (Adwake) - BI / Analytics Specialist
    #    Barcelona, Spain. US media company. Mid-senior. Looker, Tableau. Remote.
    #    Mid-senior BI specialist Barcelona at media company: 40k-55k
    2: (2000, "Santa Monica, USA", "501-1000 employees",
        "Media & Entertainment", "100M-500M", "Public Company", 3.3,
        40000, 55000),

    # 3: Odixcity Consulting - Data Set Curator
    #    No location. Small HR consulting. Mid-senior. Dataset curation AI/ML.
    #    Unknown small company, no location: 45k-65k
    3: ("N/A", "N/A", "11-50 employees",
        "Consulting & Professional Services", "<1M", "Private Company", "N/A",
        45000, 65000),

    # 4: Grupo TECDATA Engineering - Data Engineer / BI Developer, SQL Server
    #    Madrid, Spain. Spanish IT consulting. Entry level. SQL Server, SSIS. 2 yrs exp.
    #    Entry level DE/BI Madrid at IT consulting: 28k-38k
    4: (2009, "Madrid, Spain", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", 3.2,
        28000, 38000),

    # 5: Signify Technology - Data Analyst
    #    San Francisco, CA. UK staffing firm. Contract. Entry level. SQL, Python, Tableau.
    #    Entry level DA SF (contract, staffing): 75k-100k (USD→EUR)
    5: (2016, "London, UK", "51-200 employees",
        "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
        75000, 100000),

    # 6: Kforce Inc - Data Analyst
    #    Huntsville, AL. Major US staffing firm. Contract. Mid-senior.
    #    Mid-senior DA Huntsville via staffing: 60k-78k (USD→EUR)
    6: (1962, "Tampa, USA", "5001-10000 employees",
        "Consulting & Professional Services", "1B-5B", "Public Company", 3.5,
        60000, 78000),

    # 7: AARATECH - Data Analyst – Healthcare
    #    No location (US only). Small IT consulting. Mid-senior. Tableau, Power BI.
    #    Mid-senior DA healthcare US at small company: 64k-87k (USD→EUR)
    7: ("N/A", "N/A", "11-50 employees",
        "Information Technology", "<1M", "Private Company", "N/A",
        64000, 87000),

    # 8: AARATECH - Data Analyst – Banking & Finance
    #    No location (US only). Same company. Mid-senior. Finance domain +25%.
    #    Mid-senior DA finance US: 69k-92k (USD→EUR)
    8: ("N/A", "N/A", "11-50 employees",
        "Information Technology", "<1M", "Private Company", "N/A",
        69000, 92000),

    # 9: Bristol Myers Squibb - Data Analyst
    #    Lawrenceville, NJ. Major pharma. Contract. Mid-senior. $60.19-$67.19/hr W2.
    #    Annualized: $125k-$140k USD → 115k-129k EUR
    9: (1887, "New Brunswick, USA", "10001+ employees",
        "Pharmaceutical & Biotechnology", "10B+", "Public Company", 3.9,
        115000, 129000),

    # 10: Trellis - Data Analyst, Agency
    #     No location (remote US/Canada). Series A insurtech startup. Mid-senior.
    #     Compensation: $145K-$155K. USD→EUR: 133k-143k
    10: (2020, "New York, USA", "51-200 employees",
         "Information Technology", "10M-50M", "Startup", "N/A",
         133000, 143000),

    # 11: NYU Langone Health - Data Analyst
    #     New York, NY. Academic health system. Not applicable level.
    #     Salary $66,300-$79,023 USD → 61k-73k EUR
    11: (1841, "New York, USA", "10001+ employees",
         "Healthcare", "5B-10B", "Non-Profit", 3.8,
         61000, 73000),

    # 12: Insight Global - Business/Data Analyst
    #     West Palm Beach, FL. Major staffing firm. Contract. Associate.
    #     Associate DA West Palm Beach: 51k-69k (USD→EUR)
    12: (2001, "Atlanta, USA", "5001-10000 employees",
         "Consulting & Professional Services", "1B-5B", "Private Company", 3.7,
         51000, 69000),

    # 13: Mercor - Senior Data Analyst | Upto $95/hr
    #     Remote. AI talent marketplace startup. Contract. $70-$95/hr.
    #     Annualized hourly: $145k-$198k USD → 134k-182k EUR
    13: (2023, "San Francisco, USA", "51-200 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         134000, 182000),

    # 14: Zynga - Data Analyst - Hit It Rich
    #     Chicago, IL. Game developer (Take-Two). Entry level. Python, SQL.
    #     IL range $77.1k-$114.1k USD → 71k-105k EUR
    14: (2007, "San Francisco, USA", "1001-5000 employees",
         "Media & Entertainment", "1B-5B", "Subsidiary", 3.8,
         71000, 105000),

    # 15: Schonfeld - Data Analyst
    #     New York, NY. Multi-manager hedge fund. Entry level. Python, SQL.
    #     $135k-$165k USD → 124k-152k EUR. Finance +25%.
    15: (1988, "New York, USA", "1001-5000 employees",
         "Finance & Banking", "1B-5B", "Private Company", 3.8,
         124000, 152000),

    # 16: TikTok - Data Analyst Graduate (Supply Chain) - 2026 Start (MBA)
    #     Seattle, WA. ByteDance. Internship/Graduate. $82.2k-$128.4k USD.
    #     USD→EUR: 76k-118k
    16: (2012, "Beijing, China", "10001+ employees",
         "Media & Entertainment", "10B+", "Private Company", 3.7,
         76000, 118000),

    # 17: Rackspace Technology - GCP Data Analyst - BigQuery (USA)
    #     Texas, US. Major cloud/IT services. Not applicable level (5+ yrs exp).
    #     CO range $143.7k-$210.8k USD → 132k-194k EUR
    17: (1998, "San Antonio, USA", "5001-10000 employees",
         "Information Technology", "1B-5B", "Public Company", 3.3,
         132000, 194000),

    # 18: University of Arizona - Data Analyst (Part Time)
    #     Tucson, AZ. Public university. Mid-senior. Part-time 0.5 FTE.
    #     FTE salary $59.4k-$74.3k → 0.5 FTE: $29.7k-$37.1k USD → 27k-34k EUR
    18: (1885, "Tucson, USA", "10001+ employees",
         "Education", "1B-5B", "Government", 3.9,
         27000, 34000),

    # 19: Vertisystem (MOURI Tech) - Data Quality Analyst
    #     Sunnyvale, CA. Indian IT consulting subsidiary. Contract. Mid-senior.
    #     Mid-senior DA Sunnyvale contract: 83k-110k (USD→EUR)
    19: (2005, "Hyderabad, India", "1001-5000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.4,
         83000, 110000),

    # 20: Google - Business and Product Insights Analyst
    #     San Francisco, CA. FAANG. Not applicable level (4+ yrs). SQL, data viz.
    #     $118k-$170k USD → 109k-156k EUR. FAANG +40%.
    20: (1998, "Mountain View, USA", "10001+ employees",
         "Information Technology", "10B+", "Public Company", 4.3,
         109000, 156000),

    # 21: Programmers.io - Lead Data Analyst
    #     Colorado, US. Small IT staffing. Contract. Mid-senior. SQL, Python, AI.
    #     Lead DA Colorado: 92k-129k (USD→EUR)
    21: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         92000, 129000),

    # 22: The Walt Disney Company - Data Analyst
    #     New York, NY. Entertainment giant. Mid-senior. R, Python, SQL, Snowflake.
    #     NY range $102.1k-$136.9k USD → 94k-126k EUR
    22: (1923, "Burbank, USA", "10001+ employees",
         "Media & Entertainment", "10B+", "Public Company", 4.0,
         94000, 126000),

    # 23: LatentView Analytics - Associate Data Analyst
    #     San Jose, CA. Indian analytics consulting. Associate. SQL, Excel.
    #     Associate DA Bay area at Indian consulting: 64k-87k (USD→EUR)
    23: (2006, "Chennai, India", "1001-5000 employees",
         "Consulting & Professional Services", "50M-100M", "Public Company", 3.5,
         64000, 87000),

    # 24: Cushman & Wakefield - Spatial Data Analyst
    #     St Louis, MO. Major real estate services. Entry level. PowerBI.
    #     $68k-$80k USD → 63k-74k EUR
    24: (1917, "Chicago, USA", "10001+ employees",
         "Real Estate", "5B-10B", "Public Company", 3.5,
         63000, 74000),

    # 25: RightClick - Data Analyst
    #     New York, NY. Small IT staffing. Mid-senior. SQL, Power BI, SSRS.
    #     Starting at $100k+ → 92k-110k EUR
    25: ("N/A", "New York, USA", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         92000, 110000),

    # 26: LTIMindtree - Data Analyst
    #     Irving, TX. Large Indian IT services. Mid-senior. SQL, Power BI, Python.
    #     Mid-senior DA Irving at LTIMindtree: 69k-92k (USD→EUR)
    26: (1997, "Mumbai, India", "10001+ employees",
         "Information Technology", "5B-10B", "Public Company", 3.6,
         69000, 92000),

    # 27: LatentView Analytics - Consultant Data Analyst
    #     San Jose, CA. Same LatentView. Associate level. SQL, Python, Tableau.
    #     Consultant DA Bay area: 74k-101k (USD→EUR)
    27: (2006, "Chennai, India", "1001-5000 employees",
         "Consulting & Professional Services", "50M-100M", "Public Company", 3.5,
         74000, 101000),

    # 28: Okta - Data Analyst Intern (Summer 2026)
    #     San Francisco, CA. Identity/security company. Internship. Excel, Anaplan.
    #     Intern at SF tech company annualized equivalent: 60k-78k EUR
    28: (2009, "San Francisco, USA", "5001-10000 employees",
         "Information Technology", "1B-5B", "Public Company", 4.1,
         60000, 78000),

    # 29: Alarm.com - Data Analyst
    #     Tysons Corner, VA. Smart home/IoT tech. Mid-senior. SQL, MicroStrategy.
    #     Mid-senior DA Tysons Corner: 83k-101k (USD→EUR)
    29: (2000, "Tysons Corner, USA", "1001-5000 employees",
         "Information Technology", "500M-1B", "Public Company", 3.5,
         83000, 101000),

    # 30: Heyer Expectations LLC - Business-Data Analyst
    #     Oakland, CA. Small staffing. Contract. Entry level. SharePoint, GIS, Access.
    #     Entry level BA/DA Oakland contract: 60k-78k (USD→EUR)
    30: ("N/A", "Oakland, USA", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         60000, 78000),

    # 31: Weights & Biases (CoreWeave) - Data Analyst - Product
    #     Bellevue, WA. ML/AI tools company. Entry level. SQL, Python, dbt.
    #     $139k-$204k USD → 128k-188k EUR
    31: (2017, "San Francisco, USA", "201-500 employees",
         "Information Technology", "10M-50M", "Subsidiary", 4.2,
         128000, 188000),

    # 32: SynMax - Part-Time Data Operations Analyst
    #     Houston, TX. Small analytics startup. Associate. Part-time 10-15 hrs/week.
    #     Part-time ~0.3 FTE: 14k-21k EUR
    32: (2020, "Houston, USA", "11-50 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         14000, 21000),

    # 33: Neogen Corporation - Data Analyst I
    #     Hume, MO. Food safety/genomics. Entry level. Lab data, genotyping.
    #     Entry level DA biotech rural MO: 41k-55k (USD→EUR)
    33: (1982, "Lansing, USA", "1001-5000 employees",
         "Pharmaceutical & Biotechnology", "500M-1B", "Public Company", 3.3,
         41000, 55000),

    # 34: Insight Global - Supply Chain Data Analyst
    #     Phoenix, AZ. Staffing firm for children's hospital client. Not applicable.
    #     DA Phoenix hospital via staffing: 55k-74k (USD→EUR)
    34: (2001, "Atlanta, USA", "5001-10000 employees",
         "Consulting & Professional Services", "1B-5B", "Private Company", 3.7,
         55000, 74000),

    # 35: Hi-Line Inc. - Purchasing Data Analyst
    #     Dallas, TX. Industrial distributor. Mid-senior. Excel, ERP, Power BI.
    #     Mid-senior purchasing DA Dallas: 69k-92k (USD→EUR)
    35: ("N/A", "Dallas, USA", "201-500 employees",
         "Manufacturing", "50M-100M", "Private Company", "N/A",
         69000, 92000),

    # 36: Insight Global - Data Analyst - Product Quality
    #     Santa Clara, CA. Staffing for consumer electronics client. Associate.
    #     $50-$55/hr → annualized: $104k-$114k USD → 96k-105k EUR
    36: (2001, "Atlanta, USA", "5001-10000 employees",
         "Consulting & Professional Services", "1B-5B", "Private Company", 3.7,
         96000, 105000),

    # 37: Morson Edge (USA) - Data Analyst
    #     New York, NY. UK staffing for PE firm. Mid-senior. Snowflake, Python, AI.
    #     Mid-senior DA NYC PE environment: 110k-156k (USD→EUR)
    37: (1969, "Manchester, UK", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.4,
         110000, 156000),

    # 38: CGI - Data Analyst
    #     Plano, TX. Major IT consulting. Entry level. SQL, Python, Tableau.
    #     $83.8k-$108.3k USD → 77k-100k EUR
    38: (1976, "Montreal, Canada", "10001+ employees",
         "Information Technology", "10B+", "Public Company", 3.7,
         77000, 100000),

    # 39: Talent Groups - Public Health Data Analyst
    #     Providence, RI. Small staffing firm. Contract. Mid-senior. EMS data.
    #     Mid-senior PH DA Providence contract: 64k-83k (USD→EUR)
    39: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         64000, 83000),

    # 40: InterEx Group - Data Analyst
    #     No location. Small staffing. Contract. Mid-senior. SQL.
    #     Mid-senior DA contract, generic US: 55k-75k (USD→EUR)
    40: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         55000, 75000),

    # 41: Talent Glider - Data Analyst - Entry Level
    #     No location. Small staffing. Entry level. SQL, BI tools, Python.
    #     Entry level DA US (generic): 51k-64k (USD→EUR)
    41: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         51000, 64000),

    # 42: Apexon - Senior Data Analyst
    #     Berkeley Heights, NJ. Indian IT services. Mid-senior. 20+ yrs exp. SQL.
    #     Very senior DA NJ finance/payments: 120k-156k (USD→EUR)
    42: (2000, "San Jose, USA", "5001-10000 employees",
         "Information Technology", "100M-500M", "Private Company", 3.5,
         120000, 156000),

    # 43: SEPHORA - Analyst, BI & Analytics, Digital
    #     San Francisco, CA. LVMH brand luxury retail. Entry level.
    #     $94k-$117k USD → 86k-108k EUR
    43: (1969, "Paris, France", "10001+ employees",
         "E-commerce & Retail", "10B+", "Subsidiary", 3.7,
         86000, 108000),

    # 44: Tennr - Data Analyst
    #     New York, NY. Healthcare tech startup. Entry level. SQL, BI tools, Python.
    #     $90k-$135k USD → 83k-124k EUR
    44: (2021, "New York, USA", "11-50 employees",
         "Healthcare", "1M-10M", "Startup", "N/A",
         83000, 124000),

    # 45: Monarch Air Group - Data Analyst
    #     Fort Lauderdale, FL. Private jet charter. Mid-senior. Python, ML.
    #     $70k base → 64k-83k EUR
    45: (2007, "Fort Lauderdale, USA", "51-200 employees",
         "Transportation & Logistics", "50M-100M", "Private Company", "N/A",
         64000, 83000),

    # 46: Microsoft - Sales Operations Data Analyst
    #     Redmond, WA. FAANG-like. Not applicable level. Power BI, SQL.
    #     $85.1k-$169.8k USD → 78k-156k EUR. FAANG +40%.
    46: (1975, "Redmond, USA", "10001+ employees",
         "Information Technology", "10B+", "Public Company", 4.3,
         78000, 156000),

    # 47: Crash Champions - Senior Data Analyst
    #     No location (US). Collision repair MSO. Mid-senior. Power BI, SQL.
    #     $90k-$120k USD → 83k-110k EUR
    47: (1999, "Chicago, USA", "5001-10000 employees",
         "Automotive", "1B-5B", "Private Company", 3.2,
         83000, 110000),

    # 48: Confidential - Data Analyst
    #     San Antonio, TX. Unknown company. Associate. Excel focus.
    #     Associate DA San Antonio at unknown company: 41k-55k (USD→EUR)
    48: ("N/A", "N/A", "N/A",
         "N/A", "N/A", "N/A", "N/A",
         41000, 55000),

    # 49: Agile Resources, Inc. - Data Analyst (SQL/BigQuery/Shell)
    #     No location (Atlanta/St Louis). Small staffing. Contract. Mid-senior.
    #     Mid-senior DA contract: 74k-101k (USD→EUR)
    49: (2003, "Atlanta, USA", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", 3.5,
         74000, 101000),
}


def aplicar_lote_017():
    archivo = "lotes_gpt/lote_017_de_021.csv"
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
    print("=== LOTE 17 DE 21 COMPLETADO ===")
    print("=" * 60)
    print(f"  Registros procesados: {total}")
    print(f"  Empresas conocidas (con rating): {empresas_conocidas}")
    print(f"  Empresas con algún N/A: {empresas_na}")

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
    print(f"  Sectores: {', '.join(str(s) for s in sectores)}")

    # Rango salarial promedio
    avg_min = df["min_salary (GPT)"].mean()
    avg_max = df["max_salary (GPT)"].mean()
    print(f"  Rango salarial promedio: {avg_min:,.0f}€ - {avg_max:,.0f}€")

    # Guardar
    df.to_csv(archivo, index=False)
    print(f"\n💾 Guardado en: {archivo}")

    return df


if __name__ == "__main__":
    aplicar_lote_017()
