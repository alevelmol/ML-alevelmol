"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 9 de 21.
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
    # 0: Sopra Steria - Data Analyst - Spain (no city) - fulltime - mid-senior
    # French IT consulting giant, ~56K employees. Data Analyst + Architecture. GCP, Spark, dbt.
    0: (1968, "Paris, France", "10001+ employees",
        "Information Technology", "5B-10B", "Public Company", 3.5,
        38000, 50000),

    # 1: Santander - Data & AI Governance & Oversight Analyst - Boadilla del Monte - fulltime - entry level
    # Major Spanish bank. Description says 5+ yrs experience (mislabeled entry). AI Governance.
    1: (1857, "Santander, Spain", "10001+ employees",
        "Finance & Banking", "10B+", "Public Company", 3.9,
        50000, 65000),

    # 2: Logicalis Spain - Data Engineer PowerCenter - Spain - fulltime - associate
    # IT solutions provider, subsidiary of Datatec. 4+ yrs PowerCenter experience.
    2: (1997, "London, UK", "5001-10000 employees",
        "Information Technology", "1B-5B", "Subsidiary", 3.5,
        35000, 48000),

    # 3: Cognizant Netcentric - Data Analyst - Barcelona - fulltime - remote - mid-senior
    # Subsidiary of Cognizant. 3-5 yrs exp. Holacracy. 30 vacation days. SQL, Python, Tableau.
    3: (1994, "Teaneck, USA", "10001+ employees",
        "Information Technology", "10B+", "Subsidiary", 3.8,
        38000, 50000),

    # 4: 4finance Spain - Business Data Analyst - Madrid - fulltime - associate
    # Latvian online lending group. SQL, Excel, Power BI, Python.
    4: (2008, "Riga, Latvia", "1001-5000 employees",
        "Finance & Banking", "100M-500M", "Private Company", 3.2,
        30000, 40000),

    # 5: La Casa de las Carcasas - Analista de datos junior - Jaraíz de la Vera, Extremadura - fulltime - associate
    # Spanish phone accessories retail chain. Junior. Very small town, low cost area.
    5: (2012, "Madrid, Spain", "1001-5000 employees",
        "E-commerce & Retail", "100M-500M", "Private Company", 3.3,
        18000, 24000),

    # 6: Keepler Data Tech - Senior Data Analyst (QuickSight) - Madrid - fulltime - associate
    # Spanish data consultancy. Description says 51K-61K + bonus. AWS QuickSight. 5+ yrs.
    6: (2017, "Madrid, Spain", "51-200 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        51000, 61000),

    # 7: Docplanner - Senior Data Analyst - Madrid - fulltime - remote/hybrid - mid-senior
    # Health tech unicorn (ZnanyLekarz/Doctoralia). 3-6+ yrs. SQL, Python, dbt, Tableau.
    7: (2012, "Warsaw, Poland", "1001-5000 employees",
        "Information Technology", "100M-500M", "Private Company", 4.0,
        45000, 60000),

    # 8: SOTEC CONSULTING - Data Analyst - Finance Markets - Spain - fulltime - remote - associate
    # Small Spanish IT consulting. 4+ yrs banking data analyst.
    8: ("N/A", "Madrid, Spain", "51-200 employees",
        "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
        35000, 45000),

    # 9: Indra Group - Data Engineer Junior - Recién graduado - Lleida - fulltime - entry level
    # Major Spanish IT/defense company. Fresh graduate. DataBricks, Scala, Spark. Lleida (small city).
    9: (1993, "Madrid, Spain", "10001+ employees",
        "Information Technology", "1B-5B", "Public Company", 3.3,
        22000, 28000),

    # 10: Reckitt - Master Data Associate Iberia - Barcelona - fulltime - entry level
    # British FMCG company. SAP master data. 2 yrs experience. Barcelona.
    10: (1823, "Slough, UK", "10001+ employees",
         "Manufacturing", "10B+", "Public Company", 3.6,
         28000, 36000),

    # 11: May Business Consulting (Spain) by Izertis - Business Analyst Data Governance - Madrid - mid-senior
    # Izertis subsidiary. Capital Markets data governance. Mid-senior.
    11: (1996, "Gijón, Spain", "1001-5000 employees",
         "Consulting & Professional Services", "50M-100M", "Public Company", 3.5,
         42000, 55000),

    # 12: Novartis - Data, Analytics and Tool Manager - Barcelona - fulltime - mid-senior
    # Swiss pharma giant. Manager role. Barcelona.
    12: (1996, "Basel, Switzerland", "10001+ employees",
         "Pharmaceutical & Biotechnology", "10B+", "Public Company", 4.0,
         65000, 85000),

    # 13: Banco Sabadell - Data Analyst para Información de Gestión - Spain - fulltime - associate
    # Major Spanish bank. Management information analyst. Associate level.
    13: (1881, "Sabadell, Spain", "10001+ employees",
         "Finance & Banking", "5B-10B", "Public Company", 3.6,
         30000, 40000),

    # 14: Ayesa - Business & Data Analyst - A Coruña - fulltime - mid-senior
    # Spanish engineering/IT consulting. Mid-senior. A Coruña (lower cost).
    14: (1966, "Seville, Spain", "5001-10000 employees",
         "Consulting & Professional Services", "500M-1B", "Private Company", 3.4,
         32000, 42000),

    # 15: SEGULA Technologies - ANALISTA (PYTHON, LOOKER, SQL) - Automoción - Seville - associate
    # French engineering consulting. Automotive sector. Seville.
    15: (1985, "Nanterre, France", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Private Company", 3.2,
         28000, 38000),

    # 16: Sanofi - RWE Data Analyst Expert - Barcelona - fulltime - mid-senior
    # French pharma giant. Expert/senior+ level. Real World Evidence. Barcelona.
    16: (1973, "Paris, France", "10001+ employees",
         "Pharmaceutical & Biotechnology", "10B+", "Public Company", 3.9,
         55000, 70000),

    # 17: Softtek - Data Analyst - Madrid - fulltime - mid-senior
    # Mexican IT services. Mid-senior DA. Madrid.
    17: (1982, "Monterrey, Mexico", "10001+ employees",
         "Information Technology", "1B-5B", "Private Company", 3.5,
         32000, 42000),

    # 18: OcasionPlus - Analista de datos - Las Rozas de Madrid - fulltime - associate
    # Spanish used car marketplace. Associate. Madrid area.
    18: (2015, "Madrid, Spain", "201-500 employees",
         "Automotive", "50M-100M", "Private Company", "N/A",
         28000, 36000),

    # 19: Kraken - Data Analyst, Product - remote - fulltime - mid-senior
    # Crypto exchange. Remote. Mid-senior product analyst. Pays competitively.
    19: (2011, "San Francisco, USA", "1001-5000 employees",
         "Finance & Banking", "500M-1B", "Private Company", 3.5,
         55000, 75000),

    # 20: Inetum - Data Engineer / Data Scientist - Madrid - fulltime - entry level
    # French/Spanish IT services (ex-GFI). Entry level DE/DS. Madrid.
    20: (1970, "Paris, France", "10001+ employees",
         "Information Technology", "1B-5B", "Private Company", 3.3,
         24000, 32000),

    # 21: Excelia - Data Analyst - Power BI (3-4 años) - Spain - fulltime - mid-senior
    # Small Spanish IT consulting. 3-4 yrs Power BI experience.
    21: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         30000, 40000),

    # 22: ByRatings - Data Scientist - Barcelona - fulltime - remote - entry level
    # Small Spanish AI startup for hotels/tourism. Entry level DS.
    22: (2016, "Barcelona, Spain", "11-50 employees",
         "Information Technology", "<1M", "Startup", "N/A",
         25000, 35000),

    # 23: Helvetia Insurance Spain - Data Lakehouse Engineer - Madrid - fulltime - mid-senior
    # Swiss insurance company subsidiary. Mid-senior data engineer. Madrid.
    23: (1858, "St. Gallen, Switzerland", "5001-10000 employees",
         "Finance & Banking", "5B-10B", "Subsidiary", 3.7,
         45000, 58000),

    # 24: Zurich Insurance - Investment Analyst (Reporting & Analytics) - Barcelona - remote - mid-senior
    # Major Swiss insurer. Investment analyst with analytics. Barcelona.
    24: (1872, "Zurich, Switzerland", "10001+ employees",
         "Finance & Banking", "10B+", "Public Company", 3.8,
         45000, 60000),

    # 25: UDDI Universidad Digital - Analista de datos de marketing - Villaviciosa de Odón - fulltime
    # Small Spanish online education company. Marketing data analyst.
    25: ("N/A", "Madrid, Spain", "11-50 employees",
         "Education", "<1M", "Private Company", "N/A",
         22000, 30000),

    # 26: Winning - Data Engineer - Sector Financiero - Barcelona - fulltime - associate
    # Small Spanish IT consulting. Associate DE for financial sector. Barcelona.
    26: ("N/A", "Barcelona, Spain", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         32000, 42000),

    # 27: Ibercaja - Analista de gestión de relaciones digitales - Zaragoza - fulltime - associate
    # Spanish savings bank. Digital customer relations analyst. Zaragoza.
    27: (1873, "Zaragoza, Spain", "5001-10000 employees",
         "Finance & Banking", "1B-5B", "Private Company", 3.4,
         28000, 36000),

    # 28: Agoda - Data Analyst (Marketing Analytics, Bangkok Based, Relocation) - Bangkok - entry level
    # Booking Holdings subsidiary. Bangkok-based role with relocation. Entry level.
    # Bangkok salary converted to EUR.
    28: (2005, "Singapore, Singapore", "1001-5000 employees",
         "E-commerce & Retail", "1B-5B", "Subsidiary", 3.8,
         25000, 38000),

    # 29: Mars - Business Intelligence Analyst - Barcelona - fulltime - associate
    # American food/FMCG giant. BI Analyst associate. Barcelona.
    29: (1911, "McLean, USA", "10001+ employees",
         "Food & Beverage", "10B+", "Private Company", 4.1,
         32000, 42000),

    # 30: KPMG España - Consultor/a Junior Data Analytics & IA - Madrid - fulltime - entry level
    # Big 4. Junior/entry level consultant. Madrid.
    30: (1987, "Amstelveen, Netherlands", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Partnership", 3.6,
         22000, 28000),

    # 31: Securitas Direct / Verisure - Data Analyst Latam - Power BI - Pozuelo - fulltime
    # Home security company. Data analyst, Power BI, Latam focus. Madrid area.
    31: (1988, "Geneva, Switzerland", "10001+ employees",
         "Manufacturing", "1B-5B", "Private Company", 3.2,
         30000, 40000),

    # 32: PwC España - Junior AI & Analytics | Septiembre - Spain - fulltime - internship
    # Big 4. Internship/junior program. Likely starting September intake.
    32: (1998, "London, UK", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Partnership", 3.7,
         18000, 24000),

    # 33: PrimeIT España - Analista de datos - Madrid - fulltime - mid-senior
    # Portuguese IT consulting. Mid-senior analyst. Madrid.
    33: (2006, "Lisbon, Portugal", "1001-5000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.2,
         30000, 40000),

    # 34: Deloitte - Junior Analytic & Forensic Technology - Madrid - fulltime - entry level
    # Big 4. Junior/entry level. Madrid.
    34: (1845, "London, UK", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Partnership", 3.8,
         22000, 28000),

    # 35: Desigual - Tableau Specialist - Barcelona - fulltime - associate
    # Spanish fashion brand. Tableau specialist. Barcelona.
    35: (1984, "Barcelona, Spain", "1001-5000 employees",
         "E-commerce & Retail", "500M-1B", "Private Company", 3.4,
         30000, 40000),

    # 36: Amaris Consulting - DATA ENGINEER - Valencia - fulltime - mid-senior
    # French IT/engineering consulting. Mid-senior DE. Valencia.
    36: (2007, "Paris, France", "5001-10000 employees",
         "Consulting & Professional Services", "500M-1B", "Private Company", 3.4,
         38000, 50000),

    # 37: Shalion - Data Engineer - Barcelona - fulltime - remote - associate
    # Spanish startup, digital commerce analytics. Associate DE.
    37: (2017, "Barcelona, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         32000, 40000),

    # 38: Santander Digital Services - Data Analyst for AI projects - Madrid - remote - entry level
    # Subsidiary of Santander. Entry level DA. AI projects. Madrid.
    38: (2019, "Madrid, Spain", "1001-5000 employees",
         "Finance & Banking", "N/A", "Subsidiary", 3.9,
         26000, 35000),

    # 39: Geprom (Telefónica Tech) - Data Scientist Junior - Barcelona - fulltime - entry level
    # Industrial consulting, Telefónica Tech subsidiary. Junior DS. Barcelona.
    39: (2003, "Barcelona, Spain", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Subsidiary", 3.5,
         24000, 32000),

    # 40: Geprom (Telefónica Tech) - Data Scientist - Barcelona - fulltime - associate
    # Same company, but associate level (not junior).
    40: (2003, "Barcelona, Spain", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Subsidiary", 3.5,
         32000, 42000),

    # 41: Capitole - Data Analyst - Madrid - fulltime - associate
    # Spanish IT consulting firm. Associate DA. Madrid.
    41: (2010, "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         28000, 36000),

    # 42: Vermont Solutions - Analista de Datos – Control de Calidad - Pozuelo - fulltime
    # Small Spanish IT consultancy. Data analyst QC. Madrid area.
    42: ("N/A", "Madrid, Spain", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         25000, 35000),

    # 43: Verisure - Portfolio Intelligence Analyst - Pozuelo de Alarcón - fulltime
    # Home security multinational. Portfolio intelligence. Madrid area.
    43: (1988, "Geneva, Switzerland", "10001+ employees",
         "Manufacturing", "1B-5B", "Private Company", 3.2,
         38000, 50000),

    # 44: Algorath - Data Engineer - Málaga - fulltime - mid-senior
    # Small Spanish IT consultancy. Mid-senior DE. Málaga.
    44: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         32000, 42000),

    # 45: Empresa Confidencial - Data Engineer - remote - fulltime - associate
    # Unknown company. Associate DE. Remote Spain.
    45: ("N/A", "N/A", "N/A",
         "N/A", "N/A", "N/A", "N/A",
         32000, 42000),

    # 46: FDS Spain / DXC Technology - Data Engineer / Databricks - Valencia - fulltime - associate
    # DXC Technology subsidiary. Associate DE Databricks. Valencia.
    46: (2017, "Ashburn, USA", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.4,
         30000, 40000),

    # 47: Qonto - Senior Product Data Analyst - Barcelona - fulltime - remote - mid-senior
    # French fintech unicorn. Senior product DA. Barcelona.
    47: (2016, "Paris, France", "1001-5000 employees",
         "Finance & Banking", "100M-500M", "Startup", 4.2,
         50000, 65000),

    # 48: Securitas Seguridad España - Analista de Datos - Control de Gestión - Madrid - associate
    # Subsidiary of Securitas AB. Associate DA, management control. Madrid.
    48: (1934, "Stockholm, Sweden", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Subsidiary", 3.2,
         28000, 36000),

    # 49: Empresa Confidencial - Analista de Datos Junior - Madrid - fulltime - associate
    # Unknown company. Junior DA. Madrid.
    49: ("N/A", "N/A", "N/A",
         "N/A", "N/A", "N/A", "N/A",
         20000, 28000),
}


def aplicar_lote_009():
    archivo = "lotes_gpt/lote_009_de_021.csv"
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
    print("=== LOTE 9 DE 21 COMPLETADO ===")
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
    aplicar_lote_009()
