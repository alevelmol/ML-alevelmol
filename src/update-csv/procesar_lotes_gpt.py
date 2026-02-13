"""
Script para procesar CSV en lotes para completar con GPT
Divide un CSV grande en lotes manejables y luego los une una vez procesados
"""

import pandas as pd
import os
import sys

def dividir_csv_en_lotes(archivo_entrada, tamano_lote=50, carpeta_salida="lotes_gpt"):
    """
    Divide un CSV grande en lotes más pequeños para procesamiento por IA
    
    Args:
        archivo_entrada: Ruta al CSV maestro (ej: data/JOBS.csv)
        tamano_lote: Número de registros por lote (default: 50)
        carpeta_salida: Carpeta donde guardar los lotes (default: lotes_gpt)
    
    Returns:
        Lista con rutas de los archivos creados
    """
    # Crear carpeta de salida
    os.makedirs(carpeta_salida, exist_ok=True)
    
    # Leer CSV original
    print(f"📂 Leyendo {archivo_entrada}...")
    try:
        df = pd.read_csv(archivo_entrada)
    except FileNotFoundError:
        print(f"❌ Error: No se encontró el archivo {archivo_entrada}")
        return []
    except Exception as e:
        print(f"❌ Error al leer el archivo: {e}")
        return []
    
    total_registros = len(df)
    
    # Calcular número de lotes
    num_lotes = (total_registros + tamano_lote - 1) // tamano_lote
    
    print(f"📊 Total de registros: {total_registros}")
    print(f"📦 Se crearán {num_lotes} lotes de hasta {tamano_lote} registros\n")
    
    # Agregar columnas GPT si no existen
    columnas_gpt = ["min_salary (GPT)", "max_salary (GPT)", "avg_salary (GPT)"]
    for col in columnas_gpt:
        if col not in df.columns:
            df[col] = None
    
    # Dividir en lotes
    archivos_creados = []
    for i in range(num_lotes):
        inicio = i * tamano_lote
        fin = min((i + 1) * tamano_lote, total_registros)
        
        lote = df.iloc[inicio:fin].copy()
        nombre_archivo = f"{carpeta_salida}/lote_{i+1:03d}_de_{num_lotes:03d}.csv"
        
        lote.to_csv(nombre_archivo, index=False)
        archivos_creados.append(nombre_archivo)
        
        print(f"✅ Lote {i+1}/{num_lotes}: {nombre_archivo} ({len(lote)} registros)")
    
    print(f"\n🎉 Se crearon {len(archivos_creados)} archivos en '{carpeta_salida}/'")
    print(f"\n📋 SIGUIENTE PASO:")
    print(f"   1. Lee el archivo 'prompt_maestro.md' en la raíz del proyecto")
    print(f"   2. Copia el prompt completo")
    print(f"   3. Abre cada archivo CSV en orden (lote_001, lote_002, etc.)")
    print(f"   4. Envía a la IA: 'LOTE X DE {num_lotes}' + contenido del CSV")
    print(f"   5. Guarda la respuesta de la IA en el mismo archivo")
    print(f"   6. Una vez procesados todos, ejecuta opción 2 para unir los lotes")
    
    return archivos_creados

def unir_lotes_procesados(carpeta_lotes="lotes_gpt", archivo_salida="data/JOBS_COMPLETO_GPT.csv"):
    """
    Une todos los lotes procesados en un solo CSV
    
    Args:
        carpeta_lotes: Carpeta donde están los lotes procesados (default: lotes_gpt)
        archivo_salida: Nombre del archivo final unificado
    
    Returns:
        Ruta del archivo creado o None si hay error
    """
    if not os.path.exists(carpeta_lotes):
        print(f"❌ Error: No se encontró la carpeta '{carpeta_lotes}'")
        return None
    
    archivos = sorted([f for f in os.listdir(carpeta_lotes) if f.endswith('.csv')])
    
    if not archivos:
        print(f"❌ No se encontraron archivos CSV en '{carpeta_lotes}'")
        return None
    
    print(f"📂 Uniendo {len(archivos)} lotes...")
    
    dfs = []
    errores = []
    
    for archivo in archivos:
        ruta = os.path.join(carpeta_lotes, archivo)
        try:
            df = pd.read_csv(ruta)
            dfs.append(df)
            print(f"   ✓ {archivo}: {len(df)} registros")
        except Exception as e:
            print(f"   ❌ Error en {archivo}: {e}")
            errores.append(archivo)
    
    if errores:
        print(f"\n⚠️  Se encontraron {len(errores)} archivos con errores:")
        for err in errores:
            print(f"      - {err}")
        continuar = input("\n¿Continuar sin estos archivos? (s/n): ").lower()
        if continuar != 's':
            print("Operación cancelada.")
            return None
    
    if not dfs:
        print("❌ No hay datos para unir.")
        return None
    
    # Unir todos
    df_final = pd.concat(dfs, ignore_index=True)
    
    # Eliminar duplicados por ID si existen
    if 'Id' in df_final.columns:
        antes = len(df_final)
        df_final = df_final.drop_duplicates(subset=['Id'], keep='first')
        despues = len(df_final)
        if antes != despues:
            print(f"\n⚠️  Se eliminaron {antes - despues} registros duplicados")
    
    # Crear directorio data si no existe
    os.makedirs(os.path.dirname(archivo_salida), exist_ok=True)
    
    # Guardar
    df_final.to_csv(archivo_salida, index=False)
    print(f"\n🎉 CSV unificado guardado en: {archivo_salida}")
    print(f"📊 Total de registros: {len(df_final)}")
    
    # Estadísticas de columnas GPT
    columnas_gpt = ["min_salary (GPT)", "max_salary (GPT)", "avg_salary (GPT)"]
    for col in columnas_gpt:
        if col in df_final.columns:
            completos = df_final[col].notna().sum()
            vacios = len(df_final) - completos
            porcentaje = (completos / len(df_final)) * 100
            print(f"   {col}: {completos} completos ({porcentaje:.1f}%), {vacios} vacíos")
    
    return archivo_salida

def validar_lotes(carpeta_lotes="lotes_gpt"):
    """
    Revisa los lotes y muestra estadísticas de completitud
    
    Args:
        carpeta_lotes: Carpeta donde están los lotes
    """
    if not os.path.exists(carpeta_lotes):
        print(f"❌ Error: No se encontró la carpeta '{carpeta_lotes}'")
        return
    
    archivos = sorted([f for f in os.listdir(carpeta_lotes) if f.endswith('.csv')])
    
    if not archivos:
        print(f"❌ No se encontraron archivos CSV en '{carpeta_lotes}'")
        return
    
    print(f"\n📋 VALIDACIÓN DE LOTES ({len(archivos)} archivos)\n")
    print(f"{'Archivo':<30} {'Registros':<12} {'min_GPT':<10} {'max_GPT':<10} {'avg_GPT':<10}")
    print("=" * 75)
    
    total_registros = 0
    total_min_completo = 0
    total_max_completo = 0
    total_avg_completo = 0
    lotes_sin_procesar = []
    
    for archivo in archivos:
        ruta = os.path.join(carpeta_lotes, archivo)
        try:
            df = pd.read_csv(ruta)
            registros = len(df)
            total_registros += registros
            
            min_completo = df["min_salary (GPT)"].notna().sum() if "min_salary (GPT)" in df.columns else 0
            max_completo = df["max_salary (GPT)"].notna().sum() if "max_salary (GPT)" in df.columns else 0
            avg_completo = df["avg_salary (GPT)"].notna().sum() if "avg_salary (GPT)" in df.columns else 0
            
            total_min_completo += min_completo
            total_max_completo += max_completo
            total_avg_completo += avg_completo
            
            estado = "✅" if min_completo == registros else "⚠️" if min_completo > 0 else "❌"
            
            print(f"{estado} {archivo:<27} {registros:<12} {min_completo:<10} {max_completo:<10} {avg_completo:<10}")
            
            if min_completo == 0:
                lotes_sin_procesar.append(archivo)
                
        except Exception as e:
            print(f"❌ {archivo:<27} ERROR: {str(e)[:40]}")
    
    print("=" * 75)
    print(f"{'TOTAL':<30} {total_registros:<12} {total_min_completo:<10} {total_max_completo:<10} {total_avg_completo:<10}")
    
    if total_registros > 0:
        porcentaje = (total_min_completo / total_registros) * 100
        print(f"\n📊 Progreso global: {porcentaje:.1f}% completado")
    
    if lotes_sin_procesar:
        print(f"\n⚠️  Lotes sin procesar: {len(lotes_sin_procesar)}")
        for lote in lotes_sin_procesar[:5]:  # Mostrar solo los primeros 5
            print(f"      - {lote}")
        if len(lotes_sin_procesar) > 5:
            print(f"      ... y {len(lotes_sin_procesar) - 5} más")

def main():
    """Función principal con menú interactivo"""
    print("="*70)
    print("PROCESAMIENTO DE CSV EN LOTES PARA GPT")
    print("="*70)
    print("\n1. Dividir CSV maestro en lotes")
    print("2. Unir lotes procesados en CSV final")
    print("3. Validar estado de los lotes")
    print("4. Salir\n")
    
    opcion = input("Selecciona opción (1-4): ")
    
    if opcion == "1":
        print("\n--- DIVIDIR CSV EN LOTES ---\n")
        archivo = input("📄 Ruta del CSV maestro (default: data/JOBS.csv): ").strip()
        archivo = archivo if archivo else "data/JOBS.csv"
        
        tamano = input("📦 Tamaño de lote (default: 50): ").strip()
        tamano = int(tamano) if tamano else 50
        
        carpeta = input("📁 Carpeta de salida (default: lotes_gpt): ").strip()
        carpeta = carpeta if carpeta else "lotes_gpt"
        
        dividir_csv_en_lotes(archivo, tamano_lote=tamano, carpeta_salida=carpeta)
        
    elif opcion == "2":
        print("\n--- UNIR LOTES PROCESADOS ---\n")
        carpeta = input("📂 Carpeta con lotes (default: lotes_gpt): ").strip()
        carpeta = carpeta if carpeta else "lotes_gpt"
        
        salida = input("💾 Nombre archivo salida (default: data/JOBS_COMPLETO_GPT.csv): ").strip()
        salida = salida if salida else "data/JOBS_COMPLETO_GPT.csv"
        
        unir_lotes_procesados(carpeta_lotes=carpeta, archivo_salida=salida)
        
    elif opcion == "3":
        print("\n--- VALIDAR LOTES ---\n")
        carpeta = input("📂 Carpeta con lotes (default: lotes_gpt): ").strip()
        carpeta = carpeta if carpeta else "lotes_gpt"
        
        validar_lotes(carpeta_lotes=carpeta)
        
    elif opcion == "4":
        print("👋 Hasta luego!")
        sys.exit(0)
        
    else:
        print("❌ Opción no válida. Saliendo...")
        sys.exit(1)

if __name__ == "__main__":
    main()
