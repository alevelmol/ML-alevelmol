"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 16 de 21.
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
    # 0: MA (Montreal Associates) - Data Analyst-Engineer - Madrid, Spain
    #    UK IT recruitment firm. Entry level. GCP, BigQuery, dashboarding.
    #    Entry level DA-Engineer Madrid: 28k-40k
    0: (2009, "London, UK", "51-200 employees",
        "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
        28000, 40000),

    # 1: Optimissa - Finance Data Analyst (sector banca) - (no location, Madrid implied)
    #    Spanish IT/financial consulting. Associate. Finance, SAP, anomaly detection.
    #    Associate Finance DA Madrid: 30k-42k
    1: (2006, "Madrid, Spain", "201-500 employees",
        "Consulting & Professional Services", "10M-50M", "Private Company", 3.3,
        30000, 42000),

    # 2: E-Frontiers - Marketing Data Analyst - Madrid, Spain
    #    Irish IT recruitment/staffing. Mid-senior. Python, SQL, ELT/ETL, Salesforce, HubSpot.
    #    Description says 50k-65k range. Mid-senior Marketing DA Madrid: 50k-65k
    2: (2003, "Dublin, Ireland", "51-200 employees",
        "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
        50000, 65000),

    # 3: Optimissa - Analista de datos - (no location, remote implied)
    #    Same Optimissa. Associate. Spark/Scala, ETL, 6 yrs exp. Remote.
    #    Associate (senior-like exp) data analyst remote: 40k-55k
    3: (2006, "Madrid, Spain", "201-500 employees",
        "Consulting & Professional Services", "10M-50M", "Private Company", 3.3,
        40000, 55000),

    # 4: Evolve - Data Analyst – Crecimiento dentro del sector tech - (no location)
    #    Training program (30 weeks), other jornada. Entry level. Python, SQL, Power BI.
    #    Training/bootcamp program: 15k-22k
    4: ("N/A", "N/A", "11-50 employees",
        "Education", "<1M", "Private Company", "N/A",
        15000, 22000),

    # 5: KAIROS DIGITAL SOLUTIONS - Data Analytics - Madrid, Spain
    #    Spanish tech consulting. Not applicable level. PySpark, QuickSight, AWS, SQL, Python.
    #    DA Madrid at mid-size consulting: 35k-50k
    5: (2014, "Madrid, Spain", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", 3.6,
        35000, 50000),

    # 6: Ayesa - Functional Analyst - Madrid, Spain
    #    Large Spanish engineering/IT consulting. Associate. J2EE, software dev.
    #    Associate functional analyst Madrid: 30k-42k
    6: (1966, "Seville, Spain", "5001-10000 employees",
        "Consulting & Professional Services", "500M-1B", "Private Company", 3.3,
        30000, 42000),

    # 7: UST - Data Modeller (Remote from Spain) - Madrid, Spain
    #    US IT services, large. Mid-senior. Data modelling, governance. Remote.
    #    Mid-senior data modeller remote at UST: 45k-65k
    7: (1999, "Aliso Viejo, USA", "10001+ employees",
        "Information Technology", "1B-5B", "Private Company", 3.6,
        45000, 65000),

    # 8: B. Braun Group - Data Engineer - Barcelona, Spain
    #    German medical equipment multinational. Mid-senior. Azure, Databricks, SAP FI/CO, Python.
    #    Mid-senior DE Barcelona at large medical corp: 50k-70k
    8: (1839, "Melsungen, Germany", "10001+ employees",
        "Healthcare", "5B-10B", "Private Company", 3.6,
        50000, 70000),

    # 9: Evolve - Programa Talento Joven - Data Science - (no location)
    #    Same Evolve training program. Entry level. Python, SQL, Power BI. Other jornada.
    #    Training/bootcamp: 15k-22k
    9: ("N/A", "N/A", "11-50 employees",
        "Education", "<1M", "Private Company", "N/A",
        15000, 22000),

    # 10: VISEO IBERIA - Azure Data Engineer (Multinacional) - Madrid, Spain
    #     French/Spanish IT consulting. Mid-senior. Azure, Databricks, ADF, Python, C#.
    #     Mid-senior Azure DE Madrid: 40k-58k
    10: (1999, "Paris, France", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.5,
         40000, 58000),

    # 11: Huspy - Data Analytics Engineer - Madrid, Spain
    #     Dubai-based real estate fintech. Associate. dbt, Snowflake, SQL, Python. Remote.
    #     Associate analytics eng remote at startup (well-funded): 45k-65k
    11: (2020, "Dubai, UAE", "201-500 employees",
         "Real Estate", "10M-50M", "Startup", "N/A",
         45000, 65000),

    # 12: Hiretech - Arquitecto de Datos / Preventa - Barcelona, Spain
    #     Small Spanish IT recruitment/consulting. Entry level (mislabeled, Architect role).
    #     Data Architect / Presales Barcelona: 50k-72k
    12: ("N/A", "Barcelona, Spain", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         50000, 72000),

    # 13: Rover.com - Senior Product Analyst - Barcelona, Spain
    #     US pet care marketplace. Mid-senior. SQL, A/B testing, Looker, Tableau. Remote.
    #     Senior Product Analyst Barcelona at US tech (+20%): 55k-75k
    13: (2011, "Seattle, USA", "501-1000 employees",
         "E-commerce & Retail", "100M-500M", "Public Company", 3.8,
         55000, 75000),

    # 14: Robert Walters - Senior Data Modeller (Databricks) - Barcelona, Spain
    #     UK recruitment firm posting for client. Mid-senior. Databricks, 12-month contract.
    #     Senior Data Modeller Barcelona contract: 50k-70k
    14: (1985, "London, UK", "5001-10000 employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.6,
         50000, 70000),

    # 15: MOBA Mobile Automation - Data Analyst - Ia & Python - Barcelona, Spain
    #     Dutch/German industrial automation company. Mid-senior. Python, AI.
    #     Mid-senior DA Barcelona at manufacturing/automation: 38k-52k
    15: (1963, "Barneveld, Netherlands", "201-500 employees",
         "Manufacturing", "50M-100M", "Private Company", "N/A",
         38000, 52000),

    # 16: Checkout.com - Senior Data Analyst - Payment Success - Barcelona, Spain
    #     UK fintech unicorn. Mid-senior. Payments domain.
    #     Senior DA Barcelona at fintech unicorn (+20% unicorn, +25% fintech): 55k-78k
    16: (2012, "London, UK", "1001-5000 employees",
         "Finance & Banking", "500M-1B", "Private Company", 4.0,
         55000, 78000),

    # 17: Externalia Outsourcing Comercial - Business Intelligence Analyst - Barcelona, Spain
    #     Spanish commercial outsourcing firm. Entry level. BI tools.
    #     Entry level BI analyst Barcelona: 22k-30k
    17: ("N/A", "Barcelona, Spain", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         22000, 30000),

    # 18: Alignerr - Health Informatics Analyst - (no location, remote)
    #     AI data training company. Entry level. Health informatics. Contract, remote.
    #     Entry level health informatics remote: 22k-32k
    18: (2023, "San Francisco, USA", "51-200 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         22000, 32000),

    # 19: The Adecco Group - Data Analyst / BI Developer (Power BI) - Binéfar, Aragon, Spain
    #     Large global HR/staffing group. Associate. Power BI. Small town.
    #     Associate DA/BI Binéfar (small city): 25k-35k
    19: (1996, "Zurich, Switzerland", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Public Company", 3.6,
         25000, 35000),

    # 20: Devoteam - Junior GCP Data/AI Engineer (primer empleo) - Madrid, Spain
    #     French IT consulting, large. Entry level. GCP, first job.
    #     Junior DE Madrid first job: 22k-30k
    20: (1995, "Paris, France", "5001-10000 employees",
         "Consulting & Professional Services", "500M-1B", "Private Company", 3.5,
         22000, 30000),

    # 21: Inetum - Senior Data Analyst - Madrid, Spain
    #     Large French/Spanish IT services. Mid-senior.
    #     Senior DA Madrid at large IT services: 38k-52k
    21: (2000, "Paris, France", "10001+ employees",
         "Information Technology", "1B-5B", "Private Company", 3.4,
         38000, 52000),

    # 22: CIDETEC - Ingeniero/a de Datos y Sistemas - San Sebastián, Spain
    #     Spanish research center (Basque). Entry level. Data engineering.
    #     Entry level DE San Sebastián at research center: 28k-38k
    22: (2001, "San Sebastián, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Non-Profit", 3.8,
         28000, 38000),

    # 23: Fundraise Up - Product Analyst, GTM - Catalonia, Spain
    #     US fundraising tech company. Mid-senior. Remote.
    #     Mid-senior Product Analyst remote at US tech: 50k-70k
    23: (2017, "New York, USA", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 4.0,
         50000, 70000),

    # 24: Mtech Group - Data Analyst - Pinto, Community of Madrid, Spain
    #     Small Spanish company. Entry level. Pinto is industrial area near Madrid.
    #     Entry level DA Pinto: 22k-30k
    24: ("N/A", "Madrid, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         22000, 30000),

    # 25: SDG Group España - Data Analyst - Santiago de Compostela, Galicia, Spain
    #     Italian data consulting group with Spanish operations. Entry level.
    #     Entry level DA Santiago small city: 22k-30k
    25: (2000, "Milan, Italy", "501-1000 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
         22000, 30000),

    # 26: Experis España - Analista de Datos BI Junior - Lliçà de Vall, Catalonia, Spain
    #     ManpowerGroup brand (large). Entry level. BI Junior.
    #     Junior BI analyst small town near Barcelona: 20k-28k
    26: (1967, "Milwaukee, USA", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Subsidiary", 3.5,
         20000, 28000),

    # 27: Bysidecar - Analista Digital - A Coruña, Galicia, Spain
    #     Spanish digital marketing agency. Entry level.
    #     Entry level digital analyst A Coruña: 20k-28k
    27: (2013, "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.4,
         20000, 28000),

    # 28: Banco Sabadell - Data Scientist Innovación de Riesgos - Barcelona, Spain
    #     Major Spanish bank. Associate. DS risk innovation. Fintech +25%.
    #     Associate DS Barcelona at major bank: 38k-52k
    28: (1881, "Barcelona, Spain", "10001+ employees",
         "Finance & Banking", "5B-10B", "Public Company", 3.5,
         38000, 52000),

    # 29: Corebridge Financial - Business Intelligence Analyst - Vega del Codorno, Spain
    #     US financial services (AIG spin-off). Mid-senior. Remote.
    #     Mid-senior BI analyst remote at large US financial: 42k-58k
    29: (2022, "Houston, USA", "5001-10000 employees",
         "Finance & Banking", "5B-10B", "Public Company", 3.5,
         42000, 58000),

    # 30: Marriott International - Analyst-Revenue Management - (no location, remote)
    #     Global hotel chain. Entry level. Revenue management.
    #     Entry level revenue analyst remote at Marriott: 28k-38k
    30: (1927, "Bethesda, USA", "10001+ employees",
         "E-commerce & Retail", "10B+", "Public Company", 3.8,
         28000, 38000),

    # 31: ICF - Survey Programmer & Analyst - Madrid, Spain
    #     US consulting firm, large. Entry level. Survey programming.
    #     Entry level analyst Madrid at ICF: 25k-35k
    31: (1969, "Reston, USA", "5001-10000 employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.7,
         25000, 35000),

    # 32: Allianz España - Analista de Planificación y Datos - Madrid, Spain
    #     Major German insurer Spanish subsidiary. Entry level.
    #     Entry level data analyst Madrid at Allianz: 26k-36k
    32: (1890, "Munich, Germany", "10001+ employees",
         "Finance & Banking", "10B+", "Subsidiary", 3.9,
         26000, 36000),

    # 33: Banco Sabadell - Data Engineer de Reporting Financiero - Sant Cugat, Spain
    #     Same Sabadell. Associate. Financial reporting DE. Fintech +25%.
    #     Associate DE financial reporting Sabadell: 35k-48k
    33: (1881, "Barcelona, Spain", "10001+ employees",
         "Finance & Banking", "5B-10B", "Public Company", 3.5,
         35000, 48000),

    # 34: Securitas Direct (Verisure) - Analyst – Reporting A&I Fraude - Pozuelo, Madrid
    #     Swedish security company. Not applicable level. Fraud analytics.
    #     Fraud analyst Pozuelo de Alarcón: 30k-42k
    34: (1988, "Stockholm, Sweden", "10001+ employees",
         "Manufacturing", "5B-10B", "Private Company", 3.4,
         30000, 42000),

    # 35: LHH - Junior Data Intelligence Coordinator - Madrid, Spain
    #     Adecco Group subsidiary. Associate. Junior title.
    #     Junior data coordinator Madrid: 22k-30k
    35: (1967, "Zurich, Switzerland", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Subsidiary", 3.5,
         22000, 30000),

    # 36: NTT DATA Europe & Latam - DATA SCIENTIST - BUSINESS ANALYTICS UTILITIES (ENERGÍA) - Madrid
    #     Large Japanese IT services. Mid-senior. DS energy/utilities domain.
    #     Mid-senior DS Madrid at NTT DATA: 40k-55k
    36: (1988, "Tokyo, Japan", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.5,
         40000, 55000),

    # 37: Tiger Analytics - Lead Data Engineer - Barcelona, Spain
    #     US/Indian analytics consulting. Mid-senior/Lead. Lead level +60%.
    #     Lead DE Barcelona at Tiger Analytics: 60k-82k
    37: (2011, "Chennai, India", "1001-5000 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", 3.8,
         60000, 82000),

    # 38: Xata.io - Expression of Interest - Barcelona, Spain
    #     Database/data platform startup. Not applicable (general interest). Remote.
    #     General interest, estimate as mid-level: 45k-65k
    38: (2022, "San Francisco, USA", "11-50 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         45000, 65000),

    # 39: Endesa - BECA NUEVOS SUMINISTROS (DATA ANALYTICS) - Palma de Mallorca
    #     Major Spanish utility (Enel group). Internship.
    #     Internship Palma de Mallorca Endesa: 8k-14k
    39: (1944, "Madrid, Spain", "10001+ employees",
         "Energy & Utilities", "10B+", "Subsidiary", 3.5,
         8000, 14000),

    # 40: Merkle - Data Engineer - (no location, Spain implied)
    #     Dentsu Group company, digital marketing. Entry level.
    #     Entry level DE Spain at Merkle (Dentsu): 26k-36k
    40: (1988, "Columbia, USA", "5001-10000 employees",
         "Information Technology", "1B-5B", "Subsidiary", 3.5,
         26000, 36000),

    # 41: TheWhiteam - Data Engineer Big Data (Python/Pyspark) - Bilbao, Spain (100% remoto)
    #     Small Spanish IT consulting. Mid-senior. PySpark, Big Data. Remote.
    #     Mid-senior DE remote Bilbao: 38k-52k
    41: ("N/A", "Madrid, Spain", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         38000, 52000),

    # 42: Biorce - Data Engineer - Barcelona, Spain
    #     Small biotech CRO. Mid-senior. Data engineering in biotech.
    #     Mid-senior DE Barcelona biotech: 38k-52k
    42: ("N/A", "Barcelona, Spain", "11-50 employees",
         "Pharmaceutical & Biotechnology", "1M-10M", "Private Company", "N/A",
         38000, 52000),

    # 43: Allianz España - Data Engineer - Barcelona, Spain
    #     Major insurer Spanish subsidiary. Entry level.
    #     Entry level DE Barcelona at Allianz: 28k-38k
    43: (1890, "Munich, Germany", "10001+ employees",
         "Finance & Banking", "10B+", "Subsidiary", 3.9,
         28000, 38000),

    # 44: Grifols - Trainne Clinical Affairs Data Management - Sant Cugat, Spain
    #     Major Spanish pharma/biotech. Internship.
    #     Internship at Grifols Sant Cugat: 10k-16k
    44: (1940, "Barcelona, Spain", "10001+ employees",
         "Pharmaceutical & Biotechnology", "5B-10B", "Public Company", 3.5,
         10000, 16000),

    # 45: MCENG ESPAÑA - Data Analyst - Barcelona, Spain
    #     Small/unknown IT consulting. Not applicable level.
    #     DA Barcelona at small company: 25k-35k
    45: ("N/A", "Barcelona, Spain", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         25000, 35000),

    # 46: Unilabs - Senior Data Analyst - Barcelona, Spain
    #     European diagnostics/healthcare company. Mid-senior.
    #     Senior DA Barcelona at healthcare: 42k-58k
    46: (1987, "Geneva, Switzerland", "5001-10000 employees",
         "Healthcare", "1B-5B", "Private Company", 3.4,
         42000, 58000),

    # 47: GamblingCareers.com - Senior Insight Analyst - Valencia, Spain
    #     Niche gambling recruitment/job board. Mid-senior. Gambling sector.
    #     Senior Insight Analyst Valencia gambling: 38k-52k
    47: ("N/A", "N/A", "11-50 employees",
         "Media & Entertainment", "<1M", "Private Company", "N/A",
         38000, 52000),

    # 48: Berners Ads - Ingeniero de Datos - Madrid, Spain
    #     Small advertising company. Entry level.
    #     Entry level DE Madrid at small ad company: 24k-34k
    48: ("N/A", "Madrid, Spain", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         24000, 34000),

    # 49: MIOTI | Tech & Business School - Data Scientist Junior - Madrid, Spain
    #     Spanish tech education/training school. Not applicable. Junior DS.
    #     Junior DS Madrid at school: 22k-30k
    49: (2017, "Madrid, Spain", "11-50 employees",
         "Education", "1M-10M", "Private Company", "N/A",
         22000, 30000),
}


def aplicar_lote_016():
    archivo = "lotes_gpt/lote_016_de_021.csv"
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
    print("=== LOTE 16 DE 21 COMPLETADO ===")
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
    aplicar_lote_016()
