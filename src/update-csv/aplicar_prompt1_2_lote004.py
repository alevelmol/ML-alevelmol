"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 4 de 21.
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
    # 0: Criteo - Data Analyst Intern, Performance Media EMEA - Barcelona, internship
    # Adtech francesa cotizada. Consistente con lotes 1 (idx 20) y 3 (idx 1).
    # Internship en Barcelona.
    0: (2005, "Paris, France", "1001-5000 employees",
        "Information Technology", "1B-5B", "Public Company", 3.9,
        12000, 18000),

    # 1: Paradigma Digital - Data Engineer - sin ubicación, fulltime, not applicable
    # Consultora de transformación digital española fundada ~2006. Madrid.
    # Skills senior requeridos (AWS, Snowflake, Airflow, PySpark, Iceberg).
    1: (2006, "Madrid, Spain", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", 3.5,
        45000, 65000),

    # 2: Between Technology - Junior Data Analyst - Barcelona, fulltime
    # Consistente con lotes anteriores: 2005, Barcelona, 501-1000, IT, 10M-50M, Private, 3.3
    # Junior en Barcelona.
    2: (2005, "Barcelona, Spain", "501-1000 employees",
        "Information Technology", "10M-50M", "Private Company", 3.3,
        22000, 28000),

    # 3: THE CT ENGINEERING GROUP - Work with us! - Madrid, entry level
    # Consultora de ingeniería española. ~3000 empleados. Puesto genérico, entry level.
    3: (2004, "Madrid, Spain", "1001-5000 employees",
        "Consulting & Professional Services", "50M-100M", "Private Company", 3.3,
        22000, 30000),

    # 4: Capitole - Data Analyst - sin ubicación, fulltime, mid-senior level
    # Consultora IT española fundada ~2011. Presencia en Madrid/Barcelona.
    # Mid-senior Data Analyst.
    4: (2011, "Madrid, Spain", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", 3.4,
        35000, 50000),

    # 5: MAPFRE - Experto/a en Analítica & Datos (Clientes) - Majadahonda, mid-senior
    # Consistente con lotes 2 (idx 0,12): 1933, Madrid, 10001+, Finance & Banking, 10B+, Public, 3.6
    # Puesto experto/senior analytics (3+ años, C1 inglés, IA).
    5: (1933, "Madrid, Spain", "10001+ employees",
        "Finance & Banking", "10B+", "Public Company", 3.6,
        42000, 60000),

    # 6: Fever - Operations Analyst - Madrid, entry level
    # Plataforma de eventos/entretenimiento, unicornio español. Fuerte crecimiento.
    6: (2014, "Madrid, Spain", "1001-5000 employees",
        "Media & Entertainment", "100M-500M", "Private Company", 3.8,
        25000, 35000),

    # 7: Darkroom - Data Engineer - Madrid, mid-senior level
    # Agencia de marketing digital USA. Pequeña. 5+ años exp, GCP/BigQuery/Python expert.
    7: (2020, "New York, USA", "51-200 employees",
        "Media & Entertainment", "10M-50M", "Private Company", "N/A",
        55000, 80000),

    # 8: Optimissa - PL/SQL - Madrid, mid-senior level
    # Consultora IT española. Mediana. PL/SQL developer con 5 años exp.
    8: ("N/A", "Madrid, Spain", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", "N/A",
        35000, 48000),

    # 9: Alsa - Data Analyst - Analista de Datos - sin ubicación, entry level
    # Consistente con lote 3 (idx 15): 1923, Madrid, 5001-10000, Transp & Log, 500M-1B, Subsidiary, 3.3
    # Entry level pero pide 2 años exp. Gijón.
    9: (1923, "Madrid, Spain", "5001-10000 employees",
        "Transportation & Logistics", "500M-1B", "Subsidiary", 3.3,
        26000, 35000),

    # 10: Booksy - Senior Product Data Analyst - sin ubicación, mid-senior
    # Consistente con lotes 1 (idx 43), 3 (idx 8): 2015, Warsaw, 501-1000, IT, 50M-100M, Private, 3.7
    # Senior Product DA. Lote 1 DA=38-50K, Lote 3 Lead=50-70K. Senior intermedio.
    10: (2015, "Warsaw, Poland", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.7,
         48000, 65000),

    # 11: TripleTen - Data Analyst (Finance Department) - Madrid, remote, mid-senior
    # EdTech americana (bootcamps). Remoto. Mid-senior financial analyst.
    11: (2021, "New York, USA", "501-1000 employees",
         "Education", "50M-100M", "Private Company", 3.5,
         35000, 50000),

    # 12: NTT DATA Europe & Latam - BUSINESS ANALYTICS CONSULTANT - Madrid, mid-senior
    # Consistente con lotes 2 (idx 48), 3 (idx 37): 1988, Tokyo, 10001+, IT, 10B+, Subsidiary, 3.6
    # Mid-senior consultant en Madrid.
    12: (1988, "Tokyo, Japan", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.6,
         35000, 48000),

    # 13: Xata.io - Expression of Interest - Barcelona, remote, internship
    # Startup de bases de datos serverless. Muy pequeña. Open source.
    13: (2020, "San Francisco, USA", "11-50 employees",
         "Information Technology", "1M-10M", "Startup", "N/A",
         10000, 16000),

    # 14: Tech Rise - Data Engineer - Barcelona, mid-senior
    # Agencia de recruiting/staffing tech. El puesto es para un cliente.
    # Mid-senior DE en Barcelona.
    14: ("N/A", "Barcelona, Spain", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         40000, 55000),

    # 15: Lognext - Data Analyst - Madrid, associate
    # Consistente con lote 1 (idx 11): N/A age, Madrid, 11-50, IT, <1M, Startup, N/A
    # Associate DA. Mismo rango que lote 1.
    15: ("N/A", "Madrid, Spain", "11-50 employees",
         "Information Technology", "<1M", "Startup", "N/A",
         26000, 34000),

    # 16: TK Elevator - Working Student Data Analytics - Madrid, parttime, internship
    # Ex ThyssenKrupp Elevator. Gran multinacional industrial.
    # Part-time internship.
    16: (2020, "Essen, Germany", "10001+ employees",
         "Manufacturing", "5B-10B", "Private Company", 3.5,
         8000, 14000),

    # 17: Arktic - Senior Data Quality & Governance Analyst - Madrid, mid-senior
    # Consultora pequeña española.
    17: ("N/A", "Madrid, Spain", "11-50 employees",
         "Consulting & Professional Services", "1M-10M", "Private Company", "N/A",
         40000, 55000),

    # 18: Elecnor Group - Junior Business Analyst (BI/Power BI) - Bilbao, associate
    # Gran grupo español de infraestructuras/ingeniería.
    18: (1958, "Madrid, Spain", "5001-10000 employees",
         "Energy & Utilities", "1B-5B", "Private Company", 3.3,
         24000, 32000),

    # 19: Cabify - Senior Marketing Data Analyst - Madrid, mid-senior
    # Unicornio español de ride-hailing. Fundada en Madrid.
    19: (2011, "Madrid, Spain", "1001-5000 employees",
         "Information Technology", "100M-500M", "Private Company", 3.8,
         42000, 58000),

    # 20: Atradius Suomi - Técnico Análisis Predictivos (Iberinform) - Madrid, entry level
    # Compañía holandesa de seguros de crédito. Subsidiaria Grupo Catalana Occidente.
    20: (1925, "Amsterdam, Netherlands", "1001-5000 employees",
         "Finance & Banking", "1B-5B", "Subsidiary", 3.5,
         24000, 32000),

    # 21: Socialpoint - Principal Data Analyst - Barcelona, mid-senior
    # Consistente con lote 1 (idx 47): 2008, Barcelona, 201-500, Media & Ent, 50M-100M, Subsidiary, 3.8
    # Principal → nivel muy senior (+100% base). Lote 1 Senior DA = 40-55K.
    21: (2008, "Barcelona, Spain", "201-500 employees",
         "Media & Entertainment", "50M-100M", "Subsidiary", 3.8,
         55000, 75000),

    # 22: Escribano Mechanical and Engineering - Analista de datos - Alcalá de Henares, mid-senior
    # Empresa española de defensa/ingeniería mecánica.
    22: (1986, "Alcalá de Henares, Spain", "201-500 employees",
         "Aerospace & Defense", "50M-100M", "Private Company", 3.4,
         35000, 48000),

    # 23: Elecnor Group - Becario/a Ciencia Datos - Alacuás, Valencia, parttime, internship
    # Mismos datos corporativos que row 18.
    23: (1958, "Madrid, Spain", "5001-10000 employees",
         "Energy & Utilities", "1B-5B", "Private Company", 3.3,
         8000, 14000),

    # 24: Criteo - Data Analyst EMEA Performance Media - Barcelona, remote, entry level
    # Consistente: 2005, Paris, 1001-5000, IT, 1B-5B, Public, 3.9
    # Entry level full-time (no internship). Lote 1 DA = 30-40K.
    24: (2005, "Paris, France", "1001-5000 employees",
         "Information Technology", "1B-5B", "Public Company", 3.9,
         28000, 36000),

    # 25: Evinova - Senior Clinical Data Analyst - Barcelona, mid-senior
    # Subsidiaria de AstraZeneca para datos clínicos. Fundada 2023.
    25: (2023, "Cambridge, UK", "201-500 employees",
         "Pharmaceutical & Biotechnology", "100M-500M", "Subsidiary", 4.0,
         45000, 62000),

    # 26: Amara NZero - Analista Power BI - Madrid, associate
    # Consultora española de energía renovable.
    26: (2007, "Madrid, Spain", "51-200 employees",
         "Energy & Utilities", "10M-50M", "Private Company", "N/A",
         26000, 34000),

    # 27: SOTEC CONSULTING - Data Analyst - Pozuelo de Alarcón, Madrid, associate
    # Consistente con lote 2 (idx 13,17,28,29): N/A age, Madrid, 201-500, IT, 10M-50M, Private, N/A
    27: ("N/A", "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         26000, 34000),

    # 28: Sener - Data Analyst Senior - Cerdanyola del Vallès, Barcelona, mid-senior
    # Gran grupo español de ingeniería. Fundado 1956 en Bilbao.
    28: (1956, "Bilbao, Spain", "1001-5000 employees",
         "Consulting & Professional Services", "500M-1B", "Private Company", 3.7,
         40000, 55000),

    # 29: Aegon Seguros - Desarrollador Data Integration & BI - sin ubicación, mid-senior
    # Aseguradora holandesa. Aegon Seguros = filial española.
    29: (1983, "The Hague, Netherlands", "10001+ employees",
         "Finance & Banking", "10B+", "Public Company", 3.5,
         38000, 52000),

    # 30: agap2 Spain - Data Analyst con Power BI - sin ubicación, associate
    # Consultora francesa de IT/ingeniería, presencia global.
    30: (2005, "Paris, France", "1001-5000 employees",
         "Consulting & Professional Services", "100M-500M", "Private Company", 3.4,
         26000, 34000),

    # 31: ALTEN - Data Process Analyst - Madrid, associate
    # Gran consultora francesa de IT/ingeniería. ~45k empleados.
    31: (1988, "Boulogne-Billancourt, France", "10001+ employees",
         "Consulting & Professional Services", "1B-5B", "Public Company", 3.5,
         26000, 34000),

    # 32: NEXT DIGITAL - Data Engineer - sin ubicación, associate
    # Pequeña consultora IT española.
    32: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         28000, 38000),

    # 33: Senovo IT Ltd - Data Engineer - sin ubicación, contract, mid-senior
    # Pequeña empresa de staffing/IT UK. Contrato para cliente.
    33: ("N/A", "London, UK", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         45000, 60000),

    # 34: BNP Paribas - Trade Operations Data Analyst & Performance Monitoring - Madrid, entry level
    # Gran banco francés. Uno de los mayores de Europa.
    34: (2000, "Paris, France", "10001+ employees",
         "Finance & Banking", "10B+", "Public Company", 3.7,
         26000, 34000),

    # 35: Rubix Iberia - Analista de datos - Madrid, associate
    # Distribuidor industrial europeo (ex Brammer/IPH). PE-backed.
    35: (2017, "Paris, France", "5001-10000 employees",
         "Manufacturing", "1B-5B", "Private Company", 3.2,
         26000, 34000),

    # 36: NTT DATA Europe & Latam - Analista de Gobierno del Dato - Madrid, associate
    # Consistente: 1988, Tokyo, 10001+, IT, 10B+, Subsidiary, 3.6
    36: (1988, "Tokyo, Japan", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.6,
         28000, 36000),

    # 37: Accenture - Data Science - Madrid, remote, entry level
    # Gran consultora global. Irlanda.
    37: (1989, "Dublin, Ireland", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Public Company", 3.8,
         24000, 32000),

    # 38: Endesa - BECA NUEVOS SUMINISTROS (INGENIERIA & DATA ANALYTICS) - Palma, internship
    # Gran eléctrica española, subsidiaria de Enel. Beca.
    38: (1944, "Madrid, Spain", "5001-10000 employees",
         "Energy & Utilities", "10B+", "Subsidiary", 3.5,
         8000, 14000),

    # 39: Bestinver - Analista de datos - Madrid, associate
    # Gestora de inversiones española, subsidiaria de Acciona.
    39: (1987, "Madrid, Spain", "201-500 employees",
         "Finance & Banking", "500M-1B", "Subsidiary", 3.7,
         30000, 40000),

    # 40: Seresco - Data Scientist - Oviedo, not applicable
    # Empresa IT española de nóminas y servicios. Fundada 1969.
    40: (1969, "Oviedo, Spain", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.3,
         28000, 38000),

    # 41: Volkswagen Group España Distribución - Data Analysis Internship - Barcelona, internship
    # Subsidiaria VW en España. VW AG fundada 1937, Wolfsburg.
    41: (1937, "Wolfsburg, Germany", "10001+ employees",
         "Automotive", "10B+", "Subsidiary", 3.8,
         10000, 16000),

    # 42: Axpe Consulting - Data Analyst (Power BI) - sin ubicación, mid-senior
    # Consultora IT española.
    42: (2005, "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.3,
         34000, 46000),

    # 43: Domingo Alonso Group - Business Intelligence Analyst (Junior) - Las Palmas, not applicable
    # Grupo de concesionarios de coches, Canarias. Fundado ~1935.
    43: (1935, "Las Palmas de Gran Canaria, Spain", "501-1000 employees",
         "Automotive", "100M-500M", "Private Company", 3.3,
         22000, 28000),

    # 44: INQUIBA S.A. - Analista de datos - Guareña, Extremadura, mid-senior
    # Empresa química española. Mediana.
    44: ("N/A", "Guareña, Spain", "51-200 employees",
         "Manufacturing", "10M-50M", "Private Company", "N/A",
         28000, 38000),

    # 45: Plexus Tech - Data Analyst - Madrid, remote, mid-senior
    # Consistente con lotes 1 (idx 42), 3 (idx 7, 25): 2010, A Coruña, 201-500, IT, 10M-50M, Private, 3.4
    # Mid-senior DA remoto. Lote 1 functional=30-40K, Lote 3 associate=26-34K.
    45: (2010, "A Coruña, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.4,
         34000, 45000),

    # 46: VINCI - Analista de datos (H/M) - Gatika, Basque Country, associate
    # Gran grupo francés de construcción/concesiones. ~280k empleados.
    46: (1899, "Nanterre, France", "10001+ employees",
         "Manufacturing", "10B+", "Public Company", 3.6,
         26000, 34000),

    # 47: Efinti - Data Analyst - Product - sin ubicación, associate
    # Empresa pequeña española logística/fintech.
    47: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         26000, 34000),

    # 48: Rakuten TV - Data Analyst - Barcelona, associate
    # Subsidiaria de Rakuten (Japón). Plataforma de streaming en Barcelona (ex Wuaki.tv).
    48: (2012, "Barcelona, Spain", "201-500 employees",
         "Media & Entertainment", "50M-100M", "Subsidiary", 3.5,
         28000, 38000),

    # 49: iryo - Técnico Data Science - Madrid, not applicable
    # Consistente con lote 2 (idx 9): 2022, Madrid, 501-1000, Transp & Log, 100M-500M, Subsidiary, 3.5
    49: (2022, "Madrid, Spain", "501-1000 employees",
         "Transportation & Logistics", "100M-500M", "Subsidiary", 3.5,
         30000, 40000),
}


def aplicar_lote_004():
    archivo = "lotes_gpt/lote_004_de_021.csv"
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
    print("=== LOTE 4 DE 21 COMPLETADO ===")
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
    aplicar_lote_004()
