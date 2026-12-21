import pandas as pd
import numpy as np
import os
from sklearn.preprocessing import MinMaxScaler

def scale_numeric_features(df):
    """Aplica escalado Min-Max a las variables numéricas del dataset.

    Crea columnas escaladas ('scaled_rating', 'scaled_salary') adyacentes a sus
    columnas originales. Cada columna usa un scaler independiente para permitir
    la persistencia y reutilización del escalado en nuevas predicciones.

    Args:
        df: DataFrame con las columnas 'Rating (GPT)' y/o 'avg_salary (GPT)'
            a escalar.

    Returns:
        Tupla (df, scalers) donde df es el DataFrame con las nuevas columnas
        escaladas insertadas, y scalers es un diccionario con los objetos
        MinMaxScaler ajustados, indexados por el nombre de la columna original
        ('Rating (GPT)' y 'avg_salary (GPT)').
    """
    print("\nAplicando escalado Min-Max a variables numéricas...")
    scalers = {}

    # 1. Escalado de Rating (GPT)
    if 'Rating (GPT)' in df.columns:
        scaler_rating = MinMaxScaler()
        idx_rating = df.columns.get_loc('Rating (GPT)') + 1
        scaled_rating = scaler_rating.fit_transform(df[['Rating (GPT)']]).flatten()
        df.insert(idx_rating, 'scaled_rating', scaled_rating)
        scalers['Rating (GPT)'] = scaler_rating
        print("  - OK: Columna 'scaled_rating' creada junto a 'Rating (GPT)'.")

    # 2. Escalado de avg_salary (GPT)
    if 'avg_salary (GPT)' in df.columns:
        df['avg_salary (GPT)'] = pd.to_numeric(df['avg_salary (GPT)'], errors='coerce')
        if df['avg_salary (GPT)'].isnull().any():
            median_salary = df['avg_salary (GPT)'].median()
            df['avg_salary (GPT)'] = df['avg_salary (GPT)'].fillna(median_salary)
            print(f"  - Aviso: Nulos en 'avg_salary (GPT)' imputados con mediana ({median_salary:.1f}) para permitir el escalado.")

        scaler_salary = MinMaxScaler()
        idx_salary = df.columns.get_loc('avg_salary (GPT)') + 1
        scaled_salary = scaler_salary.fit_transform(df[['avg_salary (GPT)']]).flatten()
        df.insert(idx_salary, 'scaled_salary', scaled_salary)
        scalers['avg_salary (GPT)'] = scaler_salary
        print("  - OK: Columna 'scaled_salary' creada junto a 'avg_salary (GPT)'.")

    return df, scalers

def refine_dataset(input_path, output_path):
    """Limpia, imputa y escala el dataset de empleos para el modelo K-Prototypes.

    Aplica una pipeline de preprocesamiento completa sobre el CSV de entrada:
    eliminación de filas con nulos críticos, imputación jerárquica del Rating,
    categorización de la antigüedad de la empresa, imputación de columnas
    categóricas y escalado Min-Max de variables numéricas. Guarda el resultado
    en output_path.

    Args:
        input_path: Ruta al CSV de entrada con los datos crudos de empleos
                    (p. ej., 'data/JOBS_COMPLETO_GPT.csv').
        output_path: Ruta donde se guardará el CSV refinado resultante
                     (p. ej., 'data/JOBS_COMPLETO_REFINADO.csv').

    Returns:
        Tupla (df, scalers) donde df es el DataFrame refinado listo para
        clustering, y scalers es el diccionario de objetos MinMaxScaler
        ajustados (necesario para escalar nuevas muestras con el mismo rango).
    """
    print(f"Cargando dataset desde: {input_path}")
    df = pd.read_csv(input_path)
    
    # 0. Limpieza inicial: Eliminar filas con nulos en columnas críticas no imputables
    cols_to_drop_nans = ['Funcion', 'Revenue (€) (GPT)', 'Type of Ownership (GPT)']
    initial_rows = len(df)
    df.dropna(subset=[col for col in cols_to_drop_nans if col in df.columns], inplace=True)
    dropped_rows = initial_rows - len(df)
    print(f"\nLimpieza inicial:")
    print(f"  - Filas eliminadas por nulos en {cols_to_drop_nans}: {dropped_rows}")
    print("\nImputando 'Rating (GPT)'...")
    # Asegurar que es numérico
    df['Rating (GPT)'] = pd.to_numeric(df['Rating (GPT)'], errors='coerce')
    
    # Paso A: Imputar por la mediana del Sector e Industria (más específico)
    # Nota: Si el grupo entero es NaN, transform devuelve NaN
    df['Rating (GPT)'] = df.groupby(['Sector (GPT)', 'Industria'])['Rating (GPT)'].transform(lambda x: x.fillna(x.median()))
    
    # Paso B: Imputar por la mediana del Sector (menos específico)
    df['Rating (GPT)'] = df.groupby('Sector (GPT)')['Rating (GPT)'].transform(lambda x: x.fillna(x.median()))
    
    # Paso C: Fallback a la mediana global si aún quedan nulos
    global_median_rating = df['Rating (GPT)'].median()
    df['Rating (GPT)'] = df['Rating (GPT)'].fillna(global_median_rating)

    # Redondear a un solo decimal
    df['Rating (GPT)'] = df['Rating (GPT)'].round(1)

    print(f"  - OK: Rating imputado y redondeado (Mediana global: {global_median_rating:.1f}).")


    # 2. Categorización de 'Company Age (GPT)'
    print("\nCategorizando 'Company Age (GPT)'...")
    # Asegurar que es numérico para el cálculo
    df['Company Age (GPT)'] = pd.to_numeric(df['Company Age (GPT)'], errors='coerce')
    
    # Detectar si los valores son años de fundación (ej: 1998) o edad (ej: 25)
    current_year = 2026
    calculated_age = df['Company Age (GPT)'].apply(
        lambda x: current_year - x if pd.notnull(x) and x > 1000 else x
    )
    
    # Definir rangos (bins) y etiquetas para la EDAD
    bins = [-1, 5, 15, 50, 3000]
    labels = ['Startup (0-5)', 'Joven (6-15)', 'Madura (16-50)', 'Consolidada (+50)']
    
    # SOBREESCRIBIR la columna original con las categorías
    df['Company Age (GPT)'] = pd.cut(calculated_age, bins=bins, labels=labels)
    
    # Convertir a object para permitir la etiqueta "Desconocida"
    df['Company Age (GPT)'] = df['Company Age (GPT)'].astype(object).fillna('Desconocida')
    
    print("  - OK: Columna 'Company Age (GPT)' sustituida por categorías.")
    
    # 3. Imputar nulos restantes en columnas categóricas clave
    cols_to_fill = [
        'Location', 
        'Headquarters (GPT)', 
        'Industria', 
        'Sector (GPT)', 
        'Size (GPT)'
    ]
    
    print("\nImputando nulos en columnas categóricas con 'Desconocido'...")
    for col in cols_to_fill:
        if col in df.columns:
            df[col] = df[col].fillna('Desconocido')
            print(f"  - OK: Imputados nulos en '{col}'.")
        else:
            print(f"  - Advertencia: La columna '{col}' no se encontró en el dataset.")

    # 4. Escalar variables numéricas
    df, scalers = scale_numeric_features(df)

    # Guardar el resultado
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"\nProceso completado. Dataset refinado guardado en:\n  -> {output_path}")

    # Mostrar resumen de Age Category
    print("\nDistribución de la edad de las empresas:")
    print(df['Company Age (GPT)'].value_counts())

    return df, scalers

if __name__ == "__main__":
    # Rutas relativas pensadas para ejecutarse desde la raíz del proyecto (ml-glassdoor/)
    INPUT_CSV = "data/JOBS_COMPLETO_GPT.csv"
    OUTPUT_CSV = "data/JOBS_COMPLETO_REFINADO.csv"
    
    # Fallback por si ejecutas el script directamente desde la carpeta src/model/
    if not os.path.exists(INPUT_CSV):
        INPUT_CSV = "../../data/JOBS_COMPLETO_GPT.csv"
        OUTPUT_CSV = "../../data/JOBS_COMPLETO_REFINADO.csv"
        
    if os.path.exists(INPUT_CSV):
        df_limpio, scalers = refine_dataset(INPUT_CSV, OUTPUT_CSV)

        # Opcional: Mostrar una pequeña muestra de cómo quedaron los datos
        print("\nMuestra de los datos tras la imputación:")
        print(df_limpio[['Location', 'Rating (GPT)', 'Company Age (GPT)']].head(10))

        # Guardar los scalers para poder transformar nuevas muestras con el mismo rango
        import joblib
        os.makedirs('models', exist_ok=True)
        joblib.dump(scalers, 'models/feature_scalers.pkl')
        print("Scalers guardados en 'models/feature_scalers.pkl'")
    else:
        print(f"Error: No se pudo encontrar el archivo de entrada en {INPUT_CSV}")
        print("Asegúrate de ejecutar el script desde la raíz del proyecto o verificar la ruta al CSV.")
