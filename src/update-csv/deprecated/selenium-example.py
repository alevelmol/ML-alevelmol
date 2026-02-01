from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
from bs4 import BeautifulSoup
import getpass

def login_glassdoor_con_google(driver, email=None, password=None):
    """
    Realiza login en Glassdoor usando la autenticación de Google
    
    Args:
        driver: Instancia del webdriver
        email (str): Email de Google (si no se proporciona, se pedirá por input)
        password (str): Contraseña de Google (si no se proporciona, se pedirá por input)
    
    Returns:
        bool: True si el login fue exitoso, False en caso contrario
    """
    try:
        print("🔐 Iniciando proceso de login con Google en Glassdoor...")
        
        # Ir a la página de login
        driver.get("https://www.glassdoor.es/profile/login_input.htm")
        wait = WebDriverWait(driver, 15)
        
        # Esperar a que la página cargue
        time.sleep(3)
        
        # Buscar y hacer clic en el botón de "Continuar con Google"
        try:
            # Posibles selectores para el botón de Google
            google_selectors = [
                "//button[contains(text(), 'Google')]",
                "//button[contains(@class, 'google')]",
                "//a[contains(text(), 'Google')]",
                "//a[contains(@class, 'google')]",
                "//button[contains(text(), 'Continuar con Google')]",
                "//a[contains(text(), 'Continuar con Google')]",
                "//*[contains(@class, 'google-signin')]",
                "//*[contains(@data-test, 'google')]"
            ]
            
            google_button = None
            for selector in google_selectors:
                try:
                    google_button = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    break
                except TimeoutException:
                    continue
            
            if not google_button:
                print("❌ No se encontró el botón de Google. Buscando manualmente...")
                # Imprimir todos los botones disponibles para debug
                buttons = driver.find_elements(By.TAG_NAME, "button")
                links = driver.find_elements(By.TAG_NAME, "a")
                
                print("Botones encontrados:")
                for i, btn in enumerate(buttons[:10]):  # Solo los primeros 10
                    try:
                        text = btn.text.strip()
                        classes = btn.get_attribute("class")
                        print(f"  {i}: '{text}' - class: '{classes}'")
                        if "google" in text.lower() or "google" in (classes or "").lower():
                            google_button = btn
                            break
                    except:
                        continue
                
                if not google_button:
                    print("Enlaces encontrados:")
                    for i, link in enumerate(links[:10]):  # Solo los primeros 10
                        try:
                            text = link.text.strip()
                            classes = link.get_attribute("class")
                            print(f"  {i}: '{text}' - class: '{classes}'")
                            if "google" in text.lower() or "google" in (classes or "").lower():
                                google_button = link
                                break
                        except:
                            continue
            
            if not google_button:
                print("❌ No se pudo encontrar el botón de Google")
                return False
            
            print("🔄 Haciendo clic en 'Continuar con Google'...")
            driver.execute_script("arguments[0].click();", google_button)
            time.sleep(3)
            
        except Exception as e:
            print(f"❌ Error al buscar el botón de Google: {str(e)}")
            return False
        
        # Pedir credenciales si no se proporcionaron
        if not email:
            email = input("📧 Ingresa tu email de Google: ")
        if not password:
            password = getpass.getpass("🔒 Ingresa tu contraseña de Google: ")
        
        # Ahora estamos en la página de Google - llenar email
        try:
            print("📧 Ingresando email de Google...")
            email_field = wait.until(EC.presence_of_element_located((By.ID, "identifierId")))
            email_field.clear()
            email_field.send_keys(email)
            print("✅ Email de Google ingresado")
            
            # Hacer clic en "Siguiente"
            next_button = wait.until(EC.element_to_be_clickable((By.ID, "identifierNext")))
            next_button.click()
            time.sleep(3)
            
        except TimeoutException:
            print("❌ No se pudo encontrar el campo de email de Google")
            return False
        
        # Llenar contraseña
        try:
            print("🔒 Ingresando contraseña de Google...")
            password_field = wait.until(EC.element_to_be_clickable((By.NAME, "password")))
            password_field.clear()
            password_field.send_keys(password)
            print("✅ Contraseña de Google ingresada")
            
            # Hacer clic en "Siguiente"
            password_next = wait.until(EC.element_to_be_clickable((By.ID, "passwordNext")))
            password_next.click()
            time.sleep(5)
            
        except TimeoutException:
            print("❌ No se pudo encontrar el campo de contraseña de Google")
            return False
        
        # Verificar si hay verificación en 2 pasos
        try:
            # Buscar si aparece verificación en 2 pasos
            two_factor_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'verificación') or contains(text(), '2-Step') or contains(text(), 'código')]")
            if two_factor_elements:
                print("🔐 Se detectó verificación en 2 pasos...")
                codigo_2fa = input("📱 Ingresa el código de verificación en 2 pasos: ")
                
                # Buscar el campo para el código
                code_field = driver.find_element(By.ID, "totpPin")
                code_field.send_keys(codigo_2fa)
                
                # Hacer clic en siguiente
                verify_button = driver.find_element(By.ID, "totpNext")
                verify_button.click()
                time.sleep(3)
                
        except NoSuchElementException:
            # No hay 2FA, continuar
            pass
        except Exception as e:
            print(f"⚠️ Posible problema con 2FA: {str(e)}")
        
        # Esperar a que regrese a Glassdoor
        time.sleep(5)
        
        # Verificar si el login fue exitoso
        current_url = driver.current_url
        if "glassdoor" in current_url.lower() and "login" not in current_url.lower():
            print("✅ Login con Google exitoso!")
            return True
        else:
            print("❌ Login con Google falló")
            print(f"URL actual: {current_url}")
            return False
            
    except Exception as e:
        print(f"❌ Error durante el login con Google: {str(e)}")
        return False

def login_glassdoor(driver, email=None, password=None):
    """
    Realiza login en Glassdoor (versión original con email/contraseña directo)
    """
    try:
        print("🔐 Iniciando proceso de login directo en Glassdoor...")
        
        # Ir a la página de login
        driver.get("https://www.glassdoor.es/profile/login_input.htm")
        wait = WebDriverWait(driver, 10)
        
        # Esperar a que la página cargue
        time.sleep(3)
        
        # Pedir credenciales si no se proporcionaron
        if not email:
            email = input("📧 Ingresa tu email de Glassdoor: ")
        if not password:
            password = getpass.getpass("🔒 Ingresa tu contraseña: ")
        
        # Buscar y llenar el campo de email
        try:
            email_field = wait.until(EC.presence_of_element_located((By.ID, "inlineUserEmail")))
            email_field.clear()
            email_field.send_keys(email)
            print("✅ Email ingresado")
        except TimeoutException:
            # Intentar con otros selectores posibles
            try:
                email_field = driver.find_element(By.NAME, "username")
                email_field.clear()
                email_field.send_keys(email)
                print("✅ Email ingresado (selector alternativo)")
            except NoSuchElementException:
                print("❌ No se pudo encontrar el campo de email")
                return False
        
        time.sleep(1)
        
        # Buscar y llenar el campo de contraseña
        try:
            password_field = driver.find_element(By.ID, "inlineUserPassword")
            password_field.clear()
            password_field.send_keys(password)
            print("✅ Contraseña ingresada")
        except NoSuchElementException:
            try:
                password_field = driver.find_element(By.NAME, "password")
                password_field.clear()
                password_field.send_keys(password)
                print("✅ Contraseña ingresada (selector alternativo)")
            except NoSuchElementException:
                print("❌ No se pudo encontrar el campo de contraseña")
                return False
        
        time.sleep(1)
        
        # Hacer clic en el botón de login
        try:
            login_button = driver.find_element(By.XPATH, "//button[@type='submit' and contains(text(), 'Iniciar')]")
            login_button.click()
            print("🔄 Enviando formulario de login...")
        except NoSuchElementException:
            try:
                login_button = driver.find_element(By.XPATH, "//input[@type='submit']")
                login_button.click()
                print("🔄 Enviando formulario de login (selector alternativo)...")
            except NoSuchElementException:
                print("❌ No se pudo encontrar el botón de login")
                return False
        
        # Esperar a que el login se complete
        time.sleep(5)
        
        # Verificar si el login fue exitoso
        current_url = driver.current_url
        if "login" not in current_url.lower() and "profile" not in current_url.lower():
            print("✅ Login exitoso!")
            return True
        else:
            print("❌ Login falló - verificar credenciales")
            return False
            
    except Exception as e:
        print(f"❌ Error durante el login: {str(e)}")
        return False

def login_manual_y_scroll_infinito(url, max_scrolls=50, wait_time=2, tiempo_login=60):
    """
    Abre el navegador para login manual y luego hace scroll infinito automáticamente.
    
    Args:
        url (str): URL de la página web a hacer scraping
        max_scrolls (int): Número máximo de scrolls para evitar bucles infinitos
        wait_time (int): Tiempo de espera entre scrolls en segundos
        tiempo_login (int): Tiempo máximo para login manual en segundos
    
    Returns:
        str: HTML completo de la página después del scroll
    """
    # Configuración del driver - NO en modo headless para que puedas ver y loguearte
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
    # NO agregar --headless para que puedas ver el navegador
    
    # Inicializa el driver
    driver = webdriver.Chrome(options=chrome_options)
    driver.maximize_window()  # Maximizar para mejor visibilidad
    
    try:
        print("🌐 Abriendo navegador para login manual...")
        
        # Ir primero a la página de login de Glassdoor
        login_url = "https://www.glassdoor.es/profile/login_input.htm"
        driver.get(login_url)
        
        print("=" * 60)
        print("🔐 LOGUEATE MANUALMENTE EN EL NAVEGADOR")
        print("=" * 60)
        print("1. Se ha abierto el navegador con la página de login")
        print("2. Loguéate usando tu método preferido:")
        print("   - Email y contraseña")
        print("   - Google")
        print("   - Facebook")
        print("   - O cualquier otro método")
        print("3. Una vez logueado, navega a la página donde quieres hacer scraping")
        print("4. Cuando estés listo, presiona ENTER aquí...")
        print("=" * 60)
        
        # Esperar a que el usuario se loguee manualmente
        input("⏳ Presiona ENTER cuando hayas terminado de loguearte y estés en la página correcta...")
        
        # Obtener la URL actual (por si el usuario navegó a otra página)
        current_url = driver.current_url
        print(f"📍 URL actual: {current_url}")
        
        # Si el usuario no navegó a la URL objetivo, ir ahí
        if url not in current_url:
            print(f"🚀 Navegando a la página objetivo: {url}")
            driver.get(url)
            time.sleep(3)
        
        print("📜 Iniciando scroll infinito automático...")
        print("=" * 60)
        
        # Variables para controlar el scroll
        ultimo_alto = driver.execute_script("return document.body.scrollHeight")
        scroll_count = 0
        contenido_sin_cambios = 0
        
        while scroll_count < max_scrolls:
            # Scroll hasta el final de la página
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            
            # Espera para que se cargue el contenido
            time.sleep(wait_time)
            
            # Obtiene la nueva altura de la página
            nuevo_alto = driver.execute_script("return document.body.scrollHeight")
            
            print(f"📏 Scroll {scroll_count + 1}: Altura anterior: {ultimo_alto}, Nueva altura: {nuevo_alto}")
            
            # Si no hay cambio en la altura
            if nuevo_alto == ultimo_alto:
                contenido_sin_cambios += 1
                print(f"⚠️ Sin cambios detectados ({contenido_sin_cambios}/3)")
                
                # Si no hay cambios por 3 veces consecutivas, probablemente terminamos
                if contenido_sin_cambios >= 3:
                    print("🔚 No se detectó más contenido nuevo después de 3 intentos. Finalizando scroll.")
                    break
            else:
                contenido_sin_cambios = 0  # Reset contador si hay cambios
            
            ultimo_alto = nuevo_alto
            scroll_count += 1
            
            # Pequeña pausa visual
            time.sleep(0.5)
        
        if scroll_count >= max_scrolls:
            print(f"⚠️ Se alcanzó el máximo de scrolls ({max_scrolls}). Finalizando.")
        
        # Scroll adicional más lento para asegurar que todo esté cargado
        print("🐌 Realizando scrolls finales para asegurar carga completa...")
        for i in range(5):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(wait_time + 1)
            print(f"   Scroll final {i + 1}/5...")
        
        # Scroll hasta arriba y luego hasta abajo una vez más
        print("🔄 Scroll final completo...")
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(2)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)
        
        # Obtiene el HTML completo de la página
        print("📄 Obteniendo HTML completo de la página...")
        html_completo = driver.page_source
        
        print("=" * 60)
        print(f"✅ ¡PROCESO COMPLETADO!")
        print(f"📊 Página completamente cargada")
        print(f"📏 Tamaño del HTML: {len(html_completo):,} caracteres")
        print(f"🔢 Scrolls realizados: {scroll_count}")
        print("=" * 60)
        
        # Preguntar si quiere mantener el navegador abierto
        mantener_abierto = input("🔍 ¿Quieres mantener el navegador abierto para revisar? (s/N): ").strip().lower()
        if mantener_abierto in ['s', 'si', 'sí', 'y', 'yes']:
            print("🌐 Navegador mantenido abierto. Ciérralo manualmente cuando termines.")
            print("⚠️ IMPORTANTE: El HTML ya se ha capturado, puedes cerrar cuando quieras.")
            input("Presiona ENTER cuando quieras cerrar el navegador y continuar...")
        
        return html_completo
        
    except KeyboardInterrupt:
        print("\n⚠️ Proceso interrumpido por el usuario")
        return None
        
    except Exception as e:
        print(f"❌ Error durante el proceso: {str(e)}")
        return None
        
    finally:
        try:
            driver.quit()
            print("🔒 Navegador cerrado.")
        except:
            pass

def scroll_infinito_y_obtener_pagina_completa(url, max_scrolls=50, wait_time=2):
    """
    Función de compatibilidad - hace scroll sin login (automático)
    """
    # Configuración del driver con opciones para mejor rendimiento
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--headless')  # Sin interfaz visual
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        print(f"🌐 Cargando página sin login: {url}")
        driver.get(url)
        time.sleep(wait_time * 2)
        
        ultimo_alto = driver.execute_script("return document.body.scrollHeight")
        scroll_count = 0
        
        while scroll_count < max_scrolls:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(wait_time)
            nuevo_alto = driver.execute_script("return document.body.scrollHeight")
            
            if nuevo_alto == ultimo_alto:
                break
            
            ultimo_alto = nuevo_alto
            scroll_count += 1
        
        return driver.page_source
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None
    finally:
        driver.quit()

def obtener_pagina_glassdoor_completa():
    """
    Función específica para obtener la página completa de Glassdoor CON LOGIN MANUAL
    """
    url = "https://www.glassdoor.es/Job/index.htm"
    return login_manual_y_scroll_infinito(url)

def obtener_pagina_glassdoor_sin_login():
    """
    Función específica para obtener la página completa de Glassdoor SIN LOGIN
    """
    url = "https://www.glassdoor.es/Job/index.htm"
    return scroll_infinito_y_obtener_pagina_completa(url)

# Ejemplo de uso:
if __name__ == "__main__":
    print("🚀 Opciones de scraping disponibles:")
    print("1. Login con GOOGLE (recomendado)")
    print("2. Login DIRECTO con email/contraseña")
    print("3. Scraping SIN login (limitado)")
    
    opcion = input("Elige una opción (1, 2 o 3): ").strip()
    
    if opcion == "1":
        print("� Login con Google seleccionado")
        print("�📧 Puedes ingresar tus credenciales de Google ahora o cuando se te pida")
        email = input("Email de Google (opcional, presiona Enter para ingresarlo después): ").strip()
        password = getpass.getpass("Contraseña de Google (opcional, presiona Enter para ingresarla después): ") if email else ""
        
        url_ejemplo = 'https://www.glassdoor.es/Job/index.htm'
        html_completo = login_manual_y_scroll_infinito(
            url_ejemplo
        )
        
    elif opcion == "2":
        print("🔐 Login directo seleccionado")
        print("📧 Puedes ingresar tus credenciales de Glassdoor ahora o cuando se te pida")
        email = input("Email de Glassdoor (opcional, presiona Enter para ingresarlo después): ").strip()
        password = getpass.getpass("Contraseña de Glassdoor (opcional, presiona Enter para ingresarla después): ") if email else ""
        
        url_ejemplo = 'https://www.glassdoor.es/Job/index.htm'
        html_completo = scroll_infinito_con_login(
            url_ejemplo, 
            email if email else None, 
            password if password else None,
            usar_google=False
        )
        
    else:
        print("🌐 Scraping sin login seleccionado")
        url_ejemplo = 'https://www.glassdoor.es/Job/index.htm'
        html_completo = scroll_infinito_y_obtener_pagina_completa(url_ejemplo)
    
    if html_completo:
        print("✅ Página cargada exitosamente!")
        print(f"Primeros 500 caracteres del HTML:\n{html_completo[:500]}...")
        
        # Opcional: guardar el HTML en un archivo
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        tipo_login = "google" if opcion == "1" else "directo" if opcion == "2" else "sin_login"
        filename = f'glassdoor_{tipo_login}_{timestamp}.html'
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_completo)
        print(f"💾 HTML guardado en '{filename}'")
    else:
        print("❌ Error al cargar la página")

