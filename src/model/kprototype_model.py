import pandas as pd
import numpy as np
import os

def refine_dataset(input_path, output_path):
    print(f"Cargando dataset desde: {input_path}")
    df = pd.read_csv(input_path)
    
    # Imputar valores nulos con "Desconocido".
    # Al poner "Desconocido" en columnas numéricas como Rating o Age, 
    # estas pasarán a ser tratadas como variables categóricas si se especifican así en K-Prototypes.
    # Así el algoritmo las agrupará por coincidencia y los nulos no afectarán a la distancia euclídea (numérica).
    
    cols_to_fill = [
        'Location', 
        'Headquarters (GPT)', 
        'Rating (GPT)', 
        'Company Age (GPT)'
    ]
    
    print("\nImputando nulos con 'Desconocido'...")
    for col in cols_to_fill:
        if col in df.columns:
            # Forzamos que la columna sea de tipo objeto (texto) para alojar "Desconocido" sin errores
            df[col] = df[col].astype(object)
            df[col] = df[col].fillna('Desconocido')
            print(f"  - OK: Imputados nulos en '{col}'.")
        else:
            print(f"  - Advertencia: La columna '{col}' no se encontró en el dataset.")

    # Guardar el resultado
    # Aseguramos que el directorio de salida exista
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"\nProceso completado. Dataset refinado guardado en:\n  -> {output_path}")
    
    return df

if __name__ == "__main__":
    # Rutas relativas pensadas para ejecutarse desde la raíz del proyecto (ml-glassdoor/)
    INPUT_CSV = "data/JOBS_COMPLETO_GPT.csv"
    OUTPUT_CSV = "data/JOBS_COMPLETO_REFINADO.csv"
    
    # Fallback por si ejecutas el script directamente desde la carpeta src/model/
    if not os.path.exists(INPUT_CSV):
        INPUT_CSV = "../../data/JOBS_COMPLETO_GPT.csv"
        OUTPUT_CSV = "../../data/JOBS_COMPLETO_REFINADO.csv"
        
    if os.path.exists(INPUT_CSV):
        df_limpio = refine_dataset(INPUT_CSV, OUTPUT_CSV)
        
        # Opcional: Mostrar una pequeña muestra de cómo quedaron los datos
        print("\nMuestra de los datos tras la imputación:")
        print(df_limpio[['Location', 'Rating (GPT)', 'Company Age (GPT)']].head(10))
    else:
        print(f"Error: No se pudo encontrar el archivo de entrada en {INPUT_CSV}")
        print("Asegúrate de ejecutar el script desde la raíz del proyecto o verificar la ruta al CSV.")
