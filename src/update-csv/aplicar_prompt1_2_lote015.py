"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 15 de 21.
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
    # 0: TechDelivery - Data Analyst - Barcelona, Spain
    #    Small IT staffing/consulting. Entry level. Power BI, Azure, SQL.
    #    Entry level DA Barcelona: 24k-34k
    0: ("N/A", "Barcelona, Spain", "11-50 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        24000, 34000),

    # 1: Mitsui Chemicals Group - Analyst Autonomous Driving - Madrid, Spain
    #    Japanese chemical giant. Entry level but autonomous driving niche.
    #    Entry level analyst Madrid at large corp: 28k-38k
    1: (1955, "Tokyo, Japan", "10001+ employees",
        "Manufacturing", "10B+", "Public Company", 3.5,
        28000, 38000),

    # 2: Improving (Improving Metrics) - CRO y Analista Digital - Barcelona, Spain
    #    Small digital analytics consultancy. Mid-senior. CRO, Adobe Target, A/B testing.
    #    Mid-senior CRO analyst Barcelona: 35k-48k
    2: ("N/A", "Barcelona, Spain", "11-50 employees",
        "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
        35000, 48000),

    # 3: Between Technology - Data Analyst (Retail Media-Marketing) - Madrid, Spain
    #    Spanish IT consulting, 2000+ emp. Not applicable level. SQL, Snowflake, Python.
    #    DA Madrid at Between: 30k-42k
    3: (2005, "Barcelona, Spain", "1001-5000 employees",
        "Information Technology", "100M-500M", "Private Company", 3.4,
        30000, 42000),

    # 4: Ardanis - BI Specialist - No location (Spain/EU implied)
    #    Irish IT consulting, mid-size. Mid-senior. Power BI, Tableau, SQL, ETL, Looker.
    #    Mid-senior BI specialist: 40k-55k
    4: (2010, "Dublin, Ireland", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", "N/A",
        40000, 55000),

    # 5: Between Technology - Business Intelligence Data Analyst (Power BI) - Sant Cugat, Spain
    #    Same Between Technology. Not applicable. Power BI, SQL, DAX. 2+ yrs.
    #    BI DA Sant Cugat: 28k-38k
    5: (2005, "Barcelona, Spain", "1001-5000 employees",
        "Information Technology", "100M-500M", "Private Company", 3.4,
        28000, 38000),

    # 6: TripleTen Indonesia - Data Analyst (Finance Department) - Madrid, Spain (remote)
    #    E-learning tech company. Entry level. Python, SQL, PySpark, Airflow, Tableau.
    #    Entry level financial DA remote Madrid at edtech: 28k-38k
    6: (2019, "Tel Aviv, Israel", "501-1000 employees",
        "Education", "50M-100M", "Private Company", 3.8,
        28000, 38000),

    # 7: Grupo Insur - Científico/a de Datos - Seville, Spain
    #    Spanish real estate group. Mid-senior. Power BI, Python, R, AI/ML.
    #    Mid-senior DS Seville, real estate: 35k-50k
    7: (1945, "Seville, Spain", "201-500 employees",
        "Real Estate", "100M-500M", "Public Company", 3.2,
        35000, 50000),

    # 8: Morson Talent - Data Engineer - No location (remote, contract)
    #    UK recruitment/staffing firm. Mid-senior. Python ETL, Airflow, JSON Schema.
    #    Mid-senior DE contract remote pharma: 45k-65k
    8: (1969, "Manchester, UK", "5001-10000 employees",
        "Consulting & Professional Services", "500M-1B", "Private Company", 3.4,
        45000, 65000),

    # 9: Swish Analytics - Data Engineer - EU - Barcelona, Spain (remote)
    #    US sports betting analytics startup. Entry level. Python, SQL, Airflow, AWS, K8s.
    #    Entry level DE remote at US sports tech (pays well): 50k-70k
    9: (2014, "San Francisco, USA", "51-200 employees",
        "Information Technology", "10M-50M", "Private Company", "N/A",
        50000, 70000),

    # 10: ITERIAM - Científico De Datos Senior - Valencia, Spain
    #     Small Spanish consulting. Mid-senior. Python, Azure, SQL, AWS, GCP, ML/DL.
    #     Senior DS Valencia: 42k-60k
    10: ("N/A", "Madrid, Spain", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         42000, 60000),

    # 11: Akkodis - Ingeniero de datos - Madrid, Spain
    #     Large global IT staffing (Adecco Group). Associate. Spark, Azure, SQL, Docker, K8s.
    #     Associate Data Eng Madrid at Akkodis (large company, GenAI/RAG role): 35k-50k
    11: (2022, "Zurich, Switzerland", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Subsidiary", 3.5,
         35000, 50000),

    # 12: h&k | Smart Tech. Human Touch - Data Scientist - No location (remote)
    #     Spanish IT consulting. Associate. Python, SQL, ML, Azure, MLOps.
    #     Associate DS remote: 35k-48k
    12: ("N/A", "N/A", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         35000, 48000),

    # 13: Dékuple España - Data Analyst Junior - Madrid, Spain
    #     French data marketing group (Dékuple). Mid-senior level listed but title says Junior.
    #     Junior DA Madrid: 22k-30k
    13: (2002, "Paris, France", "1001-5000 employees",
         "Information Technology", "100M-500M", "Public Company", 3.3,
         22000, 30000),

    # 14: Ryanair - Data Analyst – Oficinas Centrales - Seville, Spain
    #     Major European airline. Internship/training contract (formación).
    #     Intern/training Seville airline: 12k-18k
    14: (1984, "Dublin, Ireland", "10001+ employees",
         "Transportation & Logistics", "10B+", "Public Company", 3.2,
         12000, 18000),

    # 15: REBI - Analista de Datos Energéticos para Redes de Calor - San Sebastián de los Reyes
    #     Spanish biomass district heating company. Mid-senior. Energy data analysis.
    #     Mid-senior energy data analyst Madrid area: 32k-45k
    15: ("N/A", "Valladolid, Spain", "51-200 employees",
         "Energy & Utilities", "10M-50M", "Private Company", "N/A",
         32000, 45000),

    # 16: ACCIONA - Data Engineer - Madrid, Spain
    #     Large Spanish infrastructure/renewable energy group. Associate. Databricks, Python, SQL.
    #     Associate DE Madrid at ACCIONA (large): 32k-45k
    16: (1997, "Madrid, Spain", "10001+ employees",
         "Energy & Utilities", "5B-10B", "Public Company", 3.5,
         32000, 45000),

    # 17: INGENIEROJOB - Consultor de BI - Power BI - Martorell, Spain
    #     Recruitment platform posting for client. Mid-senior. Power BI, SQL.
    #     Mid-senior BI consultant Martorell (smaller, Seat/auto area): 28k-38k
    17: ("N/A", "Madrid, Spain", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         28000, 38000),

    # 18: Randstad Digital España - Data analyst (POWER BI) - Madrid, Spain
    #     Large Dutch recruitment/staffing. Associate. Power BI, SQL, Excel.
    #     Associate DA Madrid at Randstad: 26k-35k
    18: (1960, "Amsterdam, Netherlands", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Public Company", 3.6,
         26000, 35000),

    # 19: Between Technology - Data Analyst (Retail) - Madrid, Spain
    #     Same Between. Not applicable. SQL, Snowflake, Power BI. Hybrid.
    #     DA Madrid retail project: 28k-40k
    19: (2005, "Barcelona, Spain", "1001-5000 employees",
         "Information Technology", "100M-500M", "Private Company", 3.4,
         28000, 40000),

    # 20: Balance - Data Analyst - No location (remote, Madrid HQ implied)
    #     Unknown/small company in public health. Entry level.
    #     Entry level DA remote: 25k-35k
    20: ("N/A", "Madrid, Spain", "11-50 employees",
         "Healthcare", "1M-10M", "Private Company", "N/A",
         25000, 35000),

    # 21: Fundación ADEIT - Analista de datos - Valencia, Spain
    #     University foundation (UV). Entry level. Description says 37.374,58€.
    #     Entry level DA Valencia at foundation: fixed ~37k
    21: (1987, "Valencia, Spain", "51-200 employees",
         "Education", "1M-10M", "Non-Profit", "N/A",
         34000, 40000),

    # 22: HomeBuddy - Data Engineer - No location (remote)
    #     US home services tech company. Mid-senior. Fully remote.
    #     Mid-senior DE remote at US tech: 55k-75k
    22: (2020, "Wilmington, USA", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         55000, 75000),

    # 23: Joinrs - Junior Data Scientist - No location (Spain remote likely)
    #     Italian HR tech startup. Entry level. Python, ML.
    #     Junior DS at startup: 22k-28k
    23: (2020, "Milan, Italy", "11-50 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         22000, 28000),

    # 24: Barcelona Supercomputing Center (BSC) - Master Student Historical Food Recipe Analysis
    #     Public research center. Internship, part-time 20.5h/week.
    #     Intern BSC part-time: 10k-16k
    24: (2005, "Barcelona, Spain", "501-1000 employees",
         "Education", "100M-500M", "Government", 4.0,
         10000, 16000),

    # 25: Hays - Data Engineer - Fabric - No location (Spain)
    #     Recruitment posting for client. Associate. Microsoft Fabric, Azure, SQL.
    #     Associate/mid DE Spain: 35k-48k
    25: (1968, "London, UK", "10001+ employees",
         "Consulting & Professional Services", "5B-10B", "Public Company", 3.7,
         35000, 48000),

    # 26: Paradigma Digital - Data Analyst - No location (Madrid likely)
    #     Spanish digital consulting. Not applicable. SQL, Python, visualization.
    #     DA Madrid at Paradigma: 28k-40k
    26: (1996, "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.5,
         28000, 40000),

    # 27: Sngular - Senior Data Analyst - No location (Spain remote)
    #     Spanish tech consulting, 1000+ emp. Mid-senior. SQL, Python, BI.
    #     Senior DA Spain (Sngular): 38k-52k
    27: (2015, "Madrid, Spain", "1001-5000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.7,
         38000, 52000),

    # 28: Jobgether - BI Analyst (Remote from Spain) - No location (remote)
    #     Jobgether is a job platform posting for client. Entry level. BI tools.
    #     Entry level BI analyst remote from Spain: 28k-38k
    28: ("N/A", "Brussels, Belgium", "11-50 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         28000, 38000),

    # 29: Deel - Data Analyst, Sales - No location (remote)
    #     Global HR/payroll unicorn. Mid-senior. 5+ yrs. SQL, BI tools.
    #     Mid-senior DA remote at Deel (unicorn +20%): 45k-65k
    29: (2019, "San Francisco, USA", "5001-10000 employees",
         "Information Technology", "500M-1B", "Private Company", 4.0,
         45000, 65000),

    # 30: HBX Group - Competitiveness Analyst (Hybrid, Mallorca) - Mallorca
    #     Travel tech company (formerly Hotelbeds). Entry level. Analytics.
    #     Entry level analyst Mallorca, travel tech: 25k-35k
    30: (2001, "Palma de Mallorca, Spain", "1001-5000 employees",
         "E-commerce & Retail", "1B-5B", "Private Company", 3.5,
         25000, 35000),

    # 31: Esferize - Ingeniero/a DATOS, DataBricks, DataFactory - Madrid, Spain
    #     Spanish IT consulting. Mid-senior. Databricks, Azure Data Factory.
    #     Mid-senior DE Madrid: 38k-52k
    31: ("N/A", "Madrid, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         38000, 52000),

    # 32: Datavant - Data Engineer (Python) - Barcelona, Spain
    #     US health data tech company. Entry level. Python, cloud, data pipelines.
    #     Entry level DE Barcelona at US tech: 35k-50k
    32: (2017, "San Francisco, USA", "501-1000 employees",
         "Information Technology", "100M-500M", "Private Company", 3.8,
         35000, 50000),

    # 33: NEORIS - Ingeniero Datos - Madrid, Spain
    #     Mexican IT consulting (Cemex group). Mid-senior. Azure, Databricks, SQL.
    #     Mid-senior DE Madrid NEORIS: 38k-52k
    33: (2000, "Miami, USA", "5001-10000 employees",
         "Information Technology", "500M-1B", "Subsidiary", 3.4,
         38000, 52000),

    # 34: WeHunt España - Data Scientist (Forecasting) - No location (remote Spain)
    #     Spanish recruitment firm posting for client. Mid-senior. Forecasting, Python.
    #     Mid-senior DS remote Spain: 38k-52k
    34: ("N/A", "Madrid, Spain", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         38000, 52000),

    # 35: Talent Insights - Senior Data & Insight Business Analyst - Viladecans, Spain
    #     Recruitment firm posting for client. Mid-senior. Senior level, Barcelona area.
    #     Senior BA Viladecans: 40k-55k
    35: ("N/A", "Barcelona, Spain", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         40000, 55000),

    # 36: SynTalent - Data Analyst - Oviedo, Spain
    #     Small/unknown company, hospitality sector. Not applicable.
    #     DA Oviedo (smaller city): 22k-30k
    36: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         22000, 30000),

    # 37: IKEA - (Senior) Data Analyst, Data & Analytics - San Sebastián de los Reyes, Madrid
    #     Global furniture retailer. Not applicable level (Senior implied). Power BI, SQL.
    #     Senior DA Madrid IKEA: 35k-50k
    37: (1943, "Delft, Netherlands", "10001+ employees",
         "E-commerce & Retail", "10B+", "Private Company", 3.8,
         35000, 50000),

    # 38: imatia - BI Data Analyst Senior - Galicia, Spain
    #     Spanish tech company. Mid-senior. Power BI, SQL, ETL.
    #     Senior BI analyst Galicia: 32k-45k
    38: (2004, "Vigo, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.5,
         32000, 45000),

    # 39: Telpark - Data Analyst - Madrid, Spain
    #     Empark subsidiary, parking/mobility (Mutua Madrileña group). Entry level.
    #     Entry level DA Madrid: 22k-30k
    39: (2000, "Madrid, Spain", "51-200 employees",
         "Information Technology", "10M-50M", "Subsidiary", "N/A",
         22000, 30000),

    # 40: Biorce - Clinical Data Specialist - Barcelona, Spain
    #     Small biotech CRO. Not applicable level. Clinical data, regulatory.
    #     Clinical data specialist Barcelona: 30k-42k
    40: ("N/A", "Barcelona, Spain", "11-50 employees",
         "Pharmaceutical & Biotechnology", "1M-10M", "Private Company", "N/A",
         30000, 42000),

    # 41: Oliver Bernard - Senior Data Scientist - €125k + bonus - Madrid, Spain
    #     UK recruitment firm posting for client. Mid-senior. Title says €125k.
    #     Senior DS Madrid (client offering 125k): 110000-140000
    41: ("N/A", "Newcastle, UK", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         110000, 140000),

    # 42: Mindrift - Freelance Data Scientist (Python & SQL) - AI Trainer - Barcelona
    #     AI training data company. Mid-senior but freelance/part-time.
    #     Freelance AI trainer part-time Barcelona: 15k-25k (part-time)
    42: (2023, "London, UK", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         15000, 25000),

    # 43: Mindrift - Freelance Data Scientist (Python & SQL) - AI Trainer - Madrid
    #     Same Mindrift. Mid-senior, freelance/part-time.
    #     Freelance AI trainer part-time Madrid: 15k-25k (part-time)
    43: (2023, "London, UK", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         15000, 25000),

    # 44: Jobgether - Manager, Data Science (Product Analytics) - No location (remote)
    #     Jobgether posting for client. Mid-senior/Manager. DS Product Analytics.
    #     Manager DS remote: 65k-90k
    44: ("N/A", "Brussels, Belgium", "11-50 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         65000, 90000),

    # 45: SEIDOR - Responsable de proyectos IA y Data - Vitoria-Gasteiz, Spain
    #     Spanish IT consulting, 8000+ emp. Associate. IA, Data projects. Part-time.
    #     Associate/Responsable IA data Vitoria at SEIDOR: 38k-52k
    45: (1982, "Barcelona, Spain", "5001-10000 employees",
         "Information Technology", "500M-1B", "Private Company", 3.5,
         38000, 52000),

    # 46: IT Partner - Data Engineer – Microsoft Fabric (100% Remoto) - Madrid
    #     Small Spanish IT consulting. Not applicable level. MS Fabric, Azure.
    #     DE remote Spain at small consulting: 32k-44k
    46: ("N/A", "Madrid, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         32000, 44000),

    # 47: Apollo Solutions - Data Engineer - Madrid, Spain
    #     Small recruitment/consulting. Mid-senior. Contract.
    #     Mid-senior DE Madrid contract: 40k-55k
    47: ("N/A", "Madrid, Spain", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         40000, 55000),

    # 48: Plexus Tech - Analista de Datos Remoto - No location (remote Spain)
    #     Spanish IT outsourcing, 700+ emp. Mid-senior. Remote.
    #     Mid-senior DA remote at Plexus: 30k-42k
    48: (2003, "A Coruña, Spain", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.4,
         30000, 42000),

    # 49: UST España & Latam - Data Modeller (Remote from Spain) - remote
    #     US IT services company, large. Mid-senior. Data modelling.
    #     Mid-senior data modeller remote Spain at UST: 38k-52k
    49: (1999, "Aliso Viejo, USA", "10001+ employees",
         "Information Technology", "1B-5B", "Private Company", 3.6,
         38000, 52000),
}


def aplicar_lote_015():
    archivo = "lotes_gpt/lote_015_de_021.csv"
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
    print("=== LOTE 15 DE 21 COMPLETADO ===")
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
    aplicar_lote_015()
