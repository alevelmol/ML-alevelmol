"""
Script que aplica la lógica del Prompt Maestro 3 (Desviaciones Salariales)
automáticamente sobre JOBS.csv, calculando diferencias entre columnas LLM y GPT.

PREREQUISITO: Las columnas *_salary (GPT) deben estar ya completadas.
"""

import pandas as pd
import numpy as np
import sys
import os


def calcular_desviacion(llm_val, gpt_val):
    """
    Calcula la desviación entre un valor LLM y uno GPT.
    Retorna: (diferencia, porcentaje) o (None, None) si no se puede calcular.
    Si LLM es nulo pero GPT tiene valor, devuelve (0, 0) → se acepta GPT.
    """
    try:
        gpt = float(gpt_val)
    except (ValueError, TypeError):
        return None, None
    if np.isnan(gpt):
        return None, None
    
    try:
        llm = float(llm_val)
    except (ValueError, TypeError):
        # LLM nulo, GPT válido → aceptar GPT sin desviación
        return 0, 0
    if np.isnan(llm):
        return 0, 0
    
    if llm == 0:
        return None, None
    
    diferencia = gpt - llm
    porcentaje = ((gpt - llm) / llm) * 100
    
    return diferencia, porcentaje


def formatear_desviacion_numerica(diferencia, porcentaje):
    """Formatea: +5000 (+12%) o -3000 (-8%) o 0 (0%)"""
    if diferencia is None:
        return "N/A"
    
    diff_int = int(round(diferencia))
    pct_int = int(round(porcentaje))
    
    if diff_int == 0:
        return "0 (0%)"
    
    signo = "+" if diff_int > 0 else ""
    return f"{signo}{diff_int} ({signo}{pct_int}%)"


def formatear_desviacion_rango(min_llm, min_gpt, max_llm, max_gpt):
    """Formatea la desviación del rango salarial completo."""
    diff_min, _ = calcular_desviacion(min_llm, min_gpt)
    diff_max, _ = calcular_desviacion(max_llm, max_gpt)
    
    if diff_min is None or diff_max is None:
        return "N/A"
    
    # Ambos idénticos
    if diff_min == 0 and diff_max == 0:
        return "Idéntico"
    
    # Promedio de desviaciones absolutas
    promedio_abs = (abs(diff_min) + abs(diff_max)) / 2
    
    if promedio_abs < 1000:
        return "Mínima (<1.000€)"
    
    # Calcular porcentaje promedio
    try:
        min_llm_f = float(min_llm)
        max_llm_f = float(max_llm)
        base = (min_llm_f + max_llm_f) / 2
        if base > 0:
            pct = (promedio_abs / base) * 100
        else:
            pct = 0
    except (ValueError, TypeError):
        pct = 0
    
    # Formatear con puntos de miles
    promedio_str = f"{int(round(promedio_abs)):,}".replace(",", ".")
    pct_int = int(round(pct))
    
    return f"±{promedio_str}€ ({pct_int}%)"


def aplicar_prompt3(archivo_csv: str, archivo_salida: str = None):
    """
    Aplica el cálculo de desviaciones salariales sobre el CSV.
    Requiere que las columnas (LLM) y (GPT) ya estén rellenas.
    """
    print(f"📖 Leyendo {archivo_csv}...")
    df = pd.read_csv(archivo_csv)
    total = len(df)
    print(f"📊 Total registros: {total}")
    
    # Verificar que existen las columnas necesarias
    required_llm = ['min_salary (LLM)', 'max_salary (LLM)', 'avg_salary (LLM)']
    required_gpt = ['min_salary (GPT)', 'max_salary (GPT)', 'avg_salary (GPT)']
    
    for col in required_llm + required_gpt:
        if col not in df.columns:
            print(f"❌ Columna requerida no encontrada: {col}")
            return None
    
    # Verificar que GPT tiene datos
    gpt_filled = df['min_salary (GPT)'].notna().sum()
    if gpt_filled == 0:
        print("⚠️  ADVERTENCIA: Las columnas GPT están vacías.")
        print("   Ejecuta primero el Prompt Maestro 1 para completar salarios GPT.")
        print("   ¿Continuar de todas formas? Las desviaciones serán todas N/A.")
        # Continuar para poder rellenar las columnas con N/A
    
    print(f"\n📊 Datos disponibles:")
    print(f"   LLM rellenos: {df['min_salary (LLM)'].notna().sum()}/{total}")
    print(f"   GPT rellenos: {gpt_filled}/{total}")
    
    # ── Calcular desviaciones ──
    print("\n🔄 Calculando desviaciones...")
    
    # Desviation min_salary
    results_min = df.apply(
        lambda row: calcular_desviacion(row['min_salary (LLM)'], row['min_salary (GPT)']),
        axis=1
    )
    df['Desviation min_salary'] = results_min.apply(
        lambda x: formatear_desviacion_numerica(x[0], x[1])
    )
    
    # Desviation max_salary
    results_max = df.apply(
        lambda row: calcular_desviacion(row['max_salary (LLM)'], row['max_salary (GPT)']),
        axis=1
    )
    df['Desviation max_salary'] = results_max.apply(
        lambda x: formatear_desviacion_numerica(x[0], x[1])
    )
    
    # Desviation avg_salary
    results_avg = df.apply(
        lambda row: calcular_desviacion(row['avg_salary (LLM)'], row['avg_salary (GPT)']),
        axis=1
    )
    df['Desviation avg_salary'] = results_avg.apply(
        lambda x: formatear_desviacion_numerica(x[0], x[1])
    )
    
    # Desviation Range Salary
    df['Desviation Range Salary'] = df.apply(
        lambda row: formatear_desviacion_rango(
            row['min_salary (LLM)'], row['min_salary (GPT)'],
            row['max_salary (LLM)'], row['max_salary (GPT)']
        ),
        axis=1
    )
    
    # ── Estadísticas ──
    print("\n" + "="*60)
    print("📊 ESTADÍSTICAS DE DESVIACIONES")
    print("="*60)
    
    for col_name, results in [
        ('min_salary', results_min),
        ('max_salary', results_max),
        ('avg_salary', results_avg),
    ]:
        diffs = [r[0] for r in results if r[0] is not None]
        pcts = [r[1] for r in results if r[1] is not None]
        
        if diffs:
            avg_diff = np.mean([abs(d) for d in diffs])
            avg_pct = np.mean([abs(p) for p in pcts])
            n_positive = sum(1 for d in diffs if d > 0)
            n_negative = sum(1 for d in diffs if d < 0)
            n_zero = sum(1 for d in diffs if d == 0)
            n_na = total - len(diffs)
            
            # Categorizar desviaciones
            n_minima = sum(1 for p in pcts if abs(p) < 5)
            n_baja = sum(1 for p in pcts if 5 <= abs(p) < 15)
            n_media = sum(1 for p in pcts if 15 <= abs(p) < 30)
            n_alta = sum(1 for p in pcts if abs(p) >= 30)
            
            print(f"\n  {col_name}:")
            print(f"    Calculadas: {len(diffs)}, N/A: {n_na}")
            print(f"    GPT > LLM: {n_positive}, GPT < LLM: {n_negative}, Idénticos: {n_zero}")
            print(f"    Desviación media: ±{avg_diff:.0f}€ ({avg_pct:.1f}%)")
            print(f"    Mínima (<5%): {n_minima} | Baja (5-15%): {n_baja} | Media (15-30%): {n_media} | Alta (>30%): {n_alta}")
        else:
            print(f"\n  {col_name}: Sin datos calculables (todo N/A)")
    
    # ── Guardar ──
    if archivo_salida is None:
        archivo_salida = archivo_csv
    
    df.to_csv(archivo_salida, index=False)
    print(f"\n💾 Guardado en: {archivo_salida}")
    
    return df


if __name__ == "__main__":
    archivo = input("📂 Ruta del CSV de entrada (default: data/JOBS.csv): ").strip()
    archivo = archivo if archivo else "data/JOBS.csv"
    salida = input("💾 Ruta del CSV de salida (default: mismo archivo): ").strip()
    salida = salida if salida else None
    aplicar_prompt3(archivo, salida)
