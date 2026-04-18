import pandas as pd
import numpy as np
from kmodes.kprototypes import KPrototypes
import matplotlib.pyplot as plt
import seaborn as sns
import os
import joblib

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

def generate_visualizations(df, output_dir="docs"):
    """Genera el conjunto completo de visualizaciones analíticas de los clústeres.

    Produce gráficos de distribución de tamaño de clústeres, boxplots de salario
    y rating, heatmaps de adopción de herramientas por categoría (lenguajes, BI,
    cloud, ingeniería, ML, BBDD), heatmap combinado herramientas+beneficios, y
    un scatterplot salario vs. rating coloreado por clúster. Todos los archivos
    se guardan en output_dir.

    Args:
        df: DataFrame con la columna 'Cluster' asignada tras el entrenamiento,
            así como las columnas de herramientas, beneficios, salario y rating.
        output_dir: Directorio de salida para los archivos .png generados.
                    Se crea automáticamente si no existe. Por defecto 'docs'.

    Returns:
        None. Las imágenes se guardan en disco en output_dir.
    """
    print("\nGenerando visualizaciones analiticas con Seaborn...")
    os.makedirs(output_dir, exist_ok=True)

    df['Cluster'] = df['Cluster'].astype(str)
    cluster_order = sorted(df['Cluster'].unique())

    # Grupos temáticos de herramientas
    tools_lenguajes  = ['python', 'r', 'sql', 'scala', 'java', 'javascript', 'html', 'vba']
    tools_bi_viz     = ['tableau', 'powerbi', 'looker', 'excel', 'qlik', 'mode', 'powerpoint']
    tools_cloud_dw   = ['aws', 'azure', 'gcp', 'snowflake', 'redshift', 'bigquery', 'databricks']
    tools_ingenieria = ['spark', 'hadoop', 'kafka', 'airflow', 'dbt', 'etl', 'git',
                        'docker', 'kubernetes', 'linux', 'api', 'hive']
    tools_ml         = ['pandas', 'numpy', 'scikit learn', 'tensorflow', 'pytorch',
                        'matplotlib', 'seaborn', 'plotly', 'spss', 'sas']
    tools_bbdd       = ['mysql', 'postgresql', 'mongodb', 'oracle', 'json', 'jupyter']

    tools_all = (tools_lenguajes + tools_bi_viz + tools_cloud_dw +
                 tools_ingenieria + tools_ml + tools_bbdd)

    benefits = ['formacion', 'familia', 'seguro', 'medico', 'guarderia', 'transporte',
                'teletrabajo', 'curso', 'vehiculo', 'comedor']

    # Precalcular columnas numéricas para todas las herramientas disponibles
    present_all = [c for c in tools_all if c in df.columns]
    df_tools = df[['Cluster'] + present_all].copy()
    for col in present_all:
        df_tools[col] = pd.to_numeric(df_tools[col], errors='coerce').fillna(0)

    def _heatmap(group_cols, title, filename, cmap='Blues'):
        present = [c for c in group_cols if c in df_tools.columns]
        if not present:
            return
        pct = df_tools.groupby('Cluster')[present].mean() * 100
        pct = pct.sort_index()
        plt.figure(figsize=(max(10, len(present) * 1.2), 5))
        sns.heatmap(pct, annot=True, cmap=cmap, fmt='.0f', linewidths=0.5)
        plt.title(title)
        plt.ylabel('Cluster')
        plt.tight_layout()
        plt.savefig(f'{output_dir}/{filename}')
        plt.close()

    # 1. Distribución de tamaños de los clústeres
    plt.figure(figsize=(8, 5))
    sns.countplot(data=df, x='Cluster', hue='Cluster', palette='viridis', legend=False, order=cluster_order)
    plt.title('Numero de Ofertas por Cluster')
    plt.savefig(f'{output_dir}/cluster_distribution.png')
    plt.close()

    # 2. Boxplot de Salario por Clúster
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x='Cluster', y='avg_salary (GPT)', hue='Cluster', palette='viridis', legend=False, order=cluster_order)
    plt.title('Distribucion de Salarios por Cluster')
    plt.ylabel('Salario Medio (EUR)')
    plt.savefig(f'{output_dir}/cluster_salary_boxplot.png')
    plt.close()

    # 3. Boxplot de Rating por Clúster
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x='Cluster', y='Rating (GPT)', hue='Cluster', palette='viridis', legend=False, order=cluster_order)
    plt.title('Distribucion de Ratings por Cluster')
    plt.ylabel('Rating')
    plt.savefig(f'{output_dir}/cluster_rating_boxplot.png')
    plt.close()

    # --- HEATMAPS POR CATEGORIA ---

    # 4. Lenguajes de programación
    _heatmap(tools_lenguajes, '% Exigencia por Lenguaje de Programacion', 'heatmap_lenguajes.png', 'Blues')

    # 5. BI y Visualización
    _heatmap(tools_bi_viz, '% Exigencia por Herramienta BI / Visualizacion', 'heatmap_bi_viz.png', 'Oranges')

    # 6. Cloud y Data Warehousing
    _heatmap(tools_cloud_dw, '% Exigencia por Plataforma Cloud / Data Warehouse', 'heatmap_cloud_dw.png', 'Purples')

    # 7. Ingeniería de Datos
    _heatmap(tools_ingenieria, '% Exigencia por Herramienta de Ingenieria de Datos', 'heatmap_ingenieria.png', 'Greens')

    # 8. ML / Ciencia de Datos
    _heatmap(tools_ml, '% Exigencia por Libreria ML / Ciencia de Datos', 'heatmap_ml.png', 'Reds')

    # 9. Bases de datos y entornos
    _heatmap(tools_bbdd, '% Exigencia por Base de Datos / Entorno', 'heatmap_bbdd.png', 'YlOrBr')

    # 10. Heatmap global de todas las herramientas
    pct_all = df_tools.groupby('Cluster')[present_all].mean() * 100
    pct_all = pct_all.sort_index()
    plt.figure(figsize=(max(28, len(present_all) * 0.85), 6))
    sns.heatmap(pct_all, annot=True, cmap='Blues', fmt='.0f', linewidths=0.4)
    plt.title('% de Ofertas que Exigen Cada Herramienta (Vista Global)')
    plt.ylabel('Cluster')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/cluster_tools_heatmap.png')
    plt.close()

    # 11. Heatmap combinado: herramientas + beneficios
    present_ben = [c for c in benefits if c in df.columns]
    df_ben = df[['Cluster'] + present_ben].copy()
    for col in present_ben:
        df_ben[col] = pd.to_numeric(df_ben[col], errors='coerce').fillna(0)
    pct_ben = df_ben.groupby('Cluster')[present_ben].mean() * 100
    pct_ben = pct_ben.sort_index()
    combined = pd.concat([pct_all, pct_ben], axis=1)
    plt.figure(figsize=(max(36, len(combined.columns) * 0.85), 6))
    sns.heatmap(combined, annot=True, cmap='Greens', fmt='.0f', linewidths=0.4)
    plt.title('% de Aparicion de Herramientas y Beneficios (Perfil Completo)')
    plt.ylabel('Cluster')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/cluster_combined_heatmap.png')
    plt.close()

    # 12. Scatterplot: Salario vs Rating
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='Rating (GPT)', y='avg_salary (GPT)', hue='Cluster', palette='viridis', alpha=0.7, s=60, hue_order=cluster_order)
    plt.title('Segmentacion del Modelo: Salario vs Nota de la Empresa')
    plt.xlabel('Rating de Glassdoor')
    plt.ylabel('Salario Medio (EUR)')
    plt.legend(title='Cluster')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/scatter_salary_rating.png')
    plt.close()

    # 13. Boxplot: Salario según la Cantidad de Herramientas Pedidas
    df['num_tools_requested'] = df_tools[present_all].sum(axis=1)
    plt.figure(figsize=(16, 6))
    sns.boxplot(data=df, x='num_tools_requested', y='avg_salary (GPT)', hue='Cluster', palette='viridis', hue_order=cluster_order)
    plt.title('Impacto de la Exigencia Tecnica (No de herramientas) en el Salario por Cluster')
    plt.xlabel('Numero total de herramientas tecnologicas exigidas')
    plt.ylabel('Salario Medio (EUR)')
    plt.legend(title='Cluster')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/boxplot_salary_vs_num_tools.png')
    plt.close()

    print(f"  -> Visualizaciones avanzadas guardadas en la carpeta '{output_dir}/'")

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
