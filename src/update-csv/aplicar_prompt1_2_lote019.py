"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 19 de 21.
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
    # 0: DataAnnotation - Data Insights Analyst - Washington, United States - entry level
    # AI data labeling company, remote. $40+/hr coding, $30+/hr writing.
    0: (2019, "San Diego, USA", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", "N/A",
        60000, 76000),
    # 1: ITC Infotech - Senior Data Analyst - San Jose, CA - mid-senior level
    # Indian IT services subsidiary of ITC Group. Senior in Silicon Valley area.
    1: (2000, "Bangalore, India", "5001-10000 employees",
        "Information Technology", "500M-1B", "Subsidiary", 3.7,
        92000, 129000),
    # 2: itD - Data Analyst III - Remote (6031) - Phoenix, AZ - mid-senior level
    # Small consulting firm, woman/minority-led. Remote US. 5+ yrs SQL.
    2: ("N/A", "Phoenix, USA", "51-200 employees",
        "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
        81000, 101000),
    # 3: DataAnnotation - Data Insights Analyst - Georgia, United States - entry level
    # Same company as record 0, different state.
    3: (2019, "San Diego, USA", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", "N/A",
        55000, 74000),
    # 4: Veteran Benefits Guide - Data & Insight Analyst II - Las Vegas, NV - mid-senior
    # Founded ~2014, 225+ employees. Description says $73k-$89k.
    4: (2014, "Las Vegas, USA", "201-500 employees",
        "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
        67000, 82000),
    # 5: MIT Lincoln Laboratory - Data Analyst - Lexington, MA - entry level
    # FFRDC est. 1951. Description: $100,200-$120,000 recent grads.
    5: (1951, "Lexington, USA", "5001-10000 employees",
        "Aerospace & Defense", "1B-5B", "Non-Profit", 4.2,
        92000, 110000),
    # 6: Nordstrom - Senior Data Analyst - Hybrid - Seattle, WA - mid-senior level
    # Major retailer. Description: $121,000-$199,000.
    6: (1901, "Seattle, USA", "10001+ employees",
        "E-commerce & Retail", "10B+", "Public Company", 3.6,
        111000, 183000),
    # 7: Stripe - Data Analyst - New York, United States - mid-senior level
    # Major fintech. Description: $146,900-$220,300.
    7: (2010, "San Francisco, USA", "5001-10000 employees",
        "Information Technology", "5B-10B", "Private Company", 4.1,
        135000, 203000),
    # 8: Stripe - Data Analyst - (no location) - mid-senior level
    # Same company, same salary range.
    8: (2010, "San Francisco, USA", "5001-10000 employees",
        "Information Technology", "5B-10B", "Private Company", 4.1,
        135000, 203000),
    # 9: Stripe - Data Analyst - San Francisco, CA - mid-senior level
    # Same company, same salary range.
    9: (2010, "San Francisco, USA", "5001-10000 employees",
        "Information Technology", "5B-10B", "Private Company", 4.1,
        135000, 203000),
    # 10: Entrega - Data Analyst - Troy, MI - not applicable
    # Smaller company, Construction industry. 5+ yrs SQL required.
    10: ("N/A", "Troy, USA", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         74000, 92000),
    # 11: Revolut - Data Analyst (Engineer) - (no location) - mid-senior level
    # Major fintech unicorn. 3+ years, financial/banking industry.
    11: (2015, "London, UK", "10001+ employees",
         "Finance & Banking", "1B-5B", "Private Company", 3.6,
         70000, 100000),
    # 12: Crossing Hurdles - Data Analyst | $95/hr Remote - (no location) - associate
    # Small staffing agency. Client likely major tech. $70-$95/hr.
    12: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         133000, 182000),
    # 13: FanDuel - Analyst - New York, NY - mid-senior level
    # Subsidiary of Flutter Entertainment. Description: $79,000-$99,000.
    13: (2009, "New York, USA", "5001-10000 employees",
         "Media & Entertainment", "5B-10B", "Subsidiary", 4.0,
         73000, 91000),
    # 14: Crossing Hurdles - Data Analyst | $75/hr Remote - (no location) - mid-senior
    # Same staffing agency. $75/hr contract, SQL specialist.
    14: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         110000, 143000),
    # 15: Bandai Namco Entertainment America Inc. - Data Analyst - Irvine, CA - mid-senior
    # Japanese gaming giant subsidiary. Description: $90,131-$100,000.
    15: (2006, "Tokyo, Japan", "10001+ employees",
         "Media & Entertainment", "5B-10B", "Subsidiary", 3.8,
         83000, 92000),
    # 16: Wiraa (job for NRMP) - Data Analyst - (no location) - associate
    # NRMP non-profit posted via Wiraa. Description: $73,790-$93,270.
    16: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         68000, 86000),
    # 17: PineQ Lab Technology - Data Analyst (W2 Only) - North Carolina - mid-senior
    # Small IT staffing firm. 12+ months contract, Raleigh NC, 4 days onsite.
    17: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         78000, 101000),
    # 18: EXL - Business Intelligence Lead - New Jersey, United States - mid-senior
    # Major Indian analytics/IT services. 8+ years. Public company.
    18: (1999, "New York, USA", "10001+ employees",
         "Information Technology", "1B-5B", "Public Company", 3.6,
         101000, 138000),
    # 19: Curana Health - Business Intelligence (BI) Analyst - (no location) - entry level
    # Founded 2021, healthcare/seniors. 1000+ employees. Inc 5000.
    19: (2021, "Dallas, USA", "1001-5000 employees",
         "Healthcare", "50M-100M", "Private Company", "N/A",
         55000, 74000),
    # 20: MillerKnoll - Senior Systems Analyst - Michigan, United States - mid-senior
    # Formed 2021 (Herman Miller + Knoll merger). ERP/systems, 6+ years.
    20: (2021, "Zeeland, USA", "10001+ employees",
         "Manufacturing", "1B-5B", "Public Company", 3.8,
         87000, 120000),
    # 21: Nordstrom - Data Analyst 2, HR Operations (Remote) - Seattle, WA - mid-senior
    # Same company as record 6. Description: $76,500-$145,500.
    21: (1901, "Seattle, USA", "10001+ employees",
         "E-commerce & Retail", "10B+", "Public Company", 3.6,
         70000, 134000),
    # 22: impact.com - Data Analyst (Data Governance) - New York, NY - mid-senior
    # Partnership marketing platform. Description: $90,000-$100,000 + 5%.
    22: (2008, "Santa Barbara, USA", "1001-5000 employees",
         "Information Technology", "100M-500M", "Private Company", 3.9,
         83000, 92000),
    # 23: Stripe - Bridge Data & Finance Analyst - San Francisco, CA - mid-senior
    # Same company, Bridge team. Description: $122,400-$183,600.
    23: (2010, "San Francisco, USA", "5001-10000 employees",
         "Information Technology", "5B-10B", "Private Company", 4.1,
         113000, 169000),
    # 24: Tatari - Data Science Analyst, Intern - Los Angeles, CA - internship
    # AdTech startup. $30-$38/hr intern. Annualized for comparison.
    24: (2016, "San Francisco, USA", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         57000, 73000),
    # 25: HireArt - Product Data Analyst - Foster City, CA - mid-senior
    # Staffing platform. Client: autonomous vehicle co. $80/hr.
    25: (2012, "New York, USA", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         140000, 155000),
    # 26: Whirlpool Corporation - Quality Data Analyst - Benton Harbor, MI - mid-senior
    # Major appliance manufacturer. Founded 1911.
    26: (1911, "Benton Harbor, USA", "10001+ employees",
         "Manufacturing", "10B+", "Public Company", 3.7,
         69000, 87000),
    # 27: IDEXX - Data Analyst – Customer Experience & Product Insights - Westbrook, ME
    # Biotech/veterinary leader. Description: $110K-$130K.
    27: (1983, "Westbrook, USA", "10001+ employees",
         "Healthcare", "1B-5B", "Public Company", 4.0,
         101000, 120000),
    # 28: Centric Consulting - Business Data Analyst - (no location) - mid-senior
    # US consulting firm. Founded 1999. Remote. 7+ years.
    28: (1999, "Dayton, USA", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.9,
         83000, 110000),
    # 29: IntePros - Sustainability Data Analyst - Arlington, VA - mid-senior
    # IT staffing firm. Sustainability/GHG focus. 5+ years.
    29: ("N/A", "Blue Bell, USA", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         87000, 120000),
    # 30: Velir - Senior Data Analyst - Boston, MA - mid-senior
    # Digital agency + Brooklyn Data Company. Description: $110K-$135K.
    30: (2000, "Boston, USA", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.8,
         101000, 124000),
    # 31: Stripe - Data Analyst - Seattle, WA - mid-senior level
    # Same company. $146,900-$220,300.
    31: (2010, "San Francisco, USA", "5001-10000 employees",
         "Information Technology", "5B-10B", "Private Company", 4.1,
         135000, 203000),
    # 32: Melio - Senior Data Analyst - New York, NY - mid-senior
    # B2B payments fintech. Description: $140K-$155K.
    32: (2018, "New York, USA", "501-1000 employees",
         "Finance & Banking", "50M-100M", "Private Company", 4.0,
         129000, 143000),
    # 33: Insight Global - Data Analyst - Downers Grove, IL - associate
    # Major staffing firm. Contract in chemical manufacturing client.
    33: (2001, "Atlanta, USA", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Private Company", 3.5,
         69000, 87000),
    # 34: Joint Commission - Data Analyst II - (no location) - associate
    # Non-profit healthcare accreditor. 6-month contract, remote.
    34: (1951, "Oakbrook Terrace, USA", "1001-5000 employees",
         "Healthcare", "100M-500M", "Non-Profit", 3.5,
         74000, 92000),
    # 35: Ajinomoto Foods North America, Inc. - Data Analyst - Ontario, CA - entry level
    # Japanese food giant subsidiary. Description: $80K-$100K + bonus.
    35: (1909, "Tokyo, Japan", "10001+ employees",
         "Food & Beverage", "10B+", "Subsidiary", 3.7,
         74000, 92000),
    # 36: Scale Media - Data Analyst - (no location) - associate
    # DTC e-commerce startup. Description: $80K-$90K.
    36: ("N/A", "N/A", "11-50 employees",
         "E-commerce & Retail", "1M-10M", "Private Company", "N/A",
         74000, 83000),
    # 37: Data Ideology - Data Analyst - Pittsburgh, PA - associate
    # Small data consulting firm. Remote. 2-3 years exp.
    37: ("N/A", "Pittsburgh, USA", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         64000, 83000),
    # 38: ATC (American Technology Consulting) - Data Analyst - New York, US - entry level
    # IT consulting/staffing. Entry-level, NYC. H1B sponsor.
    38: ("N/A", "New York, USA", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         55000, 74000),
    # 39: Agilent Technologies - Data Analyst/Data Scientist - Connecticut - associate
    # Life sciences/diagnostics leader. Description: $96K-$115K.
    39: (1999, "Santa Clara, USA", "10001+ employees",
         "Pharmaceutical & Biotechnology", "5B-10B", "Public Company", 4.0,
         88000, 106000),
    # 40: Razorfish - Data Science and Analytics Analyst - Birmingham, MI - not applicable
    # Part of Publicis Groupe. Description: $51K-$62.3K.
    40: (1995, "New York, USA", "1001-5000 employees",
         "Media & Entertainment", "500M-1B", "Subsidiary", 3.6,
         47000, 57000),
    # 41: Molina Healthcare - Analyst, Data - Long Beach, CA - entry level
    # Major healthcare company. Description: $73,008-$111,967.
    41: (1980, "Long Beach, USA", "10001+ employees",
         "Healthcare", "10B+", "Public Company", 3.5,
         67000, 103000),
    # 42: Haystack - Data Analyst - (no location) - mid-senior
    # Recruitment platform. Client: government consulting. $77.6K-$176K.
    42: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         71000, 162000),
    # 43: Tatari - Data Science Analyst, Intern - San Francisco, CA - internship
    # Same company as record 24. Same salary range.
    43: (2016, "San Francisco, USA", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         57000, 73000),
    # 44: Amazon - Data Analyst, Amazon Air NCC - Erlanger, KY - not applicable
    # FAANG. Hourly airport operations role. $23-$34/hr → annualized.
    44: (1994, "Seattle, USA", "10001+ employees",
         "E-commerce & Retail", "10B+", "Public Company", 3.8,
         44000, 65000),
    # 45: Cardio Partners (Sarnova) - Data Analyst - Dublin, OH - mid-senior
    # Healthcare equipment division. 2-6 years exp.
    45: ("N/A", "Dublin, USA", "501-1000 employees",
         "Healthcare", "100M-500M", "Private Company", "N/A",
         64000, 87000),
    # 46: Insight Global - Data Analyst - Santa Clara, CA - associate
    # Same staffing company as record 33. SAP + Power BI in Silicon Valley.
    46: (2001, "Atlanta, USA", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Private Company", 3.5,
         87000, 115000),
    # 47: Fanatics - Staff Data Analyst, Marketing - (no location) - mid-senior
    # Major sports/e-commerce platform. Staff level (+60%).
    47: (1995, "Jacksonville, USA", "10001+ employees",
         "E-commerce & Retail", "5B-10B", "Private Company", 3.8,
         92000, 129000),
    # 48: Sierra Solutions - Sr. Data Analyst - REMOTE - New York, NY - mid-senior
    # Small IT staffing. Contract for pharma client.
    48: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         83000, 110000),
    # 49: ASSA ABLOY Group - Data Analyst Intern - Lake Forest, CA - internship
    # Swedish manufacturing giant. Intern, hybrid. Annualized.
    49: (1994, "Stockholm, Sweden", "10001+ employees",
         "Manufacturing", "10B+", "Public Company", 3.7,
         46000, 64000),
}


def aplicar_lote_019():
    archivo = "lotes_gpt/lote_019_de_021.csv"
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
    print("=== LOTE 19 DE 21 COMPLETADO ===")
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
    aplicar_lote_019()
