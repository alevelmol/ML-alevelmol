from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
from bs4 import BeautifulSoup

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

def scroll_sin_login(url, max_scrolls=50, wait_time=2):
    """
    Hace scroll automático sin login (limitado)
    """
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
            
            print(f"📏 Scroll {scroll_count + 1}: {ultimo_alto} -> {nuevo_alto}")
            
            if nuevo_alto == ultimo_alto:
                print("🔚 Sin más contenido. Finalizando.")
                break
            
            ultimo_alto = nuevo_alto
            scroll_count += 1
        
        return driver.page_source
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None
    finally:
        driver.quit()

# Ejemplo de uso:
if __name__ == "__main__":
    print("🚀 Glassdoor Scraper - Login Manual")
    print("=" * 50)
    print("1. LOGIN MANUAL + Scroll automático (RECOMENDADO)")
    print("2. Scraping SIN login (limitado)")
    
    opcion = input("\nElige una opción (1 o 2): ").strip()
    
    if opcion == "1":
        print("\n🔐 Opción seleccionada: Login manual + Scroll automático")
        print("📝 Configuración opcional:")
        
        # Opciones de configuración
        url_personalizada = input("URL personalizada (Enter para Glassdoor Jobs): ").strip()
        url_objetivo = url_personalizada if url_personalizada else 'https://www.glassdoor.es/Job/index.htm'
        
        try:
            max_scrolls = int(input("Máximo de scrolls (Enter para 50): ").strip() or "50")
        except ValueError:
            max_scrolls = 50
            
        try:
            wait_time = int(input("Tiempo entre scrolls en segundos (Enter para 2): ").strip() or "2")
        except ValueError:
            wait_time = 2
        
        print(f"\n⚙️ Configuración:")
        print(f"   📍 URL: {url_objetivo}")
        print(f"   🔢 Max scrolls: {max_scrolls}")
        print(f"   ⏱️ Tiempo espera: {wait_time}s")
        print()
        
        html_completo = login_manual_y_scroll_infinito(
            url_objetivo, 
            max_scrolls=max_scrolls, 
            wait_time=wait_time
        )
        
    else:
        print("\n🌐 Scraping sin login seleccionado")
        url_ejemplo = 'https://www.glassdoor.es/Job/index.htm'
        html_completo = scroll_sin_login(url_ejemplo)
    
    if html_completo:
        print("\n✅ ¡Proceso completado exitosamente!")
        print(f"📊 Tamaño total del HTML: {len(html_completo):,} caracteres")
        print(f"📄 Primeros 500 caracteres:\n{html_completo[:500]}...")
        
        # Guardar el HTML en un archivo
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        tipo_scraping = "login_manual" if opcion == "1" else "sin_login"
        filename = f'glassdoor_{tipo_scraping}_{timestamp}.html'
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html_completo)
            print(f"\n💾 HTML guardado exitosamente en: '{filename}'")
            print(f"📁 Ubicación: {filename}")
        except Exception as e:
            print(f"\n⚠️ Error al guardar archivo: {str(e)}")
            
    else:
        print("\n❌ Error: No se pudo obtener el contenido de la página")
    
    print("\n🎉 ¡Gracias por usar Glassdoor Scraper!")