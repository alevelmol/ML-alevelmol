"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 12 de 21.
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
    # 0: On-Demand Group - Data Analyst (BI Analyst) - Chaska, MN
    #    Contract, associate. Desc: $60-80k conversion, $35-48/hr
    #    USD 60k-80k * 0.92 = 55,200-73,600 EUR
    0: ("N/A", "Chaska, USA", "51-200 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        55000, 74000),

    # 1: PharmaForce - 340B Data Analyst - Remote
    #    Fulltime, mid-senior, healthcare pharmacy solutions
    #    USD 85k-115k * 0.92 = 78,200-105,800 EUR
    1: ("N/A", "N/A", "51-200 employees",
        "Healthcare", "10M-50M", "Private Company", "N/A",
        74000, 101000),

    # 2: INSPYR Solutions - Business/Data Analyst - Charlotte, NC
    #    Contract, associate, IT staffing firm
    #    USD 35-45/hr → 73k-94k * 0.92 = 67k-86k EUR
    2: (1999, "Fort Lauderdale, USA", "201-500 employees",
        "Information Technology", "50M-100M", "Private Company", 3.5,
        67000, 86000),

    # 3: CRG - Master Data Management Analyst - Remote (Charlotte)
    #    Contract, mid-senior, $40+/hr. Staffing for Fortune 500 food services
    #    USD 40-55/hr → 83k-115k * 0.92 = 77k-106k EUR
    3: ("N/A", "Charlotte, USA", "51-200 employees",
        "Information Technology", "10M-50M", "Private Company", "N/A",
        69000, 92000),

    # 4: Independence Physician Management (IPM) - Data Analyst Intern - King of Prussia, PA
    #    UHS subsidiary (NYSE: UHS $14.3B revenue), temporary internship
    #    USD 18-25/hr annualized → 37k-52k * 0.92 = 34k-48k EUR
    4: (2012, "King of Prussia, USA", "1001-5000 employees",
        "Healthcare", "10B+", "Subsidiary", 3.5,
        32000, 42000),

    # 5: Elevait Solutions - Master Data Analyst - Fairport, NY
    #    Contract, mid-senior, 1yr, onsite, DOD compliant, ERP 3-5+ yrs
    #    Small staffing firm. USD 35-50/hr → 73k-104k * 0.92 = 60k-78k EUR
    5: ("N/A", "N/A", "11-50 employees",
        "Information Technology", "<1M", "Private Company", "N/A",
        60000, 78000),

    # 6: Lockheed Martin - Data Analyst Level 2 - Fort Worth, TX
    #    Entry level, defense contractor. "Part-time remote" = hybrid
    #    USD 65k-85k * 0.92 = 60k-78k EUR
    6: (1995, "Bethesda, USA", "10001+ employees",
        "Aerospace & Defense", "10B+", "Public Company", 4.0,
        60000, 78000),

    # 7: Novo - Senior Data Analyst Growth+CX - New York
    #    Fintech (banking for small biz), mid-senior, 5-7 yrs exp
    #    NYC × fintech × senior: USD 120k-170k * 0.92 = 110k-156k EUR
    7: (2018, "New York, USA", "201-500 employees",
        "Finance & Banking", "50M-100M", "Private Company", 3.8,
        110000, 156000),

    # 8: Bayside Solutions - Clinical Data Analyst - Redwood City/San Mateo, CA
    #    Contract, mid-senior, $55-$65/hr stated
    #    USD 114k-135k * 0.92 = 105k-124k EUR
    8: (2001, "San Mateo, USA", "51-200 employees",
        "Information Technology", "10M-50M", "Private Company", 3.7,
        105000, 124000),

    # 9: CyberCoders - Health Data Analyst - Salisbury, MD
    #    Recruiting firm (ASGN subsidiary). Healthcare data role
    #    USD 65k-90k * 0.92 = 60k-83k EUR
    9: (1999, "Irvine, USA", "501-1000 employees",
        "Information Technology", "100M-500M", "Subsidiary", 3.5,
        60000, 83000),

    # 10: Lawndale Christian Health Center - Data Analyst - Chicago, IL
    #     Entry level, non-profit community health center
    #     USD 55k-72k * 0.92 = 51k-66k EUR
    10: (1984, "Chicago, USA", "201-500 employees",
         "Healthcare", "10M-50M", "Non-Profit", "N/A",
         51000, 66000),

    # 11: FanDuel - Data Analyst - New York, NY
    #     Subsidiary of Flutter Entertainment. Desc: $94k-$117.5k
    #     USD 94k-117.5k * 0.92 = 86k-108k EUR
    11: (2009, "New York, USA", "1001-5000 employees",
         "Media & Entertainment", "1B-5B", "Subsidiary", 3.9,
         86000, 108000),

    # 12: FanDuel - Data Analyst - Jersey City, NJ
    #     Same company, same role. $94k-$117.5k → 86k-108k EUR
    12: (2009, "New York, USA", "1001-5000 employees",
         "Media & Entertainment", "1B-5B", "Subsidiary", 3.9,
         86000, 108000),

    # 13: HockeyStack - Data Analyst - San Francisco, CA
    #     YC startup, $26M Series A. Desc: $80k-$105k
    #     USD 80k-105k * 0.92 = 74k-97k EUR
    13: (2021, "San Francisco, USA", "51-200 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         74000, 97000),

    # 14: PDI Technologies - Data Analyst - Dallas, TX
    #     Convenience retail/petroleum tech, 3-5 yrs BI exp
    #     USD 75k-95k * 0.92 = 69k-87k EUR
    14: (1983, "Temple Terrace, USA", "1001-5000 employees",
         "Information Technology", "100M-500M", "Private Company", 3.5,
         69000, 87000),

    # 15: Agile Premier - Operations Data Analyst - Madison, IN
    #     Associate, manufacturing, onsite small city, staffing firm
    #     USD 55k-70k * 0.92 = 51k-64k EUR
    15: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         51000, 64000),

    # 16: Okta (for Developers) - Data Analyst Intern Summer 2026 - San Francisco
    #     Major identity SaaS company. Intern annualized ~$35-45/hr
    #     USD 73k-94k * 0.92 = 55k-74k EUR (annualized intern rate)
    16: (2009, "San Francisco, USA", "5001-10000 employees",
         "Information Technology", "1B-5B", "Public Company", 4.0,
         55000, 74000),

    # 17: C1 (ConvergeOne) - Data Analyst Intern - No location specified
    #     IT services/consulting, temporary internship
    #     USD 20-28/hr → 42k-58k * 0.92 = 37k-51k EUR
    17: (1993, "Eagan, USA", "1001-5000 employees",
         "Information Technology", "500M-1B", "Private Company", 3.3,
         37000, 51000),

    # 18: EquipmentShare - Data Analyst III - Columbia, MO (Remote)
    #     Construction tech, mid-senior, supply chain analytics
    #     USD 90k-115k * 0.92 = 83k-106k EUR
    18: (2014, "Columbia, USA", "1001-5000 employees",
         "Information Technology", "500M-1B", "Private Company", 3.5,
         83000, 106000),

    # 19: Adobe - Business Intelligence Analyst - Lehi, UT
    #     Major tech company. Desc: $109k-$200.7k
    #     USD 109k-201k * 0.92 = 100k-185k EUR
    19: (1982, "San Jose, USA", "10001+ employees",
         "Information Technology", "10B+", "Public Company", 4.3,
         100000, 185000),

    # 20: Connecticut Innovations (Arccos Golf) - Senior Data Analyst - Stamford, CT
    #     State VC fund, job is at Arccos Golf portfolio company
    #     USD 100k-140k * 0.92 = 92k-129k EUR
    20: (1989, "Rocky Hill, USA", "51-200 employees",
         "Finance & Banking", "100M-500M", "Government", "N/A",
         92000, 129000),

    # 21: Phillips Foods - Data Quality Analyst - Halethorpe, MD
    #     Seafood company. Desc: $65k-$85k
    #     USD 65k-85k * 0.92 = 60k-78k EUR
    21: (1914, "Baltimore, USA", "501-1000 employees",
         "Food & Beverage", "100M-500M", "Private Company", 3.3,
         60000, 78000),

    # 22: Los Angeles Tourism & Convention Board - BI Analyst - LA, CA
    #     Non-profit tourism board. Desc: $80k-$100k
    #     USD 80k-100k * 0.92 = 74k-92k EUR
    22: (1977, "Los Angeles, USA", "201-500 employees",
         "Media & Entertainment", "50M-100M", "Non-Profit", "N/A",
         74000, 92000),

    # 23: Fendi - Intern, Retail Business Analyst - New York
    #     LVMH subsidiary, luxury fashion. Internship
    #     USD 22-30/hr → 46k-62k * 0.92 = 37k-51k EUR (annualized)
    23: (1925, "Rome, Italy", "5001-10000 employees",
         "E-commerce & Retail", "1B-5B", "Subsidiary", 3.8,
         37000, 51000),

    # 24: Amphenol Communications Solutions - Data Analyst - Yocumtown, PA
    #     Large electronics manufacturer. Mid-senior, sales analytics
    #     USD 80k-105k * 0.92 = 74k-97k EUR
    24: (1932, "Wallingford, USA", "10001+ employees",
         "Manufacturing", "10B+", "Public Company", 3.7,
         74000, 97000),

    # 25: Vevo - Data Analyst - New York, NY
    #     Music video platform, UMG/Sony JV. Desc: $70k-$80k
    #     USD 70k-80k * 0.92 = 64k-74k EUR
    25: (2009, "New York, USA", "201-500 employees",
         "Media & Entertainment", "100M-500M", "Subsidiary", 3.5,
         64000, 74000),

    # 26: Sharp Decisions - Business Data Analyst - Charlotte, NC
    #     IT staffing/consulting. Contract, mid-senior
    #     USD 35-50/hr → 73k-104k * 0.92 = 55k-74k EUR
    26: (1990, "New York, USA", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.5,
         55000, 74000),

    # 27: UNFI - Fresh Data Analyst - Providence, RI (Remote)
    #     Major organic food distributor (NYSE: UNFI). Entry level
    #     USD 65k-85k * 0.92 = 60k-78k EUR
    27: (1976, "Providence, USA", "10001+ employees",
         "Food & Beverage", "10B+", "Public Company", 3.3,
         60000, 78000),

    # 28: AAR - Data Entry Analyst - Illinois
    #     Aviation/aerospace services. Desc: $16.59-$20.11/hr
    #     USD 35k-42k * 0.92 = 32k-38k EUR
    28: (1955, "Wood Dale, USA", "5001-10000 employees",
         "Aerospace & Defense", "1B-5B", "Public Company", 3.7,
         32000, 38000),

    # 29: HCLTech - Data Analyst - Fremont, CA
    #     Major Indian IT services. Desc: $59k-$109k
    #     USD 59k-109k * 0.92 = 54k-100k EUR
    29: (1976, "Noida, India", "10001+ employees",
         "Information Technology", "10B+", "Public Company", 3.5,
         54000, 100000),

    # 30: Visionaire Partners - Data Analyst - Alpharetta, GA
    #     Small staffing firm. Contract, mid-senior, 3-5 yrs
    #     USD 40-55/hr → 83k-115k * 0.92 = 55k-83k EUR
    30: ("N/A", "Atlanta, USA", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         55000, 83000),

    # 31: Baton Corporation (pump.fun) - Senior Data Analyst $250k-$300k - NYC
    #     Crypto memecoin launchpad. Very high comp
    #     USD 250k-300k * 0.92 = 230k-276k EUR
    31: (2023, "New York, USA", "11-50 employees",
         "Information Technology", "50M-100M", "Startup", "N/A",
         230000, 276000),

    # 32: CLEAR - Data Analyst II Subscriptions - New York
    #     Identity verification (NYSE: YOU). Desc: $100k-$140k
    #     USD 100k-140k * 0.92 = 92k-129k EUR
    32: (2010, "New York, USA", "5001-10000 employees",
         "Information Technology", "500M-1B", "Public Company", 3.5,
         92000, 129000),

    # 33: The Voleon Group - Data Analyst - Berkeley, CA (implied)
    #     Quantitative hedge fund. Desc: $115k-$125k
    #     USD 115k-125k * 0.92 = 106k-115k EUR
    33: (2007, "Berkeley, USA", "51-200 employees",
         "Finance & Banking", "N/A", "Private Company", "N/A",
         106000, 115000),

    # 34: Orion Innovation - Data Analyst - Edison, NJ
    #     IT services company. Master's required, no exp required
    #     USD 65k-80k * 0.92 = 60k-74k EUR
    34: (1993, "Edison, USA", "5001-10000 employees",
         "Information Technology", "500M-1B", "Private Company", 3.5,
         60000, 74000),

    # 35: Honeywell - Data Analyst I - Phoenix, AZ
    #     Major industrial conglomerate. Entry level, 1+ yrs
    #     USD 75k-100k * 0.92 = 69k-92k EUR
    35: (1906, "Charlotte, USA", "10001+ employees",
         "Manufacturing", "10B+", "Public Company", 3.9,
         69000, 92000),

    # 36: Allison Worldwide - Senior Data Analyst - San Diego, CA
    #     PR/communications agency. Desc: $70k-$115k
    #     USD 70k-115k * 0.92 = 64k-106k EUR
    36: (2001, "San Francisco, USA", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.8,
         64000, 106000),

    # 37: STO Building Group (LF Driscoll) - Data Analyst - Bala Cynwyd, PA
    #     Large construction management firm, GCP/Power BI
    #     USD 85k-110k * 0.92 = 78k-101k EUR
    37: (1971, "New York, USA", "1001-5000 employees",
         "Manufacturing", "1B-5B", "Private Company", 3.7,
         78000, 101000),

    # 38: SimplePractice - BI Data Analyst - No location (remote implied)
    #     Healthcare SaaS. Desc: $100k-$125k
    #     USD 100k-125k * 0.92 = 92k-115k EUR
    38: (2012, "Santa Monica, USA", "201-500 employees",
         "Information Technology", "50M-100M", "Private Company", 4.0,
         92000, 115000),

    # 39: Trane Technologies - Finance Data Analyst - Davidson, NC
    #     Major HVAC/industrial company. Desc: $56.5k-$98.5k
    #     USD 56.5k-98.5k * 0.92 = 52k-91k EUR
    39: (1885, "Davidson, USA", "10001+ employees",
         "Manufacturing", "10B+", "Public Company", 4.0,
         52000, 91000),

    # 40: Forbes - Marketing Data Analyst Accolades - Remote
    #     Iconic media brand. Desc: $85k-$90k
    #     USD 85k-90k * 0.92 = 78k-83k EUR
    40: (1917, "Jersey City, USA", "1001-5000 employees",
         "Media & Entertainment", "500M-1B", "Private Company", 3.7,
         78000, 83000),

    # 41: James Search Group - Data Analyst - Remote
    #     Small recruiting firm. Desc: $100k-$130k (for a life insurance co)
    #     USD 100k-130k * 0.92 = 92k-120k EUR
    41: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         92000, 120000),

    # 42: Lensa (Insight Global → global law firm) - SQL Data Analyst - Boston (Remote)
    #     Job aggregator. Desc: $45-$50/hr → 94k-104k USD
    #     USD 94k-104k * 0.92 = 86k-96k EUR
    42: (2016, "N/A", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         86000, 96000),

    # 43: Jobot - Data Analyst - Mansfield, TX
    #     Recruiting platform. Desc: $50k-$58k
    #     USD 50k-58k * 0.92 = 46k-53k EUR
    43: (2018, "Irvine, USA", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.5,
         46000, 53000),

    # 44: Bright Vision Technologies - Data Analyst - Denver, CO (Remote)
    #     Small IT company, H-1B sponsor. 3-5+ yrs
    #     USD 75k-100k * 0.92 = 69k-92k EUR
    44: ("N/A", "Bridgewater, USA", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         69000, 92000),

    # 45: Boston Children's Hospital - Analyst II Healthcare Data - Boston, MA
    #     Major pediatric hospital, non-profit. Associate level
    #     USD 65k-85k * 0.92 = 60k-78k EUR
    45: (1869, "Boston, USA", "10001+ employees",
         "Healthcare", "1B-5B", "Non-Profit", 4.0,
         60000, 78000),

    # 46: Garner Health - Data Analyst II - New York, NY
    #     Healthcare tech startup. Desc: $131k-$150k
    #     USD 131k-150k * 0.92 = 121k-138k EUR
    46: (2019, "New York, USA", "201-500 employees",
         "Information Technology", "10M-50M", "Startup", 4.0,
         121000, 138000),

    # 47: Lensa (World Insurance Associates) - Data Analyst - Iselin, NJ
    #     Job aggregator. Desc: $80k-$90k for insurance broker
    #     USD 80k-90k * 0.92 = 74k-83k EUR
    47: (2016, "N/A", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         74000, 83000),

    # 48: Wecom Fiber - Data Analyst - California (Remote)
    #     Part-time (~20h/w), entry level, tiny/unknown company
    #     USD 25-35/hr * 1040h = 26k-36k * 0.92 = 24k-33k EUR
    48: ("N/A", "N/A", "1-10 employees",
         "Telecommunications", "<1M", "Startup", "N/A",
         24000, 33000),

    # 49: MP Materials - Data Analyst - Fort Worth, TX
    #     NYSE: MP, rare earth mining & magnets. Mid-senior, 3+ yrs
    #     USD 90k-115k * 0.92 = 83k-106k EUR
    49: (2017, "Las Vegas, USA", "201-500 employees",
         "Manufacturing", "100M-500M", "Public Company", 3.5,
         83000, 106000),
}


def aplicar_lote_012():
    archivo = "lotes_gpt/lote_012_de_021.csv"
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
    print("=== LOTE 12 DE 21 COMPLETADO ===")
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
    aplicar_lote_012()
