"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 10 de 21.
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
    # 0: Tinámica - Ingeniero de datos (Data Engineer Junior) - Madrid - entry level
    # Small Spanish data consultancy. Junior DE role. Python, SQL, Azure, AWS, GCP, Airflow.
    # Description says "Data Engineer Junior", entry level, Madrid.
    0: (2015, "Madrid, Spain", "11-50 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        22000, 28000),

    # 1: Orga AI - Doctor PhD (IA Researcher) - no location (Spain implied) - mid-senior
    # Spanish AI startup, health sector. PhD required. Python. NLP, ML, neural networks.
    # Small startup, research-focused. No clear location but Spain-based.
    1: (2022, "Madrid, Spain", "1-10 employees",
        "Information Technology", "<1M", "Startup", "N/A",
        35000, 45000),

    # 2: Puig - Data Analyst (Supply Chain) - Barcelona - associate
    # Major Spanish luxury/fashion/fragrance company. 3-5 yrs exp. Power BI, SQL, Excel, Python.
    # LLM estimated 80K-120K which is too high for associate DA in Barcelona.
    2: (1914, "Barcelona, Spain", "5001-10000 employees",
        "E-commerce & Retail", "1B-5B", "Private Company", 3.8,
        38000, 50000),

    # 3: Hasten Group - QA Data Analyst - Madrid - mid-senior - IT
    # Spanish IT consulting/staffing. QA Data Analyst, hybrid, mid-senior. Python, Power BI.
    3: ("N/A", "Madrid, Spain", "51-200 employees",
        "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
        35000, 48000),

    # 4: SKELAR - Monetization Analyst (Leaply) - no location - entry level
    # SKELAR is a Ukrainian tech company network. Leaply launched 2024, health/wellness app.
    # Monetization analyst, entry level. BigQuery, Tableau, Amplitude. Remote likely.
    4: (2020, "Kyiv, Ukraine", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", "N/A",
        30000, 42000),

    # 5: Optimissa - Data Analyst (Teletrabajo) - no location (Spain) - associate
    # Spanish consulting for financial sector. Banking data analyst. Power BI. Remote Spain.
    5: (2007, "Madrid, Spain", "201-500 employees",
        "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
        28000, 36000),

    # 6: TELUS Digital - Freelance Online Data Analyst (Spanish) - Granada - part-time - entry
    # Canadian tech services company. Freelance/part-time position, map data evaluation.
    # Low-commitment gig work. Very low effective salary for part-time freelance.
    6: (2005, "Vancouver, Canada", "10001+ employees",
        "Information Technology", "10B+", "Public Company", 3.7,
        12000, 18000),

    # 7: BizAway - CRM & Lifecycle Analyst - Barcelona - mid-senior
    # Italian/Spanish travel tech startup. CRM analyst. Python, SQL. Mid-senior.
    7: (2015, "Spilimbergo, Italy", "201-500 employees",
        "E-commerce & Retail", "50M-100M", "Private Company", 3.8,
        38000, 50000),

    # 8: Atida Mifarma - Data Engineer - Albacete - not applicable
    # Spanish online pharmacy, part of Atida group. DE role. Airflow, BigQuery, Python, SQL.
    # Description mentions 1-2 yrs experience. Albacete is lower cost city.
    8: (2007, "Albacete, Spain", "201-500 employees",
        "E-commerce & Retail", "100M-500M", "Private Company", 3.5,
        28000, 38000),

    # 9: Solcasino (Starcasino) - Data Analyst - Madrid - associate
    # Online casino/gambling company. Power BI, SQL. Associate DA. Madrid.
    9: (2002, "Brussels, Belgium", "201-500 employees",
        "Media & Entertainment", "50M-100M", "Private Company", "N/A",
        28000, 38000),

    # 10: papernest - Data Analyst Internship - Barcelona - not applicable (internship)
    # French/Spanish tech company (contract management). Internship. Tableau, SQL, Looker.
    10: (2015, "Paris, France", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", 4.0,
         8000, 14000),

    # 11: Luzia - Data Engineer - Madrid - not applicable
    # Spanish AI chatbot startup (Latin America focused). Raised significant funding.
    # DE role. Python, SQL, Azure, Snowflake, AWS, GCP. Description says 4+ yrs exp.
    # LLM estimated 120K-180K which seems very high for Madrid startup.
    11: (2023, "Madrid, Spain", "51-200 employees",
         "Information Technology", "10M-50M", "Startup", "N/A",
         45000, 60000),

    # 12: Logicalis Spain - Service Manager Data & Analytics - Madrid - mid-senior
    # IT solutions provider, subsidiary of Datatec. Manager role. Azure, Snowflake, AWS, GCP.
    # Same company appeared in lote 9. Mid-senior manager. Madrid.
    12: (1997, "London, UK", "5001-10000 employees",
         "Information Technology", "1B-5B", "Subsidiary", 3.5,
         55000, 72000),

    # 13: SPRINTER - Programa de prácticas (Database & Reporting) - Alicante - internship
    # Spanish sporting goods retail chain (part of JD Sports group). Internship. Excel.
    # Alicante, low cost city. Internship paid.
    13: (2001, "Alicante, Spain", "1001-5000 employees",
         "E-commerce & Retail", "500M-1B", "Subsidiary", 3.2,
         8000, 12000),

    # 14: Blip - APIN Data Analyst - Madrid - entry level
    # Portuguese software development company (Blip.pt). Entry level DA. Python, Spark, SQL, Power BI.
    14: (2008, "Porto, Portugal", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.9,
         24000, 32000),

    # 15: Astrafy - Data Engineer - Madrid - mid-senior
    # Small French/Spanish data consulting firm (Google Cloud partner). Mid-senior DE.
    # Snowflake, Airflow. Madrid.
    15: (2019, "Paris, France", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         40000, 52000),

    # 16: LANIT Consulting - Data Engineer - no location (Spain implied) - not applicable
    # Small Spanish IT consulting. DE role. Azure, SQL, Power BI. Spain.
    16: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         30000, 40000),

    # 17: Conversia Consulting Group - Becario Análisis de Datos (Power BI & Excel)
    # El Prat de Llobregat (Barcelona area) - internship effectively
    # Small Spanish consulting. Intern/becario. Excel, Power BI.
    17: (2007, "Barcelona, Spain", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         6000, 9000),

    # 18: CINTECX - Contrato indefinido investigación - Vigo - entry level
    # University of Vigo research center (Centro de Investigación en Tecnoloxías).
    # Research position. Public research. Vigo.
    18: (2009, "Vigo, Spain", "51-200 employees",
         "Education", "1M-10M", "Government", "N/A",
         24000, 30000),

    # 19: CINTECX - Contrato indefinido investigación - Vigo - internship
    # Same center. Description says monthly salary of 2000€ so ~24K/year.
    19: (2009, "Vigo, Spain", "51-200 employees",
         "Education", "1M-10M", "Government", "N/A",
         22000, 26000),

    # 20: Smadex - Data Scientist - Barcelona - mid-senior
    # Spanish ad-tech/programmatic platform. Mid-senior DS. Python, SQL.
    20: (2013, "Barcelona, Spain", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         45000, 60000),

    # 21: Morningstar - Multilingual Data Research Analyst - Madrid - entry level
    # Major US financial data/research company. Entry level. Excel.
    # Good benefits package (formacion, seguro, medico, guarderia, teletrabajo, vehiculo, comedor).
    21: (1984, "Chicago, USA", "10001+ employees",
         "Finance & Banking", "1B-5B", "Public Company", 3.9,
         25000, 33000),

    # 22: OGA.ai - Senior Data Analyst - Madrid - not applicable
    # Small Spanish AI startup. Senior DA. Excel, Tableau, Power BI.
    22: ("N/A", "Madrid, Spain", "11-50 employees",
         "Information Technology", "<1M", "Startup", "N/A",
         35000, 45000),

    # 23: Envira - Técnico Explotación de datos - Alcobendas (Madrid area) - not applicable
    # Spanish environmental services company. Data analyst/technician. R.
    23: (2014, "Madrid, Spain", "201-500 employees",
         "Energy & Utilities", "10M-50M", "Private Company", "N/A",
         25000, 33000),

    # 24: YoBrands - Data Analyst - Barcelona - mid-senior - Gambling
    # Spanish iGaming/gambling company. Mid-senior DA. Python, SQL, Power BI.
    24: ("N/A", "Barcelona, Spain", "51-200 employees",
         "Media & Entertainment", "10M-50M", "Private Company", "N/A",
         35000, 48000),

    # 25: Hyland - Sales Data Analyst - no location - mid-senior
    # US enterprise content management software company. Mid-senior sales analyst. SQL, Power BI.
    # No location given; Hyland is US-based. Likely remote US role.
    25: (1991, "Westlake, USA", "1001-5000 employees",
         "Information Technology", "500M-1B", "Private Company", 3.8,
         65000, 85000),

    # 26: CMV Consultores - Data Analyst BI - Madrid - entry level
    # Small Spanish IT consulting. Entry level BI analyst. AWS, Looker.
    26: ("N/A", "Madrid, Spain", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         22000, 28000),

    # 27: GamblingCareers.com - Analytics Engineer (Data Quality & Tracking) - Valencia - entry level
    # Gambling industry job board/recruiters. Valencia. Snowflake. Entry level AE.
    27: ("N/A", "N/A", "11-50 employees",
         "Media & Entertainment", "<1M", "Private Company", "N/A",
         28000, 36000),

    # 28: BBVA - Data Scientist Control COE Compliance - Madrid - mid-senior
    # Major Spanish bank. Mid-senior DS in compliance. Python, Hadoop, Spark, Tableau, R.
    28: (1857, "Bilbao, Spain", "10001+ employees",
         "Finance & Banking", "10B+", "Public Company", 3.7,
         45000, 60000),

    # ──── US-based jobs (converted to EUR: USD × 0.92) ────

    # 29: Jiffy.com - Data Analyst - San Francisco, CA - associate
    # Small US tech/IT services company. SF. Associate DA. Python, Excel, Tableau, SQL, Snowflake, Power BI, R.
    # SF associate DA: ~$85K-$110K USD → 78K-101K EUR
    29: ("N/A", "San Francisco, USA", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         78000, 101000),

    # 30: Jiffy.com - Data Analyst - Miami, FL - associate
    # Same company, Miami office. Lower cost than SF.
    # Miami associate DA: ~$65K-$85K USD → 60K-78K EUR
    30: ("N/A", "Miami, USA", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         60000, 78000),

    # 31: Weedmaps - Staff Data Analyst (Hybrid) - New York, NY - associate (really Staff level)
    # US cannabis tech company. "Staff" title = very senior. NYC.
    # Staff DA in NYC: ~$140K-$180K USD → 129K-166K EUR
    31: (2008, "Irvine, USA", "501-1000 employees",
         "Information Technology", "100M-500M", "Public Company", 3.1,
         129000, 166000),

    # 32: Crossing Hurdles - Data Analyst Remote - no location (US company)
    # Expert network / Mercor talent platform. $70-$120/hr. Project-based/part-time.
    # At ~1500 hrs/year: ~$105K-$180K USD → 97K-166K EUR
    # But part-time/project based makes effective annual lower. Let's estimate at ~20hrs/week avg.
    # ~20hrs × 50 weeks × $95 avg = $95K → 87K EUR roughly. But listing ranges by hourly.
    # Let's estimate an annualized full-time equivalent range.
    32: ("N/A", "N/A", "1-10 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         65000, 110000),

    # 33: Aditi Consulting - Data Analyst - Cambridge, MA - entry level
    # Indian IT staffing/consulting firm US operations. Entry level DA. $38-40/hr.
    # $38-$40/hr × 2080 = $79K-$83K USD → 73K-76K EUR
    33: (1994, "Bangalore, India", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.4,
         73000, 76000),

    # 34: AARATECH - Data Analyst (Retail/E-Commerce) - no location (US, no visa sponsorship)
    # Small US IT services company. Mid-senior DA. Excel, Tableau, SQL, Power BI.
    # US mid-senior DA: ~$80K-$105K USD → 74K-97K EUR
    34: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         74000, 97000),

    # 35: YO HR Consultancy - Data Analyst Remote - no location (US-based AI lab collab)
    # Indian HR consultancy. Remote. AI labs collaboration. SQL. Mid-senior.
    # US remote DA for AI projects: ~$85K-$115K USD → 78K-106K EUR
    35: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         78000, 106000),

    # 36: CitiusTech - Clinical Data Analyst - no location (US, healthcare IT firm)
    # Indian healthcare IT company, 8500+ employees. Sr. Data Analyst. Python, GCP. Mid-senior.
    # US healthcare senior DA: ~$100K-$130K USD → 92K-120K EUR
    36: (2005, "Mumbai, India", "5001-10000 employees",
         "Information Technology", "500M-1B", "Private Company", 3.7,
         92000, 120000),

    # 37: Bambee - Business Intelligence Analyst - Glendale, CA - mid-senior
    # US HR tech startup. BI Analyst. Snowflake. Glendale (LA area).
    # LA area mid-senior BI: ~$90K-$115K USD → 83K-106K EUR
    37: (2016, "Los Angeles, USA", "201-500 employees",
         "Information Technology", "50M-100M", "Startup", 3.5,
         83000, 106000),

    # 38: NetApp - Data Analyst Intern - Morrisville, NC - internship
    # Major US data storage/cloud company. Intern. Snowflake, Power BI.
    # US tech intern: ~$25-$35/hr × 2080 partial = ~$50K-$70K annualized → 46K-64K EUR
    38: (1992, "San Jose, USA", "10001+ employees",
         "Information Technology", "5B-10B", "Public Company", 4.0,
         46000, 64000),

    # 39: OPS Consulting, LLC - Data Analyst - Annapolis Junction, MD - mid-senior
    # US government/defense IT consulting. Security clearance likely. Maryland.
    # Gov/defense DA mid-senior: ~$85K-$115K USD → 78K-106K EUR
    39: (2001, "Hanover, USA", "201-500 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", "N/A",
         78000, 106000),

    # 40: Above Lending - Senior Data and Business Analyst (Credit) - Chicago, IL
    # US fintech/lending company. Senior analyst. Python, Excel, Tableau, SQL, R.
    # Chicago senior analyst fintech: ~$100K-$130K USD → 92K-120K EUR
    40: (2015, "Chicago, USA", "201-500 employees",
         "Finance & Banking", "50M-100M", "Private Company", "N/A",
         92000, 120000),

    # 41: Netflix - Data Quality Analyst - Los Angeles, CA - not applicable
    # FAANG. Data Quality Analyst. Python, Excel, SQL.
    # Netflix LA: ~$120K-$160K USD → 110K-147K EUR
    41: (1997, "Los Gatos, USA", "5001-10000 employees",
         "Media & Entertainment", "5B-10B", "Public Company", 4.0,
         110000, 147000),

    # 42: Microsoft - Data Analyst II - Redmond, WA - not applicable
    # FAANG/Big Tech. DA II (mid-level). Python, Excel, Tableau, Azure, SQL, Power BI, AWS, R.
    # Microsoft Redmond DA II: ~$110K-$150K USD → 101K-138K EUR
    42: (1975, "Redmond, USA", "10001+ employees",
         "Information Technology", "10B+", "Public Company", 4.3,
         101000, 138000),

    # 43: GlossGenius - Data Analyst - New York, NY - mid-senior
    # US beauty/SaaS startup. Mid-senior DA. Python, SQL. NYC.
    # NYC startup mid-senior DA: ~$110K-$140K USD → 101K-129K EUR
    43: (2016, "New York, USA", "201-500 employees",
         "Information Technology", "50M-100M", "Startup", 3.8,
         101000, 129000),

    # 44: AbbVie - Statistical Analyst (ADaM/TLF) Hybrid - South San Francisco, CA - entry level
    # Major US pharma. Entry level statistical analyst. Pharma/biotech entry in SF area.
    # SF pharma entry: ~$80K-$110K USD → 74K-101K EUR
    44: (2013, "North Chicago, USA", "10001+ employees",
         "Pharmaceutical & Biotechnology", "10B+", "Public Company", 3.9,
         74000, 101000),

    # 45: Lumen Solutions Group Inc. - Data Analyst - Washington, DC - mid-senior
    # Small US IT consulting/gov contracting. Mid-senior DA. SQL, Power BI. DC.
    # DC mid-senior DA: ~$85K-$110K USD → 78K-101K EUR
    45: (2006, "Washington, USA", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         78000, 101000),

    # 46: CATHEXIS - Data Analyst/BI Analyst - Peterson Air Force Base, CO - mid-senior
    # US defense/gov IT consulting. Military base. Mid-senior. Python, Excel, Tableau, SQL, Power BI.
    # CO defense mid-senior: ~$80K-$110K USD → 74K-101K EUR
    46: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         74000, 101000),

    # 47: Brooksource - Business Data Analyst - Houston, TX - mid-senior
    # US IT staffing firm. Houston. Mid-senior BDA. Excel, SQL, Snowflake, Power BI.
    # Houston mid-senior: ~$80K-$105K USD → 74K-97K EUR
    47: (2000, "Indianapolis, USA", "501-1000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.5,
         74000, 97000),

    # 48: Talent Groups - Data Analyst - Quincy, MA - mid-senior
    # US IT staffing. Boston area. Mid-senior DA. Tableau, Snowflake.
    # Boston mid-senior DA: ~$90K-$115K USD → 83K-106K EUR
    48: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         83000, 106000),

    # 49: Thermo Fisher Scientific - Data Analyst III - Carlsbad, CA - not applicable
    # Major US life sciences company. DA III (senior-ish). Excel, Tableau, Azure, SQL, ETL, Power BI, AWS.
    # Carlsbad (San Diego area) senior DA: ~$95K-$125K USD → 87K-115K EUR
    49: (1956, "Waltham, USA", "10001+ employees",
         "Pharmaceutical & Biotechnology", "10B+", "Public Company", 4.0,
         87000, 115000),
}


def aplicar_lote_010():
    archivo = "lotes_gpt/lote_010_de_021.csv"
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
    print("=== LOTE 10 DE 21 COMPLETADO ===")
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
    aplicar_lote_010()
