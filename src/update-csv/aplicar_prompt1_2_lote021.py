"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 21 de 21.
Estimaciones manuales de salarios + info de empresa para 19 registros.
"""

import pandas as pd
import os


def format_range_salary(min_sal, max_sal):
    """Formatea el rango salarial: 45.000€ - 65.000€"""
    if min_sal == "N/A" or max_sal == "N/A":
        return "N/A"
    return f"{min_sal:,.0f}€ - {max_sal:,.0f}€".replace(",", ".")


# ── Datos estimados para cada registro (índice 0-18) ──────────────────────────
# Formato: (company_age, headquarters, size, sector, revenue, ownership, rating,
#           min_salary, max_salary)

ESTIMACIONES = {
    # 0: San Diego Metropolitan Transit System (MTS) - Support Services Data Analyst - San Diego, CA
    # Government transit agency, associate level, USD→EUR ×0.92
    # Base ~55K-70K USD for associate analyst at gov agency in San Diego
    0: (1981, "San Diego, USA", "1001-5000 employees",
        "Transportation & Logistics", "500M-1B", "Government", 3.5,
        50600, 64400),

    # 1: The Church of Jesus Christ of Latter-day Saints - Paid Intern - Data Analyst - Salt Lake City, UT
    # Non-profit, internship, part-time, USD→EUR ×0.92
    # Intern ~$18-22/hr part-time ≈ 18K-22K USD/yr → EUR
    1: (1830, "Salt Lake City, USA", "10001+ employees",
        "Government & Public Sector", "10B+", "Non-Profit", 3.9,
        16500, 20200),

    # 2: Diversified Energy Company - Production Data Analyst - Birmingham, AL
    # Public oil/gas company, entry level, USD→EUR ×0.92
    # Entry data analyst in Birmingham AL ~50K-65K USD
    2: (2001, "Birmingham, USA", "1001-5000 employees",
        "Energy & Utilities", "1B-5B", "Public Company", 3.2,
        46000, 59800),

    # 3: LinkedIn - Sr. Staff Data Scientist - Mountain View, CA
    # FAANG-tier (Microsoft subsidiary), Staff level (+60%), Silicon Valley (×2.0)
    # Sr Staff DS at LinkedIn: $250K-400K+ total comp, base ~$200K-280K USD
    # USD→EUR ×0.92
    3: (2002, "Sunnyvale, USA", "10001+ employees",
        "Information Technology", "10B+", "Subsidiary", 4.1,
        184000, 257600),

    # 4: New York Technology Partners - Data Analyst - no location (contract)
    # Small IT staffing/consulting, mid-senior level, contract rate
    # Contract Data Analyst mid-senior ~$80K-100K USD → EUR
    4: ("N/A", "New York, USA", "51-200 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        73600, 92000),

    # 5: IhaCo - Data Analyst - no location (remote, entry level)
    # Small unknown HR services company, entry level, remote
    # Entry data analyst ~$50K-65K USD → EUR
    5: ("N/A", "N/A", "11-50 employees",
        "Consulting & Professional Services", "<1M", "Private Company", "N/A",
        46000, 59800),

    # 6: AARATECH - Data Analyst (Banking & Finance) - no location
    # Small IT consulting, mid-senior level
    # Mid-senior Data Analyst ~$75K-100K USD → EUR
    6: ("N/A", "N/A", "51-200 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        64400, 92000),

    # 7: AARATECH - Data Analyst (CRM/Salesforce) - no location
    # Same company, mid-senior level
    7: ("N/A", "N/A", "51-200 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        64400, 92000),

    # 8: eTeam - Data Analyst III - Bellevue, WA (contract)
    # Staffing firm, contract, Bellevue WA (Seattle area ×1.5)
    # $61-66/hr = ~$127K-137K USD/yr → EUR
    8: (1999, "South Plainfield, USA", "1001-5000 employees",
        "Information Technology", "100M-500M", "Private Company", 3.4,
        116800, 126000),

    # 9: Convergenz - Data Analyst - Richardson, TX (contract, remote)
    # Small IT/real estate services, associate, contract
    # Description mentions $40-50/hr equivalent → ~$83K-104K USD → EUR
    9: ("N/A", "Richardson, USA", "51-200 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        76500, 96600),

    # 10: Bristol Myers Squibb - Data Analyst - Lawrenceville, NJ (contract)
    # Big pharma (+25%), mid-senior, contract
    # $60-67/hr = ~$125K-139K USD/yr → EUR, but contract so base ~$60-67/hr
    10: (1887, "New York, USA", "10001+ employees",
         "Pharmaceutical & Biotechnology", "10B+", "Public Company", 4.0,
         110400, 123600),

    # 11: SkyWater Search Partners - Data Support Analyst - Chicago, IL
    # Staffing/recruiting firm (client placement), entry level
    # Entry data analyst in Chicago ~$55K-65K USD → EUR
    # But description mentions $87.5K-$92.5K range → those are from LLM column
    # Entry level but with Python/API skills → ~$60K-70K USD
    11: ("N/A", "Minneapolis, USA", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         55200, 64400),

    # 12: NVIDIA - Sales Operations Data Analyst - Santa Clara, CA
    # FAANG-tier (+40%), mid-senior, Silicon Valley (×2.0)
    # NVIDIA mid-senior analyst ~$150K-200K USD base → EUR
    12: (1993, "Santa Clara, USA", "10001+ employees",
         "Information Technology", "10B+", "Public Company", 4.4,
         138000, 184000),

    # 13: Spot On Talent - NetSuite Data Analyst - Georgetown, TX
    # Staffing firm (client placement), associate level
    # NetSuite analyst in TX ~$70K-95K USD → EUR
    13: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         64400, 87400),

    # 14: Ripple - Business Insights Analyst - Chicago, IL
    # Crypto/fintech unicorn (+20% fintech, +25%), well-funded
    # Business Insights Analyst at Ripple ~$120K-170K USD → EUR
    14: (2012, "San Francisco, USA", "501-1000 employees",
         "Finance & Banking", "100M-500M", "Private Company", 3.8,
         110400, 156400),

    # 15: Workhuman - Senior Data Analyst, Marketing Analytics - Framingham, MA
    # HR tech company, mid-senior, Boston area (×1.3)
    # Senior Data Analyst ~$100K-130K USD → EUR
    15: (1999, "Framingham, USA", "1001-5000 employees",
         "Information Technology", "500M-1B", "Private Company", 4.0,
         92000, 119600),

    # 16: Agilent Technologies - Data Analyst/Data Scientist - Indiana (remote)
    # Large biotech/measurement company, associate level
    # Data Analyst at Agilent ~$75K-100K USD → EUR
    16: (1999, "Santa Clara, USA", "10001+ employees",
         "Pharmaceutical & Biotechnology", "5B-10B", "Public Company", 4.0,
         69000, 92000),

    # 17: AdventHealth - Research Data Analyst II - Orlando, FL
    # Large healthcare system, mid-level
    # Research Data Analyst in healthcare ~$60K-80K USD → EUR
    17: (1973, "Altamonte Springs, USA", "10001+ employees",
         "Healthcare", "10B+", "Non-Profit", 3.6,
         55200, 73600),

    # 18: IMC Trading - Compliance Data Analyst - Chicago, IL
    # Financial trading firm (+25% finance), entry level
    # Entry data analyst at trading firm Chicago ~$70K-90K USD → EUR
    18: (1989, "Amsterdam, Netherlands", "1001-5000 employees",
         "Finance & Banking", "1B-5B", "Private Company", 4.0,
         64400, 82800),
}


def aplicar_lote_021():
    archivo = "lotes_gpt/lote_021_de_021.csv"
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
        if age != "N/A" and rating != "N/A":
            empresas_conocidas += 1
        if age == "N/A" or hq == "N/A" or rating == "N/A":
            empresas_na += 1

    # ── Estadísticas ──
    print("\n=== ESTADÍSTICAS LOTE 21 DE 21 ===")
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
    print(f"  Sectores: {', '.join(sectores)}")

    # Rango salarial promedio
    avg_min = df["min_salary (GPT)"].mean()
    avg_max = df["max_salary (GPT)"].mean()
    print(f"  Rango salarial promedio: {avg_min:,.0f}€ - {avg_max:,.0f}€")

    # Guardar
    df.to_csv(archivo, index=False)
    print(f"\n💾 Guardado en: {archivo}")

    return df


if __name__ == "__main__":
    aplicar_lote_021()
