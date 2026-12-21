import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import os
from sklearn.metrics import silhouette_score
from kmodes.kprototypes import KPrototypes

def calculate_feature_importance(model, df_model, cat_indices):
    """
    Calcula la importancia de las características (Feature Importance) 
    midiendo la "Estabilidad de las Etiquetas" (Label Stability).
    
    Idea: Si desordeno (permutación) los valores de una columna y vuelvo a 
    predecir a qué clúster pertenece cada oferta, ¿cuántas ofertas cambian de clúster?
    - Si cambian muchas (alto %), la variable era vital para definir el clúster.
    - Si no cambia ninguna (0%), la variable es ignorada por el modelo.
    """
    print("\nCalculando importancia de variables (Label Stability Permutation)...")
    
    matrix = df_model.to_numpy()
    
    # Etiquetas originales
    original_labels = model.predict(matrix, categorical=cat_indices)
    
    importances = {}
    n_iters = 3 # Número de permutaciones
    
    cols = df_model.columns.tolist()
    
    for i, col in enumerate(cols):
        col_changes = []
        for _ in range(n_iters):
            matrix_permuted = matrix.copy()
            np.random.shuffle(matrix_permuted[:, i])
            
            # Predecir con la columna alterada
            new_labels = model.predict(matrix_permuted, categorical=cat_indices)
            
            # Calcular % de ofertas que cambiaron de clúster
            percent_changed = np.mean(original_labels != new_labels) * 100
            col_changes.append(percent_changed)
            
        importances[col] = np.mean(col_changes)
        print(f"  - {col}: {importances[col]:.2f}% de ofertas cambiaron de clúster")
        
    return importances

def generate_model_diagnostics(df, model, df_model, cat_indices, output_dir="graphs"):
    """Genera diagnósticos avanzados del modelo K-Prototypes entrenado.

    Ejecuta tres análisis de interpretabilidad del modelo:
    1. Feature Importance por permutación (Label Stability): mide cuántas
       ofertas cambian de clúster al permutar cada variable, identificando
       las variables más influyentes en la segmentación.
    2. Perfilado de centroides numéricos: visualiza los valores escalados (0-1)
       de los centroides para comparar clústeres en las variables continuas.
    3. Composición categórica de los clústeres: gráficos de proporción por
       Sector y Nivel de seniority para interpretar el "perfil" de cada clúster.

    Args:
        df: DataFrame con la columna 'Cluster' y todas las variables originales,
            generalmente cargado desde 'data/JOBS_CLUSTERED.csv'.
        model: Objeto KPrototypes entrenado y cargado desde disco.
        df_model: DataFrame con las columnas exactas con las que se entrenó el
                  modelo (mismo orden y tipos que durante el entrenamiento).
        cat_indices: Lista de índices de columnas categóricas dentro de df_model,
                     igual que la usada durante el entrenamiento.
        output_dir: Directorio donde se guardarán los gráficos de diagnóstico.
                    Por defecto 'graphs'.

    Returns:
        None. Los gráficos se guardan en disco en output_dir.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Feature Importance (Permutation)
    importances = calculate_feature_importance(model, df_model, cat_indices)
    
    # Ordenar importancias
    imp_df = pd.DataFrame(list(importances.items()), columns=['Variable', 'Aumento de Coste (Importancia)'])
    imp_df = imp_df.sort_values(by='Aumento de Coste (Importancia)', ascending=False)
    
    # Normalizar para que sumen 100% y sea más fácil de leer
    imp_df['Importancia Relativa (%)'] = (imp_df['Aumento de Coste (Importancia)'] / imp_df['Aumento de Coste (Importancia)'].sum()) * 100
    
    plt.figure(figsize=(12, 10))
    sns.barplot(data=imp_df.head(20), x='Importancia Relativa (%)', y='Variable', hue='Variable', palette='magma', legend=False)
    plt.title('Importancia de las Variables en la Creación de Clústeres (Top 20)')
    plt.xlabel('Importancia Relativa (%) - ¿Qué variables influyeron más?')
    plt.ylabel('')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/feature_importance.png')
    plt.close()
    
    # 2. Perfilado de Centroides (Cómo "piensa" el modelo)
    # Vamos a extraer los centroides exactos que el modelo ha fijado
    
    # Numéricos (KPrototypes guarda los centroides como una matriz 2D. Las numéricas suelen ser las primeras o podemos usar los índices)
    num_indices = [i for i in range(df_model.shape[1]) if i not in cat_indices]
    num_cols = [df_model.columns[i] for i in num_indices]
    
    # Extraer de la matriz de centroides y convertir a float
    numerical_centroid_data = model.cluster_centroids_[:, num_indices].astype(float)
    centroids_num = pd.DataFrame(numerical_centroid_data, columns=num_cols)
    centroids_num['Cluster'] = [f'Cluster {i}' for i in range(model.n_clusters)]
    
    # Reestructurar para gráfico radar o barras agrupadas
    centroids_num_melted = centroids_num.melt(id_vars='Cluster', var_name='Métrica Numérica', value_name='Valor Medio del Centroide')

    
    plt.figure(figsize=(10, 6))
    sns.barplot(data=centroids_num_melted, x='Métrica Numérica', y='Valor Medio del Centroide', hue='Cluster', palette='viridis')
    plt.title('Valores de los Centroides Numéricos (Escalados 0-1)')
    plt.ylabel('Valor del Centroide')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/centroids_numerical.png')
    plt.close()
    
    # 3. Variación de Categorías dentro del Clúster (Pureza)
    # Queremos ver si los clústeres son muy puros en ciertas categorías (ej. Sector)
    
    plt.figure(figsize=(14, 6))
    # Para no saturar, elegimos Sector y Nivel
    ax = sns.histplot(data=df, x='Cluster', hue='Sector (GPT)', multiple='fill', palette='tab20', shrink=0.8)
    plt.title('Composición de los Clústeres por Sector (Proporción)')
    plt.ylabel('Proporción')
    # Mover leyenda fuera
    sns.move_legend(ax, "upper left", bbox_to_anchor=(1, 1))
    plt.tight_layout()
    plt.savefig(f'{output_dir}/cluster_composition_sector.png', bbox_inches='tight')
    plt.close()

    plt.figure(figsize=(14, 6))
    ax = sns.histplot(data=df, x='Cluster', hue='Nivel', multiple='fill', palette='Set2', shrink=0.8)
    plt.title('Composición de los Clústeres por Nivel de Seniority (Proporción)')
    plt.ylabel('Proporción')
    sns.move_legend(ax, "upper left", bbox_to_anchor=(1, 1))
    plt.tight_layout()
    plt.savefig(f'{output_dir}/cluster_composition_nivel.png', bbox_inches='tight')
    plt.close()
    
    print(f"\nGráficos de diagnóstico del modelo generados en la carpeta '{output_dir}/'")

if __name__ == "__main__":
    from train_kprototype import load_and_prepare_data
    
    print("Cargando modelo y datos para análisis profundo...")
    input_csv = "data/JOBS_CON_HERRAMIENTAS_CORREGIDAS_TFIDF.csv"
    model_path = "models/kprototypes_model.pkl"
    clustered_csv = "data/JOBS_CLUSTERED.csv"
    
    if os.path.exists(input_csv) and os.path.exists(model_path) and os.path.exists(clustered_csv):
        # Cargar modelo entrenado
        model = joblib.load(model_path)
        
        # Cargar datos originales agrupados
        df_clustered = pd.read_csv(clustered_csv)
        
        # Re-preparar la matriz exacta que vio el modelo
        _, df_model, cat_indices = load_and_prepare_data(input_csv)
        
        # Generar gráficas del "Cerebro" del modelo
        generate_model_diagnostics(df_clustered, model, df_model, cat_indices, output_dir="graphs")
    else:
        print("Error: Faltan archivos. Asegúrate de haber ejecutado train_kprototype.py primero.")