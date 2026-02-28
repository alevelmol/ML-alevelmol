"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 7 de 21.
Estimaciones manuales de salarios + info de empresa para 50 registros.
Todos los puestos son USA → USD × 0.92 = EUR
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
#           min_salary_eur, max_salary_eur)
# Conversión: USD × 0.92 = EUR

ESTIMACIONES = {
    # 0: Coda Search│Staffing - Equity Data Analyst - Trading Firm in Midtown - NYC - associate
    # Coda Search is a small staffing/recruiting agency. Client is a trading firm in NYC.
    # Associate (1-5 yrs), financial services, SQL/VBA/Python. $80K-$115K USD
    0: ("N/A", "New York, USA", "11-50 employees",
        "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
        73600, 105800),

    # 1: Virta Health - Senior People Data Analyst - remote - mid-senior
    # Health tech, raised $350M+. Description: $92,000-$108,386.
    1: (2015, "San Francisco, USA", "201-500 employees",
        "Healthcare", "50M-100M", "Private Company", 3.8,
        84640, 99715),

    # 2: DSV - Global Transport and Logistics - Business/Data Analyst - Whitestown, IN - entry level
    # Major Danish logistics company. Entry level in Indiana.
    # $55K-$75K USD → EUR
    2: (1976, "Hedehusene, Denmark", "10001+ employees",
        "Transportation & Logistics", "10B+", "Public Company", 3.5,
        50600, 69000),

    # 3: Tremendous - Senior Data Analyst - NYC - mid-senior - remote
    # Payment platform startup. Description: $160,000-$190,000.
    3: (2015, "New York, USA", "51-200 employees",
        "Information Technology", "10M-50M", "Private Company", "N/A",
        147200, 174800),

    # 4: Circle K - Lead Data Analyst (Global Data and Analytics) - Charlotte, NC - mid-senior
    # Convenience store chain (subsidiary of Alimentation Couche-Tard).
    # Description: $90,000-$100,000.
    4: (1951, "Tempe, USA", "10001+ employees",
        "E-commerce & Retail", "10B+", "Subsidiary", 3.4,
        82800, 92000),

    # 5: hims & hers - Sr. Data Analyst, Marketing - remote - mid-senior
    # Health & wellness platform, public company. No explicit salary.
    # Sr analyst, tech/health company, remote. $130K-$160K USD
    5: (2017, "San Francisco, USA", "1001-5000 employees",
        "Healthcare", "1B-5B", "Public Company", 3.6,
        119600, 147200),

    # 6: LifeMoves - Philanthropy Data Analyst - Santa Clara, CA - mid-senior
    # Nonprofit fighting homelessness in Bay Area. $80K-$105K USD
    6: (1987, "Santa Clara, USA", "201-500 employees",
        "Healthcare", "10M-50M", "Non-Profit", 3.8,
        73600, 96600),

    # 7: Constellation West - Data Analyst-NC3 - Offutt Air Force Base, NE - mid-senior
    # Defense contractor. TS/SCI clearance required. $100K-$140K USD
    7: (2002, "Chantilly, USA", "201-500 employees",
        "Aerospace & Defense", "50M-100M", "Private Company", "N/A",
        92000, 128800),

    # 8: ExxonMobil - Data Analyst - Houston, TX - mid-senior
    # Major oil company. $100K-$130K USD
    8: (1999, "Spring, USA", "10001+ employees",
        "Energy & Utilities", "10B+", "Public Company", 4.0,
        92000, 119600),

    # 9: Brooksource - Senior Data Analyst - Orlando, FL - mid-senior - remote
    # IT staffing company (part of Eight Eleven Group). $85K-$110K USD
    9: (2000, "Indianapolis, USA", "1001-5000 employees",
        "Consulting & Professional Services", "100M-500M", "Private Company", 3.5,
        78200, 101200),

    # 10: Turo - Senior Data Analyst - San Francisco, CA - mid-senior
    # Car-sharing marketplace. Description: $146,000-$182,000 in SF.
    10: (2009, "San Francisco, USA", "501-1000 employees",
         "Information Technology", "500M-1B", "Private Company", 3.8,
         134320, 167440),

    # 11: Mutual of Omaha Mortgage - BI Reporting Analyst (Power BI) - San Diego remote - mid-senior
    # Subsidiary of Mutual of Omaha. Description: $75,000-$90,000.
    11: (1909, "Omaha, USA", "1001-5000 employees",
         "Finance & Banking", "1B-5B", "Subsidiary", 3.5,
         69000, 82800),

    # 12: Fanatics - Data Analyst III - Denver, CO - mid-senior - remote
    # Sports merchandise/betting. Description: $100,500-$124,000.
    12: (1995, "Jacksonville, USA", "10001+ employees",
         "E-commerce & Retail", "5B-10B", "Private Company", 3.7,
         92460, 114080),

    # 13: Mastech Digital - Data Analyst - Irving, TX - mid-senior
    # IT staffing company. $75K-$95K USD
    13: (1997, "Pittsburgh, USA", "1001-5000 employees",
         "Information Technology", "100M-500M", "Public Company", 3.3,
         69000, 87400),

    # 14: Elder Research - Data Analyst (Remote) - mid-senior - remote
    # Analytics consultancy. $80K-$110K USD
    14: (1995, "Charlottesville, USA", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", 4.0,
         73600, 101200),

    # 15: Scale AI - Data Analyst, GenAI Marketplace - mid-senior
    # AI data platform, unicorn. Description: $149,600-$187,000.
    15: (2016, "San Francisco, USA", "1001-5000 employees",
         "Information Technology", "500M-1B", "Private Company", 3.5,
         137632, 172040),

    # 16: OpenAI - People Data Automation Analyst - San Francisco, CA - mid-senior - remote
    # Top AI company. No explicit salary. $140K-$180K USD
    16: (2015, "San Francisco, USA", "1001-5000 employees",
         "Information Technology", "1B-5B", "Private Company", 4.2,
         128800, 165600),

    # 17: Deltek - Senior Data Analyst - remote - mid-senior
    # Enterprise software. Description: $80,000-$125,000.
    17: (1983, "Herndon, USA", "1001-5000 employees",
         "Information Technology", "500M-1B", "Private Company", 3.8,
         73600, 115000),

    # 18: SelectQuote Insurance Services - Data Analyst I - entry level
    # Insurance distribution. Entry level. $50K-$65K USD
    18: (1985, "Overland Park, USA", "1001-5000 employees",
         "Finance & Banking", "500M-1B", "Public Company", 3.2,
         46000, 59800),

    # 19: Lockton - Data Analyst I - Pharmacy - Dallas, TX - entry level
    # Largest privately held insurance brokerage. Entry level. $55K-$70K USD
    19: (1966, "Kansas City, USA", "5001-10000 employees",
         "Finance & Banking", "1B-5B", "Private Company", 4.0,
         50600, 64400),

    # 20: Insight Global - Data Analyst - Marlborough, MA - entry level - remote
    # Large staffing company. Entry level. $50K-$65K USD
    20: (2001, "Atlanta, USA", "5001-10000 employees",
         "Consulting & Professional Services", "1B-5B", "Private Company", 3.7,
         46000, 59800),

    # 21: DataAnnotation - Data Analyst - Vermont - entry level - remote
    # AI training data platform. Gig/freelance work ~$40/hr. $45K-$65K equiv.
    21: (2019, "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         41400, 59800),

    # 22: DataAnnotation - Data Analyst - New Mexico - entry level - remote
    22: (2019, "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         41400, 59800),

    # 23: DataAnnotation - Data Analyst - Oregon - entry level - remote
    23: (2019, "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         41400, 59800),

    # 24: SmartLight Analytics - Sr. Data Analyst - Plano, TX - mid-senior - remote
    # Small analytics company, healthcare claims. $85K-$110K USD
    24: ("N/A", "Plano, USA", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         78200, 101200),

    # 25: Oxford Global Resources - Data Warehouse Analyst - mid-senior
    # IT staffing/consulting. $80K-$110K USD
    25: (1984, "Beverly, USA", "501-1000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.4,
         73600, 101200),

    # 26: DataAnnotation - Data Analyst - Indiana - entry level - remote
    26: (2019, "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         41400, 59800),

    # 27: DataAnnotation - Data Analyst - Wyoming - entry level - remote
    27: (2019, "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         41400, 59800),

    # 28: DataAnnotation - Data Analyst - Kentucky - entry level - remote
    28: (2019, "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         41400, 59800),

    # 29: Omada Health - Senior Data Analyst, Growth Marketing Analytics - director - remote
    # Health tech. Description: $142,600-$178,300 (CA/NY).
    29: (2011, "San Francisco, USA", "501-1000 employees",
         "Healthcare", "100M-500M", "Private Company", 3.8,
         131192, 164036),

    # 30: Michael Page - Data Analyst - Stamford, CT - entry level
    # Global recruiting firm (PageGroup subsidiary). Description: ~$59K-$72K.
    30: (1976, "London, UK", "5001-10000 employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.7,
         54280, 66240),

    # 31: Forbes Technical Consulting - HRIT Reporting and Data Analyst - Chicago - associate
    # Small IT consulting firm. Contract position. $55K-$75K USD
    31: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         50600, 69000),

    # 32: Lyft - Senior Analyst, Market Insights - San Francisco County, CA
    # Ride-sharing company. Description: $136,000-$172,500.
    32: (2012, "San Francisco, USA", "1001-5000 employees",
         "Transportation & Logistics", "1B-5B", "Public Company", 3.7,
         125120, 158700),

    # 33: The Phoenix Group - Data Analyst - associate
    # Likely a staffing/recruiting firm. Description: $100K-$120K.
    33: ("N/A", "N/A", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         92000, 110400),

    # 34: Cardinal Health - Data Analyst, Data Analytics - Ohio - entry level
    # Major healthcare company. Description: $80,900-$115,500.
    34: (1971, "Dublin, USA", "10001+ employees",
         "Healthcare", "10B+", "Public Company", 3.6,
         74428, 106260),

    # 35: Truveta - Healthcare Data Analyst, Data Ecosystem Team - mid-senior
    # Health data startup. Description: $105,000-$130,000.
    35: (2020, "Seattle, USA", "201-500 employees",
         "Healthcare", "10M-50M", "Private Company", 4.0,
         96600, 119600),

    # 36: Realtor.com - Data Analyst - Austin, TX - remote
    # Real estate platform (owned by News Corp/Move Inc). $70K-$95K USD
    36: (1996, "Santa Clara, USA", "1001-5000 employees",
         "Real Estate", "500M-1B", "Subsidiary", 3.8,
         64400, 87400),

    # 37: Equativ - Data Analyst - New York, NY - remote
    # Ad tech company (formerly Smart AdServer). $70K-$95K USD
    37: (2001, "Paris, France", "501-1000 employees",
         "Information Technology", "100M-500M", "Private Company", 3.5,
         64400, 87400),

    # 38: Haystack - Data Analyst - mid-senior - remote
    # Description: $77,600-$176,000 (wide range).
    38: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         71392, 161920),

    # 39: Heyer Expectations LLC - Data Analyst - Oakland, CA - entry level
    # Very small consulting/services company, contract role. $55K-$70K USD
    39: ("N/A", "Oakland, USA", "1-10 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         50600, 64400),

    # 40: Zest AI - Senior Data Analyst - entry level (title says Senior)
    # AI fintech for lending, founded 2009. $90K-$120K USD
    40: (2009, "Los Angeles, USA", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", 3.8,
         82800, 110400),

    # 41: Lensa - Data Analyst (Remote) - Columbus, OH - mid-senior - remote
    # Job aggregator. Description: $105,000-$110,000.
    41: (2016, "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         96600, 101200),

    # 42: Solomon Page - Senior Data Analyst - mid-senior
    # Staffing/recruiting firm in NYC. $90K-$120K USD
    42: (1990, "New York, USA", "201-500 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
         82800, 110400),

    # 43: The Walt Disney Company - Sr Data Analyst - New York, NY - mid-senior
    # Major entertainment conglomerate. Description: $123K-$165K (NYC).
    43: (1923, "Burbank, USA", "10001+ employees",
         "Media & Entertainment", "10B+", "Public Company", 4.0,
         113160, 151800),

    # 44: TALENT Software Services - Operational Data Analyst - Denver, CO - mid-senior
    # Small IT staffing firm, contract-to-hire. $75K-$100K USD
    44: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         69000, 92000),

    # 45: Lensa - Analyst, Data and Analysis - Boston, MA - entry level
    # Job aggregator. Description: $55,765-$82,208.
    45: (2016, "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         51304, 75631),

    # 46: Lensa - Data Analyst - New York, NY - entry level
    # Job aggregator. Description: Min $52,426, Max $60,246.
    46: (2016, "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         48232, 55426),

    # 47: THOR Solutions, LLC - Data Analyst (Navy/DoD) - San Diego, CA - entry level - remote
    # Small defense contractor. $55K-$75K USD
    47: (2009, "San Diego, USA", "51-200 employees",
         "Aerospace & Defense", "10M-50M", "Private Company", "N/A",
         50600, 69000),

    # 48: Tetra Tech - Data Analyst - Nashville, TN - entry level
    # Environmental/engineering consulting. Entry level. $55K-$70K USD
    48: (1966, "Pasadena, USA", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.7,
         50600, 64400),

    # 49: Walmart Data Ventures - Data Analyst II - Data Ventures - Bentonville, AR - mid-senior
    # Walmart subsidiary data arm. Description: $70,000-$130,000.
    49: (1962, "Bentonville, USA", "10001+ employees",
         "E-commerce & Retail", "10B+", "Subsidiary", 3.4,
         64400, 119600),
}


def aplicar_lote_007():
    archivo = "lotes_gpt/lote_007_de_021.csv"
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
    print("=== LOTE 7 DE 21 COMPLETADO ===")
    print("=" * 60)
    print(f"  Registros procesados: {total}")
    print(f"  Empresas conocidas (con rating): {empresas_conocidas}")
    print(f"  Empresas con algún N/A: {empresas_na}")

    # Conversiones de divisa
    print(f"  Conversiones USD→EUR aplicadas: {total} (todos USA)")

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

    # Tipos de empresa
    types = df["Type of Ownership (GPT)"].dropna().unique()
    print(f"  Tipos de propiedad: {', '.join(types)}")

    # Guardar
    df.to_csv(archivo, index=False)
    print(f"\n💾 Guardado en: {archivo}")

    return df


if __name__ == "__main__":
    aplicar_lote_007()
