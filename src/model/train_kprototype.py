import pandas as pd
import numpy as np
from kmodes.kprototypes import KPrototypes
import matplotlib.pyplot as plt
import seaborn as sns
import os
import joblib

def load_and_prepare_data(filepath):
    print(f"Cargando datos desde: {filepath}")
    df = pd.read_csv(filepath)
    
    # 1. Definir las columnas a usar
    num_cols = ['scaled_salary', 'scaled_rating']
    
    cat_base_cols = ['Nivel', 'Sector (GPT)', 'Company Age (GPT)', 'Size (GPT)', 'Remoto']
    
    tools_cols = ['python', 'excel', 'hadoop', 'spark', 'tableau', 'azure', 'sql', 'etl', 
                  'snowflake', 'powerbi', 'aws', 'r', 'gcp', 'airflow', 'looker']
                  
    benefits_cols = ['formacion', 'familia', 'seguro', 'medico', 'guarderia', 'transporte', 
                     'teletrabajo', 'curso', 'vehiculo', 'comedor']
                     
    # 2. Conversión de variables binarias (0/1) y booleanas a strings
    print("Convirtiendo variables binarias a texto (strings) para evitar cálculo euclidiano...")
    for col in tools_cols + benefits_cols:
        df[col] = df[col].astype(str)
        
    df['Remoto'] = df['Remoto'].astype(str)
    
    # 3. Crear el subconjunto de datos para el modelo
    all_selected_cols = num_cols + cat_base_cols + tools_cols + benefits_cols
    df_model = df[all_selected_cols].copy()
    
    # Obtener índices de las columnas categóricas (k-prototypes lo necesita)
    cat_indices = [df_model.columns.get_loc(col) for col in cat_base_cols + tools_cols + benefits_cols]
    
    print(f"Datos preparados. Columnas totales: {len(all_selected_cols)}")
    print(f"Índices categóricos identificados: {cat_indices}")
    
    return df, df_model, cat_indices

def find_optimal_k(df_model, cat_indices, max_k=10):
    print("\nCalculando el coste para diferentes valores de K (Método del Codo)...")
    costs = []
    K = range(2, max_k + 1)
    
    # Convertir dataframe a numpy array (esperado por kmodes)
    matrix = df_model.to_numpy()
    
    for k in K:
        kproto = KPrototypes(n_clusters=k, init='Cao', n_init=3, verbose=0, random_state=42, n_jobs=-1)
        clusters = kproto.fit_predict(matrix, categorical=cat_indices)
        costs.append(kproto.cost_)
        print(f"  - K={k} -> Coste: {kproto.cost_:.2f}")
        
    # Graficar
    plt.figure(figsize=(8, 5))
    plt.plot(K, costs, marker='o', linestyle='--')
    plt.xlabel('Número de Clústeres (K)')
    plt.ylabel('Coste (Inercia)')
    plt.title('Método del Codo para K-Prototypes')
    plt.grid(True)
    os.makedirs('docs', exist_ok=True)
    plt.savefig('docs/codo_kprototypes.png')
    print("  -> Gráfico del codo guardado en 'docs/codo_kprototypes.png'")

def train_model(df_model, cat_indices, k=4):
    print(f"\nEntrenando modelo K-Prototypes final con K={k}...")
    matrix = df_model.to_numpy()
    # init='Cao' es óptimo para inicializar basándose en frecuencias de categorías
    kproto = KPrototypes(n_clusters=k, init='Cao', n_init=5, verbose=1, random_state=42, n_jobs=-1)
    clusters = kproto.fit_predict(matrix, categorical=cat_indices)
    
    return kproto, clusters

def generate_visualizations(df, output_dir="docs"):
    print("\nGenerando visualizaciones analíticas con Seaborn...")
    os.makedirs(output_dir, exist_ok=True)
    
    # Asegurar tipo categórico para el clúster en los gráficos
    df['Cluster'] = df['Cluster'].astype(str)
    
    # Obtener la lista ordenada de clústeres ('0', '1', '2', '3'...)
    cluster_order = sorted(df['Cluster'].unique())
    
    # Listas completas de variables
    tools = ['python', 'excel', 'hadoop', 'spark', 'tableau', 'azure', 'sql', 'etl', 
             'snowflake', 'powerbi', 'aws', 'r', 'gcp', 'airflow', 'looker']
    benefits = ['formacion', 'familia', 'seguro', 'medico', 'guarderia', 'transporte', 
                'teletrabajo', 'curso', 'vehiculo', 'comedor']
    
    # 1. Distribución de tamaños de los clústeres
    plt.figure(figsize=(8, 5))
    sns.countplot(data=df, x='Cluster', hue='Cluster', palette='viridis', legend=False, order=cluster_order)
    plt.title('Número de Ofertas por Clúster')
    plt.savefig(f'{output_dir}/cluster_distribution.png')
    plt.close()
    
    # 2. Boxplot de Salario por Clúster
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x='Cluster', y='avg_salary (GPT)', hue='Cluster', palette='viridis', legend=False, order=cluster_order)
    plt.title('Distribución de Salarios por Clúster')
    plt.ylabel('Salario Medio (€)')
    plt.savefig(f'{output_dir}/cluster_salary_boxplot.png')
    plt.close()

    # 3. Boxplot de Rating por Clúster
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x='Cluster', y='Rating (GPT)', hue='Cluster', palette='viridis', legend=False, order=cluster_order)
    plt.title('Distribución de Ratings por Clúster')
    plt.ylabel('Rating')
    plt.savefig(f'{output_dir}/cluster_rating_boxplot.png')
    plt.close()
    
    # --- NUEVAS GRÁFICAS ANALÍTICAS ---
    
    # 4. Heatmap Completo de Herramientas
    df_tools = df[['Cluster'] + tools].copy()
    for col in tools:
        df_tools[col] = pd.to_numeric(df_tools[col], errors='coerce').fillna(0)
    
    # Agrupar, multiplicar por 100 y ORDENAR el índice
    tool_percentages = df_tools.groupby('Cluster')[tools].mean() * 100
    tool_percentages = tool_percentages.sort_index()
    
    plt.figure(figsize=(16, 6))
    sns.heatmap(tool_percentages, annot=True, cmap='Blues', fmt='.0f')
    plt.title('% de Ofertas que exigen cada Herramienta')
    plt.ylabel('Clúster')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/cluster_tools_heatmap.png')
    plt.close()

    # 5. Heatmap Combinado: Herramientas + Beneficios
    all_features = tools + benefits
    df_all = df[['Cluster'] + all_features].copy()
    for col in all_features:
        df_all[col] = pd.to_numeric(df_all[col], errors='coerce').fillna(0)
        
    all_percentages = df_all.groupby('Cluster')[all_features].mean() * 100
    all_percentages = all_percentages.sort_index()
    
    plt.figure(figsize=(24, 8))
    sns.heatmap(all_percentages, annot=True, cmap='Greens', fmt='.0f')
    plt.title('% de Aparición de Herramientas y Beneficios (Perfil Completo)')
    plt.ylabel('Clúster')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/cluster_combined_heatmap.png')
    plt.close()

    # 6. Scatterplot: Salario vs Rating
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='Rating (GPT)', y='avg_salary (GPT)', hue='Cluster', palette='viridis', alpha=0.7, s=60, hue_order=cluster_order)
    plt.title('Segmentación del Modelo: Salario vs Nota de la Empresa')
    plt.xlabel('Rating de Glassdoor')
    plt.ylabel('Salario Medio (€)')
    plt.legend(title='Clúster')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/scatter_salary_rating.png')
    plt.close()
    
    # 7. Boxplot: Salario según la Cantidad de Herramientas Pedidas
    df['num_tools_requested'] = df_tools[tools].sum(axis=1)
    
    plt.figure(figsize=(14, 6))
    sns.boxplot(data=df, x='num_tools_requested', y='avg_salary (GPT)', hue='Cluster', palette='viridis', hue_order=cluster_order)
    plt.title('Impacto de la Exigencia Técnica (Nº de herramientas) en el Salario por Clúster')
    plt.xlabel('Número total de herramientas tecnológicas exigidas')
    plt.ylabel('Salario Medio (€)')
    plt.legend(title='Clúster')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/boxplot_salary_vs_num_tools.png')
    plt.close()
    
    print(f"  -> Visualizaciones avanzadas guardadas en la carpeta '{output_dir}/'")

if __name__ == "__main__":
    input_csv = "data/JOBS_CON_HERRAMIENTAS_CORREGIDAS_TFIDF.csv"
    
    if not os.path.exists(input_csv):
        print(f"Error: No se encuentra el archivo en {input_csv}. Asegúrate de ejecutar desde la raíz.")
    else:
        # 1. Preparar datos
        df_original, df_model, cat_indices = load_and_prepare_data(input_csv)
        
        # 2. Encontrar K óptimo 
        # (Esto puede tardar un poco. Puedes comentarlo una vez decidas tu K final)
        find_optimal_k(df_model, cat_indices, max_k=8)
        
        # 3. Entrenar el modelo (Suponiendo K=4 como prueba inicial, cámbialo según el codo)
        k_optimo = 4 
        model, clusters = train_model(df_model, cat_indices, k=k_optimo)
        
        # 4. Asignar clústeres al dataset original y guardar
        df_original['Cluster'] = clusters
        output_csv = "data/JOBS_CLUSTERED.csv"
        df_original.to_csv(output_csv, index=False)
        print(f"\nProceso finalizado. Dataset con clústeres guardado en: {output_csv}")
        
        # 5. Generar visualizaciones del resultado
        generate_visualizations(df_original)
        
        # 6. Guardar el modelo para análisis posterior
        os.makedirs('models', exist_ok=True)
        joblib.dump(model, 'models/kprototypes_model.pkl')
        print("Modelo guardado en 'models/kprototypes_model.pkl'")