"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 8 de 21.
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
    # 0: Delta System & Software, Inc. - Data Analyst Oracle EBS/Power BI - Remote US - contract - mid-senior
    # Small IT staffing/consulting firm, unknown. 10+ yrs exp, Oracle EBS specialist.
    # USD $90K-$120K * 0.92 = 82,800-110,400
    0: ("N/A", "N/A", "51-200 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        83000, 110000),

    # 1: J RAM IT Consulting - Data Analyst (Senior-level) - Alpharetta, GA - contract - mid-senior
    # Small IT consulting, unknown. 10+ yrs exp.
    # USD $80K-$105K * 0.92 = 73,600-96,600
    1: ("N/A", "N/A", "11-50 employees",
        "Information Technology", "<1M", "Private Company", "N/A",
        74000, 97000),

    # 2: Jobgether - Data Reporting Analyst - US - fulltime - mid-senior
    # Job matching platform founded ~2021 in Paris. Description says $110K-$120K.
    # USD $110K-$120K * 0.92 = 101,200-110,400
    2: (2021, "Paris, France", "51-200 employees",
        "Information Technology", "1M-10M", "Startup", "N/A",
        101000, 110000),

    # 3: STI - Data Analyst - Indianapolis, IN - fulltime - entry level - Higher Education
    # Likely educational institution. Unknown specifics.
    # USD $48K-$60K * 0.92 = 44,160-55,200
    3: ("N/A", "Indianapolis, USA", "201-500 employees",
        "Education", "10M-50M", "Private Company", "N/A",
        44000, 55000),

    # 4: New York State Department of Health - Data Analyst 1 - Albany, NY - fulltime - entry level
    # Government agency, large. Albany (not NYC).
    # USD $52K-$68K * 0.92 = 47,840-62,560
    4: ("N/A", "Albany, USA", "10001+ employees",
        "Government & Public Sector", "N/A", "Government", "N/A",
        48000, 63000),

    # 5: JASA - Data Analyst Brooklyn Home Delivered Meals - Brooklyn, NY - fulltime - mid-senior
    # Jewish Association Serving the Aging, founded 1968. Non-profit.
    # NYC, non-profit. USD $58K-$78K * 0.92 = 53,360-71,760
    5: (1968, "New York, USA", "501-1000 employees",
        "Healthcare", "50M-100M", "Non-Profit", "N/A",
        53000, 72000),

    # 6: University of Oklahoma - Data Analyst - Norman, OK - fulltime - entry level
    # Major public university, founded 1890. Oklahoma = low cost area.
    # USD $48K-$62K * 0.92 = 44,160-57,040
    6: (1890, "Norman, USA", "10001+ employees",
        "Education", "1B-5B", "Government", 3.8,
        44000, 57000),

    # 7: MacGregor Black - Senior Analyst - New York, US - fulltime - mid-senior
    # Executive search/recruitment firm. NYC ecommerce analytics role.
    # USD $90K-$125K * 0.92 = 82,800-115,000
    7: ("N/A", "London, UK", "51-200 employees",
        "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
        83000, 115000),

    # 8: ARAG Legal Insurance - Data Analyst - Des Moines, IA - fulltime - mid-senior
    # German insurance company founded 1935. Des Moines = low cost.
    # USD $70K-$92K * 0.92 = 64,400-84,640
    8: (1935, "Düsseldorf, Germany", "5001-10000 employees",
        "Finance & Banking", "1B-5B", "Private Company", 3.6,
        64000, 85000),

    # 9: 8am - Senior Data Analyst - US (no location) - fulltime - mid-senior
    # Fintech startup, ~2019. B2B SaaS payments.
    # USD $88K-$115K * 0.92 = 80,960-105,800
    9: (2019, "N/A", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", "N/A",
        81000, 106000),

    # 10: U.S. Bank - Risk Data Analyst Payment Services - Irvine, CA - mid-senior
    # Major US bank (U.S. Bancorp), founded 1863. California location.
    # USD $95K-$125K * 0.92 = 87,400-115,000
    10: (1863, "Minneapolis, USA", "10001+ employees",
         "Finance & Banking", "10B+", "Public Company", 3.7,
         87000, 115000),

    # 11: Product Madness - Product Analyst - Barcelona - mid-senior
    # Mobile gaming studio, subsidiary of Aristocrat Leisure. Founded 2007.
    # Barcelona, mid-senior, gaming.
    11: (2007, "London, UK", "501-1000 employees",
         "Media & Entertainment", "100M-500M", "Subsidiary", 3.9,
         35000, 48000),

    # 12: Freudenberg Sealing Technologies - Data Engineer - Germany (no location, f/m/d) - mid-senior
    # Large German industrial conglomerate, founded 1849.
    # Germany, mid-senior, data engineer.
    12: (1849, "Weinheim, Germany", "10001+ employees",
         "Manufacturing", "5B-10B", "Private Company", 3.6,
         55000, 72000),

    # 13: BASF - Data Engineer - Madrid - not applicable
    # Major chemical company, founded 1865.
    # Madrid, data engineer.
    13: (1865, "Ludwigshafen, Germany", "10001+ employees",
         "Manufacturing", "10B+", "Public Company", 3.7,
         35000, 48000),

    # 14: Randstad Digital España - Data Analyst JUNIOR (POWER BI) - Madrid - associate
    # Global staffing giant, founded 1960.
    # Madrid, junior.
    14: (1960, "Diemen, Netherlands", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Public Company", 3.7,
         20000, 26000),

    # 15: Fundación Cibervoluntarios - Analista de Datos Junior - Madrid - entry level
    # Spanish non-profit foundation, founded 2001.
    # Madrid, entry level, non-profit.
    15: (2001, "Madrid, Spain", "51-200 employees",
         "Education", "<1M", "Non-Profit", "N/A",
         18000, 24000),

    # 16: ALTEN Spain - Data Analyst (Sustainability) - Madrid - not applicable
    # French engineering/IT consulting, founded 1988.
    # Madrid, mid-level.
    16: (1988, "Boulogne-Billancourt, France", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.5,
         26000, 35000),

    # 17: Robert Walters - Junior Data Analyst (Power BI, SQL, Qlik) - Barcelona - entry level
    # Global recruitment consultancy, founded 1985.
    # Barcelona, junior.
    17: (1985, "London, UK", "5001-10000 employees",
         "Consulting & Professional Services", "500M-1B", "Public Company", 3.6,
         22000, 28000),

    # 18: ENGIE - Forecasting Analyst - Madrid - mid-senior
    # French energy multinational (GDF Suez merger 2008).
    # Madrid, mid-senior, energy sector.
    18: (2008, "Paris, France", "10001+ employees",
         "Energy & Utilities", "10B+", "Public Company", 3.6,
         35000, 48000),

    # 19: Santander - Data Analytics & Models Analyst - Madrid - mid-senior
    # Major Spanish bank, founded 1857. Banking premium +25%.
    # Madrid, mid-senior, banking.
    19: (1857, "Santander, Spain", "10001+ employees",
         "Finance & Banking", "10B+", "Public Company", 3.8,
         35000, 48000),

    # 20: Movistar Prosegur Alarmas - Analista de Datos Junior - Madrid - entry level
    # Telefónica & Prosegur joint venture, founded ~2020.
    # Madrid, entry level, telecom/security.
    20: (2020, "Madrid, Spain", "1001-5000 employees",
         "Telecommunications", "100M-500M", "Subsidiary", "N/A",
         20000, 26000),

    # 21: Securitas Seguridad España - Data Analyst Junior - Madrid - associate
    # Swedish security giant, founded 1934.
    # Madrid, junior.
    21: (1934, "Stockholm, Sweden", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Subsidiary", 3.4,
         22000, 28000),

    # 22: Haybury - Business Data Analyst (Tableau) - Barcelona - associate
    # Small recruitment agency. Unknown.
    # Barcelona, associate.
    22: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         28000, 36000),

    # 23: NEORIS - Data Analyst Risk Models - Madrid - mid-senior
    # IT consulting spun from CEMEX, founded 2000.
    # Madrid, mid-senior, risk models.
    23: (2000, "Miami, USA", "5001-10000 employees",
         "Information Technology", "100M-500M", "Subsidiary", 3.5,
         32000, 42000),

    # 24: Capgemini Engineering - Data Analyst - Madrid - associate
    # Major French IT consulting, founded 1967.
    # Madrid, associate.
    24: (1967, "Paris, France", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Public Company", 3.8,
         25000, 33000),

    # 25: Emotiva - Programador Power BI - Community of Madrid - mid-senior
    # Small unknown Spanish company.
    # Madrid, mid-senior, Power BI.
    25: ("N/A", "Madrid, Spain", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         28000, 38000),

    # 26: Stradivarius - Senior Data Scientist - Cerdanyola del Vallès - mid-senior
    # Inditex subsidiary (fashion), founded 1994.
    # Barcelona area, senior data scientist.
    26: (1994, "Cerdanyola del Vallès, Spain", "5001-10000 employees",
         "E-commerce & Retail", "1B-5B", "Subsidiary", 3.5,
         45000, 60000),

    # 27: Haybury - Global Data Analyst - Barcelona - mid-senior
    # Same small recruitment agency as #22.
    # Barcelona, mid-senior.
    27: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         32000, 42000),

    # 28: Allianz España - Data Analyst Contact Center (BBVA Allianz) - Madrid - mid-senior
    # Major German insurance company, founded 1890.
    # Madrid, mid-senior, insurance.
    28: (1890, "Munich, Germany", "10001+ employees",
         "Finance & Banking", "10B+", "Subsidiary", 3.7,
         32000, 42000),

    # 29: Tenth Revolution Group - Business & Reporting Analyst - (no location) - mid-senior
    # UK tech recruitment firm, founded 2006. Likely UK-based role.
    # UK, mid-senior. GBP £38K-£50K * 1.17 = 44,460-58,500
    29: (2006, "Newcastle, UK", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.5,
         45000, 59000),

    # 30: PrimeIT España - BUSINESS INTELLIGENCE ANALYST - Community of Madrid - mid-senior
    # Portuguese IT consulting, founded 2006.
    # Madrid, mid-senior, BI.
    30: (2006, "Lisbon, Portugal", "1001-5000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.3,
         30000, 40000),

    # 31: Deutsche Telekom - CX Researcher Quantitative & Neuroscientific - Barcelona - mid-senior
    # Major German telecom, founded 1995.
    # Barcelona, mid-senior, specialized research.
    31: (1995, "Bonn, Germany", "10001+ employees",
         "Telecommunications", "10B+", "Public Company", 3.7,
         38000, 52000),

    # 32: Clínicas Dental Company - Programador/a Power BI - Seville - associate
    # Small dental chain. Unknown.
    # Seville, associate, Power BI.
    32: ("N/A", "Seville, Spain", "201-500 employees",
         "Healthcare", "10M-50M", "Private Company", "N/A",
         22000, 28000),

    # 33: TRIOTECA - Analista de operaciones - Barcelona - mid-senior
    # Spanish fintech for mortgages, founded ~2017.
    # Barcelona, mid-senior, fintech startup.
    33: (2017, "Barcelona, Spain", "11-50 employees",
         "Finance & Banking", "<1M", "Startup", "N/A",
         30000, 40000),

    # 34: Fever - People Operations Data Analyst - Madrid - entry level
    # Spanish entertainment tech unicorn, founded 2014.
    # Madrid, entry level, unicorn (+20%).
    34: (2014, "Madrid, Spain", "1001-5000 employees",
         "Media & Entertainment", "100M-500M", "Private Company", 4.0,
         24000, 32000),

    # 35: Factoría F5 - Mentor Data Analyst - Barcelona - mid-senior
    # Non-profit coding school, founded 2018.
    # Barcelona, mid-senior, education/non-profit.
    35: (2018, "Barcelona, Spain", "51-200 employees",
         "Education", "1M-10M", "Non-Profit", "N/A",
         28000, 36000),

    # 36: SQLI - Data Engineer - Barcelona - mid-senior
    # French digital services company, founded 1990.
    # Barcelona, mid-senior, data engineer.
    36: (1990, "Paris, France", "1001-5000 employees",
         "Information Technology", "100M-500M", "Public Company", 3.4,
         35000, 48000),

    # 37: MIO Group - Data Engineer - Madrid - associate
    # Spanish digital marketing company. Unknown.
    # Madrid, associate, data engineer.
    37: ("N/A", "Madrid, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         28000, 36000),

    # 38: Entelgy - Analista de Datos Google Looker (100% teletrabajo) - remote - mid-senior
    # Spanish IT consulting, founded 2001.
    # Spain remote, mid-senior.
    38: (2001, "Madrid, Spain", "1001-5000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.3,
         30000, 40000),

    # 39: MIGx AG - Data Analyst - Barcelona - mid-senior
    # Unknown, possibly German/Swiss company.
    # Barcelona, mid-senior.
    39: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         32000, 42000),

    # 40: MCA España - Data Analyst - Madrid - mid-senior
    # Unknown consulting/staffing firm.
    # Madrid, mid-senior.
    40: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         30000, 40000),

    # 41: BAT (British American Tobacco) - Business Insights Executive - Madrid - executive
    # Major tobacco company, founded 1902.
    # Madrid, executive level.
    41: (1902, "London, UK", "10001+ employees",
         "Manufacturing", "10B+", "Public Company", 3.6,
         50000, 70000),

    # 42: SII Group Spain - Ingeniero/a Junior Power BI Sector Defensa - Cadiz - associate
    # French IT consulting, founded 1979.
    # Cadiz (low cost), junior.
    42: (1979, "Paris, France", "10001+ employees",
         "Consulting & Professional Services", "500M-1B", "Public Company", 3.5,
         22000, 28000),

    # 43: La Roca Village (Value Retail / The Bicester Collection) - Guest Knowledge Analyst - Catalonia - associate
    # Luxury outlet shopping, Value Retail founded 1992.
    # Barcelona area, associate.
    43: (1992, "London, UK", "1001-5000 employees",
         "E-commerce & Retail", "500M-1B", "Private Company", 3.5,
         25000, 32000),

    # 44: Lucentra Group - Data Analysis Internship - Seville - internship
    # Unknown small company.
    # Seville, internship.
    44: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Startup", "N/A",
         8000, 14000),

    # 45: Amazon - Data Analyst Junior 3PL Control Tower - Barcelona - entry level
    # FAANG, founded 1994. Barcelona, entry level, FAANG premium (+40%).
    45: (1994, "Seattle, USA", "10001+ employees",
         "E-commerce & Retail", "10B+", "Public Company", 3.8,
         28000, 36000),

    # 46: Deel - Senior Data Analyst, Onboarding - (no location) - mid-senior
    # HR tech unicorn, founded 2019. Remote, senior, unicorn premium (+20%).
    46: (2019, "San Francisco, USA", "5001-10000 employees",
         "Information Technology", "500M-1B", "Private Company", 4.2,
         55000, 75000),

    # 47: PwC España - Deals | Senior Associate D&A in Deals - Madrid - mid-senior
    # Big4 consulting, founded 1998.
    # Madrid, mid-senior, Big4.
    47: (1998, "London, UK", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Partnership", 3.7,
         38000, 50000),

    # 48: PwC España - Senior Data Scientist - Madrid - mid-senior
    # Big4 consulting, same PwC.
    # Madrid, senior data scientist, Big4.
    48: (1998, "London, UK", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Partnership", 3.7,
         42000, 58000),

    # 49: MOBA SPAIN - Data Analyst IA & Python - Castellar del Vallès - mid-senior
    # Dutch agricultural tech company, founded 1947.
    # Barcelona area, mid-senior.
    49: (1947, "Barneveld, Netherlands", "501-1000 employees",
         "Manufacturing", "100M-500M", "Private Company", 3.5,
         32000, 42000),
}


def aplicar_lote_008():
    archivo = "lotes_gpt/lote_008_de_021.csv"
    print(f"📖 Leyendo {archivo}...")
    df = pd.read_csv(archivo)

    total = len(df)
    print(f"📊 Total registros: {total}")

    empresas_conocidas = 0
    empresas_na = 0
    conversiones_usd = 0
    conversiones_gbp = 0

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

    # Contar conversiones USD (indices 0-10 son USA)
    conversiones_usd = 11  # Registros 0-10 convertidos de USD a EUR
    # Conversión GBP (index 29 - Tenth Revolution Group, UK)
    conversiones_gbp = 1

    # ── Estadísticas ──
    print("\n" + "=" * 60)
    print("=== LOTE 8 DE 21 COMPLETADO ===")
    print("=" * 60)
    print(f"  Registros procesados: {total}")
    print(f"  Empresas conocidas (con rating): {empresas_conocidas}")
    print(f"  Empresas con algún N/A: {empresas_na}")
    print(f"  Conversiones USD→EUR: {conversiones_usd}")
    print(f"  Conversiones GBP→EUR: {conversiones_gbp}")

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
    aplicar_lote_008()
