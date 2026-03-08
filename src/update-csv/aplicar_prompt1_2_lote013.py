"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 13 de 21.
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
    # 0: Agilent Technologies - Data Analyst/Data Scientist M/F/D - Massachusetts, US
    #    Founded 1999 (HP spin-off), life science/biotech instrumentation
    #    Desc: $96k-$115k USD → *0.92 = 88,320-105,800 EUR
    0: (1999, "Santa Clara, USA", "10001+ employees",
        "Pharmaceutical & Biotechnology", "5B-10B", "Public Company", 4.0,
        88000, 106000),

    # 1: Bright Vision Technologies - Data Analyst - Phoenix, AZ
    #    Small unknown IT/staffing company. Mid-senior, 3-5+ yrs
    #    USD 70k-90k * 0.92 = 64k-83k EUR
    1: ("N/A", "N/A", "11-50 employees",
        "Information Technology", "<1M", "Private Company", "N/A",
        64000, 83000),

    # 2: Foot Locker - Sr. Data Analyst - New York, US
    #    Global footwear/retail chain. Desc: $70k-$115k
    #    USD * 0.92 = 64,400-105,800 EUR
    2: (1974, "New York, USA", "10001+ employees",
        "E-commerce & Retail", "5B-10B", "Public Company", 3.5,
        64000, 106000),

    # 3: TekVizor - Senior Data Analyst (Healthcare) - NYC area
    #    Small staffing/recruiting firm. Desc: $110-120k + bonus
    #    USD 110k-120k * 0.92 = 101k-110k EUR
    3: ("N/A", "N/A", "11-50 employees",
        "Healthcare", "<1M", "Private Company", "N/A",
        101000, 110000),

    # 4: University of California, San Francisco - Data Analyst - San Francisco, CA
    #    Major public research university. Hourly: $34.48-$74.04
    #    Annualized lower range for 1yr exp role: USD 72k-95k * 0.92 = 66k-87k EUR
    4: (1864, "San Francisco, USA", "10001+ employees",
        "Education", "5B-10B", "Government", 4.0,
        66000, 87000),

    # 5: DHL Supply Chain - Business Data Analyst I - Whiteland, IN
    #    Subsidiary of Deutsche Post DHL. Desc: $70k-$115k
    #    USD * 0.92 = 64k-106k EUR
    5: (1969, "Bonn, Germany", "10001+ employees",
        "Transportation & Logistics", "10B+", "Subsidiary", 3.7,
        64000, 106000),

    # 6: Hearst Magazines - Data Analyst, Social Media & Video - New York, NY
    #    Subsidiary of Hearst Corp. Desc: $66k-$80k
    #    USD * 0.92 = 61k-74k EUR
    6: (1887, "New York, USA", "10001+ employees",
        "Media & Entertainment", "10B+", "Private Company", 3.8,
        61000, 74000),

    # 7: Constructor - Data Analyst (Remote) - no location
    #    E-commerce search AI startup, founded 2019. Desc: $80k-$120k
    #    USD * 0.92 = 74k-110k EUR
    7: (2019, "San Francisco, USA", "51-200 employees",
        "Information Technology", "10M-50M", "Private Company", "N/A",
        74000, 110000),

    # 8: KPMG España - Financial Data Analyst - A Coruña, Galicia, Spain
    #    Big4 consulting. Mid-senior, 3+ yrs. Spain, smaller city.
    #    Spain Big4 mid-senior DA in small city: 33k-45k EUR
    8: (1987, "Amstelveen, Netherlands", "10001+ employees",
        "Consulting & Professional Services", "10B+", "Partnership", 3.6,
        33000, 45000),

    # 9: Mindrift - Freelance Data Science Engineer - no location
    #    AI training data platform startup. Part-time freelance.
    #    Up to $34/hr. FTE: ~$25-34/hr * 2080 = $52k-71k * 0.92 = 48k-65k EUR
    9: ("N/A", "N/A", "51-200 employees",
        "Information Technology", "1M-10M", "Startup", "N/A",
        48000, 65000),

    # 10: Preply - Senior Data Analyst - CEO Office - Barcelona, Spain
    #     Unicorn edtech ($150M Series D). 5+ yrs exp. CEO Office.
    #     Barcelona senior DA at unicorn: 55k-75k EUR
    10: (2012, "Barcelona, Spain", "501-1000 employees",
         "Education", "50M-100M", "Private Company", 3.8,
         55000, 75000),

    # 11: Ayesa - Consultor/a PySpark y QuickSight - Madrid, Spain
    #     Spanish engineering/IT consulting multinational. Mid-senior.
    #     Madrid PySpark consultant: 38k-52k EUR
    11: (1966, "Seville, Spain", "5001-10000 employees",
         "Consulting & Professional Services", "500M-1B", "Private Company", 3.3,
         38000, 52000),

    # 12: Aubay Spain - Ingeniero/a de Datos 100% remoto - Madrid, Spain
    #     French IT consulting, Euronext listed. 7,500 employees.
    #     Entry level data engineer in Spain: 25k-33k EUR
    12: (1997, "Paris, France", "5001-10000 employees",
         "Information Technology", "100M-500M", "Public Company", 3.5,
         25000, 33000),

    # 13: Qualentum - #BecaDescubre (internship at Redeia) - Madrid, Spain
    #     Training/talent company. Internship: 1,000€/month
    #     Annualized: 12,000 EUR
    13: ("N/A", "Madrid, Spain", "51-200 employees",
         "Education", "1M-10M", "Private Company", "N/A",
         10000, 12000),

    # 14: Remynd - Data Analyst - Madrid, Spain
    #     Small Data/AI consulting, Paris and Madrid. Mid-senior, 3+ yrs.
    #     Madrid mid-senior DA at small consulting: 35k-48k EUR
    14: ("N/A", "Paris, France", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         35000, 48000),

    # 15: Rover.com - Lead Data Analyst - Product Analytics - Barcelona, Spain
    #     Pet services marketplace, public (ROVR). 6+ yrs exp, Lead.
    #     Barcelona Lead DA at US tech company: 55k-75k EUR
    15: (2011, "Seattle, USA", "501-1000 employees",
         "E-commerce & Retail", "100M-500M", "Public Company", 4.0,
         55000, 75000),

    # 16: Veepee - Data Analyst - no location (likely Paris, France)
    #     French flash sales e-commerce. Associate level, 4+ yrs.
    #     Paris associate DA: 40k-55k EUR
    16: (2001, "Paris, France", "5001-10000 employees",
         "E-commerce & Retail", "1B-5B", "Private Company", 3.4,
         40000, 55000),

    # 17: EscapadaRural - Analista de datos End to End - Barcelona, Spain
    #     Spanish rural tourism platform, ~18 yrs old. 3 yrs exp.
    #     Barcelona junior-mid DA at small company: 32k-42k EUR
    17: (2007, "Barcelona, Spain", "11-50 employees",
         "E-commerce & Retail", "1M-10M", "Private Company", "N/A",
         32000, 42000),

    # 18: NatureRe Capital AG - Sustainability Analyst - Valencia, Spain
    #     Swiss carbon/sustainability startup. Internship 6-12 months.
    #     Spain internship: 10k-18k EUR
    18: ("N/A", "Zurich, Switzerland", "11-50 employees",
         "Energy & Utilities", "<1M", "Startup", "N/A",
         10000, 18000),

    # 19: VISEO IBERIA - Power BI Developer / Business Analyst - Madrid, Spain
    #     French IT consulting. Mid-senior.
    #     Madrid mid-senior Power BI developer: 35k-50k EUR
    19: (1999, "Paris, France", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.5,
         35000, 50000),

    # 20: IRIUM - Data Engineer Python - no location (Spain, remote)
    #     Spanish IT consulting. Desc: "hasta 38k"
    #     Salary: 30k-38k EUR
    20: ("N/A", "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         30000, 38000),

    # 21: E-Frontiers - Marketing Data Engineer - Madrid, Spain
    #     Irish IT recruitment (role for British fintech client).
    #     Desc: "Salario: 65-95K" EUR
    21: (2004, "Dublin, Ireland", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         65000, 95000),

    # 22: NatureRe Capital AG - Sustainability Analyst - Seville, Spain
    #     Same as #18, duplicate posting for different location.
    #     Spain internship: 10k-18k EUR
    22: ("N/A", "Zurich, Switzerland", "11-50 employees",
         "Energy & Utilities", "<1M", "Startup", "N/A",
         10000, 18000),

    # 23: Biwares - Microsoft Power BI Sr - no location (Spain, remote)
    #     Small IT consulting company. Senior PBI, 3+ yrs.
    #     Spain senior Power BI: 35k-48k EUR
    23: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         35000, 48000),

    # 24: Kube Group - CRM Data Analyst - Junior - Barcelona, Spain
    #     French IT staffing/consulting, ~20 yrs. Junior role.
    #     Barcelona junior CRM analyst: 25k-32k EUR
    24: ("N/A", "Paris, France", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         25000, 32000),

    # 25: UNICEF - Consultancy: Junior Data Analyst - Valencia, Spain
    #     UN agency, entry level consultancy, remote.
    #     Junior DA consultant at UNICEF: 35k-50k EUR
    25: (1946, "New York, USA", "10001+ employees",
         "Government & Public Sector", "5B-10B", "Non-Profit", 4.0,
         35000, 50000),

    # 26: IRIUM - REGULATORY REPORTING DATA ANALYST – CAPITAL - Spain
    #     Same company as #20. Desc: "Banda salarial: 20-40K"
    #     Salary: 25k-40k EUR
    26: ("N/A", "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         25000, 40000),

    # 27: Codere - Data Engineer - Alcobendas, Madrid, Spain
    #     Spanish gaming/entertainment multinational. 10,000+ employees.
    #     Associate level, 5+ yrs exp, Azure/PySpark: 38k-50k EUR
    27: (1980, "Alcobendas, Spain", "10001+ employees",
         "Media & Entertainment", "500M-1B", "Public Company", 3.0,
         38000, 50000),

    # 28: Excelia - Data Lead - no location (likely Spain)
    #     Small multinational IT consulting, 25+ yrs. Mid-senior.
    #     Spain Data Lead, 3-4 yrs: 35k-48k EUR
    28: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         35000, 48000),

    # 29: Inetum - Data Analyst - Madrid, Spain
    #     European digital services, 28k consultants, €2.5B revenue.
    #     Mid-senior DA in Madrid, banking sector: 32k-45k EUR
    29: (1968, "Paris, France", "10001+ employees",
         "Information Technology", "1B-5B", "Private Company", 3.3,
         32000, 45000),

    # 30: Siemens - Senior Data Analyst (f/m/d) - Valencia, Spain
    #     Global engineering/manufacturing giant.
    #     Senior DA in Valencia, Spain: 45k-60k EUR
    30: (1847, "Munich, Germany", "10001+ employees",
         "Manufacturing", "10B+", "Public Company", 4.0,
         45000, 60000),

    # 31: Between Technology - Power BI - Remoto - Barcelona, Spain
    #     Spanish IT consulting/outsourcing. 4+ yrs exp.
    #     Spain Power BI developer: 35k-48k EUR
    31: (2015, "Barcelona, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         35000, 48000),

    # 32: Stayforlong - Data Engineer - Barcelona, Spain
    #     Barcelona travel tech startup, 100+ people, founded 2015.
    #     Mid-senior Data Engineer in Barcelona: 35k-48k EUR
    32: (2015, "Barcelona, Spain", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         35000, 48000),

    # 33: Ormco (Envista) - Data Analyst - Madrid, Spain
    #     Subsidiary of Envista Holdings (NYSE). Medical orthodontics.
    #     Entry/junior DA in Madrid: 28k-38k EUR
    33: (1960, "Brea, USA", "1001-5000 employees",
         "Healthcare", "1B-5B", "Subsidiary", 3.5,
         28000, 38000),

    # 34: Agrupa Global Talent - Data Analyst (Power BI) - Barcelona, Spain
    #     Recruitment firm (actual client: Catalan cultural org).
    #     Mid-senior DA in Barcelona, cultural sector: 30k-40k EUR
    34: ("N/A", "Barcelona, Spain", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         30000, 40000),

    # 35: Universidad Europea - Técnico/a analista de datos académicos - Madrid
    #     Private university (Permira). Associate level, 2 yrs exp.
    #     Madrid academic data analyst: 28k-37k EUR
    35: (1995, "Madrid, Spain", "1001-5000 employees",
         "Education", "100M-500M", "Private Company", 3.3,
         28000, 37000),

    # 36: Logicalis Spain - Data Scientist / IA Engineer - Spain (remote)
    #     International IT solutions (Datatec subsidiary). 3+ yrs DS/AI.
    #     Spain DS/AI Engineer: 38k-52k EUR
    36: (1997, "London, UK", "5001-10000 employees",
         "Information Technology", "1B-5B", "Subsidiary", 3.4,
         38000, 52000),

    # 37: SPHERAG - Ingeniero de datos - Zaragoza, Spain
    #     IoT/AgTech startup, 50+ countries but small. 4+ yrs exp.
    #     Zaragoza Data Engineer: 30k-40k EUR
    37: ("N/A", "Zaragoza, Spain", "11-50 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         30000, 40000),

    # 38: Capitole - Data KPI Analyst - Pozuelo de Alarcón, Madrid, Spain
    #     Spanish IT consulting. Mid-senior, hybrid Madrid.
    #     Madrid mid-senior KPI analyst: 35k-48k EUR
    38: ("N/A", "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.5,
         35000, 48000),

    # 39: CDS, an HPE company - Intern Data Analyst (Becario) - Barcelona
    #     HPE subsidiary. Internship, 4-5 hrs/day.
    #     Barcelona internship: 8k-12k EUR
    39: (2015, "Houston, USA", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.8,
         8000, 12000),

    # 40: Hays - Senior Digital Data Analyst - 50K - Madrid, Spain
    #     Major recruitment company (actual client: digital leader Spain).
    #     Desc: "45K-53K". Salary: 45k-53k EUR
    40: (1968, "London, UK", "10001+ employees",
         "Consulting & Professional Services", "5B-10B", "Public Company", 3.8,
         45000, 53000),

    # 41: Finerge - Energy Management Data Analyst - Madrid, Spain
    #     Portuguese renewable energy IPP. 5+ yrs exp, mid-senior.
    #     Madrid energy data analyst: 45k-65k EUR
    41: ("N/A", "Porto, Portugal", "201-500 employees",
         "Energy & Utilities", "100M-500M", "Private Company", "N/A",
         45000, 65000),

    # 42: Quantum One - Data Engineer (Remote) - Barcelona, Spain
    #     UAE AI consulting startup. Mid-senior, 2-3+ yrs.
    #     Remote DE for UAE firm from Spain: 40k-55k EUR
    42: ("N/A", "Dubai, UAE", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         40000, 55000),

    # 43: NatureRe Capital AG - Sustainability Analyst - Madrid, Spain
    #     Same company as #18 and #22. Internship.
    43: ("N/A", "Zurich, Switzerland", "11-50 employees",
         "Energy & Utilities", "<1M", "Startup", "N/A",
         10000, 18000),

    # 44: Exclusive Networks - Data Analyst - Madrid, Spain
    #     French cybersecurity VAD, Euronext listed. Entry level, 3+ yrs.
    #     Madrid DA at cybersecurity company: 35k-48k EUR
    44: (2003, "Paris, France", "1001-5000 employees",
         "Information Technology", "1B-5B", "Public Company", 3.7,
         35000, 48000),

    # 45: Zurich Insurance (Sabadell Zurich JV) - Analista de Datos y Reporting - Barcelona
    #     JV Sabadell+Zurich, ~300 employees. Mid-senior, 3+ yrs.
    #     Barcelona insurance data analyst: 35k-48k EUR
    45: (1872, "Zurich, Switzerland", "10001+ employees",
         "Finance & Banking", "10B+", "Subsidiary", 4.0,
         35000, 48000),

    # 46: Revolut - Data Analyst (Engineer) - no location (likely Spain/Barcelona)
    #     Major fintech unicorn, 70M+ customers. Mid-senior, 5+ yrs.
    #     Fintech unicorn DA (Spain office): 55k-75k EUR
    46: (2015, "London, UK", "10001+ employees",
         "Finance & Banking", "1B-5B", "Private Company", 3.8,
         55000, 75000),

    # 47: SDG Group España - Data Analyst - Logroño, Spain
    #     Spanish/Italian data consulting. Entry level, recent grad.
    #     Logroño entry DA: 22k-30k EUR
    47: (1994, "Milan, Italy", "501-1000 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
         22000, 30000),

    # 48: El Corte Inglés - Experto de dominio de datos - Madrid, Spain
    #     Major Spanish retail chain. Associate, 1-3 yrs exp.
    #     Madrid data domain expert at large retail: 28k-38k EUR
    48: (1940, "Madrid, Spain", "10001+ employees",
         "E-commerce & Retail", "10B+", "Private Company", 3.3,
         28000, 38000),

    # 49: Col·legi Oficial de Metges de Barcelona - Tècnic Analista Junior - Barcelona/Madrid
    #     Barcelona Medical College, professional association. Entry, 2 yrs.
    #     Junior analyst at non-profit: 25k-32k EUR
    49: (1894, "Barcelona, Spain", "51-200 employees",
         "Healthcare", "1M-10M", "Non-Profit", "N/A",
         25000, 32000),
}


def aplicar_lote_013():
    archivo = "lotes_gpt/lote_013_de_021.csv"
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
    print("=== LOTE 13 DE 21 COMPLETADO ===")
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
    aplicar_lote_013()
