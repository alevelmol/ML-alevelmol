"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 11 de 21.
Estimaciones manuales de salarios + info de empresa para 50 registros.
Todos los registros son USA-based. Conversión USD → EUR: ×0.92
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
# ──── Todos USA-based (convertidos a EUR: USD × 0.92) ────

ESTIMACIONES = {
    # 0: Ricoh USA, Inc. - Advisory Analyst, Data - Exton, PA - not applicable
    # Japanese multinational (imaging/electronics/IT). 12+ yrs exp, Solution Architect level.
    # Snowflake, Oracle Analytics, Qlik. Very senior role.
    # Exton PA senior architect: ~$130K-$170K USD → 120K-156K EUR
    0: (1936, "Tokyo, Japan", "10001+ employees",
        "Information Technology", "10B+", "Public Company", 3.6,
        120000, 156000),

    # 1: New York Technology Partners - Data Analyst - El Segundo, CA - contract - mid-senior
    # Small IT staffing/consulting firm. Contract DA in LA area. SQL, data governance.
    # LA area contract mid-senior DA: ~$65K-$90K USD → 60K-83K EUR
    1: ("N/A", "New York, USA", "51-200 employees",
        "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
        60000, 83000),

    # 2: ALO - Data Analyst Intern - Beverly Hills, CA - internship
    # ALO Yoga, premium athleisure brand. Internship in Beverly Hills.
    # CA internship: ~$20-$25/hr annualized ~$40K-$50K USD → 37K-46K EUR
    2: (2007, "Beverly Hills, USA", "1001-5000 employees",
        "E-commerce & Retail", "500M-1B", "Private Company", "N/A",
        37000, 46000),

    # 3: Viant Technology - Data Analyst – IRIS.TV - Irvine, CA - mid-senior
    # US ad-tech company. Public. Dashboards, data visualization. Description says $60K-$71K.
    # $60K-$71K USD → 55K-65K EUR
    3: (1999, "Irvine, USA", "201-500 employees",
        "Media & Entertainment", "100M-500M", "Public Company", 3.2,
        55000, 65000),

    # 4: BIGO - Business Intelligence Analyst - Century City, LA (5 days on-site) - mid-senior
    # Chinese tech company (BIGO LIVE), subsidiary of JOYY Inc. Large.
    # LA mid-senior BI: ~$90K-$120K USD → 83K-110K EUR
    4: (2014, "Singapore", "5001-10000 employees",
        "Media & Entertainment", "1B-5B", "Subsidiary", 3.5,
        83000, 110000),

    # 5: Jump - Advisor AI - Data Analyst - remote US - mid-senior
    # AI startup. Description explicitly says $90K–$120K. 2-4 yrs exp.
    # $90K-$120K USD → 83K-110K EUR
    5: (2023, "N/A", "11-50 employees",
        "Information Technology", "1M-10M", "Startup", "N/A",
        83000, 110000),

    # 6: Allied Consultants, Inc. - Business Data Analyst - Austin, TX - contract - mid-senior
    # Small Austin-based IT consulting. Hybrid (3 remote, 2 onsite). Contract.
    # Austin mid-senior contract BDA: ~$75K-$100K USD → 69K-92K EUR
    6: ("N/A", "Austin, USA", "51-200 employees",
        "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
        69000, 92000),

    # 7: Inceed - Production Data Analyst - Catoosa, OK - entry level
    # US staffing firm. Description explicitly says $70K-$90K.
    # $70K-$90K USD → 64K-83K EUR
    7: (2016, "Tulsa, USA", "51-200 employees",
        "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
        64000, 83000),

    # 8: Rooms To Go - Business Data Analyst - Seffner, FL - entry level
    # Major US furniture retailer. Entry level in Florida. Corporate office.
    # FL entry DA: ~$55K-$70K USD → 51K-64K EUR
    8: (1991, "Seffner, USA", "5001-10000 employees",
        "E-commerce & Retail", "1B-5B", "Private Company", 3.3,
        51000, 64000),

    # 9: Jobgether - BI Analyst (Remote US) - entry level
    # Job platform posting on behalf of partner company. Remote US. Entry level BI.
    # Remote US entry BI: ~$60K-$80K USD → 55K-74K EUR
    9: (2021, "N/A", "11-50 employees",
        "Information Technology", "1M-10M", "Startup", "N/A",
        55000, 74000),

    # 10: Enexus Global Inc. - Data Quality Analyst (W2/1099) - Cupertino, CA - contract - mid-senior
    # IT consulting firm. Contract QA analyst. Bay Area.
    # Bay Area contract mid-senior: ~$80K-$110K USD → 74K-101K EUR
    10: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         74000, 101000),

    # 11: Agility Partners - Data Analyst - Columbus, OH - mid-senior
    # US IT staffing firm. Rebuilding client reporting platform. Columbus.
    # Columbus mid-senior DA: ~$70K-$90K USD → 64K-83K EUR
    11: (2015, "Seattle, USA", "201-500 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         64000, 83000),

    # 12: The Barcode Group - Data Analyst - Minneapolis, MN - entry level - remote
    # Retail analytics agency. Entry level DA. Remote (near Minneapolis preferred).
    # Remote entry DA: ~$55K-$70K USD → 51K-64K EUR
    12: ("N/A", "Minneapolis, USA", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         51000, 64000),

    # 13: Sierra Nevada Brewing Co. - Data Analyst I - remote - entry level
    # Major US craft brewery. Founded 1980. Entry level DA I. Food & Beverages.
    # Entry DA brewery: ~$60K-$80K USD → 55K-74K EUR
    13: (1980, "Chico, USA", "1001-5000 employees",
         "Food & Beverages", "500M-1B", "Private Company", 4.1,
         55000, 74000),

    # 14: Webologix Ltd/INC - Data Analyst - remote - entry level
    # Indian IT consulting operating in US. Entry level DA. SQL, Python, BI tools.
    # US entry DA: ~$55K-$70K USD → 51K-64K EUR
    14: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         51000, 64000),

    # 15: ONE Gas - Data Analyst II, Legal - Tulsa, OK - associate
    # US natural gas distribution. Public company. Legal ops DA. Tulsa.
    # Tulsa associate DA: ~$65K-$85K USD → 60K-78K EUR
    15: (2014, "Tulsa, USA", "1001-5000 employees",
         "Energy & Utilities", "1B-5B", "Public Company", 3.8,
         60000, 78000),

    # 16: JE Dunn Construction - Data Analyst - Kansas City, MO - entry level
    # Major US construction company. Employee-owned. Entry level DA.
    # KC entry DA: ~$55K-$70K USD → 51K-64K EUR
    16: (1924, "Kansas City, USA", "1001-5000 employees",
         "Construction", "1B-5B", "Private Company", 4.0,
         51000, 64000),

    # 17: Qualcomm - Staff Data Analyst - Austin, TX - not applicable
    # Major US semiconductor company. "Staff" = very senior. LLM: $130K-$185K.
    # $130K-$185K USD → 120K-170K EUR
    17: (1985, "San Diego, USA", "10001+ employees",
         "Information Technology", "10B+", "Public Company", 4.0,
         120000, 170000),

    # 18: Plaud - Data Analyst, Growth - San Francisco, CA - mid-senior
    # Chinese AI startup (note-taking AI). 1.5M+ users. SF. Growth analyst.
    # SF mid-senior startup: ~$100K-$140K USD → 92K-129K EUR
    18: (2023, "N/A", "51-200 employees",
         "Information Technology", "10M-50M", "Startup", "N/A",
         92000, 129000),

    # 19: Brooksource - Data Analyst - Atlanta, GA - contract - mid-senior
    # US IT staffing firm. Description says $35-$42/hr. Atlanta, on-site 5 days.
    # $35-$42/hr × 2080 = $72.8K-$87.4K USD → 67K-80K EUR
    19: (2000, "Indianapolis, USA", "501-1000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.5,
         67000, 80000),

    # 20: Bespoke Technologies, Inc. - Data Engineer Analyst - Herndon, VA - mid-senior
    # US defense/intel IT company. Senior level. TS/SCI clearance required.
    # DC area senior with clearance: ~$110K-$150K USD → 101K-138K EUR
    20: ("N/A", "Herndon, USA", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         101000, 138000),

    # 21: BryceTech - Communications Data Analyst - Dayton, OH - associate
    # Aerospace/defense consulting. NASA, DoD. Dayton (Wright-Patterson AFB area).
    # Dayton associate DA defense: ~$65K-$85K USD → 60K-78K EUR
    21: (2017, "Washington, USA", "201-500 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", "N/A",
         60000, 78000),

    # 22: TalentOla - Business System Analyst - Philadelphia, PA - contract - mid-senior
    # Small recruiting/staffing firm. BSA for healthcare (Payer domain). SQL, DWH. Contract.
    # Philly mid-senior BSA contract: ~$85K-$110K USD → 78K-101K EUR
    22: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         78000, 101000),

    # 23: Nexus Consulting - Finance & Data Research Analyst (Remote) - contract - remote
    # Small consulting firm. Part-time remote role. Finance research.
    # Part-time remote contract: ~$50K-$70K USD → 46K-64K EUR
    23: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         46000, 64000),

    # 24: Kraken - Data Analyst, Product - remote - mid-senior
    # Major US crypto exchange. Remote. Mid-senior product DA. Crypto pays well.
    # Crypto remote mid-senior: ~$110K-$150K USD → 101K-138K EUR
    24: (2011, "San Francisco, USA", "1001-5000 employees",
         "Financial Services", "500M-1B", "Private Company", 3.5,
         101000, 138000),

    # 25: Latham & Watkins - WE Senior Analyst - Data & Analytics - New York, NY - associate
    # Top-tier global law firm. Senior Analyst D&A. NYC.
    # NYC law firm senior analyst: ~$100K-$130K USD → 92K-120K EUR
    25: (1934, "Los Angeles, USA", "5001-10000 employees",
         "Law Practice", "5B-10B", "Partnership", 4.0,
         92000, 120000),

    # 26: NYC Dept of Health and Mental Hygiene - Drug-Checking Data Analyst - Queens, NY - mid-senior
    # NYC government. Bureau of Alcohol and Drug Use. Public health.
    # NYC government mid-senior: ~$75K-$95K USD → 69K-87K EUR
    26: ("N/A", "New York, USA", "5001-10000 employees",
         "Healthcare", "1B-5B", "Government", "N/A",
         69000, 87000),

    # 27: Seattle Children's - Data Analyst - Epic Cogito - Seattle, WA - entry level - remote
    # Major children's hospital. Seattle. Entry level. Healthcare analytics (Epic Cogito).
    # Seattle entry healthcare DA: ~$70K-$95K USD → 64K-87K EUR
    27: (1907, "Seattle, USA", "5001-10000 employees",
         "Healthcare", "1B-5B", "Non-Profit", 4.2,
         64000, 87000),

    # 28: New York Technology Partners - Data Analyst (SQL) - contract - mid-senior
    # Same IT staffing firm as idx 1. Contract DA with SQL focus. No location specified.
    # US mid-senior contract DA: ~$70K-$90K USD → 64K-83K EUR
    28: ("N/A", "New York, USA", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         64000, 83000),

    # 29: Emonics LLC - Data Analyst - Seattle, WA - entry level
    # Indian IT staffing firm. Entry level supply chain DA. Seattle.
    # Seattle entry DA: ~$60K-$75K USD → 55K-69K EUR
    29: ("N/A", "N/A", "201-500 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         55000, 69000),

    # 30: Emonics LLC - Data Analyst - Washington, DC - entry level
    # Same staffing firm. DC. Entry level but description mentions ML.
    # DC entry DA: ~$65K-$85K USD → 60K-78K EUR
    30: ("N/A", "N/A", "201-500 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         60000, 78000),

    # 31: Intertek - Data Analyst - Kentwood, MI - on-site - entry level
    # Major British testing/inspection company. US operations. On-site Michigan.
    # MI entry DA: ~$50K-$65K USD → 46K-60K EUR
    31: (1885, "London, UK", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.3,
         46000, 60000),

    # 32: iStaff - Data Analyst - Tallassee, AL - not applicable
    # Small staffing firm. Alabama. Quality Systems Analyst role.
    # AL DA: ~$50K-$65K USD → 46K-60K EUR
    32: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         46000, 60000),

    # 33: Joinrs - Data Analyst (Nike) - no location - entry level
    # Posted by Joinrs platform but actual employer is Nike. Nike entry DA.
    # Nike entry DA: ~$65K-$85K USD → 60K-78K EUR
    33: (1964, "Beaverton, USA", "10001+ employees",
         "E-commerce & Retail", "10B+", "Public Company", 4.0,
         60000, 78000),

    # 34: Pentangle Tech Services | P5 Group - Data Analyst - Tampa, FL - associate
    # IT staffing. Contract-to-hire. Tampa/Jersey City. Oracle ERP Cloud Reporting. Kanban.
    # Tampa associate DA: ~$65K-$85K USD → 60K-78K EUR
    34: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         60000, 78000),

    # 35: MIT Lincoln Laboratory - Data Analyst - Lexington, MA - entry level
    # MIT's R&D center for national defense. Prestigious. Entry level.
    # MIT Lincoln Lab entry: ~$75K-$95K USD → 69K-87K EUR
    35: (1951, "Lexington, USA", "1001-5000 employees",
         "Defense & Space Manufacturing", "500M-1B", "Non-Profit", 4.3,
         69000, 87000),

    # 36: Texas GovLink, Inc. - Senior Data Analyst - Austin, TX - contract - mid-senior - remote
    # Austin-based IT consulting. Senior DA. Contract. Remote.
    # Austin senior contract DA: ~$85K-$110K USD → 78K-101K EUR
    36: ("N/A", "Austin, USA", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         78000, 101000),

    # 37: nLeague - Data Analyst - Denver, CO - associate - remote
    # Indian IT staffing. CO state agency. Informatica ETL. Remote.
    # Denver associate DA: ~$65K-$80K USD → 60K-74K EUR
    37: ("N/A", "N/A", "201-500 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         60000, 74000),

    # 38: Booz Allen Hamilton - Data Analyst - Dayton, OH - not applicable - remote
    # Major US defense/gov consulting firm. Dayton. Security clearance environment.
    # Booz Allen Dayton DA: ~$75K-$105K USD → 69K-97K EUR
    38: (1914, "McLean, USA", "10001+ employees",
         "Consulting & Professional Services", "5B-10B", "Public Company", 3.7,
         69000, 97000),

    # 39: First Horizon Bank - Procurement Data Analyst - Knoxville, TN - mid-senior
    # Regional US bank. Mid-senior procurement DA. On-site Knoxville or Charlotte.
    # Knoxville mid-senior DA: ~$65K-$85K USD → 60K-78K EUR
    39: (1864, "Memphis, USA", "5001-10000 employees",
         "Finance & Banking", "1B-5B", "Public Company", 3.6,
         60000, 78000),

    # 40: AndHealth - Senior Data Analyst, Pharmacy - Columbus, OH - mid-senior
    # Healthcare tech startup. Senior DA. Columbus. Pharmacy analytics.
    # Columbus senior DA healthcare: ~$90K-$120K USD → 83K-110K EUR
    40: (2020, "Columbus, USA", "201-500 employees",
         "Healthcare", "50M-100M", "Startup", "N/A",
         83000, 110000),

    # 41: rockITdata - Data Governance Analyst - remote - mid-senior
    # Small US defense/healthcare IT consulting (SDVOSB). AI, automation. Remote.
    # Remote mid-senior data governance: ~$80K-$105K USD → 74K-97K EUR
    41: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         74000, 97000),

    # 42: FBT Gibbons - BI & Visualization Specialist - Columbus, OH - mid-senior
    # National US law firm (~1500 employees, 25 offices). Mid-senior BI/viz.
    # Columbus mid-senior BI at law firm: ~$80K-$100K USD → 74K-92K EUR
    42: (1926, "Newark, USA", "1001-5000 employees",
         "Law Practice", "500M-1B", "Private Company", 3.5,
         74000, 92000),

    # 43: Talently - Senior Data Analyst - New York, NY - mid-senior
    # Recruiting platform. Description says $90K-$120K. Financial services company in NYC.
    # $90K-$120K USD → 83K-110K EUR
    43: ("N/A", "New York, USA", "11-50 employees",
         "Financial Services", "1M-10M", "Private Company", "N/A",
         83000, 110000),

    # 44: Govini - Data Analyst - Arlington, VA - entry level
    # Defense tech company. Software for Defense Acquisition. Entry level DA.
    # Arlington entry DA defense tech: ~$70K-$90K USD → 64K-83K EUR
    44: (2011, "Arlington, USA", "201-500 employees",
         "Information Technology", "50M-100M", "Private Company", 3.5,
         64000, 83000),

    # 45: Safe-Guard Products International - Data Analyst II - Atlanta, GA - mid-senior
    # Financial services/warranty company. DA II. Atlanta. Hybrid.
    # Atlanta mid-senior DA: ~$75K-$95K USD → 69K-87K EUR
    45: (1992, "Atlanta, USA", "501-1000 employees",
         "Financial Services", "500M-1B", "Private Company", 3.5,
         69000, 87000),

    # 46: DHL Supply Chain - Business Data Analyst II - Zebulon, NC - mid-senior
    # Major logistics company. Description explicitly says $55K-$90K salary range.
    # $55K-$90K USD → 51K-83K EUR
    46: (1969, "Bonn, Germany", "10001+ employees",
         "Transportation & Logistics", "10B+", "Subsidiary", 3.5,
         51000, 83000),

    # 47: Zynga - Data Analyst - Player Success - Chicago, IL - entry level
    # Major gaming company (subsidiary of Take-Two Interactive). Entry level. Chicago.
    # Entry DA gaming Chicago: ~$70K-$90K USD → 64K-83K EUR
    47: (2007, "San Francisco, USA", "1001-5000 employees",
         "Media & Entertainment", "1B-5B", "Subsidiary", 3.8,
         64000, 83000),

    # 48: Mastech Digital - Data Analyst - remote - contract - mid-senior
    # US IT staffing (Indian-founded). Public. Contract DA for KPMG project.
    # Contract mid-senior DA: ~$70K-$90K USD → 64K-83K EUR
    48: (1997, "Pittsburgh, USA", "1001-5000 employees",
         "Information Technology", "100M-500M", "Public Company", 3.5,
         64000, 83000),

    # 49: Crossing Hurdles - Human Data Analyst - remote - contract - associate
    # Small consulting firm. Description says $40-$55/hr. Part-time (10-40 hrs/week).
    # At ~25 hrs/week avg × 50 weeks × $47.50 = ~$59K USD → 54K EUR avg.
    # Range: ~$45K-$80K USD → 41K-74K EUR
    49: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         41000, 74000),
}


def aplicar_lote_011():
    archivo = "lotes_gpt/lote_011_de_021.csv"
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
    print("=== LOTE 11 DE 21 COMPLETADO ===")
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
    aplicar_lote_011()
