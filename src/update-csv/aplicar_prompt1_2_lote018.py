"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 18 de 21.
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
    # 0: The Phoenix Group - Senior Data Analyst - New York, NY
    #    US staffing/recruiting firm. Mid-senior. Workplace operations analytics.
    #    Senior DA NYC at staffing firm (client is professional services): 95k-130k USD → EUR
    0: (2001, "New York, USA", "51-200 employees",
        "Consulting & Professional Services", "10M-50M", "Private Company", 3.6,
        87400, 119600),

    # 1: Davies brookes Pty Ltd t/as BCP Insurance Solutions - Data Analyst - Deerfield, IL
    #    Actually Curion (market research company). Mid-senior. 60k-70k USD stated.
    #    $60k-70k USD → EUR: 55200-64400
    1: (1973, "Deerfield, USA", "201-500 employees",
        "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
        55200, 64400),

    # 2: Crossing Hurdles - Advertising Data Analyst | $60/hr Remote
    #    Small staffing/training company. Contract. $25-60/hr stated. Associate.
    #    $25-60/hr → annualized ~$52k-$125k USD, but associate/flexible → 48k-72k EUR
    2: ("N/A", "N/A", "11-50 employees",
        "Consulting & Professional Services", "<1M", "Private Company", "N/A",
        48000, 72000),

    # 3: Crew (Turnberry Solutions) - Data Analyst - Marketing Analytics - Minneapolis, MN
    #    US consulting firm. Entry level. $62k-85k USD stated.
    #    $62k-85k USD → EUR: 57040-78200
    3: (2002, "Minneapolis, USA", "201-500 employees",
        "Consulting & Professional Services", "50M-100M", "Private Company", 3.7,
        57040, 78200),

    # 4: McNeil & Co. (Arch Insurance) - Claims Data Analyst - Cortland, NY
    #    US insurance company (part of Arch Capital). Entry level. $47k-55k stated.
    #    $47k-55k USD → EUR: 43240-50600
    4: (1982, "Cortland, USA", "201-500 employees",
        "Finance & Banking", "100M-500M", "Subsidiary", 3.5,
        43240, 50600),

    # 5: Phaxis - Data Analyst - Baltimore, MD
    #    US staffing firm. Entry level. Derivatives clearing project, contract.
    #    Entry DA/BA Baltimore contract at financial services: 60k-80k EUR
    5: (2003, "New York, USA", "51-200 employees",
        "Consulting & Professional Services", "10M-50M", "Private Company", 3.4,
        60000, 80000),

    # 6: Live Nation Entertainment - Sustainability Data Analyst - California, United States
    #    Major entertainment company. Entry level. $76k-95k USD stated.
    #    $76k-95k USD → EUR: 69920-87400
    6: (1996, "Beverly Hills, USA", "10001+ employees",
        "Media & Entertainment", "10B+", "Public Company", 3.9,
        69920, 87400),

    # 7: LinkedIn - Staff Data Scientist - Mountain View, CA
    #    FAANG-tier tech (Microsoft subsidiary). Mid-senior. $144k-236k stated.
    #    $144k-236k USD → EUR: 132480-217120
    7: (2003, "Sunnyvale, USA", "10001+ employees",
        "Information Technology", "10B+", "Subsidiary", 4.1,
        132480, 217120),

    # 8: TikTok - Data Analyst, Product - San Jose, CA
    #    ByteDance subsidiary. Mid-senior. $149k-311k stated.
    #    $149k-311k USD → EUR: 137080-286120
    8: (2016, "Los Angeles, USA", "10001+ employees",
        "Information Technology", "10B+", "Private Company", 3.8,
        137080, 286120),

    # 9: Cypress HCM - Analyst, Data Analytics - (no location)
    #    US staffing firm placing at entertainment client. Mid-senior. $67.38/hr stated.
    #    $67.38/hr × 2080 = ~$140k USD → EUR: ~128800. Contract mid-senior.
    #    Estimate range: 115000-140000 EUR
    9: (2005, "San Jose, USA", "201-500 employees",
        "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
        115000, 140000),

    # 10: DetaPent - Junior Data Analyst - Houston, TX
    #     Small IT consulting. Entry level. Recent grads. Junior DA Houston.
    #     Junior DA Houston: $50k-65k USD → EUR: 46000-59800
    10: ("N/A", "Houston, USA", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         46000, 59800),

    # 11: Wavelo (Tucows subsidiary) - Data Analyst - Remote
    #     SaaS telecom, subsidiary of Tucows. Mid-senior. $75.9k-84.3k USD stated.
    #     $75.9k-84.3k USD → EUR: 69828-77556
    11: (2021, "Toronto, Canada", "201-500 employees",
         "Information Technology", "50M-100M", "Subsidiary", 3.6,
         69828, 77556),

    # 12: Solutions by Text - Business Intelligence Data Analyst - Remote
    #     US fintech/SaaS for consumer finance. Associate. Dallas-based.
    #     Associate BI DA remote at SBT: $75k-100k USD → EUR: 69000-92000
    12: (2008, "Dallas, USA", "201-500 employees",
         "Information Technology", "50M-100M", "Private Company", 3.7,
         69000, 92000),

    # 13: SpaceX - Data Analyst, Supply Chain (Starlink) - Redmond, WA
    #     Aerospace/space leader. Entry level. $80k-115k USD stated.
    #     $80k-115k USD → EUR: 73600-105800
    13: (2002, "Hawthorne, USA", "10001+ employees",
         "Aerospace & Defense", "5B-10B", "Private Company", 4.1,
         73600, 105800),

    # 14: DataAnnotation - Data Insights Analyst - Hawaii, United States
    #     AI training data company. Entry level. Remote. $30-40/hr stated.
    #     $30-40/hr × 2080 = ~$62k-83k → EUR: 57000-76500
    14: (2022, "San Francisco, USA", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         57000, 76500),

    # 15: Stirista - Data Analyst - Pompano Beach, FL
    #     US adtech/data company. Entry level. $15k-65k stated (wide range).
    #     $15k-65k USD → EUR: 13874-59800
    15: (2012, "San Antonio, USA", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         13874, 59800),

    # 16: GTI Energy - Intern - Data Science - (Chicagoland area)
    #     Nonprofit energy research. Internship. Part-time. $17-28/hr stated.
    #     $17-28/hr × 2080 (pro-rated part-time ~1040): ~$17.7k-29.1k → EUR: 16300-26800
    16: (1941, "Des Plaines, USA", "501-1000 employees",
         "Energy & Utilities", "100M-500M", "Non-Profit", 3.8,
         16300, 26800),

    # 17: Carnival Corporation - Data Analyst I, Health Informatics - Miami, FL
    #     Major cruise operator. Entry level. Health informatics.
    #     Entry DA Miami at Carnival: $60k-80k USD → EUR: 55200-73600
    17: (1972, "Miami, USA", "10001+ employees",
         "Transportation & Logistics", "10B+", "Public Company", 3.8,
         55200, 73600),

    # 18: ektello - Engineering Data Analyst - Mountain View, CA
    #     US staffing firm. Contract. Mid-senior. Silicon Valley.
    #     Contract eng DA Mountain View: $85k-115k USD → EUR: 78200-105800
    18: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         78200, 105800),

    # 19: Access Search, Inc. - Senior Data Analyst (Power BI) - Chicago, IL
    #     US staffing/recruiting. Mid-senior. Client is manufacturing firm.
    #     Senior DA Chicago at manufacturing (high salary): $110k-150k USD → EUR: 101200-138000
    19: ("N/A", "Chicago, USA", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         101200, 138000),

    # 20: Advantage Behavioral Health - Data Analyst - Marlton, NJ
    #     US healthcare/behavioral health. Entry level.
    #     Entry DA NJ at healthcare: $60k-80k USD → EUR: 55200-73600
    20: ("N/A", "Marlton, USA", "51-200 employees",
         "Healthcare", "10M-50M", "Private Company", "N/A",
         55200, 73600),

    # 21: Frontline Source Group - Data Analyst - Texas, United States
    #     US staffing firm. Mid-senior. Remote. Nonprofit client.
    #     Mid-senior DA remote for nonprofit: $80k-105k USD → EUR: 73600-96600
    21: (2007, "Dallas, USA", "201-500 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
         73600, 96600),

    # 22: Crossing Hurdles - Data Analyst | Remote
    #     Same company as row 2. Contract. $62-120/hr. Associate.
    #     $62-120/hr → annualized ~$129k-249k, but contract/associate → 90k-160k EUR
    22: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         90000, 160000),

    # 23: Lennar - Data Analyst II - Irving, TX
    #     Major US homebuilder. Fortune 500. Mid-senior.
    #     Mid-senior DA II at Fortune 500 homebuilder: $80k-105k USD → EUR: 73600-96600
    23: (1954, "Miami, USA", "10001+ employees",
         "Real Estate", "10B+", "Public Company", 3.7,
         73600, 96600),

    # 24: Pyramid Consulting, Inc - Data Analyst - Omaha, NE
    #     US staffing firm. Contract. $50-56/hr stated. Not applicable level.
    #     $50-56/hr × 2080 = $104k-116k → EUR: 95680-106720
    24: (1996, "Atlanta, USA", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.4,
         95680, 106720),

    # 25: Pyramid Consulting, Inc - Data Analyst - Boston, MA
    #     Same firm. Contract. $45-48/hr stated. Insurance industry client.
    #     $45-48/hr × 2080 = $93.6k-99.8k → EUR: 86112-91816
    25: (1996, "Atlanta, USA", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.4,
         86112, 91816),

    # 26: ViaPlus - Data Analyst - Plano, TX
    #     VINCI Highways subsidiary, ITS/tolling. Mid-senior.
    #     Mid-senior DA Plano at VINCI subsidiary: $70k-95k USD → EUR: 64400-87400
    26: (2012, "Dallas, USA", "201-500 employees",
         "Transportation & Logistics", "50M-100M", "Subsidiary", 3.5,
         64400, 87400),

    # 27: The Home Depot - Data Analyst - Atlanta, GA
    #     Fortune 500 retail giant. Not applicable (mid-level). 2yr exp.
    #     DA at Home Depot Atlanta: $70k-95k USD → EUR: 64400-87400
    27: (1978, "Atlanta, USA", "10001+ employees",
         "E-commerce & Retail", "10B+", "Public Company", 3.8,
         64400, 87400),

    # 28: CFO's Domain - PowerBI Consultant - (no location, remote)
    #     US accounting/finance consulting. Contract. Mid-senior. Power BI.
    #     Mid-senior Power BI consultant remote: $85k-120k USD → EUR: 78200-110400
    28: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         78200, 110400),

    # 29: QinetiQ US - Data Analyst - Fort Meade, MD
    #     UK defense company US subsidiary. Mid-senior. $100k-120k stated. Clearance.
    #     $100k-120k USD → EUR: 92000-110400
    29: (1942, "Farnborough, UK", "5001-10000 employees",
         "Aerospace & Defense", "1B-5B", "Subsidiary", 3.7,
         92000, 110400),

    # 30: RightClick - Lead Analyst - Boston, MA
    #     US staffing firm. Mid-senior. $100k+ stated.
    #     Lead Analyst Boston: $100k-130k USD → EUR: 92000-119600
    30: ("N/A", "Boston, USA", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         92000, 119600),

    # 31: Trustmark Bank - Business Intelligence Analyst - Jackson, MS
    #     Regional US bank. Not applicable (Level I or II). BI analyst.
    #     BI analyst Jackson MS at regional bank: $60k-85k USD → EUR: 55200-78200
    31: (1889, "Jackson, USA", "5001-10000 employees",
         "Finance & Banking", "1B-5B", "Public Company", 3.6,
         55200, 78200),

    # 32: Kforce Inc - Lead Analysts - Tampa, FL
    #     Major US staffing firm. Associate/contract. $76-90/hr stated.
    #     $76-90/hr × 2080 = $158k-187k → EUR: 145360-172040
    32: (1962, "Tampa, USA", "5001-10000 employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.5,
         145360, 172040),

    # 33: Saragossa - Alternative Data Scientist / Analyst - Champaign, IL
    #     UK IT recruitment firm. Mid-senior. Hedge fund client. Up to $400k stated.
    #     Alt DS for hedge fund: $200k-370k USD → EUR: 184000-340400
    33: ("N/A", "London, UK", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         184000, 340400),

    # 34: Triumph - Data Analyst Intern – Summer 2026 - Dallas, TX
    #     US financial services. Internship. $24/hr stated.
    #     $24/hr × ~480hrs (summer) = $11.5k; annualized ~$49.9k. Intern: 22k-45k EUR
    34: (1991, "Dallas, USA", "1001-5000 employees",
         "Finance & Banking", "100M-500M", "Public Company", 3.5,
         22080, 45000),

    # 35: Envision (Centene client) - Data Analyst - Remote
    #     US staffing firm posting for Centene (large healthcare/insurance). Mid-senior.
    #     Mid-senior DA healthcare/managed care remote: $80k-110k USD → EUR: 73600-101200
    35: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         73600, 101200),

    # 36: Dexian - Business Data Analyst - Tampa, FL
    #     Large US staffing firm. Contract. Mid-senior. Payments domain.
    #     BA/DA payments Tampa contract: $75k-110k USD → EUR: 69000-101200
    36: (2023, "Tysons, USA", "5001-10000 employees",
         "Consulting & Professional Services", "1B-5B", "Private Company", 3.4,
         69000, 101200),

    # 37: Ecclesiastes Inc - Data Analyst - Newark, DE
    #     US IT services/government contractor. Remote. Not applicable.
    #     DA remote at small govt contractor: $55k-80k USD → EUR: 50600-73600
    37: ("N/A", "Newark, USA", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         50600, 73600),

    # 38: Cypress HCM - Senior Data Analyst - New York, NY
    #     US staffing firm. Contract. Mid-senior. $85.82/hr stated.
    #     $85.82/hr × 2080 = $178.5k → BUT startup ops analyst. Est: $120k-160k → EUR: 110400-147200
    38: (2005, "San Jose, USA", "201-500 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
         110400, 147200),

    # 39: Tredence Inc. - Data Modeler - (no location)
    #     Indian analytics consulting, US presence. Not applicable. 12yr exp.
    #     Senior Data Modeler remote: $130k-180k USD → EUR: 119600-165600
    39: (2013, "San Francisco, USA", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.7,
         119600, 165600),

    # 40: Orion180 - Senior Data Analyst - Irving, TX
    #     US insurtech startup. Mid-senior. Data science/analytics.
    #     Senior DA Irving at insurtech: $90k-125k USD → EUR: 82800-115000
    40: (2018, "Melbourne, USA", "201-500 employees",
         "Finance & Banking", "100M-500M", "Private Company", 3.6,
         82800, 115000),

    # 41: Bayside Solutions - Clinical Data Analyst - Remote (Redwood City, CA)
    #     US staffing firm. Contract. Mid-senior. $124.8k-145.6k stated.
    #     $124.8k-145.6k USD → EUR: 114816-133952
    41: (1999, "San Mateo, USA", "201-500 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
         114816, 133952),

    # 42: Latitude 36 Foods - Sales Data Analyst - Corona, CA
    #     US food manufacturer. Mid-senior. $80k-90k stated.
    #     $80k-90k USD → EUR: 73600-82800
    42: (2015, "Corona, USA", "201-500 employees",
         "Food & Beverage", "50M-100M", "Private Company", "N/A",
         73600, 82800),

    # 43: Waffle Labs - Staff Research Scientist - Boston, MA
    #     US AI startup. Mid-senior. PhD required. LQMs.
    #     Staff Research Scientist Boston at AI startup: $150k-200k USD → EUR: 138000-184000
    43: (2023, "Boston, USA", "1-10 employees",
         "Information Technology", "<1M", "Startup", "N/A",
         138000, 184000),

    # 44: Omada Health - Senior Data Analyst, Clinical Quality and Product - Remote
    #     US digital health company. Director level. $136k-178k stated.
    #     $136k-178k USD → EUR: 125120-163760
    44: (2011, "San Francisco, USA", "501-1000 employees",
         "Healthcare", "100M-500M", "Private Company", 4.0,
         125120, 163760),

    # 45: SimplePractice - Senior Data Analyst - (no location)
    #     US SaaS for health/wellness. Mid-senior. $140k-173k stated.
    #     $140k-173k USD → EUR: 128800-159160
    45: (2012, "Santa Monica, USA", "201-500 employees",
         "Information Technology", "100M-500M", "Private Company", 4.0,
         128800, 159160),

    # 46: MedReview Inc. - Data Scientist Analyst - Austin, TX
    #     US healthcare tech company. Mid-senior. Remote possible.
    #     DS Analyst Austin at healthcare company: $90k-120k USD → EUR: 82800-110400
    46: (2011, "Austin, USA", "51-200 employees",
         "Healthcare", "10M-50M", "Private Company", "N/A",
         82800, 110400),

    # 47: Alivi - Junior Financial Data Analyst - Miami, FL
    #     US healthcare/NEMT services. Mid-senior (mislabeled, junior title).
    #     Junior Financial DA Miami: $55k-75k USD → EUR: 50600-69000
    47: (2006, "Miami, USA", "201-500 employees",
         "Healthcare", "50M-100M", "Private Company", "N/A",
         50600, 69000),

    # 48: Agoda - Data Analyst (Marketing Analytics, Bangkok Based) - New York, NY
    #     Booking Holdings subsidiary. Entry level. Bangkok relocation.
    #     DA Bangkok-based at Agoda: ~$30k-50k USD equiv for Bangkok → EUR: 27600-46000
    48: (2005, "Singapore, Singapore", "5001-10000 employees",
         "E-commerce & Retail", "5B-10B", "Subsidiary", 3.9,
         27600, 46000),

    # 49: Book of the Month - Data Analyst, Supply Chain - New York, NY
    #     US DTC book subscription. Entry level. $75k-110k USD stated.
    #     $75k-110k USD → EUR: 69000-101200
    49: (2015, "New York, USA", "51-200 employees",
         "E-commerce & Retail", "10M-50M", "Private Company", 3.8,
         69000, 101200),
}


def aplicar_lote_018():
    archivo = "lotes_gpt/lote_018_de_021.csv"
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
    print("=== LOTE 18 DE 21 COMPLETADO ===")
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
    aplicar_lote_018()
