"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 3 de 21.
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
    # 0: Between Technology - Junior Data Analyst (Power BI) - Sant Cugat del Vallès, not applicable
    # Consultora IT española mediana. Consistente con lote 1 (idx 44): age=2005, Barcelona, 501-1000, IT, 10M-50M, Private, 3.3
    # Junior en Barcelona → salario bajo.
    0: (2005, "Barcelona, Spain", "501-1000 employees",
        "Information Technology", "10M-50M", "Private Company", 3.3,
        22000, 30000),

    # 1: Criteo - Data Analyst Intern - Business Ops Data Enablement - Barcelona, internship
    # Empresa adtech francesa cotizada. Consistente con lote 1 (idx 20): age=2005, Paris, 1001-5000, IT, 1B-5B, Public, 3.9
    # Internship en Barcelona.
    1: (2005, "Paris, France", "1001-5000 employees",
        "Information Technology", "1B-5B", "Public Company", 3.9,
        12000, 18000),

    # 2: EPAM Systems - Market Data Analyst (Capital Market) - Málaga, mid-senior
    # Gran empresa IT bielorrusa/USA cotizada. ~60k empleados.
    2: (1993, "Newtown, USA", "10001+ employees",
        "Information Technology", "1B-5B", "Public Company", 3.7,
        40000, 55000),

    # 3: KPMG España - Junior Data Analytics - Madrid, entry level
    # Big4 consultora. Consistente con lote 2 (idx 7/10): age=1987, Amstelveen, 10001+, Consulting, 10B+, Partnership, 3.6
    # Junior/Entry level → salario bajo.
    3: (1987, "Amstelveen, Netherlands", "10001+ employees",
        "Consulting & Professional Services", "10B+", "Partnership", 3.6,
        22000, 30000),

    # 4: Between Technology - Data Analyst - PowerBI/SQL - Sant Cugat del Vallès, associate
    # Mismos datos corporativos que Row 0.
    4: (2005, "Barcelona, Spain", "501-1000 employees",
        "Information Technology", "10M-50M", "Private Company", 3.3,
        26000, 36000),

    # 5: Capgemini - Senior Data Analyst PowerBi - Madrid, associate
    # Gran consultora IT francesa. ~350k empleados globales.
    5: (1967, "Paris, France", "10001+ employees",
        "Consulting & Professional Services", "10B+", "Public Company", 3.8,
        38000, 52000),

    # 6: bonÀrea Agrupa - Analista de datos (Guissona) - Guissona, associate
    # Cooperativa agroalimentaria catalana grande.
    6: (1959, "Guissona, Spain", "5001-10000 employees",
        "Food & Beverage", "1B-5B", "Private Company", 3.2,
        25000, 35000),

    # 7: Plexus Tech - Analista de datos - sin ubicación, associate
    # Consultora IT gallega. Consistente con lote 1 (idx 42): age=2010, A Coruña, 201-500, IT, 10M-50M, Private, 3.4
    7: (2010, "A Coruña, Spain", "201-500 employees",
        "Information Technology", "10M-50M", "Private Company", 3.4,
        26000, 34000),

    # 8: Booksy - Marketing Data Analyst Lead - sin ubicación, remoto, mid-senior
    # Plataforma de reservas de belleza polaca. Consistente con lote 1 (idx 43): age=2015, Warsaw, 501-1000, IT, 50M-100M, Private, 3.7
    # Lead → +60% sobre base. Remoto europeo.
    8: (2015, "Warsaw, Poland", "501-1000 employees",
        "Information Technology", "50M-100M", "Private Company", 3.7,
        50000, 70000),

    # 9: PLAYTOMIC - Data Analyst - Madrid, not applicable, remoto
    # Startup española de pádel/deportes, en crecimiento.
    9: (2017, "Madrid, Spain", "201-500 employees",
        "Information Technology", "10M-50M", "Startup", 3.8,
        30000, 42000),

    # 10: CGC Solutions - Junior ESG Data Analyst (Híbrido - Madrid) - Madrid, entry level
    # Pequeña consultora IT española.
    10: ("N/A", "Madrid, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         20000, 26000),

    # 11: Exclusive Networks - Data Analyst - Madrid, entry level, remoto
    # Distribuidor global de ciberseguridad francés, cotizado.
    11: (2003, "Boulogne-Billancourt, France", "1001-5000 employees",
         "Information Technology", "1B-5B", "Public Company", 3.6,
         25000, 33000),

    # 12: Hamelyn - Analista de Datos Junior - Coslada, internship
    # Startup/pequeña empresa tech española.
    12: ("N/A", "Coslada, Spain", "11-50 employees",
         "Information Technology", "<1M", "Startup", "N/A",
         18000, 24000),

    # 13: El Corte Inglés - Business Intelligence CRM - Madrid, associate
    # Gran grupo español de retail. Empresa líder, muy conocida.
    13: (1940, "Madrid, Spain", "10001+ employees",
         "E-commerce & Retail", "10B+", "Private Company", 3.4,
         28000, 38000),

    # 14: Appfire - Marketing Data Analyst - sin ubicación, remoto, mid-senior
    # Empresa americana de software Atlassian ecosystem, respaldada por PE.
    14: (2005, "Boston, USA", "501-1000 employees",
         "Information Technology", "100M-500M", "Private Company", 3.8,
         45000, 62000),

    # 15: Alsa - ANALISTA DE REVENUE MANAGEMENT - Madrid, entry level
    # Empresa española de transporte por carretera, filial de National Express.
    15: (1923, "Madrid, Spain", "5001-10000 employees",
         "Transportation & Logistics", "500M-1B", "Subsidiary", 3.3,
         24000, 32000),

    # 16: Serveo - Data Engineer - Madrid, associate
    # Empresa española de facility management (antes Ferrovial Servicios).
    16: (2017, "Madrid, Spain", "10001+ employees",
         "Information Technology", "500M-1B", "Private Company", 3.2,
         30000, 40000),

    # 17: ClearPeaks - Data Scientist - Barcelona, mid-senior
    # Consultora de datos y analytics española.
    17: (2012, "Barcelona, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         38000, 52000),

    # 18: AXA Partners - Analista de datos - Barcelona, not applicable
    # Filial del grupo asegurador francés AXA.
    18: (1816, "Paris, France", "10001+ employees",
         "Finance & Banking", "10B+", "Subsidiary", 3.6,
         28000, 38000),

    # 19: Gartner - Analytics & Insights Specialist - Barcelona, not applicable
    # Gran empresa americana de investigación y consultoría IT. Cotizada.
    19: (1979, "Stamford, USA", "10001+ employees",
         "Consulting & Professional Services", "5B-10B", "Public Company", 4.0,
         40000, 55000),

    # 20: Lucentra Group - Data Analysis Internship - Remote - Ribarroja, internship
    # Consistente con lote 1 (idx 0/1/2): N/A, N/A, 11-50, Consulting, <1M, Startup, N/A
    20: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Startup", "N/A",
         8000, 14000),

    # 21: Lucentra Group - Data Analysis Internship - Remote - Seville, internship
    21: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Startup", "N/A",
         8000, 14000),

    # 22: Lucentra Group - Data Analysis Internship - Remote - Palma, internship
    22: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Startup", "N/A",
         8000, 14000),

    # 23: Lucentra Group - Data Analysis Internship - Remote - Murcia, internship
    23: ("N/A", "N/A", "11-50 employees",
         "Consulting & Professional Services", "<1M", "Startup", "N/A",
         8000, 14000),

    # 24: Between Technology - Analista de Datos - Seville, not applicable
    # Mismos datos corporativos que Row 0.
    24: (2005, "Barcelona, Spain", "501-1000 employees",
         "Information Technology", "10M-50M", "Private Company", 3.3,
         26000, 34000),

    # 25: Plexus Tech - Analista de Datos (Remoto) - sin ubicación, mid-senior
    # Mismos datos corporativos que Row 7. Mid-senior → salario más alto.
    25: (2010, "A Coruña, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", 3.4,
         34000, 46000),

    # 26: Grupo Cobra - Técnico/a Junior de Datos y Power BI - Madrid, associate
    # Grupo español de ingeniería y servicios, filial de ACS.
    26: (1944, "Madrid, Spain", "10001+ employees",
         "Energy & Utilities", "1B-5B", "Subsidiary", 3.2,
         22000, 28000),

    # 27: Techsoulogy - Data Analyst - Barcelona, not applicable, remoto
    # Pequeña empresa tech española.
    27: ("N/A", "Barcelona, Spain", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         26000, 34000),

    # 28: OFITECH - Consulting - Desenvolupador/a BI & SQL - sin ubicación, entry level
    # Pequeña consultora española.
    28: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         22000, 28000),

    # 29: Ingersoll Rand Compressor Systems & Services - Web Data Analyst - Coslada, entry level
    # Gran empresa industrial americana. Cotizada.
    29: (1871, "Davidson, USA", "10001+ employees",
         "Manufacturing", "5B-10B", "Public Company", 3.8,
         25000, 33000),

    # 30: AMURA IT - Data Engineer - Madrid, associate
    # Pequeña consultora IT española especializada en Salesforce, datos, etc.
    30: ("N/A", "Madrid, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         28000, 38000),

    # 31: Cognodata - Beca Data Engineer - Madrid, not applicable
    # Consultora española de datos y analytics.
    31: (2004, "Madrid, Spain", "201-500 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", 3.4,
         10000, 16000),

    # 32: Universia España - AI Agent Associate - Barcelona, entry level
    # Filial digital del Grupo Santander enfocada a universidades.
    32: (2000, "Madrid, Spain", "501-1000 employees",
         "Education", "50M-100M", "Subsidiary", 3.3,
         24000, 32000),

    # 33: Grand Hyatt - Data Analyst Trainee (Internship) - Barcelona, internship
    # Cadena hotelera de lujo, parte de Hyatt Hotels Corporation.
    33: (1957, "Chicago, USA", "10001+ employees",
         "E-commerce & Retail", "5B-10B", "Public Company", 3.7,
         10000, 16000),

    # 34: Huxley - Data Analyst - Power BI - Barcelona, mid-senior
    # Marca de reclutamiento del Grupo SThree (staffing).
    34: (2002, "London, UK", "1001-5000 employees",
         "Consulting & Professional Services", "500M-1B", "Public Company", 3.5,
         35000, 48000),

    # 35: UST - Técnico/a de reporting PowerBI (100% remoto) - Madrid, entry level
    # Consistente con lote 2 (idx 6): age=1999, Aliso Viejo USA, 10001+, IT, 1B-5B, Private, 3.5
    # Entry level → salario bajo.
    35: (1999, "Aliso Viejo, USA", "10001+ employees",
         "Information Technology", "1B-5B", "Private Company", 3.5,
         24000, 32000),

    # 36: PrimeIT España - Business Intelligence Specialist - Community of Madrid, associate
    # Consultora IT portuguesa con presencia en España.
    36: (2006, "Lisbon, Portugal", "1001-5000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.3,
         28000, 38000),

    # 37: NTT DATA Europe & Latam - Analista de datos - Madrid, associate
    # Gran empresa IT japonesa. Consistente con lote 2 (idx 48): age=1988, Tokyo, 10001+, IT, 10B+, Subsidiary, 3.6
    37: (1988, "Tokyo, Japan", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.6,
         26000, 34000),

    # 38: Claire Joster - BI Data Analyst - Madrid, associate
    # Marca de selección de mandos intermedios y directivos del grupo Eurofirms.
    38: ("N/A", "Barcelona, Spain", "201-500 employees",
         "Consulting & Professional Services", "10M-50M", "Private Company", "N/A",
         28000, 38000),

    # 39: Tecnicas Reunidas - Especialista en Datos – BI & Ciencia de Datos - Madrid, associate
    # Gran empresa española de ingeniería para petróleo y gas. Cotizada en IBEX 35.
    39: (1960, "Madrid, Spain", "5001-10000 employees",
         "Energy & Utilities", "1B-5B", "Public Company", 3.5,
         32000, 44000),

    # 40: CaixaBank - GESTOR/A DIGITAL GROWTH ANALYST - Barcelona, entry level
    # Gran banco español, IBEX 35. Cotizado.
    40: (2011, "Valencia, Spain", "10001+ employees",
         "Finance & Banking", "10B+", "Public Company", 3.7,
         26000, 34000),

    # 41: Alstom - Business Intelligence Analyst - Madrid, entry level
    # Gran empresa francesa de transporte ferroviario. Cotizada.
    41: (1928, "Saint-Ouen, France", "10001+ employees",
         "Transportation & Logistics", "10B+", "Public Company", 3.7,
         26000, 34000),

    # 42: Unilabs Academy - Radiology Education - Senior Data Analyst - Barcelona, mid-senior
    # Unilabs es proveedor europeo de diagnóstico médico.
    42: (1987, "Geneva, Switzerland", "10001+ employees",
         "Healthcare", "1B-5B", "Private Company", 3.5,
         42000, 58000),

    # 43: Ingersoll Rand - Web Data Analyst - Coslada, entry level
    # Mismos datos corporativos que Row 29.
    43: (1871, "Davidson, USA", "10001+ employees",
         "Manufacturing", "5B-10B", "Public Company", 3.8,
         25000, 33000),

    # 44: SDG Group España - Junior Platform 24x7 - Santiago de Compostela, entry level
    # Consistente con lote 2 (idx 5/41): age=2000, Milan, 1001-5000, Consulting, 50M-100M, Private, 3.5
    # Puesto de soporte/platform 24x7 junior.
    44: (2000, "Milan, Italy", "1001-5000 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
         20000, 26000),

    # 45: IT Partner - Data Analyst / BI Analyst (QuickSight) - Madrid, not applicable
    # Pequeña consultora IT española.
    45: ("N/A", "Madrid, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         28000, 38000),

    # 46: h&k | Smart Tech. Human Touch - Data Engineer - sin ubicación, associate
    # Pequeña empresa IT española especializada en datos.
    46: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         28000, 38000),

    # 47: Glovo - Data Analytics Engineer (They/She/He) - Barcelona, entry level, remoto
    # Unicornio español de delivery (adquirido por Delivery Hero). Scale-up conocido. +20%
    47: (2015, "Barcelona, Spain", "1001-5000 employees",
         "E-commerce & Retail", "500M-1B", "Subsidiary", 3.8,
         30000, 42000),

    # 48: Boston Scientific - Data Analyst & Business Development Intern - Madrid, not applicable
    # Gran empresa americana de dispositivos médicos. Cotizada. Fortune 500.
    48: (1979, "Marlborough, USA", "10001+ employees",
         "Healthcare", "10B+", "Public Company", 4.0,
         12000, 18000),

    # 49: METRICA - Data Analyst - Seguros Vida y No Vida - sin ubicación, mid-senior
    # Consistente con lote 1 (idx 28): N/A, N/A, 51-200, IT, 1M-10M, Private, N/A
    # Mid-senior → salario más alto que el puesto anterior.
    49: ("N/A", "N/A", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         35000, 48000),
}


def aplicar_lote_003():
    archivo = "lotes_gpt/lote_003_de_021.csv"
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
    print("=== LOTE 3 DE 21 COMPLETADO ===")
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
    aplicar_lote_003()
