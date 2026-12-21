import pandas as pd
import numpy as np
from kmodes.kprototypes import KPrototypes
import matplotlib.pyplot as plt
import os
import joblib
from visualizations import generate_visualizations

def load_and_prepare_data(filepath):
    """Carga el dataset refinado y lo prepara para el entrenamiento K-Prototypes.

    Lee el CSV con el dataset procesado, selecciona las columnas numéricas,
    categóricas base, herramientas tecnológicas y beneficios laborales. Convierte
    las variables binarias de herramientas y beneficios a tipo string para que
    K-Prototypes las trate como categóricas (distancia Hamming) en lugar de
    numéricas (distancia euclídea).

    Args:
        filepath: Ruta al CSV con el dataset refinado, que debe contener columnas
                  como 'scaled_salary', 'scaled_rating', 'Nivel', 'Sector (GPT)',
                  las columnas de herramientas y las de beneficios.

    Returns:
        Tupla (df, df_model, cat_indices) donde:
          - df es el DataFrame completo original con todas las columnas,
          - df_model es el subconjunto de columnas usado para el clustering,
          - cat_indices es la lista de índices de columnas categóricas dentro
            de df_model, requerida por la API de KPrototypes.
    """
    print(f"Cargando datos desde: {filepath}")
    df = pd.read_csv(filepath)

    num_cols = ['scaled_salary', 'scaled_rating']

    cat_base_cols = ['Nivel', 'Sector (GPT)', 'Company Age (GPT)', 'Size (GPT)', 'Remoto']

    tools_cols = [
        # Lenguajes
        'python', 'r', 'sql', 'scala', 'java', 'javascript', 'html', 'vba',
        # BI / Visualización
        'tableau', 'powerbi', 'looker', 'excel', 'qlik', 'mode', 'powerpoint',
        # Cloud / DW
        'aws', 'azure', 'gcp', 'snowflake', 'redshift', 'bigquery', 'databricks',
        # Ingeniería de datos
        'spark', 'hadoop', 'kafka', 'airflow', 'dbt', 'etl', 'git', 'docker',
        'kubernetes', 'linux', 'api', 'hive',
        # ML / Ciencia de datos
        'pandas', 'numpy', 'scikit learn', 'tensorflow', 'pytorch',
        'matplotlib', 'seaborn', 'plotly', 'spss', 'sas',
        # Bases de datos
        'mysql', 'postgresql', 'mongodb', 'oracle', 'json',
        # Entornos
        'jupyter',
    ]

    benefits_cols = ['formacion', 'familia', 'seguro', 'medico', 'guarderia', 'transporte',
                     'teletrabajo', 'curso', 'vehiculo', 'comedor']

    # Filtrar columnas que realmente existen en el CSV
    tools_cols    = [c for c in tools_cols    if c in df.columns]
    benefits_cols = [c for c in benefits_cols if c in df.columns]

    print("Convirtiendo variables binarias a texto (strings) para evitar calculo euclidiano...")
    for col in tools_cols + benefits_cols:
        df[col] = df[col].astype(str)

    df['Remoto'] = df['Remoto'].astype(str)

    all_selected_cols = num_cols + cat_base_cols + tools_cols + benefits_cols
    df_model = df[all_selected_cols].copy()

    cat_indices = [df_model.columns.get_loc(col) for col in cat_base_cols + tools_cols + benefits_cols]

    print(f"Datos preparados. Columnas totales: {len(all_selected_cols)}")
    print(f"Indices categoricos identificados: {cat_indices}")

    return df, df_model, cat_indices

def find_optimal_k(df_model, cat_indices, max_k=10):
    """Calcula el coste del modelo para distintos valores de K usando el método del codo.

    Entrena un modelo K-Prototypes para cada K en el rango [2, max_k] y registra
    el coste (inercia) de cada uno. Genera un gráfico del codo guardado en
    'docs/codo_kprototypes.png' para ayudar a seleccionar visualmente el K óptimo.

    Args:
        df_model: DataFrame preparado por load_and_prepare_data() con las columnas
                  exactas que usará el modelo.
        cat_indices: Lista de índices enteros de las columnas categóricas dentro
                     de df_model.
        max_k: Número máximo de clústeres a evaluar. Por defecto 10.

    Returns:
        None. El gráfico del codo se guarda en 'docs/codo_kprototypes.png'.
    """
    print("\nCalculando el coste para diferentes valores de K (Metodo del Codo)...")
    costs = []
    K = range(2, max_k + 1)

    matrix = df_model.to_numpy()

    for k in K:
        kproto = KPrototypes(n_clusters=k, init='Cao', n_init=3, verbose=0, random_state=42, n_jobs=-1)
        clusters = kproto.fit_predict(matrix, categorical=cat_indices)
        costs.append(kproto.cost_)
        print(f"  - K={k} -> Coste: {kproto.cost_:.2f}")

    plt.figure(figsize=(8, 5))
    plt.plot(K, costs, marker='o', linestyle='--')
    plt.xlabel('Numero de Clusteres (K)')
    plt.ylabel('Coste (Inercia)')
    plt.title('Metodo del Codo para K-Prototypes')
    plt.grid(True)
    os.makedirs('docs', exist_ok=True)
    plt.savefig('docs/codo_kprototypes.png')
    print("  -> Grafico del codo guardado en 'docs/codo_kprototypes.png'")

def train_model(df_model, cat_indices, k=4):
    """Entrena el modelo K-Prototypes final con el número de clústeres especificado.

    Usa inicialización 'Cao' (heurística para datos mixtos) con 5 reinicializaciones
    para evitar mínimos locales. Es el modelo definitivo que se persistirá en disco
    para análisis posteriores y para asignar clústeres a nuevas ofertas.

    Args:
        df_model: DataFrame preparado por load_and_prepare_data() con las columnas
                  exactas que usará el modelo (numéricas + categóricas).
        cat_indices: Lista de índices enteros de las columnas categóricas, tal como
                     devuelve load_and_prepare_data().
        k: Número de clústeres. Debe elegirse a partir del gráfico del codo
           generado por find_optimal_k(). Por defecto 4.

    Returns:
        Tupla (kproto, clusters) donde kproto es el objeto KPrototypes entrenado
        y clusters es el array de enteros con la asignación de clúster de cada
        oferta de empleo.
    """
    print(f"\nEntrenando modelo K-Prototypes final con K={k}...")
    matrix = df_model.to_numpy()
    kproto = KPrototypes(n_clusters=k, init='Cao', n_init=5, verbose=1, random_state=42, n_jobs=-1)
    clusters = kproto.fit_predict(matrix, categorical=cat_indices)

    return kproto, clusters


if __name__ == "__main__":
    input_csv = "data/JOBS_CON_HERRAMIENTAS_TFIDF_LIMPIAS.csv"

    if not os.path.exists(input_csv):
        print(f"Error: No se encuentra el archivo en {input_csv}. Asegurate de ejecutar desde la raiz.")
    else:
        # 1. Preparar datos
        df_original, df_model, cat_indices = load_and_prepare_data(input_csv)

        # 2. Encontrar K optimo
        # (Esto puede tardar un poco. Puedes comentarlo una vez decidas tu K final)
        find_optimal_k(df_model, cat_indices, max_k=8)

        # 3. Entrenar el modelo (Suponiendo K=4 como prueba inicial, cambialo segun el codo)
        k_optimo = 4
        model, clusters = train_model(df_model, cat_indices, k=k_optimo)

        # 4. Asignar clusteres al dataset original y guardar
        df_original['Cluster'] = clusters
        output_csv = "data/JOBS_CLUSTERED.csv"
        df_original.to_csv(output_csv, index=False)
        print(f"\nProceso finalizado. Dataset con clusteres guardado en: {output_csv}")

        # 5. Generar visualizaciones del resultado
        generate_visualizations(df_original)

        # 6. Guardar el modelo para analisis posterior
        # Nota: el MinMaxScaler se genera y persiste durante el refinado del dataset
        # (kprototype_model.py -> refine_dataset -> scale_numeric_features).
        # Ejecuta kprototype_model.py para generar 'models/feature_scalers.pkl'.
        os.makedirs('models', exist_ok=True)
        joblib.dump(model, 'models/kprototypes_model.pkl')
        print("Modelo guardado en 'models/kprototypes_model.pkl'")

        # Guardar pipeline completo con scaler para nuevas predicciones
        pipeline = {'model': model, 'n_clusters': k_optimo}
        joblib.dump(pipeline, 'models/kprototypes_pipeline.pkl')
        print("Pipeline completo guardado en 'models/kprototypes_pipeline.pkl'")
