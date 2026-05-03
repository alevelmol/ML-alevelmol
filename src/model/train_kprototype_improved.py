import pandas as pd
import numpy as np
from kmodes.kprototypes import KPrototypes
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score
import os
import joblib
import warnings
from visualizations import generate_visualizations
warnings.filterwarnings('ignore')

# ---------------------------------------------------------------------------
# Agrupaciones temáticas de herramientas
# ---------------------------------------------------------------------------
TOOLS_LENGUAJES  = ['python', 'r', 'sql', 'scala', 'java', 'javascript', 'html', 'vba']
TOOLS_BI_VIZ     = ['tableau', 'powerbi', 'looker', 'excel', 'qlik', 'mode', 'powerpoint']
TOOLS_CLOUD_DW   = ['aws', 'azure', 'gcp', 'snowflake', 'redshift', 'bigquery', 'databricks']
TOOLS_INGENIERIA = ['spark', 'hadoop', 'kafka', 'airflow', 'dbt', 'etl', 'hive']
TOOLS_DEVOPS     = ['docker', 'git', 'kubernetes', 'linux', 'api']
TOOLS_ML         = ['pandas', 'numpy', 'scikit learn', 'tensorflow', 'pytorch',
                    'matplotlib', 'seaborn', 'plotly', 'spss', 'sas']
TOOLS_BBDD       = ['mysql', 'postgresql', 'mongodb', 'oracle', 'json', 'jupyter']

BENEFITS_COLS = ['formacion', 'familia', 'seguro', 'medico', 'guarderia',
                 'transporte', 'teletrabajo', 'curso', 'vehiculo', 'comedor']


def _to_numeric_binary(df: pd.DataFrame, cols: list) -> pd.DataFrame:
    """Convierte columnas binarias (0/1 o '0'/'1') a int."""
    for col in cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)
    return df


def load_and_prepare_data_improved(filepath: str):
    """Carga el dataset y aplica feature engineering sobre las herramientas.

    En lugar de usar las ~50 columnas binarias individuales de herramientas,
    las agrega en 7 scores temáticos (lenguajes, BI, cloud, ingeniería, devops,
    ML, bases de datos) y 1 score de beneficios. Esto reduce el ruido por alta
    dimensionalidad categórica y hace que la distancia sea más significativa.

    Returns:
        Tupla (df_original, df_model, cat_indices)
    """
    print(f"Cargando datos desde: {filepath}")
    df = pd.read_csv(filepath)

    # --- Feature Engineering: scores temáticos (numéricos) ---
    all_tool_groups = {
        'score_lenguajes':  TOOLS_LENGUAJES,
        'score_bi_viz':     TOOLS_BI_VIZ,
        'score_cloud_dw':   TOOLS_CLOUD_DW,
        'score_ingenieria': TOOLS_INGENIERIA,
        'score_devops':     TOOLS_DEVOPS,
        'score_ml':         TOOLS_ML,
        'score_bbdd':       TOOLS_BBDD,
    }

    benefits_present = [c for c in BENEFITS_COLS if c in df.columns]

    df = _to_numeric_binary(df, [t for grp in all_tool_groups.values() for t in grp])
    df = _to_numeric_binary(df, benefits_present)

    for score_col, tools in all_tool_groups.items():
        present = [t for t in tools if t in df.columns]
        df[score_col] = df[present].sum(axis=1).astype(float)

    df['score_beneficios'] = df[benefits_present].sum(axis=1).astype(float) if benefits_present else 0.0
    df['total_tools'] = sum(
        df[[t for t in grp if t in df.columns]].sum(axis=1)
        for grp in all_tool_groups.values()
    )

    # Variables numéricas: escaladas originales + scores temáticos
    num_cols = [
        'scaled_salary', 'scaled_rating',
        'score_lenguajes', 'score_bi_viz', 'score_cloud_dw',
        'score_ingenieria', 'score_devops', 'score_ml', 'score_bbdd',
        'score_beneficios', 'total_tools',
    ]

    # Variables categóricas base (igual que el modelo base)
    cat_base_cols = ['Nivel', 'Sector (GPT)', 'Company Age (GPT)', 'Size (GPT)', 'Remoto']

    df['Remoto'] = df['Remoto'].astype(str)
    for col in cat_base_cols:
        if col in df.columns:
            df[col] = df[col].astype(str)

    num_cols    = [c for c in num_cols    if c in df.columns]
    cat_base_cols = [c for c in cat_base_cols if c in df.columns]

    all_selected = num_cols + cat_base_cols
    df_model = df[all_selected].copy()

    cat_indices = [df_model.columns.get_loc(c) for c in cat_base_cols]

    print(f"Feature engineering aplicado.")
    print(f"  Columnas del modelo mejorado: {list(df_model.columns)}")
    print(f"  Numéricas: {num_cols}")
    print(f"  Categóricas: {cat_base_cols}")

    return df, df_model, cat_indices


def evaluate_clustering(matrix: np.ndarray, labels: np.ndarray, cost: float) -> dict:
    """Calcula Silhouette, Davies-Bouldin y Calinski-Harabasz sobre etiquetas dadas.

    Usa solo las columnas numéricas (float) para las métricas de sklearn, ya que
    éstas requieren distancia euclídea y no funcionan con strings categóricos.
    """
    num_matrix = matrix[:, [i for i in range(matrix.shape[1])
                             if _is_numeric_col(matrix, i)]]

    metrics = {'cost': cost}
    try:
        sample = min(3000, len(matrix))
        metrics['silhouette'] = silhouette_score(num_matrix, labels,
                                                 sample_size=sample, random_state=42)
    except Exception:
        metrics['silhouette'] = np.nan

    try:
        metrics['davies_bouldin'] = davies_bouldin_score(num_matrix.astype(float), labels)
    except Exception:
        metrics['davies_bouldin'] = np.nan

    try:
        metrics['calinski_harabasz'] = calinski_harabasz_score(num_matrix.astype(float), labels)
    except Exception:
        metrics['calinski_harabasz'] = np.nan

    return metrics


def _is_numeric_col(matrix: np.ndarray, idx: int) -> bool:
    try:
        matrix[:, idx].astype(float)
        return True
    except (ValueError, TypeError):
        return False


def tune_gamma(df_model: pd.DataFrame, cat_indices: list, k: int,
               gammas: list = None) -> tuple:
    """Busca el gamma óptimo probando distintos valores y maximizando Silhouette.

    gamma controla el balance entre la distancia euclídea (variables numéricas)
    y la distancia de Hamming (variables categóricas). Un gamma bajo da más peso
    a las categóricas; uno alto, a las numéricas.

    Args:
        df_model:    DataFrame con las columnas del modelo mejorado.
        cat_indices: Índices de las columnas categóricas.
        k:           Número de clústeres fijo para el tuning.
        gammas:      Lista de valores de gamma a probar.

    Returns:
        Tupla (best_gamma, results_df) donde results_df tiene columnas
        ['gamma', 'cost', 'silhouette', 'davies_bouldin', 'calinski_harabasz'].
    """
    if gammas is None:
        gammas = [0.1, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0]

    print(f"\nBúsqueda de gamma óptimo con K={k} (n_init=5)...")
    matrix = df_model.to_numpy()
    results = []

    for g in gammas:
        kp = KPrototypes(n_clusters=k, init='Cao', n_init=5,
                         gamma=g, verbose=0, random_state=42, n_jobs=-1)
        labels = kp.fit_predict(matrix, categorical=cat_indices)
        m = evaluate_clustering(matrix, labels, kp.cost_)
        m['gamma'] = g
        results.append(m)
        print(f"  gamma={g:.1f} -> coste={m['cost']:.1f}  "
              f"silhouette={m['silhouette']:.4f}  "
              f"davies_bouldin={m['davies_bouldin']:.4f}  "
              f"calinski={m['calinski_harabasz']:.1f}")

    results_df = pd.DataFrame(results)[['gamma', 'cost', 'silhouette',
                                         'davies_bouldin', 'calinski_harabasz']]
    # Mejor gamma = mayor Silhouette (si empate, menor Davies-Bouldin)
    best_gamma = results_df.sort_values(['silhouette', 'davies_bouldin'],
                                         ascending=[False, True]).iloc[0]['gamma']
    print(f"\n  -> Gamma óptimo seleccionado: {best_gamma}")
    return best_gamma, results_df


def find_optimal_k_improved(df_model: pd.DataFrame, cat_indices: list,
                             gamma: float, max_k: int = 10,
                             output_dir: str = "docs") -> None:
    """Codo mejorado: muestra coste + Silhouette Score juntos.

    Args:
        df_model:    DataFrame con las columnas del modelo mejorado.
        cat_indices: Índices de las columnas categóricas.
        gamma:       Valor de gamma ya optimizado.
        max_k:       K máximo a evaluar.
        output_dir:  Carpeta donde guardar el gráfico.
    """
    print(f"\nBuscando K óptimo (gamma={gamma}, max_k={max_k})...")
    K = range(2, max_k + 1)
    matrix = df_model.to_numpy()

    costs, silhouettes = [], []
    for k in K:
        kp = KPrototypes(n_clusters=k, init='Cao', n_init=5,
                         gamma=gamma, verbose=0, random_state=42, n_jobs=-1)
        labels = kp.fit_predict(matrix, categorical=cat_indices)
        m = evaluate_clustering(matrix, labels, kp.cost_)
        costs.append(m['cost'])
        silhouettes.append(m['silhouette'])
        print(f"  K={k}  coste={m['cost']:.1f}  silhouette={m['silhouette']:.4f}")

    os.makedirs(output_dir, exist_ok=True)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    ax1.plot(K, costs, marker='o', linestyle='--', color='steelblue')
    ax1.set_xlabel('K')
    ax1.set_ylabel('Coste (Inercia)')
    ax1.set_title('Método del Codo — Coste')
    ax1.grid(True)

    ax2.plot(K, silhouettes, marker='s', linestyle='--', color='coral')
    ax2.set_xlabel('K')
    ax2.set_ylabel('Silhouette Score')
    ax2.set_title('Silhouette Score por K')
    ax2.grid(True)

    plt.suptitle('Selección de K — Modelo Mejorado', fontsize=13)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/codo_kprototypes_improved.png', dpi=150)
    plt.close()
    print(f"  -> Gráfico guardado en '{output_dir}/codo_kprototypes_improved.png'")


def train_improved_model(df_model: pd.DataFrame, cat_indices: list,
                         k: int, gamma: float) -> tuple:
    """Entrena el modelo K-Prototypes mejorado con los hiperparámetros optimizados.

    Usa n_init=15 (frente a 5 del modelo base) para una exploración más robusta
    del espacio de inicialización y así evitar mínimos locales.

    Args:
        df_model:    DataFrame con las columnas del modelo mejorado.
        cat_indices: Índices de las columnas categóricas.
        k:           Número de clústeres óptimo.
        gamma:       Gamma óptimo encontrado por tune_gamma().

    Returns:
        Tupla (kproto, clusters) con el modelo entrenado y las etiquetas.
    """
    print(f"\nEntrenando modelo mejorado: K={k}, gamma={gamma}, n_init=15...")
    matrix = df_model.to_numpy()
    kp = KPrototypes(n_clusters=k, init='Cao', n_init=15,
                     gamma=gamma, verbose=1, random_state=42, n_jobs=-1)
    clusters = kp.fit_predict(matrix, categorical=cat_indices)
    return kp, clusters


def compare_models(df_model_base: pd.DataFrame, cat_indices_base: list,
                   df_model_improved: pd.DataFrame, cat_indices_improved: list,
                   model_base, model_improved,
                   labels_base: np.ndarray, labels_improved: np.ndarray,
                   output_dir: str = "docs") -> pd.DataFrame:
    """Genera tabla y gráfico comparativo entre el modelo base y el mejorado.

    Calcula las tres métricas (Silhouette, Davies-Bouldin, Calinski-Harabasz)
    para ambos modelos y los presenta en un gráfico de barras doble.

    Args:
        df_model_base:     DataFrame de características del modelo base.
        cat_indices_base:  Índices categóricos del modelo base.
        df_model_improved: DataFrame de características del modelo mejorado.
        cat_indices_improved: Índices categóricos del modelo mejorado.
        model_base:        Objeto KPrototypes del modelo base.
        model_improved:    Objeto KPrototypes del modelo mejorado.
        labels_base:       Etiquetas de clúster del modelo base.
        labels_improved:   Etiquetas del modelo mejorado.
        output_dir:        Directorio de salida para el gráfico.

    Returns:
        DataFrame con las métricas comparativas.
    """
    print("\nComparando modelos base vs mejorado...")
    os.makedirs(output_dir, exist_ok=True)

    m_base = evaluate_clustering(df_model_base.to_numpy(), labels_base, model_base.cost_)
    m_imp  = evaluate_clustering(df_model_improved.to_numpy(), labels_improved, model_improved.cost_)

    comparison = pd.DataFrame({
        'Métrica': ['Coste (inercia)', 'Silhouette ↑', 'Davies-Bouldin ↓', 'Calinski-Harabasz ↑'],
        'Modelo Base': [
            m_base['cost'], m_base['silhouette'],
            m_base['davies_bouldin'], m_base['calinski_harabasz']
        ],
        'Modelo Mejorado': [
            m_imp['cost'], m_imp['silhouette'],
            m_imp['davies_bouldin'], m_imp['calinski_harabasz']
        ],
    })
    comparison['Mejora'] = comparison['Modelo Mejorado'] - comparison['Modelo Base']

    print("\n" + "=" * 60)
    print(comparison.to_string(index=False))
    print("=" * 60)
    print("(↑ = mayor es mejor  |  ↓ = menor es mejor)")

    # Gráfico comparativo
    metrics_plot = ['Silhouette ↑', 'Davies-Bouldin ↓', 'Calinski-Harabasz ↑']
    subset = comparison[comparison['Métrica'].isin(metrics_plot)].copy()

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    colors = ['#4C72B0', '#DD8452']

    for ax, (_, row) in zip(axes, subset.iterrows()):
        vals = [row['Modelo Base'], row['Modelo Mejorado']]
        bars = ax.bar(['Base', 'Mejorado'], vals, color=colors, width=0.5)
        ax.set_title(row['Métrica'], fontsize=11)
        ax.set_ylabel('Valor')
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.01,
                    f'{v:.4f}', ha='center', va='bottom', fontsize=9)
        ax.grid(axis='y', alpha=0.4)

    plt.suptitle('Comparativa de Métricas: Modelo Base vs Modelo Mejorado', fontsize=13)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/model_comparison.png', dpi=150)
    plt.close()
    print(f"\n  -> Gráfico comparativo guardado en '{output_dir}/model_comparison.png'")

    comparison.to_csv(f'{output_dir}/model_comparison_metrics.csv', index=False)
    print(f"  -> Tabla de métricas guardada en '{output_dir}/model_comparison_metrics.csv'")

    return comparison


def generate_gamma_plot(gamma_results: pd.DataFrame, output_dir: str = "docs") -> None:
    """Visualiza cómo varía el Silhouette Score con distintos valores de gamma."""
    os.makedirs(output_dir, exist_ok=True)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

    ax1.plot(gamma_results['gamma'], gamma_results['silhouette'],
             marker='o', color='coral', linestyle='--')
    ax1.set_xlabel('Gamma')
    ax1.set_ylabel('Silhouette Score')
    ax1.set_title('Silhouette Score por Gamma')
    ax1.grid(True)

    ax2.plot(gamma_results['gamma'], gamma_results['davies_bouldin'],
             marker='s', color='steelblue', linestyle='--')
    ax2.set_xlabel('Gamma')
    ax2.set_ylabel('Davies-Bouldin Index')
    ax2.set_title('Davies-Bouldin por Gamma (menor = mejor)')
    ax2.grid(True)

    plt.suptitle('Búsqueda de Gamma Óptimo', fontsize=13)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/gamma_tuning.png', dpi=150)
    plt.close()
    print(f"  -> Gráfico de gamma guardado en '{output_dir}/gamma_tuning.png'")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    INPUT_CSV      = "data/JOBS_CON_HERRAMIENTAS_TFIDF_LIMPIAS.csv"
    BASE_MODEL_PKL = "models/kprototypes_model.pkl"
    OUTPUT_DIR     = "docs"

    if not os.path.exists(INPUT_CSV):
        print(f"Error: No se encuentra '{INPUT_CSV}'. Ejecuta desde la raíz del proyecto.")
        raise SystemExit(1)

    # 1. Preparar datos con feature engineering
    df_original, df_model_imp, cat_indices_imp = load_and_prepare_data_improved(INPUT_CSV)

    # 2. Buscar gamma óptimo (fijamos K=4 para el tuning, igual que el base)
    best_gamma, gamma_results = tune_gamma(df_model_imp, cat_indices_imp, k=4)
    generate_gamma_plot(gamma_results, output_dir=OUTPUT_DIR)

    # 3. Encontrar K óptimo con el gamma elegido
    find_optimal_k_improved(df_model_imp, cat_indices_imp,
                             gamma=best_gamma, max_k=8, output_dir=OUTPUT_DIR)

    # 4. Entrenar modelo mejorado (ajusta k_optimo según el gráfico anterior)
    k_optimo = 4
    model_imp, clusters_imp = train_improved_model(df_model_imp, cat_indices_imp,
                                                    k=k_optimo, gamma=best_gamma)

    # 5. Guardar el modelo mejorado
    os.makedirs('models', exist_ok=True)
    joblib.dump({
        'model': model_imp,
        'n_clusters': k_optimo,
        'gamma': best_gamma,
        'feature_type': 'engineered_scores',
    }, 'models/kprototypes_improved_pipeline.pkl')
    print("\nModelo mejorado guardado en 'models/kprototypes_improved_pipeline.pkl'")

    # 6. Comparar con el modelo base si está disponible
    if os.path.exists(BASE_MODEL_PKL):
        from train_kprototype import load_and_prepare_data

        model_base = joblib.load(BASE_MODEL_PKL)
        _, df_model_base, cat_indices_base = load_and_prepare_data(INPUT_CSV)
        matrix_base = df_model_base.to_numpy()
        labels_base = model_base.predict(matrix_base, categorical=cat_indices_base)

        compare_models(
            df_model_base, cat_indices_base,
            df_model_imp, cat_indices_imp,
            model_base, model_imp,
            labels_base, clusters_imp,
            output_dir=OUTPUT_DIR,
        )
    else:
        print(f"\nAviso: '{BASE_MODEL_PKL}' no encontrado. Entrena primero el modelo base "
              f"con train_kprototype.py para generar la comparativa.")

    # 7. Guardar dataset con clústeres del modelo mejorado
    df_original['Cluster_Improved'] = clusters_imp
    df_original.to_csv("data/JOBS_CLUSTERED_IMPROVED.csv", index=False)
    print("\nDataset con clústeres mejorados guardado en 'data/JOBS_CLUSTERED_IMPROVED.csv'")

    # 8. Generar visualizaciones del modelo mejorado (carpeta separada para no pisar las del base)
    generate_visualizations(df_original, output_dir="docs/improved", cluster_col="Cluster_Improved")

    print("\nProceso completado.")
