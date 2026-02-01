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
        (t, c, d)
        for t, c, d in zip(trabajos["title"], trabajos["company"], trabajos["description"])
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

def extraer_salarios(trabajos):
    trabajos_desglosados = desglosar_trabajos(trabajos)
    salarios = dict()
    for titulo, empresa, descripcion in trabajos_desglosados:
        prompt1 = (
            f"Dame el salario anual para el puesto de: {titulo} en la empresa: {empresa} en España."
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

        key = (empresa.strip(), titulo.strip())
        salarios[key] = salario_l.strip() if isinstance(salario_l, str) else salario_l
    return salarios

def extraer_herramientas(trabajos):
    trabajos_desglosados = desglosar_trabajos(trabajos)
    herramientas = dict()
    for titulo, empresa, descripcion in trabajos_desglosados:
        prompt2 = (
            f"Lee SOLO el texto que sigue y extrae literalmente todas las herramientas, lenguajes y conocimientos técnicos para análisis de datos QUE APARECEN TAL CUAL en el texto, como Excel, Python, AWS, Spark, Hadoop, SQL, PowerBI, Tableau, etc."
            " NO inventes herramientas, NO añadas ninguna que no esté escrita explícitamente."
            " Devuelve solo una lista separada por comas con los nombres tal como aparecen en la descripción."
            " No pongas ninguna explicación, introducción, ni palabras extra: solo la lista."
            f" Texto: '''{descripcion}'''"
        )
        herramienta = llm_request(prompt2)
        herramientas[(empresa.strip(), titulo.strip())] = herramienta.strip() if isinstance(herramienta, str) else herramienta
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

def listar_csv():
    # List CSV files in the 'scrap' directory
    csv_files = [f"scrap/{f}" for f in os.listdir('scrap') if f.endswith('.csv')]
    if not csv_files:
        print("No se encontraron archivos CSV en el directorio 'scrap'.")
        return None

    print("Archivos CSV disponibles:")
    for idx, file in enumerate(csv_files, start=1):
        print(f"{idx}. {file}")

    while True:
        try:
            opcion = int(input("Selecciona el número del archivo CSV que deseas usar: "))
            if 1 <= opcion <= len(csv_files):
                return csv_files[opcion - 1]
            else:
                print("Opción no válida. Intenta de nuevo.")
        except ValueError:
            print("Entrada no válida. Por favor, introduce un número.")

def extraer_salarios_desde_csv():
    csv_file = listar_csv()
    if not csv_file:
        return

    trabajos = pd.read_csv(csv_file)
    salarios = extraer_salarios(trabajos)
    print("Salarios extraídos:")
    for key, salario in salarios.items():
        print(f"Empresa: {key[0]}, Título: {key[1]}, Salario: {salario}")

def extraer_herramientas_desde_csv():
    csv_file = listar_csv()
    if not csv_file:
        return

    trabajos = pd.read_csv(csv_file)
    herramientas = extraer_herramientas(trabajos)
    print("Herramientas extraídas:")
    for key, herramienta in herramientas.items():
        print(f"Empresa: {key[0]}, Título: {key[1]}, Herramientas: {herramienta}")

def extraer_empleados_desde_csv():
    csv_file = listar_csv()
    if not csv_file:
        return

    trabajos = pd.read_csv(csv_file)
    empleados = extraer_empleados(trabajos)
    print("Empleados extraídos:")
    for key, empleado in empleados.items():
        print(f"Empresa: {key[0]}, Título: {key[1]}, Empleados: {empleado}")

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

    else:
        print("Opción no válida. Saliendo...")
        sys.exit(1)

if __name__ == "__main__":
    main()