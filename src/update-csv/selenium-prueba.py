from pandas import options
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
import time
from pynput import keyboard
import undetected_chromedriver as uc
import random
import re
import bs4
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import lxml
import os
from datetime import datetime

def open_browser(driver):
    driver.get('https://www.glassdoor.es/Job/index.htm')
    print('¡Chrome anti-detección iniciado en Windows!')

    # Simular comportamiento humano
    time.sleep(random.uniform(3, 7))
    
    # Scroll aleatorio para parecer humano
    driver.execute_script("window.scrollTo(0, Math.floor(Math.random() * 1000));")
    time.sleep(random.uniform(2, 4))

    print("Navegador simulado.")
    return driver

def extract_jobs(num_jobs):
    """Extrae trabajos de la página actual."""
    options = webdriver.ChromeOptions()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--disable-extensions')
    options.add_argument("--disable-blink-features=AutomationControlled")
    driver = webdriver.Chrome(options=options)
    driver.set_window_size(1024, 768)
    time.sleep(2)  # breve espera para asegurar carga
    driver.get('https://www.glassdoor.es/Empleo/Espa%C3%B1a-data-analyst-empleos-SRCH_IL.0,6_IN219_KO7,19.htm')
    time.sleep(5)  # espera a que la página cargue completamente
    jobs = []
    jobs_elements = driver.find_elements(By.CSS_SELECTOR, 'ul.JobsList_jobsList__lqjTr')  
    print(jobs_elements)
    
    # while len(jobs) < num_jobs:
    #     time.sleep(random.uniform(2, 5))  # espera aleatoria para simular comportamiento humano
     

    

# def sim_scroll():
#     n = int(input("¿Cuántas veces deseas simular el scroll? "))
#     print(f"Simulando scroll {n} veces...")
#     for _ in range(n):
#         driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
#         time.sleep(random.uniform(2, 4))
#         press_button()
#     driver.execute_script("window.scrollTo(0, 0);")
#     time.sleep(random.uniform(2, 4))

# def press_button():
#     try:
#         wait = WebDriverWait(driver, 15)  # espera hasta 15 segundos
#         button = wait.until(EC.element_to_be_clickable(
#             (By.CSS_SELECTOR, 'button.button_Button__o_a9q.button-base_Button__zzUq2[data-test="load-more"]')
#         ))
#         button.click()
#     except Exception as e:
#         print(f"No se pudo presionar el botón: {e}")




def main():
    # Inicializar driver (ajusta el path según tu sistema y navegador)
    # options = uc.ChromeOptions()
    # options.add_argument('--no-sandbox')
    # options.add_argument('--disable-dev-shm-usage')
    # options.add_argument('--disable-gpu')
    # options.add_argument('--disable-extensions')
    # options.add_argument("--disable-blink-features=AutomationControlled")
    # driver = uc.Chrome(options=options)
    # driver.set_window_size(1024, 768)
    print("Bienvenido al programa de scraping con Selenium.")
    select = input("Presiona '1' para iniciar el navegador o '2' para salir: ")
    if select == '1':
        open_browser(driver)
        print("Navegador abierto. Haz login manualmente y navega a la página que quieras scrapear.")
        print("Presiona F9 para iniciar el scraping o ESC para cerrar el navegador y salir.")
        # Listener para detectar teclas (se inicia después de abrir el navegador)
        def on_press(key):
            try:
                if key == keyboard.Key.f9:
                    print("Iniciando scraping...")
                    extract_jobs(driver)
                elif key == keyboard.Key.esc:
                    print("Saliendo del programa...")
                    driver.quit()
                    return False
            except AttributeError:
                pass

        with keyboard.Listener(on_press=on_press) as listener:
            listener.join()

    elif select == '2':
        print("Saliendo del programa...")
        driver.quit()
    else:
        print("Opción no válida. Saliendo...")
        driver.quit()


if __name__ == "__main__":
    #main()
    extract_jobs(1)
