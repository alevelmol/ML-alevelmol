"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 20 de 21.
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
    # 0: Dow Credit Union - Data Analyst - Midland, MI (mid-senior)
    # Credit union founded 1937, $2.3B assets, 81K members
    0: (1937, "Midland, USA", "201-500 employees",
        "Finance & Banking", "100M-500M", "Non-Profit", 3.6,
        50000, 73000),
    # 1: PeerSource - Business Data Analyst - Gulfport, MS (mid-senior)
    # IT recruiting firm, placing at financial institution
    1: ("N/A", "Denver, USA", "51-200 employees",
        "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
        64000, 87000),
    # 2: Aon - Health Analytics Data Science Analyst - Chicago, IL (associate)
    # Major professional services firm. Desc says $90K-$109K USD
    2: (1982, "London, UK", "10001+ employees",
        "Consulting & Professional Services", "10B+", "Public Company", 3.9,
        82800, 100280),
    # 3: Pacific Gas and Electric Company - Operations Data Analyst - Oakland, CA (entry)
    # Major utility. Bay Area: $90K-$136K USD
    3: (1905, "Oakland, USA", "10001+ employees",
        "Energy & Utilities", "10B+", "Public Company", 3.6,
        82800, 125120),
    # 4: Zynga - Data Analyst Hit It Rich - Carlsbad, CA (entry)
    # Game company, subsidiary of Take-Two. CA: $85,700-$126,860 USD
    4: (2007, "San Francisco, USA", "1001-5000 employees",
        "Media & Entertainment", "1B-5B", "Subsidiary", 3.8,
        78844, 116711),
    # 5: Optomi - Data Analyst - Charlotte, NC (mid-senior, contract)
    # IT staffing firm placing in telecom
    5: (2012, "Atlanta, USA", "201-500 employees",
        "Consulting & Professional Services", "10M-50M", "Private Company", 3.5,
        73600, 101200),
    # 6: CGI - Data Analyst - Arlington County, VA (entry)
    # Major IT consulting. Desc says $100K-$200K USD. TS/SCI clearance.
    6: (1976, "Montreal, Canada", "10001+ employees",
        "Information Technology", "10B+", "Public Company", 3.7,
        92000, 138000),
    # 7: Google - Business and Product Insights Analyst - Los Angeles, CA
    # FAANG. Desc says $118K-$170K + bonus + equity
    7: (1998, "Mountain View, USA", "10001+ employees",
        "Information Technology", "10B+", "Public Company", 4.3,
        108560, 156400),
    # 8: Pentangle Tech Services | P5 Group - Data Analyst - Jersey City, NJ (mid-senior, contract)
    # Small IT staffing firm
    8: ("N/A", "N/A", "11-50 employees",
        "Information Technology", "<1M", "Private Company", "N/A",
        78200, 101200),
    # 9: Payoneer - Ops Data Analyst - New York, United States (associate)
    # Fintech founded 2005. Desc says $85K-$100K USD
    9: (2005, "New York, USA", "1001-5000 employees",
        "Finance & Banking", "500M-1B", "Public Company", 3.7,
        78200, 92000),
    # 10: Fay Nutrition - Data Analyst - New York, NY (mid-senior)
    # Healthtech startup, funded by General Catalyst, 7-10 years exp required
    10: (2021, "New York, USA", "51-200 employees",
         "Healthcare", "10M-50M", "Startup", "N/A",
         119600, 156400),
    # 11: Albertsons Companies - Data Business Analyst - Pleasanton, CA (entry)
    # Major US grocery chain, $80B+ revenue, 400K+ employees
    11: (1939, "Boise, USA", "10001+ employees",
         "E-commerce & Retail", "10B+", "Public Company", 3.5,
         59800, 82800),
    # 12: EquipmentShare - Senior Data Analyst - Columbia, MO (mid-senior, remote)
    # Construction tech company
    12: (2014, "Columbia, USA", "1001-5000 employees",
         "Information Technology", "500M-1B", "Private Company", 3.8,
         82800, 119600),
    # 13: Mesa Power Solutions - Business Intelligence Analyst - Loveland, CO (entry)
    # Manufacturing, natural gas solutions
    13: ("N/A", "Loveland, USA", "201-500 employees",
         "Energy & Utilities", "50M-100M", "Private Company", "N/A",
         59800, 82800),
    # 14: Sand Cherry - Data Analyst - Denver, CO (mid-senior, contract)
    # Consulting firm. Desc says $100K-$120K USD
    14: ("N/A", "Denver, USA", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         92000, 110400),
    # 15: Intelliswift - An LTTS Company - HR-Data Analyst - Indianapolis, IN (mid-senior, contract)
    # Subsidiary of L&T Technology Services
    15: (2004, "Fremont, USA", "1001-5000 employees",
         "Information Technology", "100M-500M", "Subsidiary", 3.5,
         55200, 73600),
    # 16: City of Midland, Texas - DBA/Data Analyst I - Midland, TX (entry)
    # City government
    16: ("N/A", "Midland, USA", "1001-5000 employees",
         "Government & Public Sector", "N/A", "Government", "N/A",
         46000, 64400),
    # 17: Hunter Hamilton - Financial Data Analyst - (no location) (associate)
    # Staffing/recruiting firm, placing at "globally recognized tech org"
    17: ("N/A", "N/A", "201-500 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         78200, 105800),
    # 18: Southeast Toyota Finance (JM Family) - Senior Data Analyst - Deerfield Beach, FL (mid-senior)
    # JM Family Enterprises, major private auto distributor
    18: (1968, "Deerfield Beach, USA", "5001-10000 employees",
         "Automotive", "10B+", "Private Company", 3.8,
         82800, 119600),
    # 19: Dice (job board) - Sr Data Analyst - Kansas City, MO (mid-senior)
    # Actual employer is unnamed agri-finance cooperative
    19: ("N/A", "Kansas City, USA", "201-500 employees",
         "Finance & Banking", "100M-500M", "Non-Profit", "N/A",
         82800, 119600),
    # 20: Nordstrom - Data Analyst 2 NPG - Seattle, WA (entry)
    # Major retailer. WA: $76,500-$145,500 USD
    20: (1901, "Seattle, USA", "10001+ employees",
         "E-commerce & Retail", "10B+", "Public Company", 3.7,
         70380, 133860),
    # 21: HealthStream - Business Intelligence Analyst - Nashville, TN (entry)
    # Healthcare workforce solutions. Desc says $70,352-$90,000 USD
    21: (1990, "Nashville, USA", "501-1000 employees",
         "Healthcare", "100M-500M", "Public Company", 3.7,
         64724, 82800),
    # 22: Willow Wealth - Analyst, Data - New York, NY (entry, internship)
    # Fintech startup, private markets. Desc says $90K-$110K USD
    22: ("N/A", "New York, USA", "11-50 employees",
         "Finance & Banking", "1M-10M", "Startup", "N/A",
         82800, 101200),
    # 23: Brooksource - Marketing Data Analyst - San Francisco, CA (mid-senior)
    # Staffing firm placing in marketing tech role
    23: (2001, "Indianapolis, USA", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.5,
         110400, 147200),
    # 24: The Phoenix Group - Senior Data Analyst - New York, NY (mid-senior)
    # Staffing firm placing at professional services org
    24: ("N/A", "New York, USA", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         82800, 110400),
    # 25: Crossing Hurdles - Geoscience Data Analyst | Remote (associate, contract)
    # Specialist contractor role $55-$104/hr
    25: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         105000, 199000),
    # 26: Microsoft - Data Infrastructure & Governance Analyst - Redmond, WA
    # FAANG-level. Desc says $119,800-$234,700 USD
    26: (1975, "Redmond, USA", "10001+ employees",
         "Information Technology", "10B+", "Public Company", 4.3,
         110200, 215900),
    # 27: Solomon Page - Data Analyst - New York, NY (contract)
    # Staffing firm
    27: (1990, "New York, USA", "201-500 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
         78200, 110400),
    # 28: Kforce Inc - Data Analyst Casino - Miami, FL (associate, contract)
    # Major staffing firm
    28: (1962, "Tampa, USA", "5001-10000 employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.5,
         55200, 78200),
    # 29: MedReview Inc. - Business Intelligence Analyst/Developer - New York, NY (mid-senior)
    # Healthcare data company
    29: ("N/A", "New York, USA", "51-200 employees",
         "Healthcare", "10M-50M", "Private Company", "N/A",
         82800, 119600),
    # 30: Glacier Bancorp, Inc. - Corporate Data Analyst Fraud AML (mid-senior)
    # Bank holding company. WA: $75,663-$113,494 USD
    30: (1955, "Kalispell, USA", "5001-10000 employees",
         "Finance & Banking", "1B-5B", "Public Company", 3.6,
         69000, 104000),
    # 31: Inizio Engage - Data Analyst - (no location) (entry)
    # Healthcare commercialization, part of Inizio group
    31: (2022, "London, UK", "10001+ employees",
         "Healthcare", "1B-5B", "Private Company", 3.5,
         55200, 73600),
    # 32: Inizio Engage - Data Analyst - Cedar Knolls, NJ (entry)
    # Same company as above
    32: (2022, "London, UK", "10001+ employees",
         "Healthcare", "1B-5B", "Private Company", 3.5,
         55200, 73600),
    # 33: Castle Park Investments - Data Analytics & AI Intern / Analyst - New York, NY (internship)
    # Real estate investment firm, intern/analyst
    33: ("N/A", "New York, USA", "11-50 employees",
         "Real Estate", "10M-50M", "Private Company", "N/A",
         36800, 50600),
    # 34: DataAnnotation - Data Insights Analyst - Washington, DC (entry)
    # AI training data company, $40+/hr remote contract
    34: (2023, "N/A", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         55000, 92000),
    # 35: Empower Behavioral Health - Data Analyst - San Antonio, TX (entry)
    # Desc says $60K-$75K USD
    35: ("N/A", "San Antonio, USA", "201-500 employees",
         "Healthcare", "10M-50M", "Private Company", "N/A",
         55200, 69000),
    # 36: DataAnnotation - Data Insights Analyst - Montana (entry)
    # Same company, remote contract
    36: (2023, "N/A", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         50000, 85000),
    # 37: DataAnnotation - Data Insights Analyst - Tennessee (entry)
    # Same company, remote contract
    37: (2023, "N/A", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         50000, 85000),
    # 38: DataAnnotation - Data Insights Analyst - Arizona (entry)
    # Same company, remote contract
    38: (2023, "N/A", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         50000, 85000),
    # 39: Ulbrich Stainless Steels & Special Metals - Power BI Developer/Data Analyst - North Haven, CT (entry)
    # Manufacturing, family-owned since 1924, 700+ employees
    39: (1924, "North Haven, USA", "501-1000 employees",
         "Manufacturing", "100M-500M", "Private Company", 3.4,
         50600, 69000),
    # 40: Coda Search│Staffing - Equity Data Analyst - New York, NY (associate)
    # Staffing firm placing at trading firm, 1-5 years exp, finance
    40: ("N/A", "New York, USA", "11-50 employees",
         "Finance & Banking", "<1M", "Private Company", "N/A",
         82800, 128800),
    # 41: Diversified Energy Company - Production Data Analyst - Birmingham, AL (entry)
    # Oil & gas, NYSE/LSE listed
    41: (2001, "Birmingham, USA", "1001-5000 employees",
         "Energy & Utilities", "1B-5B", "Public Company", 3.3,
         46000, 64400),
    # 42: CRG - Junior Data Analyst - Salisbury, NC (entry, contract)
    # Staffing firm. Desc says $25-$28/hr W2
    42: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         47800, 53600),
    # 43: Jack & Jill - Data Analyst - San Francisco, CA (mid-senior)
    # AI HR-tech startup
    43: ("N/A", "San Francisco, USA", "11-50 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         92000, 128800),
    # 44: Chord - Data Analyst - Georgia, United States (entry, remote)
    # AI commerce. Desc says $109,500-$129,000 USD
    44: (2020, "New York, USA", "51-200 employees",
         "Information Technology", "10M-50M", "Startup", "N/A",
         100740, 118680),
    # 45: Protingent - Senior Data Analyst - San Francisco, CA (mid-senior, contract)
    # IT staffing. Desc says $60-$67/hr
    45: ("N/A", "Portland, USA", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         114800, 128200),
    # 46: Creative People - Lead Data Analyst Economic/Consumer Insights (mid-senior, contract)
    # Staffing. Desc says $60-80/hr, 40 hrs/wk
    46: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         114800, 153000),
    # 47: Cognizant - Data Analyst Mapping - Bothell, WA (entry)
    # Major IT services. Desc says $18-$22/hr (very low, entry mapping role)
    47: (1994, "Teaneck, USA", "10001+ employees",
         "Information Technology", "10B+", "Public Company", 3.7,
         34400, 42100),
    # 48: Digital Reach Agency - Data Analyst (Contractor) - (no location, entry)
    # Small marketing agency. Desc says $18-28/hr, 10-20 hrs/wk
    48: ("N/A", "N/A", "11-50 employees",
         "Media & Entertainment", "<1M", "Private Company", "N/A",
         34400, 53600),
    # 49: Amivero - Data Analyst - (no location) (mid-senior)
    # IT consulting, defense/government, Secret clearance
    49: ("N/A", "N/A", "201-500 employees",
         "Information Technology", "50M-100M", "Private Company", "N/A",
         82800, 119600),
}


def aplicar_lote_020():
    archivo = "lotes_gpt/lote_020_de_021.csv"
    print(f"📖 Leyendo {archivo}...")
    df = pd.read_csv(archivo)

    total = len(df)
    print(f"📊 Total registros: {total}")

    empresas_conocidas = 0
    empresas_na = 0
    conversiones = 0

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
    print("=== LOTE 20 DE 21 COMPLETADO ===")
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
    aplicar_lote_020()
