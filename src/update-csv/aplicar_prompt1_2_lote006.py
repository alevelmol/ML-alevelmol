"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 6 de 21.
Estimaciones manuales de salarios + info de empresa para 50 registros.
Todos los registros son de EE.UU. → conversión USD×0.92 = EUR.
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
# Salarios ya convertidos a EUR (USD × 0.92)

ESTIMACIONES = {
    # 0: Alpha Omega – Data Analyst – Millington, TN (mid-senior)
    #    Federal IT, founded 2016, ~800 employees, $230M rev.
    #    Desc: $65K-$71K
    0: (2016, "McLean, USA", "501-1000 employees",
        "Information Technology", "100M-500M", "Private Company", 3.8,
        59800, 65300),

    # 1: Galen College of Nursing – HR Data Analyst – Louisville, KY (mid-senior)
    #    Part of HCA Healthcare, since 1989. 6+ yr exp required.
    1: (1989, "Louisville, USA", "1001-5000 employees",
        "Education", "100M-500M", "Subsidiary", 3.7,
        64400, 87400),

    # 2: Fentress Incorporated – Statistician and Data Analyst – Maryland (mid-senior, remote)
    #    Small planning/architecture firm. 10+ yr, Master's.
    #    Desc: $90K-$115K
    2: (1986, "Falls Church, USA", "11-50 employees",
        "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
        82800, 105800),

    # 3: Canary Technologies – Business Intelligence Analyst – New York, NY (entry)
    #    Hospitality tech startup.
    #    Desc: $80K-$130K
    3: (2018, "San Francisco, USA", "51-200 employees",
        "Information Technology", "10M-50M", "Startup", 4.0,
        73600, 119600),

    # 4: United Talent Agency (UTA) – Analyst, UTA Creators – no location (entry)
    #    Major talent agency, entertainment.
    #    Desc: $75K-$80K
    4: (1991, "Beverly Hills, USA", "1001-5000 employees",
        "Media & Entertainment", "500M-1B", "Private Company", 3.6,
        69000, 73600),

    # 5: LexisNexis Risk Solutions (myGwork) – Data Analyst – Oklahoma City, OK (entry)
    #    RELX subsidiary.
    #    Desc: $48.9K-$81.5K
    5: (1970, "Alpharetta, USA", "10001+ employees",
        "Information Technology", "10B+", "Subsidiary", 3.7,
        45000, 75000),

    # 6: PENNYMAC – Data Product Analyst – Cary, NC (not applicable)
    #    Mortgage lender, public.
    #    Desc: $68K-$115K
    6: (2008, "Westlake Village, USA", "5001-10000 employees",
        "Finance & Banking", "1B-5B", "Public Company", 3.5,
        62600, 105800),

    # 7: Good Apple – Data Analyst – New York, NY (entry)
    #    Independent marketing agency.
    #    No salary in desc. 0-2 yr experience.
    7: ("N/A", "New York, USA", "51-200 employees",
        "Media & Entertainment", "1M-10M", "Private Company", "N/A",
        50600, 69000),

    # 8: Odiin. – Data Analyst – New York (mid-senior, contract)
    #    Unknown startup.
    8: ("N/A", "New York, USA", "1-10 employees",
        "Information Technology", "<1M", "Startup", "N/A",
        73600, 101200),

    # 9: Zynga – Data Analyst – Austin, TX (entry)
    #    Gaming, subsidiary of Take-Two Interactive.
    #    Desc: $71.4K-$105.66K
    9: (2007, "San Francisco, USA", "1001-5000 employees",
        "Media & Entertainment", "1B-5B", "Subsidiary", 3.8,
        65700, 97200),

    # 10: Zynga – Data Analyst Player Success – Austin, TX (entry)
    #     Same company.
    #     Desc: $77.1K-$123.4K
    10: (2007, "San Francisco, USA", "1001-5000 employees",
         "Media & Entertainment", "1B-5B", "Subsidiary", 3.8,
         70900, 113500),

    # 11: Corsair – eCommerce Data Analyst – Milpitas, CA (mid-senior)
    #     Computer hardware, public.
    #     Desc: $75K-$110K
    11: (1994, "Milpitas, USA", "1001-5000 employees",
         "Information Technology", "1B-5B", "Public Company", 3.8,
         69000, 101200),

    # 12: Daash Intelligence – Data Analyst – New York, NY (entry, remote)
    #     Unknown small data startup.
    12: ("N/A", "New York, USA", "1-10 employees",
         "Information Technology", "<1M", "Startup", "N/A",
         50600, 69000),

    # 13: Talently – Marketing Data Analyst – New York, NY (associate)
    #     Staffing/recruiting firm.
    #     Desc: $70K-$90K
    13: ("N/A", "New York, USA", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         64400, 82800),

    # 14: Major League Baseball (MLB) – Senior Data Analyst, Baseball Data Platform – SF (mid-senior)
    #     Desc: $120K-$140K + bonus
    14: (1903, "New York, USA", "1001-5000 employees",
         "Media & Entertainment", "10B+", "Non-Profit", 4.0,
         110400, 128800),

    # 15: Zynga – Data Analyst, Words with Friends – Carlsbad, CA (entry)
    #     Desc (CA): $85.7K-$126.86K
    15: (2007, "San Francisco, USA", "1001-5000 employees",
         "Media & Entertainment", "1B-5B", "Subsidiary", 3.8,
         78800, 116700),

    # 16: Piedmont – Clinical Data Analyst – Atlanta, GA (mid-senior)
    #     Major healthcare system.
    16: (1905, "Atlanta, USA", "10001+ employees",
         "Healthcare", "5B-10B", "Non-Profit", 3.6,
         64400, 87400),

    # 17: Sigma – IBP & Master Data Analyst – Scottsdale, AZ (associate)
    #     Sigma Alimentos, Mexican food company.
    17: (1939, "San Pedro Garza García, Mexico", "10001+ employees",
         "Food & Beverage", "5B-10B", "Public Company", 3.5,
         55200, 78200),

    # 18: Sonata Software – Data Modeler – New Jersey (contract)
    #     Indian IT services company.
    18: (1989, "Bangalore, India", "5001-10000 employees",
         "Information Technology", "500M-1B", "Public Company", 3.5,
         82800, 119600),

    # 19: Pandora – Business Intelligence Analyst – New York, NY
    #     Pandora Jewelry.
    #     Desc: $90K-$115K
    19: (1982, "Copenhagen, Denmark", "10001+ employees",
         "E-commerce & Retail", "5B-10B", "Public Company", 3.8,
         82800, 105800),

    # 20: Bradesco Bank – Data Analyst – Coral Gables, FL (entry)
    #     Brazilian bank.
    20: (1943, "Osasco, Brazil", "10001+ employees",
         "Finance & Banking", "10B+", "Public Company", 3.7,
         50600, 69000),

    # 21: Netflix – Data Analyst, Production Finance Ops & Innovation – LA
    #     FAANG.
    #     Desc: $150K-$230K
    21: (1997, "Los Gatos, USA", "10001+ employees",
         "Media & Entertainment", "10B+", "Public Company", 4.0,
         138000, 211600),

    # 22: Upgrade, Inc. – Product Data Analyst, Servicing – San Francisco, CA (entry)
    #     Fintech.
    #     Desc: $80K-$100K
    22: (2016, "San Francisco, USA", "1001-5000 employees",
         "Finance & Banking", "500M-1B", "Private Company", 3.8,
         73600, 92000),

    # 23: NMI – Data Analyst – no location (entry)
    #     Payment solutions.
    #     Desc: $68K-$83K
    23: (2001, "Schaumburg, USA", "201-500 employees",
         "Finance & Banking", "50M-100M", "Private Company", 3.5,
         62600, 76400),

    # 24: Motion Recruitment – Reporting Analyst – Charlotte, NC (associate, contract, remote)
    #     Staffing firm.
    24: (1989, "New York, USA", "501-1000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.6,
         50600, 69000),

    # 25: TalentBridge – Query Optimization Specialist – Charlotte, NC (associate, contract)
    #     Staffing brand.
    25: ("N/A", "Charlotte, USA", "201-500 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         59800, 82800),

    # 26: PEG Staffing & Recruiting – Data Analyst – St Louis, MO (mid-senior, contract)
    #     Staffing firm.
    26: ("N/A", "St. Louis, USA", "51-200 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         64400, 87400),

    # 27: Vanguard – Data Analyst, Specialist – Dallas, TX (mid-senior)
    #     Major financial services.
    27: (1975, "Malvern, USA", "10001+ employees",
         "Finance & Banking", "10B+", "Private Company", 3.9,
         78200, 110400),

    # 28: Kadant Black Clawson LLC – Product Data Analyst – Lebanon, OH (entry, remote)
    #     Paper/forest products manufacturing subsidiary.
    28: (1991, "Westford, USA", "1001-5000 employees",
         "Manufacturing", "500M-1B", "Subsidiary", 3.6,
         46000, 64400),

    # 29: Vanguard – Data Analyst, Specialist – Malvern, PA (mid-senior)
    #     Same company, HQ location.
    29: (1975, "Malvern, USA", "10001+ employees",
         "Finance & Banking", "10B+", "Private Company", 3.9,
         78200, 110400),

    # 30: Acorns – Data Analyst I – no location (mid-senior, remote)
    #     Fintech micro-investing app.
    #     Desc: $121K-$140K
    30: (2012, "Irvine, USA", "201-500 employees",
         "Finance & Banking", "100M-500M", "Private Company", 3.7,
         111300, 128800),

    # 31: OP Consulting Group LLC – Data Analyst – no location (mid-senior, contract)
    #     Small IT consulting firm.
    31: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         69000, 92000),

    # 32: Buxton – Data Analyst – Fort Worth, TX (entry)
    #     Consumer intelligence/analytics company.
    32: (1994, "Fort Worth, USA", "51-200 employees",
         "Information Technology", "10M-50M", "Private Company", 3.5,
         46000, 64400),

    # 33: CRG – Junior Data Analyst – no location (entry, contract, remote)
    #     Desc: $25-$28/hr W2 → ~$52K-$58K → EUR 47800-53600
    33: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         47800, 53600),

    # 34: Royal Caribbean Group – Data Analyst – Miami, FL (entry)
    #     Major cruise line.
    34: (1968, "Miami, USA", "10001+ employees",
         "Transportation & Logistics", "10B+", "Public Company", 3.8,
         50600, 69000),

    # 35: MEMIC – Business Intelligence Internship – Portland, ME
    #     Workers' compensation insurer.
    35: (1993, "Portland, USA", "201-500 employees",
         "Finance & Banking", "100M-500M", "Private Company", 3.6,
         34000, 41400),

    # 36: Weights & Biases – Data Analyst, Product – Sunnyvale, CA (entry, remote)
    #     AI/ML tools company.
    #     Desc: $139K-$204K
    36: (2017, "San Francisco, USA", "201-500 employees",
         "Information Technology", "50M-100M", "Startup", 4.2,
         127900, 187700),

    # 37: Weights & Biases – Data Analyst, Product – Livingston, NJ (entry, remote)
    #     Same company.
    37: (2017, "San Francisco, USA", "201-500 employees",
         "Information Technology", "50M-100M", "Startup", 4.2,
         127900, 187700),

    # 38: Genpact – Business Data Analyst (Aviation) – Cincinnati, OH (associate)
    #     Major consulting/BPO.
    #     Desc: $70K-$75K
    38: (1997, "New York, USA", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.6,
         64400, 69000),

    # 39: Craniometrix – Data Analyst (Series A Healthtech) – New York, NY (mid-senior)
    #     Series A startup.
    39: ("N/A", "New York, USA", "1-10 employees",
         "Healthcare", "<1M", "Startup", "N/A",
         73600, 101200),

    # 40: NYU Langone Health – Data Analyst – New York, NY
    #     Major academic medical center.
    #     Desc: $64,350-$85K
    40: (1841, "New York, USA", "10001+ employees",
         "Healthcare", "10B+", "Non-Profit", 3.8,
         59200, 78200),

    # 41: NYC Dept of Environmental Protection – Data Analyst Assistant – NYC (entry)
    #     Government.
    #     Desc: $74,536-$90,188
    41: (1905, "New York, USA", "5001-10000 employees",
         "Government & Public Sector", "N/A", "Government", 3.5,
         68600, 83000),

    # 42: Mission Staffing – HR Workforce Data Analyst – no location (mid-senior, contract)
    #     Staffing firm.
    42: ("N/A", "New York, USA", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         69000, 96600),

    # 43: Vedasoft Inc – Performance Analyst – no location (mid-senior, contract, remote)
    #     Small IT consulting.
    43: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         73600, 101200),

    # 44: ImpetusIT – Data Analyst/BI Analyst – San Diego, CA
    #     IT staffing/consulting.
    44: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         59800, 82800),

    # 45: The Value Maximizer – Data Analyst – South Carolina (mid-senior)
    #     Small IT consulting.
    45: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Private Company", "N/A",
         59800, 82800),

    # 46: Insight Global – Data Analyst – Downers Grove, IL (mid-senior)
    #     Major staffing company.
    #     Desc: $33-$38/hr → ~$68.6K-$79K → EUR 63100-72700
    46: (2001, "Atlanta, USA", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Private Company", 3.6,
         63100, 72700),

    # 47: Simpluris, Inc. – Data Analyst – Boston, MA (mid-senior)
    #     Legal administration/class action.
    47: (2003, "Costa Mesa, USA", "51-200 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", 3.5,
         69000, 96600),

    # 48: Old National Bank – Data Analyst – no location (entry)
    #     Regional bank.
    #     Desc: $51.7K-$101.5K
    48: (1834, "Evansville, USA", "5001-10000 employees",
         "Finance & Banking", "1B-5B", "Public Company", 3.6,
         47600, 93400),

    # 49: DH Pace Company, Inc. – Reporting Data Analyst – Olathe, KS (entry)
    #     Building materials/construction services.
    49: (1926, "Olathe, USA", "1001-5000 employees",
         "Manufacturing", "500M-1B", "Private Company", 3.5,
         41400, 55200),
}


def aplicar_lote_006():
    archivo = "lotes_gpt/lote_006_de_021.csv"
    print(f"📖 Leyendo {archivo}...")
    df = pd.read_csv(archivo)

    total = len(df)
    print(f"📊 Total registros: {total}")

    empresas_conocidas = 0
    empresas_na = 0
    conversiones = 0
    sectores_set = set()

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
        sectores_set.add(sector)
        if rating != "N/A":
            empresas_conocidas += 1
        if any(v == "N/A" for v in [age, hq, rating]):
            empresas_na += 1

    # Todas las filas son USD → ya convertidas
    conversiones = total

    # ── Estadísticas ──
    print("\n" + "=" * 60)
    print("=== LOTE 6 DE 21 COMPLETADO ===")
    print("=" * 60)
    print(f"  Registros procesados: {total}")
    print(f"  Empresas conocidas (con rating): {empresas_conocidas}")
    print(f"  Empresas con algún N/A: {empresas_na}")
    print(f"  Conversiones de divisa aplicadas (USD→EUR): {conversiones}")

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
    print(f"  Sectores: {', '.join(sorted(sectores_set))}")

    # Rango salarial promedio
    avg_min = df["min_salary (GPT)"].mean()
    avg_max = df["max_salary (GPT)"].mean()
    print(f"  Rango salarial promedio: {avg_min:,.0f}€ - {avg_max:,.0f}€")

    # Guardar
    df.to_csv(archivo, index=False)
    print(f"\n💾 Guardado en: {archivo}")

    return df


if __name__ == "__main__":
    aplicar_lote_006()
