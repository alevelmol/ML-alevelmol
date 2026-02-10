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
    for id, titulo, empresa, descripcion in trabajos_desglosados:
        prompt1 = (
            f"Dame el salario anual para el puesto de: {titulo} en la empresa: {empresa} en {pais}."
            " Si solo puedes estimar un rango y la media, devuélvelos exactamente así:"
            " 'Rango: XX.XXX€ - YY.YYY€\nMedia: ZZ.ZZZ€.'"
            " No incluyas explicaciones ni ningún otro texto, solo el rango y la media, exactamente como en el ejemplo."
        )

        salario = llm_request(prompt1)
        match = re.search(r'(Rango:\s*\d{1,3}(?:[.,]\d{3})*€?\s*-\s*\d{1,3}(?:[.,]\d{3})*€?\s*\nMedia:\s*\d{1,3}(?:[.,]\d{3})*€?)', salario)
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
    for id, titulo, empresa, descripcion in trabajos_desglosados:
        prompt2 = (
            f"Lee SOLO el texto que sigue y extrae literalmente todas las herramientas, lenguajes y conocimientos técnicos para análisis de datos QUE APARECEN TAL CUAL en el texto, como Excel, Python, AWS, Spark, Hadoop, SQL, PowerBI, Tableau, etc."
            " NO inventes herramientas, NO añadas ninguna que no esté escrita explícitamente."
            " Devuelve solo una lista separada por comas con los nombres tal como aparecen en la descripción."
            " No pongas ninguna explicación, introducción, ni palabras extra: solo la lista."
            f" Texto: '''{descripcion}'''"
        )
        herramienta = llm_request(prompt2)
        key = (id.strip(), empresa.strip(), titulo.strip())
        herramientas[key] = herramienta.strip() if isinstance(herramienta, str) else herramienta
    return herramientas

def extraer_empleados(trabajos):
    empleados = dict()
    for _, trabajo in trabajos.iterrows():
        job_url = trabajo.get("job_url")
        if not job_url:
            print(f"No se encontró 'job_url' para el trabajo: {trabajo['title']} en {trabajo['company']}")
            continue
    
        pagina = urllib.request.urlopen(job_url)
        soup = BeautifulSoup(pagina, 'lxml')
        ps = soup.find_all('p')
        empleados = None
        for p in ps:
            print(p.text)
            if "Servicios profesionales" in p.text:
                print(p.prettify())
                empleados = p
                break

    return empleados
        

def extraer_beneficios(trabajos, pais):
    trabajos_desglosados = desglosar_trabajos(trabajos)
    beneficios = dict()
    for id, titulo, empresa, descripcion in trabajos_desglosados:
        prompt3 = (
            f"Eres un sistema de traducción profesional. Tu única tarea es traducir descripciones de empleo del idioma del pais {pais} al español. Mantén el formato original (bullet points, encabezados). No añadidas notas, comentarios ni introducciones. Preserva los términos técnicos como \"Python\", \"SQL\", \"Cloud\" o \"Big Data\"."
            f"Lee SOLO el texto que sigue y extrae literalmente todos los beneficios, ventajas, perks o similares que se mencionan en la descripción del trabajo para el puesto de {titulo} en la empresa {empresa} en {pais}."
            " NO inventes beneficios, NO añadas ninguno que no esté escrito explícitamente."
            " Devuelve solo una lista separada por comas con los nombres tal como aparecen en la descripción."
            " No pongas ninguna explicación, introducción, ni palabras extra: solo la lista."
            f" Texto: '''{descripcion}'''"
        )
        beneficio = llm_request(prompt3)
        beneficios[(empresa.strip(), titulo.strip())] = beneficio.strip() if isinstance(beneficio, str) else beneficio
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

def extraer_salarios_desde_csv():
    seleccion = listar_csv()
    if not seleccion:
        return

    trabajos = pd.read_csv(seleccion["ruta"])
    salarios = extraer_salarios(trabajos, seleccion["pais"])
    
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
    
    # Inicializar columnas
    trabajos["Range Salary (LLM)"] = None
    trabajos["min_salary (LLM)"] = None
    trabajos["max_salary (LLM)"] = None
    trabajos["avg_salary (LLM)"] = None
    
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



def extraer_herramientas_desde_csv():
    seleccion = listar_csv()
    if not seleccion:
        return

    trabajos = pd.read_csv(seleccion["ruta"])
    herramientas = extraer_herramientas(trabajos)
    
    # Parsear herramientas en listas y obtener todas las herramientas únicas
    todas_las_herramientas = set()
    for key, herramientas_str in herramientas.items():
        if pd.isna(herramientas_str) or herramientas_str == "":
            continue
        else:
            # Dividir por comas y limpiar espacios
            lista = [h.strip() for h in str(herramientas_str).split(',')]
            todas_las_herramientas.update(lista)
    
    # Inicializar columnas para cada herramienta
    for herramienta in todas_las_herramientas:
        if herramienta not in trabajos.columns:
            trabajos[herramienta] = 0
    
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
                herramientas_trabajo = [h.strip() for h in str(herramientas_str).split(',')]
            
            # Establecer 1 para las herramientas que aparecen, 0 para el resto
            for herramienta in todas_las_herramientas:
                trabajos.at[idx, herramienta] = 1 if herramienta in herramientas_trabajo else 0
    
    # Guardar CSV actualizado
    trabajos.to_csv(seleccion["ruta"], index=False)
    print(f"\nCSV actualizado con herramientas: {seleccion['ruta']}")

def extraer_empleados_desde_csv():
    seleccion = listar_csv()
    if not seleccion:
        return

    trabajos = pd.read_csv(seleccion["ruta"])
    empleados = extraer_empleados(trabajos)
    print("Empleados extraídos:")
    for key, empleado in empleados.items():
        print(f"Id: {key[0]}, Empresa: {key[1]}, Título: {key[2]}, Empleados: {empleado}")

def extraer_beneficios_desde_csv():
    seleccion = listar_csv()
    if not seleccion:
        return

    trabajos = pd.read_csv(seleccion["ruta"])
    beneficios = extraer_beneficios(trabajos, seleccion["pais"])
    print("Beneficios extraídos:")
    for key, beneficio in beneficios.items():
        print(f"Id: {key[0]}, Empresa: {key[1]}, Título: {key[2]}, Beneficios: {beneficio}")
    
def precarga_csv():
    selection = listar_csv()
    if not selection:
        return
    trabajos = pd.read_csv(selection["ruta"])

    def obtener_columna(df, opciones):
        for col in opciones:
            if col in df.columns:
                return df[col]
        return pd.Series([None] * len(df))

    # Mapeo de columnas: nombre en JOBS.csv -> lista de posibles nombres en CSV origen
    mapeo_columnas = {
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
        "Range Salary (LLM)": ["Range Salary (LLM)", "range_salary_llm", "salario_range_llm"],
        "min_salary (LLM)": ["min_salary (LLM)", "min_salary_llm", "salario_min_llm"],
        "max_salary (LLM)": ["max_salary (LLM)", "max_salary_llm", "salario_max_llm"],
        "avg_salary (LLM)": ["avg_salary (LLM)", "avg_salary_llm", "salario_avg_llm"],
    }

    os.makedirs("data", exist_ok=True)
    ruta_global = "data/JOBS.csv"
    existe = os.path.exists(ruta_global)

    # Leer columnas existentes de JOBS.csv
    if existe:
        try:
            columnas_destino = pd.read_csv(ruta_global, nrows=0).columns.str.strip().tolist()
        except Exception:
            columnas_destino = list(mapeo_columnas.keys())
    else:
        columnas_destino = list(mapeo_columnas.keys())

    # Crear DataFrame vacío con todas las columnas destino
    datos = pd.DataFrame({col: [None] * len(trabajos) for col in columnas_destino})

    # Llenar solo las columnas que están en el mapeo
    for col_destino in columnas_destino:
        if col_destino in mapeo_columnas:
            datos[col_destino] = obtener_columna(trabajos, mapeo_columnas[col_destino])

    datos.to_csv(ruta_global, mode="a", index=False, header=not existe)
    print(f"Datos añadidos a {ruta_global}")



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
    print("4. Extraer empleados desde un CSV")
    print("5. Extraer beneficios desde un CSV")
    print("6. Precargar datos de un CSV a JOBS.csv")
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

    elif opcion == "4":
        print("Ejecutando extracción de empleados desde un CSV...")
        extraer_empleados_desde_csv()

    elif opcion == "5":
        print("Ejecutando extracción de beneficios desde un CSV...")
        extraer_beneficios_desde_csv()

    elif opcion == "6":
        print("Ejecutando precarga de datos desde un CSV a JOBS.csv...")
        precarga_csv()

    else:
        print("Opción no válida. Saliendo...")
        sys.exit(1)

if __name__ == "__main__":
    main()