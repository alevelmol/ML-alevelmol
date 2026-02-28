"""
Script para aplicar el Prompt Maestro Combinado (1+2) al Lote 2 de 21.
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
    # 0: MAPFRE - BECA EN CENTRO DE INTELIGENCIA ARTIFICIAL - Majadahonda, internship
    # Gran aseguradora española, IBEX 35. Beca: 800€/mes brutos según descripción.
    0: (1933, "Madrid, Spain", "10001+ employees",
        "Finance & Banking", "10B+", "Public Company", 3.6,
        8000, 12000),

    # 1: Blacklane - Senior Data Analyst - Barcelona, mid-senior
    # Servicio premium de chófer, Berlin. Remote-friendly.
    1: (2013, "Berlin, Germany", "501-1000 employees",
        "Transportation & Logistics", "50M-100M", "Private Company", 3.8,
        45000, 65000),

    # 2: Decskill España - Analista - Desarrollador BI (microstrategy) - 100% Remoto, mid-senior
    # Consultora IT portuguesa, ~700 consultores.
    2: (2014, "Lisbon, Portugal", "501-1000 employees",
        "Information Technology", "10M-50M", "Private Company", "N/A",
        35000, 50000),

    # 3: Aubay Spain - Analista de Datos Junior (baja maternal) - Valladolid, temporary/associate
    # Consultora IT francesa cotizada en Euronext.
    3: (1998, "Paris, France", "5001-10000 employees",
        "Information Technology", "100M-500M", "Public Company", 3.5,
        22000, 28000),

    # 4: Iberent Technology - Business Data Analyst - Barcelona, mid-senior
    # Pequeña empresa de servicios financieros.
    4: ("N/A", "Barcelona, Spain", "51-200 employees",
        "Finance & Banking", "1M-10M", "Private Company", "N/A",
        38000, 52000),

    # 5: SDG Group España - Data Analyst - Valencia, entry level
    # Consultora de datos italiana con presencia global.
    5: (2000, "Milan, Italy", "1001-5000 employees",
        "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
        22000, 30000),

    # 6: UST España & Latam - Data Business Analyst | Hybrid Madrid, mid-senior
    # Gran empresa IT de origen indio, sede en USA.
    6: (1999, "Aliso Viejo, USA", "10001+ employees",
        "Information Technology", "1B-5B", "Private Company", 3.5,
        38000, 55000),

    # 7: KPMG España - Analista Funcional y de Datos - Madrid, mid-senior
    # Big4 consultora.
    7: (1987, "Amstelveen, Netherlands", "10001+ employees",
        "Consulting & Professional Services", "10B+", "Partnership", 3.6,
        35000, 48000),

    # 8: UserWise - Data Analyst (Mobile Games) - no location, entry level
    # Pequeña empresa de gaming/analytics.
    8: ("N/A", "N/A", "11-50 employees",
        "Media & Entertainment", "<1M", "Startup", "N/A",
        25000, 35000),

    # 9: iryo - Técnico Data Science - Madrid, not applicable
    # Operador español de alta velocidad (ILSA/Trenitalia).
    9: (2022, "Madrid, Spain", "501-1000 employees",
        "Transportation & Logistics", "100M-500M", "Subsidiary", 3.5,
        30000, 40000),

    # 10: KPMG España - Analista de Datos Junior - Barcelona, entry level
    # Mismos datos corporativos que Row 7.
    10: (1987, "Amstelveen, Netherlands", "10001+ employees",
         "Consulting & Professional Services", "10B+", "Partnership", 3.6,
         24000, 32000),

    # 11: Siemens Energy - Data Analyst - Barcelona, associate
    # Gran empresa energética alemana, spin-off de Siemens.
    11: (2020, "Munich, Germany", "10001+ employees",
         "Energy & Utilities", "10B+", "Public Company", 3.8,
         32000, 42000),

    # 12: MAPFRE - Beca en Control y Seguimiento - Majadahonda, internship
    # Mismos datos corporativos que Row 0.
    12: (1933, "Madrid, Spain", "10001+ employees",
         "Finance & Banking", "10B+", "Public Company", 3.6,
         8000, 12000),

    # 13: SOTEC CONSULTING - Analista de Verificación y Análisis de Datos (Sector Banca) - Málaga, entry
    # Consultora IT española mediana.
    13: ("N/A", "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         20000, 26000),

    # 14: T-Systems Iberia - Consultor/a Data/IA sector Salud - Madrid, mid-senior
    # Filial IT de Deutsche Telekom.
    14: (2000, "Frankfurt, Germany", "10001+ employees",
         "Information Technology", "1B-5B", "Subsidiary", 3.5,
         38000, 52000),

    # 15: EssilorLuxottica - Business Intelligence Trainee - Barcelona, internship
    # Gigante global de gafas/lentes.
    15: (2018, "Paris, France", "10001+ employees",
         "Manufacturing", "10B+", "Public Company", 3.6,
         12000, 18000),

    # 16: ACCIONA - Data Engineer - Madrid, associate
    # Gran grupo español de infraestructuras y energías renovables.
    16: (1997, "Madrid, Spain", "10001+ employees",
         "Energy & Utilities", "5B-10B", "Public Company", 3.7,
         30000, 40000),

    # 17: SOTEC CONSULTING - Data Analyst - Power BI - no location, associate
    # Mismos datos corporativos que Row 13.
    17: ("N/A", "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         24000, 32000),

    # 18: MIGx AG - Data Analyst - Barcelona, mid-senior
    # Pequeña consultora suiza/alemana.
    18: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         35000, 48000),

    # 19: Hyundai Motor Company - BI & Market Analyst Intern - Madrid, internship
    # Gran fabricante de automóviles coreano.
    19: (1967, "Seoul, South Korea", "10001+ employees",
         "Automotive", "10B+", "Public Company", 3.7,
         10000, 16000),

    # 20: RES - Junior Wind Data Analyst - Albacete, not applicable
    # Renewable Energy Systems, empresa británica de energías renovables.
    20: (1981, "Kings Langley, UK", "1001-5000 employees",
         "Energy & Utilities", "500M-1B", "Private Company", 3.8,
         22000, 28000),

    # 21: Sercom Soluciones - Analista de datos - Alcobendas, associate
    # Pequeña empresa IT española.
    21: ("N/A", "Alcobendas, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         24000, 32000),

    # 22: Extia - Data Analyst - Barcelona, mid-senior
    # Consultora IT francesa en crecimiento.
    22: (2007, "Paris, France", "1001-5000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.8,
         35000, 48000),

    # 23: PreZero España - Técnica/o de datos - Murcia, associate
    # Gestión de residuos, parte de Schwarz Group (Lidl).
    23: (2018, "Neckarsulm, Germany", "10001+ employees",
         "Energy & Utilities", "1B-5B", "Subsidiary", 3.3,
         24000, 32000),

    # 24: imatia - Data Analyst - A Coruña, not applicable
    # Empresa española de software.
    24: (2004, "Vigo, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         24000, 32000),

    # 25: Innodata Inc. - Data Annotator - no location, parttime, associate
    # Empresa US de ingeniería de datos, cotizada.
    25: (1988, "Ridgewood, USA", "1001-5000 employees",
         "Information Technology", "50M-100M", "Public Company", 3.2,
         12000, 18000),

    # 26: CIRSA - Analista de Producto - Terrassa, associate
    # Gran empresa española de juego/casinos.
    26: (1978, "Terrassa, Spain", "10001+ employees",
         "Media & Entertainment", "1B-5B", "Private Company", 3.4,
         28000, 36000),

    # 27: Minsait - Junior Data Analyst – A Coruña, associate
    # Filial IT de Indra.
    27: (2016, "Madrid, Spain", "10001+ employees",
         "Information Technology", "1B-5B", "Subsidiary", 3.3,
         20000, 26000),

    # 28: SOTEC CONSULTING - Data Analyst - no location, associate
    # Mismos datos corporativos que Row 13.
    28: ("N/A", "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         24000, 32000),

    # 29: SOTEC CONSULTING - Data Analyst - no location, associate
    # Mismos datos corporativos que Row 13.
    29: ("N/A", "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Private Company", "N/A",
         24000, 32000),

    # 30: TELUS Digital - Virtual Work: Online Data Analyst - Spanish - Madrid, parttime, entry
    # Filial de TELUS (telecom canadiense). Trabajo virtual/part-time.
    30: (2005, "Vancouver, Canada", "10001+ employees",
         "Information Technology", "1B-5B", "Subsidiary", 3.4,
         12000, 18000),

    # 31: WebBeds - Finance Data Analyst - Palma, other, not applicable
    # Distribuidor B2B de alojamiento, parte de Webjet Limited.
    31: (2013, "London, UK", "1001-5000 employees",
         "E-commerce & Retail", "100M-500M", "Subsidiary", 3.5,
         30000, 40000),

    # 32: CASER - ANALISTA DE DATOS RRHH - Madrid, not applicable
    # Aseguradora española, propiedad de Helvétia.
    32: (1942, "Madrid, Spain", "1001-5000 employees",
         "Finance & Banking", "1B-5B", "Subsidiary", 3.5,
         28000, 36000),

    # 33: TUYÚ Technology - Analista de datos - Barcelona, entry level
    # Consultora IT, parte del grupo NTT DATA.
    33: (2006, "Madrid, Spain", "201-500 employees",
         "Information Technology", "10M-50M", "Subsidiary", 3.3,
         22000, 28000),

    # 34: Hospital Clínic de Barcelona - Analista Reporting - Barcelona, entry level
    # Hospital público de referencia.
    34: (1906, "Barcelona, Spain", "5001-10000 employees",
         "Healthcare", "500M-1B", "Government", 3.8,
         24000, 30000),

    # 35: Wizeline - Senior Data Analyst - Barcelona, mid-senior
    # Empresa tech mexicana/americana en crecimiento.
    35: (2014, "San Francisco, USA", "1001-5000 employees",
         "Information Technology", "50M-100M", "Private Company", 4.0,
         45000, 60000),

    # 36: Innovamat - Junior Data Analyst - Sant Cugat del Vallès, entry level
    # Startup EdTech catalana.
    36: (2017, "Barcelona, Spain", "51-200 employees",
         "Education", "1M-10M", "Startup", "N/A",
         22000, 28000),

    # 37: Agència Catalana de Turisme - Tècnic/a Model Turístic - Barcelona, not applicable
    # Agencia pública catalana de turismo.
    37: (2010, "Barcelona, Spain", "51-200 employees",
         "Government & Public Sector", "N/A", "Government", "N/A",
         28000, 36000),

    # 38: GamblingCareers.com - Senior Data Analyst - Valencia, mid-senior
    # Pequeña empresa del sector de juego online.
    38: ("N/A", "N/A", "11-50 employees",
         "Media & Entertainment", "<1M", "Private Company", "N/A",
         38000, 50000),

    # 39: AUREN - Analista de Datos Junior - A Coruña, entry level
    # Firma española de auditoría y consultoría.
    39: (2006, "Madrid, Spain", "1001-5000 employees",
         "Consulting & Professional Services", "50M-100M", "Partnership", 3.4,
         18000, 24000),

    # 40: Nacre Capital - Team Lead Data Analyst - no location, director
    # Pequeña firma de inversión/finanzas.
    40: ("N/A", "N/A", "11-50 employees",
         "Finance & Banking", "<1M", "Private Company", "N/A",
         50000, 70000),

    # 41: SDG Group España - Data Analyst - no location, entry level
    # Mismos datos corporativos que Row 5.
    41: (2000, "Milan, Italy", "1001-5000 employees",
         "Consulting & Professional Services", "50M-100M", "Private Company", 3.5,
         22000, 30000),

    # 42: Second Window - Data Analyst 100% Teletrabajo - no location, entry level
    # Empresa pequeña desconocida.
    42: ("N/A", "N/A", "11-50 employees",
         "Information Technology", "<1M", "Private Company", "N/A",
         22000, 28000),

    # 43: Improving - Analista Digital - A Coruña, mid-senior
    # Consultora IT americana.
    43: (2007, "Dallas, USA", "501-1000 employees",
         "Information Technology", "50M-100M", "Private Company", 3.8,
         30000, 40000),

    # 44: DDB Spain - Data Analyst Jr - Barcelona, entry level
    # Agencia de publicidad global, parte de Omnicom.
    44: (1949, "New York, USA", "10001+ employees",
         "Media & Entertainment", "1B-5B", "Subsidiary", 3.6,
         22000, 28000),

    # 45: Intelequia - Data Analyst (Power BI) - Canary Islands, mid-senior
    # Empresa IT española especializada en tecnologías Microsoft.
    45: (2010, "Las Palmas, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         30000, 40000),

    # 46: Hays - Analista de datos - no location, associate
    # Gran empresa de reclutamiento británica, cotizada en LSE.
    46: (1968, "London, UK", "10001+ employees",
         "Consulting & Professional Services", "5B-10B", "Public Company", 3.6,
         26000, 34000),

    # 47: Paraty Tech - Data Analyst & CRO - Torremolinos, entry level
    # Empresa española de tecnología para hostelería/turismo.
    47: (2012, "Torremolinos, Spain", "51-200 employees",
         "Information Technology", "1M-10M", "Private Company", "N/A",
         22000, 28000),

    # 48: NTT DATA Europe & Latam - Data Security Junior Analyst - Madrid, not applicable
    # Gran empresa IT japonesa.
    48: (1988, "Tokyo, Japan", "10001+ employees",
         "Information Technology", "10B+", "Subsidiary", 3.6,
         24000, 32000),

    # 49: ING Hubs Philippines - Contact Center Data Analyst - no location, entry level
    # Hub en Filipinas del banco holandés ING. Salario ajustado a mercado filipino.
    49: (1991, "Amsterdam, Netherlands", "10001+ employees",
         "Finance & Banking", "10B+", "Subsidiary", 3.8,
         8000, 14000),
}


def aplicar_lote_002():
    archivo = "lotes_gpt/lote_002_de_021.csv"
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
    print("=== LOTE 2 DE 21 COMPLETADO ===")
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
    aplicar_lote_002()
