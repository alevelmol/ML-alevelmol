"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 1 de 21.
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
    # 0: Lucentra Group - Data Analysis Internship - Seville
    0: ("N/A", "N/A", "11-50 employees",
        "Consulting & Professional Services", "<1M", "Startup", "N/A",
        8000, 14000),
    # 1: Lucentra Group - Data Analysis Internship - Ribarroja
    1: ("N/A", "N/A", "11-50 employees",
        "Consulting & Professional Services", "<1M", "Startup", "N/A",
        8000, 14000),
    # 2: Lucentra Group - Data Analysis Internship - Barcelona
    2: ("N/A", "N/A", "11-50 employees",
        "Consulting & Professional Services", "<1M", "Startup", "N/A",
        9000, 15000),
    # 3: Logicalis Spain - Data Analyst Junior - Madrid
    3: (1997, "London, UK", "5001-10000 employees",
        "Information Technology", "1B-5B", "Subsidiary", 3.5,
        22000, 28000),
    # 4: Omnitel - BI Specialist - Spain (remote, description says 30K-35K)
    4: ("N/A", "N/A", "51-200 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        30000, 35000),
    # 5: Aditelsa - Analista de datos - Madrid
    5: ("N/A", "Madrid, Spain", "51-200 employees",
        "Information Technology", "1M-10M", "Private Company", "N/A",
        28000, 38000),
    # 6: WTW - Data Analyst Intern - Madrid
    6: (1828, "London, UK", "10001+ employees",
        "Consulting & Professional Services", "5B-10B", "Public Company", 3.7,
        12000, 18000),
    # 7: JCARRION - Analista de Datos Junior - Almería
    7: ("N/A", "Almería, Spain", "201-500 employees",
        "Transportation & Logistics", "10M-50M", "Private Company", "N/A",
        18000, 24000),
    # 8: Mindrift - Freelance Data Science Expert - remote (part-time, $58/h max)
    8: (2023, "N/A", "51-200 employees",
        "Information Technology", "1M-10M", "Startup", "N/A",
        35000, 50000),
    # 9: eDreams ODIGEO - Finance Data Analyst - Barcelona
    9: (1999, "Barcelona, Spain", "1001-5000 employees",
        "E-commerce & Retail", "500M-1B", "Public Company", 3.8,
        28000, 36000),
    # 10: Omya - Data Quality Assistant - Barcelona (temporary, part-time)
    10: (1884, "Oftringen, Switzerland", "5001-10000 employees",
         "Manufacturing", "1B-5B", "Private Company", 3.5,
         18000, 24000),
    # 11: Lognext - Data Analyst - Madrid
    11: ("N/A", "Madrid, Spain", "11-50 employees",
         "Information Technology", "<1M", "Startup", "N/A",
         26000, 34000),
    # 12: Savills España - Junior Data Analyst - Madrid
    12: (1855, "London, UK", "10001+ employees",
         "Real Estate", "1B-5B", "Public Company", 3.7,
         18000, 24000),
    # 13: Empowering Knowledge Automotive - Power BI (1/2 Jornada) - Martorell
    13: ("N/A", "Martorell, Spain", "11-50 employees",
         "Automotive", "1M-10M", "Private Company", "N/A",
         14000, 20000),
    # 14: MSX International - Data Analyst Contact Center - Madrid
    14: (1931, "Southfield, USA", "5001-10000 employees",
         "Consulting & Professional Services", "500M-1B", "Private Company", 3.3,
         22000, 28000),
    # 15: WPP Media - Data Analyst - Madrid
    15: (1985, "London, UK", "10001+ employees",
         "Media & Entertainment", "10B+", "Public Company", 3.5,
         35000, 48000),
    # 16: Contentsquare - Staff Product Data Analyst - Barcelona
    16: (2012, "Paris, France", "1001-5000 employees",
         "Information Technology", "100M-500M", "Private Company", 4.0,
         55000, 75000),
    # 17: JD Sports Iberia - Property Data Analyst - Alicante
    17: (1981, "Bury, UK", "10001+ employees",
         "E-commerce & Retail", "5B-10B", "Public Company", 3.4,
         30000, 40000),
    # 18: dLocal - Operations Response Data Analyst - Barcelona
    18: (2016, "Montevideo, Uruguay", "501-1000 employees",
         "Finance & Banking", "100M-500M", "Public Company", 3.8,
         32000, 42000),
    # 19: Benjamin - Product Data Analyst - no location
    19: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         35000, 48000),
    # 20: Criteo - Data Analyst Solutions & Innovation - Barcelona
    20: (2005, "Paris, France", "1001-5000 employees",
         "Information Technology", "1B-5B", "Public Company", 3.9,
         30000, 40000),
    # 21: ENGIE España - Analyst for Power Data & Settlements - Madrid
    21: (2008, "Courbevoie, France", "10001+ employees",
         "Energy & Utilities", "10B+", "Public Company", 3.8,
         35000, 48000),
    # 22: MORCHEM - Data & BI Analyst - Fontanar
    22: ("N/A", "Fontanar, Spain", "201-500 employees",
         "Manufacturing", "10M-50M", "Private Company", "N/A",
         25000, 35000),
    # 23: Bosonit - Data Governance Analyst - no location
    23: (2014, "Logroño, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         28000, 38000),
    # 24: Kantox - FX Data Analyst Intern - Barcelona
    24: (2011, "Barcelona, Spain", "201-500 employees",
         "Finance & Banking", "10M-50M", "Subsidiary", 3.8,
         12000, 18000),
    # 25: Eventim España - BI Specialist - Madrid
    25: (1996, "Bremen, Germany", "1001-5000 employees",
         "Media & Entertainment", "1B-5B", "Public Company", 3.5,
         35000, 48000),
    # 26: dLocal - Data Analyst for Compliance - no location
    26: (2016, "Montevideo, Uruguay", "501-1000 employees",
         "Finance & Banking", "100M-500M", "Public Company", 3.8,
         35000, 45000),
    # 27: Logicalis Spain - Consultor Senior PowerBI - Madrid
    27: (1997, "London, UK", "5001-10000 employees",
         "Information Technology", "1B-5B", "Subsidiary", 3.5,
         38000, 52000),
    # 28: METRICA - Data Analyst (Remoto) - no location
    28: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         32000, 42000),
    # 29: Werfen - Senior Data Analyst - no location
    29: (1966, "Barcelona, Spain", "5001-10000 employees",
         "Healthcare", "1B-5B", "Private Company", 3.8,
         42000, 55000),
    # 30: Visium - Data & AI Strategy Analyst - Barcelona (entry level)
    30: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         25000, 32000),
    # 31: Scopely - Marketing Data Analyst Monopoly Go! - Barcelona
    31: (2011, "Los Angeles, USA", "1001-5000 employees",
         "Media & Entertainment", "500M-1B", "Subsidiary", 3.8,
         38000, 52000),
    # 32: papernest - Data Analysis Internship - Barcelona
    32: (2015, "Paris, France", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.6,
         10000, 16000),
    # 33: Logicalis Spain - Data Analyst Power BI - no location
    33: (1997, "London, UK", "5001-10000 employees",
         "Information Technology", "1B-5B", "Subsidiary", 3.5,
         28000, 36000),
    # 34: LIS Data Solutions ES - Analista de Datos - Santa Cruz de Bezana
    34: ("N/A", "Santa Cruz de Bezana, Spain", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         24000, 32000),
    # 35: Europ Assistance - Data Analyst - Madrid
    35: (1963, "Paris, France", "5001-10000 employees",
         "Finance & Banking", "1B-5B", "Subsidiary", 3.5,
         33000, 43000),
    # 36: VidaCaixa - Data Management Analyst - Barcelona
    36: (1904, "Barcelona, Spain", "1001-5000 employees",
         "Finance & Banking", "1B-5B", "Subsidiary", 3.7,
         30000, 40000),
    # 37: Deutsche Telekom - Senior CX Researcher - Barcelona
    37: (1996, "Bonn, Germany", "10001+ employees",
         "Telecommunications", "10B+", "Public Company", 3.8,
         48000, 62000),
    # 38: Tessera - Junior Data Analyst - Madrid
    38: ("N/A", "Madrid, Spain", "11-50 employees",
         "Information Technology", "<1M", "Startup", "N/A",
         22000, 28000),
    # 39: Prima - Data Analyst - Madrid (insurtech)
    39: (2015, "Milan, Italy", "1001-5000 employees",
         "Finance & Banking", "1B-5B", "Private Company", 3.8,
         33000, 43000),
    # 40: aramco - Data Management Analyst - Madrid
    40: (1933, "Dhahran, Saudi Arabia", "10001+ employees",
         "Energy & Utilities", "10B+", "Public Company", 4.0,
         50000, 70000),
    # 41: aramco - Data Management Analyst - Madrid (duplicate)
    41: (1933, "Dhahran, Saudi Arabia", "10001+ employees",
         "Energy & Utilities", "10B+", "Public Company", 4.0,
         50000, 70000),
    # 42: Plexus Tech - Analista Funcional - Madrid
    42: (2010, "A Coruña, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.4,
         30000, 40000),
    # 43: Booksy - Data Analyst - no location
    43: (2015, "Warsaw, Poland", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.7,
         38000, 50000),
    # 44: Between Technology - Data Analyst Power BI - Barcelona
    44: (2005, "Barcelona, Spain", "501-1000 employees",
         "Information Technology", "10M-50M", "Private Company", 3.3,
         28000, 36000),
    # 45: Mercadona Tech - Domain Data Analyst - Madrid
    45: (2018, "Valencia, Spain", "201-500 employees",
         "E-commerce & Retail", "10B+", "Subsidiary", 3.8,
         32000, 42000),
    # 46: n8n - Sr Customer Data Analyst - Remote Europe
    46: (2019, "Berlin, Germany", "51-200 employees",
         "Information Technology", "10M-50M", "Startup", 4.2,
         55000, 72000),
    # 47: Socialpoint - Senior Data Analyst - Barcelona
    47: (2008, "Barcelona, Spain", "201-500 employees",
         "Media & Entertainment", "50M-100M", "Subsidiary", 3.8,
         40000, 55000),
    # 48: Q-tech - Data Analyst - Barcelona (Retail Pharmacies)
    48: ("N/A", "Barcelona, Spain", "51-200 employees",
         "Healthcare", "1M-10M", "Private Company", "N/A",
         26000, 34000),
    # 49: SetoPay - Data Analyst Payments - Marbella
    49: ("N/A", "Marbella, Spain", "11-50 employees",
         "Finance & Banking", "1M-10M", "Startup", "N/A",
         24000, 32000),
}


def aplicar_lote_001():
    archivo = "lotes_gpt/lote_001_de_021.csv"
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
    print("=== LOTE 1 DE 21 COMPLETADO ===")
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
    aplicar_lote_001()
