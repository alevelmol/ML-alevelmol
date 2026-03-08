"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 14 de 21.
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
    # 0: Voltrac - Data Scientist - Paterna, Valencia, Spain
    #    Startup founded 2024, 9M funding, autonomous electric tractors
    #    Associate level, fulltime. Startup -20%. Spain base.
    #    Data Scientist Spain base ~40k-60k, associate level. Startup with good funding.
    0: (2024, "Paterna, Spain", "11-50 employees",
        "Manufacturing", "1M-10M", "Startup", "N/A",
        40000, 60000),

    # 1: Dow Jones - Lead Data Scientist - Barcelona, Spain
    #    News Corp subsidiary. Lead +60%. Large company.
    #    Lead DS Barcelona: base 50k * 1.6 = 80k-110k
    1: (1882, "New York, USA", "5001-10000 employees",
        "Media & Entertainment", "1B-5B", "Subsidiary", 3.9,
        80000, 110000),

    # 2: Lucentra Group - Data Analysis Internship - Zaragoza, Spain
    #    1-year paid internship. Small/unknown company.
    #    Internship Zaragoza: 8k-12k EUR/year
    2: ("N/A", "Zaragoza, Spain", "11-50 employees",
        "Consulting & Professional Services", "<1M", "Private Company", "N/A",
        8000, 12000),

    # 3: Crossing Hurdles - Media Specialist $35/hr Remote - contract
    #    Desc says $30-35/hr. Contract/part-time, remote. associate.
    #    USD 30-35/hr * 2080h = 62k-73k * 0.92 = 57k-67k EUR annualized
    #    But likely part-time project-based, keep hourly converted annualized
    3: ("N/A", "N/A", "1-10 employees",
        "Consulting & Professional Services", "<1M", "Private Company", "N/A",
        57000, 67000),

    # 4: Fever - Operations Analyst - Madrid, Spain
    #    Global entertainment tech scale-up (unicorn). Entry level.
    #    Entry level Madrid: base ~28k-35k. Unicorn +20% => 28k-38k
    4: (2014, "Madrid, Spain", "1001-5000 employees",
        "Media & Entertainment", "100M-500M", "Private Company", 3.8,
        28000, 38000),

    # 5: Procter & Gamble España - Data Engineer internship - Madrid, Spain
    #    Major FMCG company. Internship (not applicable level).
    #    P&G intern Spain: 12k-18k EUR
    5: (1837, "Cincinnati, USA", "10001+ employees",
        "Manufacturing", "10B+", "Public Company", 3.9,
        12000, 18000),

    # 6: LUCE IT - Data Specialist / Analyst - Madrid, Spain
    #    Spanish IT consulting (~200 emp). Mid-senior. AWS, Python, SQL.
    #    Mid-senior Data Analyst Madrid: 35k-50k
    6: (2008, "Madrid, Spain", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", 3.5,
        35000, 50000),

    # 7: DXC Technology - Data Engineer - Barcelona, Spain
    #    Major IT services. Associate level. Airflow, Snowflake, Power BI.
    #    Associate DE Barcelona: 32k-45k
    7: (2017, "Ashburn, USA", "10001+ employees",
        "Information Technology", "10B+", "Public Company", 3.4,
        32000, 45000),

    # 8: Hays - Data Engineer - No location (Spain implied)
    #    Recruiting company posting for client. Mid-senior, Azure, Spark, Power BI.
    #    Senior DE Spain: 40k-55k
    8: (1968, "London, UK", "10001+ employees",
        "Consulting & Professional Services", "5B-10B", "Public Company", 3.7,
        40000, 55000),

    # 9: Actium Digital - BI Specialist - Lleida, Spain
    #    Small/mid IT consulting. Entry level. Power BI, DAX, SQL.
    #    Entry level BI Lleida (smaller city -10%): 24k-32k
    9: ("N/A", "Lleida, Spain", "51-200 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        24000, 32000),

    # 10: Scalian Spain - Data Engineer - Cornellà de Llobregat, Barcelona area
    #     French IT consulting. Associate level. SQL, ETL, Vertica, SAS.
    #     Associate DE Barcelona area: 30k-42k
    10: (1989, "Toulouse, France", "5001-10000 employees",
         "Consulting & Professional Services", "500M-1B", "Subsidiary", 3.5,
         30000, 42000),

    # 11: Scalian - Data Analyst - No location (Spain)
    #     Same parent company. Mid-senior. SQL, SAS, UAT. 5+ yrs exp.
    #     Mid-senior DA Spain: 35k-48k
    11: (1989, "Toulouse, France", "5001-10000 employees",
         "Consulting & Professional Services", "500M-1B", "Subsidiary", 3.5,
         35000, 48000),

    # 12: Seresco - AUTOCANDIDATURA (open application) - Oviedo, Spain
    #     Spanish IT services company, 40+ yrs. Not applicable level.
    #     General IT Oviedo (smaller city): 25k-38k
    12: (1969, "Oviedo, Spain", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.5,
         25000, 38000),

    # 13: Ayesa - Data Scientist Data & Analytics - Madrid, Spain
    #     Large Spanish engineering/IT consulting. Mid-senior. Python, Spark, SQL, AWS.
    #     Mid-senior DS Madrid: 38k-55k
    13: (1966, "Seville, Spain", "5001-10000 employees",
         "Consulting & Professional Services", "500M-1B", "Private Company", 3.4,
         38000, 55000),

    # 14: Zurich Insurance - Data Scientist Intern - Barcelona, Spain
    #     Major global insurer. Part-time internship, 30h/week.
    #     Intern Barcelona part-time: 10k-15k EUR
    14: (1872, "Zurich, Switzerland", "10001+ employees",
         "Finance & Banking", "10B+", "Public Company", 3.9,
         10000, 15000),

    # 15: CDS (HPE company) - Data Analyst - Madrid, Spain
    #     Subsidiary of HPE. Associate. Excel, Power BI. 2+ yrs.
    #     Associate DA Madrid at HPE subsidiary: 28000-36000
    15: (2017, "Houston, USA", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.8,
         28000, 36000),

    # 16: Grupo Pérez Moreno - Analista de Datos - Canary Islands, Spain
    #     Local business group, 55+ years. Entry level. SQL, ETL, Power BI.
    #     Entry level Canary Islands: 22k-30k
    16: (1969, "Las Palmas, Spain", "201-500 employees",
         "Manufacturing", "50M-100M", "Private Company", "N/A",
         22000, 30000),

    # 17: ALTEN Spain - Analista Digital - Madrid, Spain
    #     Large French engineering consulting. 337M€ Spain. Associate. GA4, BigQuery.
    #     Associate digital analyst Madrid: 28k-38k
    17: (1988, "Boulogne-Billancourt, France", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.5,
         28000, 38000),

    # 18: MIGx AG - Data Engineer - Barcelona, Spain
    #     Swiss consulting for healthcare/life sciences. Mid-senior. Databricks, dbt, PySpark.
    #     Mid-senior DE Barcelona, niche consulting: 45k-65k
    18: ("N/A", "Zurich, Switzerland", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         45000, 65000),

    # 19: European Investment Bank (EIB) - Mandate Officer Reporting & Data Analysis - Luxembourg
    #     EU institution. Temporary grade 4/5. Technically based Luxembourg.
    #     EIB Luxembourg grade 4/5: 50k-70k EUR
    19: (1958, "Luxembourg, Luxembourg", "5001-10000 employees",
         "Finance & Banking", "N/A", "Government", 4.0,
         50000, 70000),

    # 20: Capitole - Azure Data Engineer - Remote Spain
    #     Spanish IT consulting, 900+ professionals. Associate. Azure, Databricks, SQL.
    #     Associate/Senior DE Spain remote: 35k-50k
    20: (2010, "Madrid, Spain", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.5,
         35000, 50000),

    # 21: Agoda - Senior Data Analyst Marketing Analytics - Bangkok (relocation)
    #     Booking Holdings subsidiary. Mid-senior. Bangkok-based.
    #     Senior DA Bangkok: ~30k-50k EUR (Thai market)
    21: (2005, "Bangkok, Thailand", "5001-10000 employees",
         "E-commerce & Retail", "1B-5B", "Subsidiary", 3.8,
         30000, 50000),

    # 22: BettingJobs - Senior Data Insight Analyst - Madrid, Spain
    #     Recruitment for gambling operator. Mid-senior. Python/R, Power BI, SQL.
    #     Senior DA Madrid gambling sector +25%: 40k-55k
    22: ("N/A", "London, UK", "11-50 employees",
         "Media & Entertainment", "1M-10M", "Private Company", "N/A",
         40000, 55000),

    # 23: Exceltic - Beca Analista de datos - Madrid, Spain
    #     IT consulting, 500+ emp. Paid internship. Power BI, Excel.
    #     Internship Madrid: 8k-14k EUR
    23: ("N/A", "Madrid, Spain", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", "N/A",
         8000, 14000),

    # 24: Vocento - Analista/Ingeniero Analítica Avanzada - Madrid, Spain
    #     Spanish media group. Mid-senior. Python, SQL, PySpark, GCP, AWS.
    #     Mid-senior analytics engineer Madrid media: 38k-52k
    24: (2001, "Madrid, Spain", "1001-5000 employees",
         "Media & Entertainment", "100M-500M", "Public Company", 3.3,
         38000, 52000),

    # 25: Grid Dynamics - Data Analyst with Spanish - Málaga, Spain
    #     NASDAQ:GDYN, Silicon Valley HQ. Contract, mid-senior. Python, LLM.
    #     Mid-senior DA Málaga for NASDAQ company: 38k-52k
    25: (2006, "San Jose, USA", "1001-5000 employees",
         "Information Technology", "100M-500M", "Public Company", 3.9,
         38000, 52000),

    # 26: Sandoz Iberia - Bio Commercial Operations Trainee - Madrid, Spain
    #     Sandoz (ex-Novartis generics). Internship 12 months. Python, SQL, Power BI.
    #     Pharma trainee Madrid: 15k-22k EUR
    26: (2023, "Basel, Switzerland", "10001+ employees",
         "Pharmaceutical & Biotechnology", "5B-10B", "Public Company", 3.7,
         15000, 22000),

    # 27: NTT DATA Europe & Latam - Analista de datos - Madrid, Spain
    #     Top IT services, 20k+ Spain. Associate. Python/R, SQL, Power BI.
    #     Associate DA Madrid at NTT DATA: 28k-38k
    27: (1988, "Tokyo, Japan", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.7,
         28000, 38000),

    # 28: mAbxience - Process Data Analyst - León, Spain
    #     Biosimilar company (Insud Pharma group). Associate. Python, R, statistics.
    #     Associate DA León (smaller city): 26k-36k
    28: (2009, "Madrid, Spain", "501-1000 employees",
         "Pharmaceutical & Biotechnology", "100M-500M", "Subsidiary", "N/A",
         26000, 36000),

    # 29: NTT DATA Europe & Latam - Científico/a de Datos en Salud - Seville, Spain
    #     NTT DATA Health division. Mid-senior. Python, SQL, NLP, Spark.
    #     Mid-senior DS Seville: 32k-48k
    29: (1988, "Tokyo, Japan", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.7,
         32000, 48000),

    # 30: NTT DATA Europe & Latam - Consultor Senior DS Business Analytics - Madrid
    #     NTT DATA, insurance sector. Mid-senior. Python/R, SQL, Spark, Tableau.
    #     Mid-senior senior consultant DS Madrid: 38k-55k
    30: (1988, "Tokyo, Japan", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.7,
         38000, 55000),

    # 31: Lognext - Data Engineer (Snowflake) - No location (Spain)
    #     Small IT consulting, 18+ years. Mid-senior. Snowflake, SQL, Power BI.
    #     Mid-senior DE Spain: 35k-50k
    31: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         35000, 50000),

    # 32: Garaje de ideas | Groupe EDG - Data Analyst - Madrid, Spain
    #     Digital agency. Associate. SQL, Snowflake, Power BI. 1-3 yrs.
    #     Associate DA Madrid small agency: 25k-34k
    32: ("N/A", "Madrid, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         25000, 34000),

    # 33: h&k Smart Tech - Functional Analyst Power BI Mid - Remote Spain
    #     Microsoft consulting partner, 200+ professionals. Associate. Power BI, DAX, SQL.
    #     Associate BI analyst Spain remote: 30k-40k
    33: ("N/A", "N/A", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         30000, 40000),

    # 34: ALTEN Spain - Data Analyst - Madrid, Spain
    #     Same large consulting. Associate. GA4, PySpark, Python, A/B testing.
    #     Associate DA Madrid at ALTEN: 28k-38k
    34: (1988, "Boulogne-Billancourt, France", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.5,
         28000, 38000),

    # 35: Hisdesat - Ingeniería de Datos - Hoyo de Manzanares, Madrid area
    #     Spanish satellite/space company. Associate. Python, TensorFlow, Docker, cloud.
    #     Associate Data Eng Madrid area, space sector: 35k-48k
    35: (2005, "Madrid, Spain", "201-500 employees",
         "Aerospace & Defense", "50M-100M", "Public Company", "N/A",
         35000, 48000),

    # 36: Digi Spain Telecom - Analista de datos (Python) - Madrid, Spain
    #     Romanian telecom in Spain, 9000+ jobs. Mid-senior. Python, Qlik.
    #     Mid-senior DA Madrid telecom: 32k-42k
    36: (1998, "Bucharest, Romania", "10001+ employees",
         "Telecommunications", "1B-5B", "Subsidiary", 3.3,
         32000, 42000),

    # 37: International SOS - Data Analyst (Israel) - relocated to Israel
    #     Global medical/security services. Associate. SQL, Excel.
    #     Associate DA in Israel: 35k-50k EUR
    37: (1985, "London, UK", "10001+ employees",
         "Healthcare", "1B-5B", "Private Company", 3.5,
         35000, 50000),

    # 38: AxesInMotion (Gamigo Group) - Speculative Application - Seville, Spain
    #     Video game studio. Entry level. General application.
    #     Entry level game dev Seville: 20k-28k
    38: (2014, "Seville, Spain", "51-200 employees",
         "Media & Entertainment", "1M-10M", "Subsidiary", "N/A",
         20000, 28000),

    # 39: Urbaser - Analista de datos - Madrid, Spain
    #     Global environmental services, 50k+ employees. Not applicable level.
    #     DA Madrid environmental services: 28k-36k
    39: (1990, "Madrid, Spain", "10001+ employees",
         "Energy & Utilities", "1B-5B", "Private Company", 3.2,
         28000, 36000),

    # 40: SKELAR - Data Analyst Leaply - No location (remote likely)
    #     Venture builder, e-commerce startup. Mid-senior. SQL, Tableau, ads data.
    #     Mid-senior DA startup: 32k-48k
    40: ("N/A", "N/A", "11-50 employees",
         "E-commerce & Retail", "<1M", "Startup", "N/A",
         32000, 48000),

    # 41: Grupo Planeta - Analista de Datos - L'Hospitalet, Barcelona area
    #     Major Spanish media/publishing group. Entry level. Excel, Power BI, ETL.
    #     Entry level DA Barcelona: 24k-32k
    41: (1949, "Barcelona, Spain", "10001+ employees",
         "Media & Entertainment", "1B-5B", "Private Company", 3.4,
         24000, 32000),

    # 42: Sesame HR - Product Data Analyst - No location (Spain)
    #     HR SaaS platform. Mid-senior. SQL, Amplitude, GA4, A/B testing.
    #     Mid-senior Product DA Spain SaaS: 35k-50k
    42: (2015, "Valencia, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.8,
         35000, 50000),

    # 43: Kidde Global Solutions (Carrier) - DA & Marketing Specialist - Barcelona
    #     Part of Carrier Group. Entry level. SQL, Power BI, Python.
    #     Entry level DA Barcelona large corp: 26k-35k
    43: (1917, "Mebane, USA", "10001+ employees",
         "Manufacturing", "10B+", "Subsidiary", 3.8,
         26000, 35000),

    # 44: ToBeIT - Data Analyst - Pozuelo de Alarcón, Madrid
    #     Small IT consulting. Not applicable. Power BI, SQL, Excel/VBA.
    #     DA Madrid IT consulting: 25k-35k
    44: ("N/A", "Madrid, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         25000, 35000),

    # 45: Bitfinex - Data Analyst Growth 100% Remote EUR - No location
    #     Major crypto exchange. Not applicable level. SQL, GA4, Looker.
    #     DA remote crypto: 40k-55k EUR
    45: (2012, "Hong Kong, China", "201-500 employees",
         "Finance & Banking", "500M-1B", "Private Company", 3.2,
         40000, 55000),

    # 46: Marfeel - Data Insights Specialist - No location (Barcelona HQ)
    #     SaaS for publishers. Mid-senior. SQL, Excel, LLMs. 4+ yrs.
    #     Mid-senior insights specialist Barcelona SaaS: 40k-58k
    46: (2011, "Barcelona, Spain", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", 3.8,
         40000, 58000),

    # 47: TechDelivery - Data Scientist R&I - Barcelona, Spain
    #     IT staffing/consulting. Entry level. Python, SQL, GenAI, LLMs.
    #     Entry level DS Barcelona consulting: 26k-36k
    47: ("N/A", "Barcelona, Spain", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         26000, 36000),

    # 48: BairesDev - Data Analytics Lead Remote - Madrid, Spain
    #     Large Latam remote outsourcing company. Mid-senior/Lead. 7+ yrs. SQL.
    #     Lead DA remote (BairesDev pays well for Latam but norm for EU): 45k-65k
    48: (2009, "San Francisco, USA", "5001-10000 employees",
         "Information Technology", "500M-1B", "Private Company", 3.5,
         45000, 65000),

    # 49: Veeva Systems - Data Analyst - Remote Spain
    #     NYSE: VEEV, $2B+ rev, life sciences SaaS. Mid-senior. SQL, Python, AWS.
    #     Mid-senior DA remote Veeva: 45k-65k EUR (public company, PBC)
    49: (2007, "Pleasanton, USA", "5001-10000 employees",
         "Information Technology", "1B-5B", "Public Company", 4.2,
         45000, 65000),
}


def aplicar_lote_014():
    archivo = "lotes_gpt/lote_014_de_021.csv"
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
    print("=== LOTE 14 DE 21 COMPLETADO ===")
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
    aplicar_lote_014()
