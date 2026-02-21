from jobspy import scrape_jobs
from matplotlib import text
import requests
import pandas as pd
import re
import sys
import os
from bs4 import BeautifulSoup
import lxml
import urllib.request
from datetime import datetime
from tqdm import tqdm
import time


def test_scrape_jobs():
    jobs = scrape_jobs(
        site_name="linkedin",
        search_term="data analyst",
        location="Spain",
        results_wanted=10,
        country_indeed="spain"
    )
    print(len(jobs))
    print(jobs.head())
    jobs.to_csv("data_analyst_jobs_spain.csv", index=False)
    return jobs

def desglosar_trabajos(trabajos):
    # devuelve lista de tuplas (title, company, description)
    return [
        (i, t, c, d)
        for i, t, c, d in zip(trabajos["id"],trabajos["title"], trabajos["company"], trabajos["description"])
    ]

def llm_request(prompt):
    url = "http://localhost:1234/v1/chat/completions"
    payload = {
        "messages":[
            {"role": "user", "content": prompt}
        ]
    }
    response = requests.post(url, json=payload)
    text = response.json()["choices"][0]["message"]["content"]
    return text

def extraer_salarios(trabajos, pais):
    trabajos_desglosados = desglosar_trabajos(trabajos)
    salarios = dict()
    print(f"\nExtrayendo salarios para {len(trabajos_desglosados)} trabajos...")
    for id, titulo, empresa, descripcion in tqdm(trabajos_desglosados, desc="Extrayendo salarios", unit="trabajo"):
        prompt1 = (
            f"Analiza la siguiente descripción de trabajo y extrae el salario anual:\n\n"
            f"Puesto: {titulo}\n"
            f"Empresa: {empresa}\n"
            f"País: {pais}\n"
            f"Descripción: '''{descripcion}'''\n\n"
            f"INSTRUCCIONES:\n"
            f"1. Primero, busca cuidadosamente en la descripción si hay un salario explícito mencionado.\n"
            f"2. Si encuentras un salario explícito, úsalo.\n"
            f"3. Si NO encuentras un salario explícito en la descripción, estima uno basándote en el puesto, empresa y país.\n"
            f"4. Debes devolver el resultado EXACTAMENTE en este formato:\n"
            f"   'Rango: XX.XXX€ - YY.YYY€\nMedia: ZZ.ZZZ€'\n"
            f"5. NO incluyas explicaciones, comentarios ni ningún otro texto. Solo el rango y la media como en el ejemplo."
        )

        salario = llm_request(prompt1)
        match = re.search(r'(Rango:\s*\d{1,3}(?:[.,]\d{3})*[€$£¥]?\s*-\s*\d{1,3}(?:[.,]\d{3})*[€$£¥]?\s*\nMedia:\s*\d{1,3}(?:[.,]\d{3})*[€$£¥]?)', salario)
        if match:
            salario_l = match.group(1).replace('\n', ' ')
        else:
            salario_l = "Rango: N/A Media: N/A"

        key = (id.strip(), empresa.strip(), titulo.strip())
        salarios[key] = salario_l.strip() if isinstance(salario_l, str) else salario_l
    return salarios

def extraer_herramientas(trabajos):
    trabajos_desglosados = desglosar_trabajos(trabajos)
    herramientas = dict()
    print(f"\nExtrayendo herramientas para {len(trabajos_desglosados)} trabajos...")
    for id, titulo, empresa, descripcion in tqdm(trabajos_desglosados, desc="Extrayendo herramientas", unit="trabajo"):
        prompt2 = (
            f"Analiza la siguiente descripción de trabajo y extrae ÚNICAMENTE las herramientas técnicas explícitamente mencionadas:\n\n"
            f"Descripción:\n'''{descripcion}'''\n\n"
            f"INSTRUCCIONES ESTRICTAS:\n"
            f"1. Busca SOLO herramientas, lenguajes de programación, software y tecnologías que estén LITERALMENTE escritas en la descripción.\n"
            f"2. Ejemplos de herramientas válidas: Python, SQL, Excel, R, Tableau, Power BI, AWS (si localizas Amazon Web Services, traducelo a AWS), Azure, GCP, Spark, Hadoop, Snowflake, Airflow, Apache, MySQL, PostgreSQL, MongoDB, Docker, Kubernetes, Git, Jupyter, Pandas, NumPy, TensorFlow, scikit-learn, etc.\n"
            f"3. Si una herramienta NO está mencionada explícitamente en el texto, NO la incluyas.\n"
            f"4. NO inventes, NO supongas, NO deduzcas herramientas que no aparecen en el texto.\n"
            f"5. Si el texto está en inglés, mantén los nombres en inglés. Si está en español y menciona nombres de herramientas, úsalos tal cual.\n"
            f"6. Devuelve SOLO una lista separada por comas con los nombres exactos de las herramientas encontradas.\n"
            f"7. Si NO encuentras ninguna herramienta mencionada explícitamente, devuelve: Ninguna\n"
            f"8. NO incluyas explicaciones, comentarios, introducciones ni ningún texto adicional.\n\n"
            f"FORMATO DE SALIDA: herramienta1, herramienta2, herramienta3\n"
            f"O si no hay herramientas: Ninguna"
        )
        herramienta = llm_request(prompt2)
        
        # Limpiar la respuesta
        herramienta_clean = herramienta.strip()
        if herramienta_clean.lower() in ["ninguna", "none", "n/a", "no aplica"]:
            herramienta_clean = ""
        
        key = (id.strip(), empresa.strip(), titulo.strip())
        herramientas[key] = herramienta_clean if isinstance(herramienta_clean, str) else herramienta_clean
    return herramientas
        

def extraer_beneficios(trabajos, pais):
    trabajos_desglosados = desglosar_trabajos(trabajos)
    beneficios = dict()
    print(f"\nExtrayendo beneficios para {len(trabajos_desglosados)} trabajos...")
    for id, titulo, empresa, descripcion in tqdm(trabajos_desglosados, desc="Extrayendo beneficios", unit="trabajo"):
        prompt3 = (
            f"Analiza la siguiente descripción de trabajo y extrae ÚNICAMENTE los beneficios, ventajas o perks explícitamente mencionados:\n\n"
            f"Descripción:\n'''{descripcion}'''\n\n"
            f"INSTRUCCIONES ESTRICTAS:\n"
            f"1. Busca SOLO beneficios que estén LITERALMENTE escritos en el texto. No deduzcas ni supongas.\n"
            f"2. Ejemplos de beneficios válidos (solo si aparecen en el texto): seguro médico, teletrabajo, horario flexible, formación, vehículo de empresa, comedor, guardería, baja parental, bonus, ticket restaurante, plan de pensiones, etc.\n"
            f"3. Si el texto NO menciona explícitamente un beneficio, NO lo incluyas bajo ningún concepto.\n"
            f"4. Si el texto está en inglés u otro idioma, traduce los beneficios encontrados al español, pero NO añadas ninguno que no esté en el texto.\n"
            f"5. NO incluyas responsabilidades del puesto, requisitos, ni características del trabajo como si fueran beneficios.\n"
            f"6. NO incluyas explicaciones, introducciones, ni ningún texto adicional.\n"
            f"7. Devuelve SOLO una lista separada por comas con los beneficios encontrados.\n"
            f"8. Si NO encuentras ningún beneficio mencionado explícitamente, devuelve: Ninguna\n\n"
            f"FORMATO DE SALIDA: beneficio1, beneficio2, beneficio3\n"
            f"O si no hay beneficios: Ninguna"
        )
        beneficio = llm_request(prompt3)

        # Limpiar la respuesta
        beneficio_clean = beneficio.strip() if isinstance(beneficio, str) else ""
        if beneficio_clean.lower() in ["ninguna", "none", "n/a", "no aplica", "ninguno"]:
            beneficio_clean = ""

        key = (id.strip(), empresa.strip(), titulo.strip())
        beneficios[key] = beneficio_clean
    return beneficios
        

def ejecutar_scrape_jobs(site_name, search_term, location, results_wanted, country_indeed):
    jobs = scrape_jobs(
        site_name=site_name,
        search_term=search_term,
        location=location,
        results_wanted=results_wanted,
        country_indeed=country_indeed,
        linkedin_fetch_description=True
    )

    # Ensure the 'scrap' directory exists
    os.makedirs('scrap', exist_ok=True)

    # Add timestamp to the filename
    timestamp = datetime.now().strftime("%d_%m_%Y")
    file_name = f"scrap/{search_term.replace(' ', '_')}_jobs_{location.replace(' ', '_').lower()}_{timestamp}.csv"
    jobs.to_csv(file_name, index=False)
    print(f"Scraping completado. Resultados guardados en {file_name}")
    return jobs

def extraer_pais_desde_filename(nombre_archivo):
    # Espera formato: data_analyst_jobs_PAIS_xx_xx_xxxx.csv
    match = re.search(r"data_analyst_jobs_(.*?)_\d{2}_\d{2}_\d{4}\.csv$", nombre_archivo)
    if not match:
        return None
    return match.group(1).replace('_', ' ').strip().title()

def listar_csv():
    # List CSV files in the 'scrap' directory
    csv_files = [f for f in os.listdir('scrap') if f.endswith('.csv')]
    if not csv_files:
        print("No se encontraron archivos CSV en el directorio 'scrap'.")
        return None

    print("Archivos CSV disponibles:")
    archivos = []
    for idx, file in enumerate(csv_files, start=1):
        pais = extraer_pais_desde_filename(file) or "Desconocido"
        archivos.append({"ruta": f"scrap/{file}", "pais": pais})
        print(f"{idx}. scrap/{file} (País: {pais})")

    while True:
        try:
            opcion = int(input("Selecciona el número del archivo CSV que deseas usar: "))
            if 1 <= opcion <= len(archivos):
                return archivos[opcion - 1]
            else:
                print("Opción no válida. Intenta de nuevo.")
        except ValueError:
            print("Entrada no válida. Por favor, introduce un número.")

def extraer_salarios_desde_csv(archivo_info=None):
    seleccion = archivo_info if archivo_info else listar_csv()
    if not seleccion:
        return

    trabajos = pd.read_csv(seleccion["ruta"])

    # --- Comprobar qué trabajos ya tienen sueldo ---
    col_rango = "Range Salary (LLM)"
    tiene_col_salario = col_rango in trabajos.columns

    def tiene_salario(row):
        if not tiene_col_salario:
            return False
        val = row.get(col_rango, None)
        return pd.notna(val) and str(val).strip() not in ("", "N/A", "Rango: N/A Media: N/A")

    mask_con_salario = trabajos.apply(tiene_salario, axis=1)
    n_con_salario = mask_con_salario.sum()
    n_sin_salario = (~mask_con_salario).sum()

    if n_con_salario > 0:
        print(f"\n{n_con_salario} trabajo(s) ya tienen sueldo registrado.")
        print(f"{n_sin_salario} trabajo(s) no tienen sueldo aún.")
        respuesta = input("¿Quieres re-procesar también los que ya tienen sueldo? (s/N): ").strip().lower()
        if respuesta == "s":
            trabajos_a_procesar = trabajos.copy()
        else:
            trabajos_a_procesar = trabajos[~mask_con_salario].copy()
            if trabajos_a_procesar.empty:
                print("Todos los trabajos ya tienen sueldo. No hay nada que procesar.")
                return
    else:
        trabajos_a_procesar = trabajos.copy()

    salarios = extraer_salarios(trabajos_a_procesar, seleccion["pais"])

    def parsear_salario(salario_str):
        """Parsea el string de salario y devuelve rango, min, max, media"""
        if pd.isna(salario_str) or "N/A" in str(salario_str):
            return "N/A", None, None, None
        
        # Buscar rango: XX.XXX€ - YY.YYY€
        rango_match = re.search(r'Rango:\s*(\d{1,3}(?:[.,]\d{3})*€?)\s*-\s*(\d{1,3}(?:[.,]\d{3})*€?)', salario_str)
        # Buscar media: ZZ.ZZZ€
        media_match = re.search(r'Media:\s*(\d{1,3}(?:[.,]\d{3})*€?)', salario_str)
        
        if rango_match:
            min_sal = rango_match.group(1).replace('.', '').replace('€', '').strip()
            max_sal = rango_match.group(2).replace('.', '').replace('€', '').strip()
            rango = f"{rango_match.group(1)} - {rango_match.group(2)}"
        else:
            min_sal, max_sal, rango = None, None, "N/A"
        
        if media_match:
            media = media_match.group(1).replace('.', '').replace('€', '').strip()
        else:
            media = None
        
        return rango, min_sal, max_sal, media
    
    # Inicializar columnas solo si no existen (no pisar valores previos)
    for col in ["Range Salary (LLM)", "min_salary (LLM)", "max_salary (LLM)", "avg_salary (LLM)"]:
        if col not in trabajos.columns:
            trabajos[col] = None
    
    print("Salarios extraídos:")
    for idx, row in trabajos.iterrows():
        id_val = str(row.get("id", "")).strip()
        empresa = str(row.get("company", "")).strip()
        titulo = str(row.get("title", "")).strip()
        key = (id_val, empresa, titulo)
        
        if key in salarios:
            salario_str = salarios[key]
            print(f"Id: {id_val}, Empresa: {empresa}, Título: {titulo}, Salario: {salario_str}")
            
            rango, min_sal, max_sal, media = parsear_salario(salario_str)
            trabajos.at[idx, "Range Salary (LLM)"] = rango
            trabajos.at[idx, "min_salary (LLM)"] = min_sal
            trabajos.at[idx, "max_salary (LLM)"] = max_sal
            trabajos.at[idx, "avg_salary (LLM)"] = media
    
    # Guardar CSV actualizado
    trabajos.to_csv(seleccion["ruta"], index=False)
    print(f"\nCSV actualizado con salarios: {seleccion['ruta']}")



def extraer_herramientas_desde_csv(archivo_info=None):
    seleccion = archivo_info if archivo_info else listar_csv()
    if not seleccion:
        return

    trabajos = pd.read_csv(seleccion["ruta"])
    herramientas = extraer_herramientas(trabajos)
    
    # Columnas fijas de herramientas que queremos en JOBS.csv
    columnas_herramientas = [
        "python", "excel", "hadoop", "spark", "tableau", "azure", 
        "sql", "etl", "snowflake", "powerbi", "aws", "r", "gcp", 
        "airflow", "looker"
    ]
    
    # Mapeo de términos encontrados a columnas fijas
    def mapear_herramienta(herramienta_texto):
        """Mapea una herramienta extraída a una columna fija"""
        herramienta_lower = herramienta_texto.lower().strip()
        columnas_activadas = []
        
        # Python
        if "python" in herramienta_lower:
            columnas_activadas.append("python")
        
        # Excel
        if any(term in herramienta_lower for term in ["excel", "ms excel", "microsoft excel"]):
            columnas_activadas.append("excel")
        
        # Hadoop
        if "hadoop" in herramienta_lower:
            columnas_activadas.append("hadoop")
        
        # Spark
        if any(term in herramienta_lower for term in ["spark", "apache spark", "pyspark"]):
            columnas_activadas.append("spark")
        
        # Tableau
        if "tableau" in herramienta_lower:
            columnas_activadas.append("tableau")
        
        # Azure
        if any(term in herramienta_lower for term in ["azure", "microsoft azure", "azure cloud"]):
            columnas_activadas.append("azure")
        
        # SQL
        if any(term in herramienta_lower for term in ["sql", "mysql", "postgresql", "tsql", "t-sql", "sql server", "oracle sql", "plsql"]):
            columnas_activadas.append("sql")
        
        # ETL
        if "etl" in herramienta_lower:
            columnas_activadas.append("etl")
        
        # Snowflake
        if "snowflake" in herramienta_lower:
            columnas_activadas.append("snowflake")
        
        # PowerBI
        if any(term in herramienta_lower for term in ["powerbi", "power bi", "power-bi"]):
            columnas_activadas.append("powerbi")
        
        # AWS
        if any(term in herramienta_lower for term in ["aws", "amazon web services", "amazon aws"]):
            columnas_activadas.append("aws")
        
        # R
        if herramienta_lower == "r" or herramienta_lower.startswith("r ") or " r " in herramienta_lower or herramienta_lower.endswith(" r"):
            columnas_activadas.append("r")
        
        # GCP
        if any(term in herramienta_lower for term in ["gcp", "google cloud", "google cloud platform"]):
            columnas_activadas.append("gcp")
        
        # Airflow
        if any(term in herramienta_lower for term in ["airflow", "apache airflow"]):
            columnas_activadas.append("airflow")
        
        # Looker
        if "looker" in herramienta_lower:
            columnas_activadas.append("looker")
        
        return list(set(columnas_activadas))  # Eliminar duplicados
    
    # Inicializar columnas de herramientas si no existen
    for col in columnas_herramientas:
        if col not in trabajos.columns:
            trabajos[col] = 0
    
    print("Herramientas extraídas:")
    for idx, row in trabajos.iterrows():
        id_val = str(row.get("id", "")).strip()
        empresa = str(row.get("company", "")).strip()
        titulo = str(row.get("title", "")).strip()
        key = (id_val, empresa, titulo)
        
        if key in herramientas:
            herramientas_str = herramientas[key]
            print(f"Id: {id_val}, Empresa: {empresa}, Título: {titulo}, Herramientas: {herramientas_str}")
            
            # Parsear las herramientas para este trabajo
            if pd.isna(herramientas_str) or herramientas_str == "":
                herramientas_trabajo = []
            else:
                herramientas_trabajo = [h.strip() for h in str(herramientas_str).split(',') if h.strip()]
            
            # Mapear cada herramienta extraída a las columnas fijas
            for herramienta in herramientas_trabajo:
                columnas_a_activar = mapear_herramienta(herramienta)
                for col in columnas_a_activar:
                    trabajos.at[idx, col] = 1
    
    # Guardar CSV actualizado
    trabajos.to_csv(seleccion["ruta"], index=False)
    print(f"\nCSV actualizado con herramientas: {seleccion['ruta']}")

def extraer_beneficios_desde_csv(archivo_info=None):
    seleccion = archivo_info if archivo_info else listar_csv()
    if not seleccion:
        return

    trabajos = pd.read_csv(seleccion["ruta"])
    beneficios = extraer_beneficios(trabajos, seleccion["pais"])
    
    # Columnas fijas de beneficios que queremos en JOBS.csv
    columnas_beneficios = [
        "formacion", "flexibilidad", "familia", 
        "seguro", "medico", "guarderia", "transporte", "teletrabajo", 
        "curso", "vehiculo", "comedor"
    ]
    
    # Mapeo de términos encontrados a columnas fijas
    def mapear_beneficio(beneficio_texto):
        """Mapea un beneficio extraído a una o más columnas fijas"""
        beneficio_lower = beneficio_texto.lower().strip()
        columnas_activadas = []
        
        # Formación, cursos, capacitación
        if any(term in beneficio_lower for term in ["formación", "formacion", "capacitación", "capacitacion", "training", "desarrollo profesional", "aprendizaje"]):
            columnas_activadas.append("formacion")
        if any(term in beneficio_lower for term in ["curso", "cursos", "course"]):
            columnas_activadas.append("curso")
        
        # Flexibilidad horaria
        if any(term in beneficio_lower for term in ["flexible", "flexibilidad", "horario flexible", "flexibility", "flexible hours", "flexible schedule"]):
            columnas_activadas.extend(["flexible", "flexibilidad"])
        
        # Baja y familia
        if any(term in beneficio_lower for term in ["baja", "permiso", "licencia", "maternidad", "paternidad", "parental", "leave"]):
            columnas_activadas.append("baja")
        if any(term in beneficio_lower for term in ["familia", "familiar", "family", "conciliación", "conciliacion"]):
            columnas_activadas.append("familia")
        
        # Seguro y médico
        if any(term in beneficio_lower for term in ["seguro", "insurance", "cobertura"]):
            columnas_activadas.append("seguro")
        if any(term in beneficio_lower for term in ["médico", "medico", "salud", "health", "dental", "vision", "sanitario"]):
            columnas_activadas.append("medico")
            # Si menciona seguro médico, activar ambos
            if "seguro" in beneficio_lower or "insurance" in beneficio_lower:
                columnas_activadas.append("seguro")
        
        # Guardería
        if any(term in beneficio_lower for term in ["guardería", "guarderia", "daycare", "childcare", "cuidado infantil"]):
            columnas_activadas.append("guarderia")
        
        # Transporte
        if any(term in beneficio_lower for term in ["transporte", "transport", "desplazamiento", "movilidad", "metro", "autobús", "autobus"]):
            columnas_activadas.append("transporte")
        
        # Teletrabajo / remoto
        if any(term in beneficio_lower for term in ["teletrabajo", "remoto", "remote", "work from home", "wfh", "home office", "trabajo en casa", "distancia"]):
            columnas_activadas.append("teletrabajo")
        
        # Vehículo
        if any(term in beneficio_lower for term in ["vehículo", "vehiculo", "coche", "car", "auto", "company car", "carro de empresa"]):
            columnas_activadas.append("vehiculo")
        
        # Comedor
        if any(term in beneficio_lower for term in ["comedor", "cafetería", "cafeteria", "meal", "comida", "lunch", "restaurante", "food"]):
            columnas_activadas.append("comedor")
        
        return list(set(columnas_activadas))  # Eliminar duplicados
    
    # Inicializar columnas de beneficios si no existen
    for col in columnas_beneficios:
        if col not in trabajos.columns:
            trabajos[col] = 0
    
    print("Beneficios extraídos:")
    for idx, row in trabajos.iterrows():
        id_val = str(row.get("id", "")).strip()
        empresa = str(row.get("company", "")).strip()
        titulo = str(row.get("title", "")).strip()
        key = (id_val, empresa, titulo)
        
        if key in beneficios:
            beneficios_str = beneficios[key]
            print(f"Id: {id_val}, Empresa: {empresa}, Título: {titulo}, Beneficios: {beneficios_str}")
            
            # Parsear los beneficios para este trabajo
            if pd.isna(beneficios_str) or beneficios_str == "":
                beneficios_trabajo = []
            else:
                beneficios_trabajo = [b.strip() for b in str(beneficios_str).split(',') if b.strip()]
            
            # Mapear cada beneficio extraído a las columnas fijas
            for beneficio in beneficios_trabajo:
                columnas_a_activar = mapear_beneficio(beneficio)
                for col in columnas_a_activar:
                    trabajos.at[idx, col] = 1
    
    # Guardar CSV actualizado
    trabajos.to_csv(seleccion["ruta"], index=False)
    print(f"\nCSV actualizado con beneficios: {seleccion['ruta']}")
    
def precarga_csv(archivo_info=None):
    selection = archivo_info if archivo_info else listar_csv()
    if not selection:
        return
    trabajos = pd.read_csv(selection["ruta"])

    def obtener_columna(df, opciones):
        for col in opciones:
            if col in df.columns:
                return df[col]
        return pd.Series([None] * len(df))

    # Mapeo de columnas base: nombre en JOBS.csv -> lista de posibles nombres en CSV origen
    mapeo_columnas_base = {
        "Id": ["id", "job_id", "jobId"],
        "Job": ["title", "job", "puesto", "position", "role"],
        "Description": ["description", "descripcion", "desc"],
        "Company": ["company", "compania", "empresa"],
        "Location": ["location", "localizacion", "ubicacion"],
        "Jornada": ["job_type", "type", "tipo", "jornada"],
        "Remoto": ["is_remote", "remote", "remoto"],
        "Nivel": ["job_level", "level", "nivel"],
        "Funcion": ["job_function", "function", "funcion"],
        "Industria": ["company_industry", "industry", "industria"],
    }
    
    # Columnas de salarios
    columnas_salarios = [
        "Range Salary (LLM)", "min_salary (LLM)", 
        "max_salary (LLM)", "avg_salary (LLM)"
    ]
    
    # Columnas de beneficios fijas
    columnas_beneficios = [
        "formacion", "flexibilidad", "familia", 
        "seguro", "medico", "guarderia", "transporte", "teletrabajo", 
        "curso", "vehiculo", "comedor"
    ]

    os.makedirs("data", exist_ok=True)
    ruta_global = "data/JOBS.csv"
    existe = os.path.exists(ruta_global)

    # Leer IDs existentes para evitar duplicados
    ids_existentes = set()
    if existe:
        try:
            df_existente = pd.read_csv(ruta_global)
            if 'Id' in df_existente.columns:
                ids_existentes = set(df_existente['Id'].astype(str).str.strip())
            columnas_destino = df_existente.columns.str.strip().tolist()
        except Exception:
            columnas_destino = list(mapeo_columnas_base.keys()) + columnas_salarios + columnas_beneficios
    else:
        columnas_destino = list(mapeo_columnas_base.keys()) + columnas_salarios + columnas_beneficios

    # Filtrar trabajos para excluir IDs duplicados
    trabajos_originales = len(trabajos)
    if ids_existentes:
        # Obtener IDs de los trabajos nuevos
        ids_trabajos = obtener_columna(trabajos, ["id", "job_id", "jobId"]).astype(str).str.strip()
        mascara_nuevos = ~ids_trabajos.isin(ids_existentes)
        trabajos = trabajos[mascara_nuevos].reset_index(drop=True)
        
        trabajos_duplicados = trabajos_originales - len(trabajos)
        if trabajos_duplicados > 0:
            print(f"Se detectaron {trabajos_duplicados} trabajo(s) duplicado(s). Se omitirán.")
        
        if len(trabajos) == 0:
            print("Todos los trabajos ya existen en JOBS.csv. No hay nada que agregar.")
            return

    # Crear DataFrame vacío con todas las columnas destino
    datos = pd.DataFrame({col: [None] * len(trabajos) for col in columnas_destino})

    # Llenar columnas base usando el mapeo
    for col_destino in columnas_destino:
        if col_destino in mapeo_columnas_base:
            datos[col_destino] = obtener_columna(trabajos, mapeo_columnas_base[col_destino])
    
    # Copiar columnas de salarios si existen en origen
    for col_salario in columnas_salarios:
        if col_salario in trabajos.columns and col_salario in datos.columns:
            datos[col_salario] = trabajos[col_salario]
    
    # Copiar columnas de beneficios si existen en origen
    for col_beneficio in columnas_beneficios:
        if col_beneficio in trabajos.columns and col_beneficio in datos.columns:
            datos[col_beneficio] = trabajos[col_beneficio]
    
    # Copiar herramientas (columnas extras que no están en mapeo base, salarios ni beneficios)
    columnas_conocidas = (
        set(mapeo_columnas_base.keys()) | 
        set(columnas_salarios) | 
        set(columnas_beneficios) |
        set([alias for aliases in mapeo_columnas_base.values() for alias in aliases])
    )
    
    for col in trabajos.columns:
        # Si la columna existe en JOBS.csv y no está en las conocidas, es una herramienta
        if col in datos.columns and col not in columnas_conocidas:
            datos[col] = trabajos[col]

    datos.to_csv(ruta_global, mode="a", index=False, header=not existe)
    print(f"{len(datos)} registro(s) nuevo(s) añadido(s) a {ruta_global}")
    
    # Resumen de columnas copiadas
    cols_copiadas = [col for col in datos.columns if datos[col].notna().any()]
    print(f"Columnas copiadas: {len(cols_copiadas)}")
    herramientas_copiadas = [col for col in cols_copiadas if col not in columnas_conocidas]
    if herramientas_copiadas:
        print(f"Herramientas encontradas: {', '.join(herramientas_copiadas)}")


def pipeline_completo():
    """
    Procesa automáticamente todos los CSVs encontrados en la carpeta scrap:
    1. Extrae salarios
    2. Extrae herramientas
    3. Extrae beneficios
    4. Precarga al CSV final (JOBS.csv)
    """
    # Listar todos los CSVs en el directorio 'scrap'
    if not os.path.exists('scrap'):
        print("No se encontró el directorio 'scrap'.")
        return
    
    csv_files = [f for f in os.listdir('scrap') if f.endswith('.csv')]
    if not csv_files:
        print("No se encontraron archivos CSV en el directorio 'scrap'.")
        return
    
    archivos = []
    for file in csv_files:
        pais = extraer_pais_desde_filename(file) or "Desconocido"
        archivos.append({"ruta": f"scrap/{file}", "pais": pais, "nombre": file})
    
    # Calcular tiempo estimado (3 extracciones * 5 mins = 15 mins por CSV)
    tiempo_por_csv = 15  # minutos
    tiempo_total = len(archivos) * tiempo_por_csv
    horas = tiempo_total // 60
    minutos = tiempo_total % 60
    
    print(f"\n{'='*70}")
    print(f"PIPELINE COMPLETO - Procesamiento automático de CSVs")
    print(f"{'='*70}")
    print(f"\nArchivos encontrados: {len(archivos)}")
    for idx, archivo in enumerate(archivos, 1):
        print(f"  {idx}. {archivo['nombre']} (País: {archivo['pais']})")
    
    print(f"\n⏱️  TIEMPO ESTIMADO: ", end="")
    if horas > 0:
        print(f"{horas}h {minutos}min")
    else:
        print(f"{minutos} minutos")
    
    print(f"\nADVERTENCIA: Este proceso realizará:")
    print(f"   - {len(archivos)} extracciones de salarios")
    print(f"   - {len(archivos)} extracciones de herramientas")
    print(f"   - {len(archivos)} extracciones de beneficios")
    print(f"   - {len(archivos)} precargas al CSV final")
    print(f"   Total: {len(archivos) * 4} operaciones\n")
    
    confirmacion = input("¿Deseas continuar? (s/n): ").lower()
    if confirmacion != 's':
        print("Operación cancelada.")
        return
    
    inicio_total = time.time()
    
    # Procesar cada archivo
    for idx, archivo_info in enumerate(archivos, 1):
        print(f"\n{'='*70}")
        print(f"Procesando archivo {idx}/{len(archivos)}: {archivo_info['nombre']}")
        print(f"País: {archivo_info['pais']}")
        print(f"{'='*70}\n")
        
        inicio_archivo = time.time()
        
        try:
            # 1. Extraer salarios
            print(f"\n[{idx}/{len(archivos)}] Paso 1/4: Extrayendo salarios...")
            extraer_salarios_desde_csv(archivo_info)
            print(f"Salarios extraídos y guardados")
            
            # 2. Extraer herramientas
            print(f"\n[{idx}/{len(archivos)}] Paso 2/4: Extrayendo herramientas...")
            extraer_herramientas_desde_csv(archivo_info)
            print(f"Herramientas extraídas y guardadas")
            
            # 3. Extraer beneficios
            print(f"\n[{idx}/{len(archivos)}] Paso 3/4: Extrayendo beneficios...")
            extraer_beneficios_desde_csv(archivo_info)
            print(f"Beneficios extraídos y guardados")
            
            # 4. Precargar al CSV final
            print(f"\n[{idx}/{len(archivos)}] Paso 4/4: Precargando al CSV final...")
            precarga_csv(archivo_info)
            print(f"Datos precargados a data/JOBS.csv")
            
            fin_archivo = time.time()
            tiempo_archivo = (fin_archivo - inicio_archivo) / 60
            print(f"\nArchivo {idx}/{len(archivos)} procesado en {tiempo_archivo:.1f} minutos")
            
        except Exception as e:
            print(f"\nError procesando {archivo_info['nombre']}: {str(e)}")
            print("Continuando con el siguiente archivo...")
            continue
    
    fin_total = time.time()
    tiempo_total_real = (fin_total - inicio_total) / 60
    horas_real = int(tiempo_total_real // 60)
    minutos_real = int(tiempo_total_real % 60)
    
    print(f"\n{'='*70}")
    print(f"PIPELINE COMPLETO FINALIZADO")
    print(f"{'='*70}")
    print(f"Archivos procesados: {len(archivos)}")
    print(f"Tiempo total: ", end="")
    if horas_real > 0:
        print(f"{horas_real}h {minutos_real}min")
    else:
        print(f"{minutos_real} minutos")
    print(f"{'='*70}\n")


def main():
    print(r"""                                                                                                                
     ___  _______  _______  _______  _______  __   __ 
    |   ||       ||  _    ||       ||       ||  | |  |
    |   ||   _   || |_|   ||  _____||    _  ||  |_|  |
    |   ||  | |  ||       || |_____ |   |_| ||       |
 ___|   ||  |_|  ||  _   | |_____  ||    ___||_     _|
|       ||       || |_|   | _____| ||   |      |   |  
|_______||_______||_______||_______||___|      |___|  

    JOBSPY - Gestión y extracción de datos
    """)
    print("Selecciona una opción:")
    print("1. Ejecutar scrape_jobs")
    print("2. Extraer salarios desde un CSV")
    print("3. Extraer herramientas desde un CSV")
    print("5. Extraer beneficios desde un CSV")
    print("6. Precargar datos desde un CSV a JOBS.csv")
    print("7. PIPELINE COMPLETO - Procesar todos los CSVs automáticamente")
    opcion = input("Introduce el número de la opción deseada: ")

    if opcion == "1":
        site_name = input("Introduce el nombre del sitio (por ejemplo, linkedin): ")
        search_term = input("Introduce el término de búsqueda (por ejemplo, data analyst): ")
        location = input("Introduce la ubicación (por ejemplo, Spain): ")
        results_wanted = int(input("Introduce el número de resultados deseados: "))
        country_indeed = input("Introduce el país para Indeed (por ejemplo, spain): ")

        ejecutar_scrape_jobs(
            site_name=site_name,
            search_term=search_term,
            location=location,
            results_wanted=results_wanted,
            country_indeed=country_indeed
        )

    elif opcion == "2":
        print("Ejecutando extracción de salarios desde un CSV...")
        extraer_salarios_desde_csv()

    elif opcion == "3":
        print("Ejecutando extracción de herramientas desde un CSV...")
        extraer_herramientas_desde_csv()

    elif opcion == "5":
        print("Ejecutando extracción de beneficios desde un CSV...")
        extraer_beneficios_desde_csv()

    elif opcion == "6":
        print("Ejecutando precarga de datos desde un CSV a JOBS.csv...")
        precarga_csv()

    elif opcion == "7":
        print("\nIniciando PIPELINE COMPLETO...")
        pipeline_completo()

    else:
        print("Opción no válida. Saliendo...")
        sys.exit(1)

if __name__ == "__main__":
    main()