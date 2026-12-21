import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os


def generate_visualizations(df, output_dir="docs", cluster_col="Cluster"):
    """Genera el conjunto completo de visualizaciones analíticas de los clústeres.

    Produce gráficos de distribución de tamaño de clústeres, boxplots de salario
    y rating, heatmaps de adopción de herramientas por categoría (lenguajes, BI,
    cloud, ingeniería, ML, BBDD), heatmap combinado herramientas+beneficios, y
    un scatterplot salario vs. rating coloreado por clúster.

    Compatible con el modelo base ('Cluster') y el modelo mejorado ('Cluster_Improved').
    Para evitar que los archivos se sobreescriban entre modelos, pasa un output_dir
    distinto (p. ej. 'docs/improved') al llamar con el modelo mejorado.

    Args:
        df:          DataFrame con la columna de clúster asignada, así como las
                     columnas de herramientas, beneficios, salario y rating.
        output_dir:  Directorio de salida para los .png. Se crea si no existe.
        cluster_col: Nombre de la columna que contiene las etiquetas de clúster.
    """
    print(f"\nGenerando visualizaciones (cluster_col='{cluster_col}') en '{output_dir}'...")
    os.makedirs(output_dir, exist_ok=True)

    df = df.copy()
    df[cluster_col] = df[cluster_col].astype(str)
    cluster_order = sorted(df[cluster_col].unique())

    tools_lenguajes  = ['python', 'r', 'sql', 'scala', 'java', 'javascript', 'html', 'vba']
    tools_bi_viz     = ['tableau', 'powerbi', 'looker', 'excel', 'qlik', 'mode', 'powerpoint']
    tools_cloud_dw   = ['aws', 'azure', 'gcp', 'snowflake', 'redshift', 'bigquery', 'databricks']
    tools_ingenieria = ['spark', 'hadoop', 'kafka', 'airflow', 'dbt', 'etl', 'git',
                        'docker', 'kubernetes', 'linux', 'api', 'hive']
    tools_ml         = ['pandas', 'numpy', 'scikit learn', 'tensorflow', 'pytorch',
                        'matplotlib', 'seaborn', 'plotly', 'spss', 'sas']
    tools_bbdd       = ['mysql', 'postgresql', 'mongodb', 'oracle', 'json', 'jupyter']
    tools_all        = (tools_lenguajes + tools_bi_viz + tools_cloud_dw +
                        tools_ingenieria + tools_ml + tools_bbdd)
    benefits         = ['formacion', 'familia', 'seguro', 'medico', 'guarderia', 'transporte',
                        'teletrabajo', 'curso', 'vehiculo', 'comedor']

    present_all = [c for c in tools_all if c in df.columns]
    df_tools = df[[cluster_col] + present_all].copy()
    for col in present_all:
        df_tools[col] = pd.to_numeric(df_tools[col], errors='coerce').fillna(0)

    def _heatmap(group_cols, title, filename, cmap='Blues'):
        present = [c for c in group_cols if c in df_tools.columns]
        if not present:
            return
        pct = df_tools.groupby(cluster_col)[present].mean() * 100
        pct = pct.sort_index()
        plt.figure(figsize=(max(10, len(present) * 1.2), 5))
        sns.heatmap(pct, annot=True, cmap=cmap, fmt='.0f', linewidths=0.5)
        plt.title(title)
        plt.ylabel('Cluster')
        plt.tight_layout()
        plt.savefig(f'{output_dir}/{filename}')
        plt.close()

    # 1. Distribución de tamaños
    plt.figure(figsize=(8, 5))
    sns.countplot(data=df, x=cluster_col, hue=cluster_col, palette='viridis',
                  legend=False, order=cluster_order)
    plt.title('Numero de Ofertas por Cluster')
    plt.savefig(f'{output_dir}/cluster_distribution.png')
    plt.close()

    # 2. Boxplot de Salario
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x=cluster_col, y='avg_salary (GPT)', hue=cluster_col,
                palette='viridis', legend=False, order=cluster_order)
    plt.title('Distribucion de Salarios por Cluster')
    plt.ylabel('Salario Medio (EUR)')
    plt.savefig(f'{output_dir}/cluster_salary_boxplot.png')
    plt.close()

    # 3. Boxplot de Rating
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x=cluster_col, y='Rating (GPT)', hue=cluster_col,
                palette='viridis', legend=False, order=cluster_order)
    plt.title('Distribucion de Ratings por Cluster')
    plt.ylabel('Rating')
    plt.savefig(f'{output_dir}/cluster_rating_boxplot.png')
    plt.close()

    # 4–9. Heatmaps por categoría
    _heatmap(tools_lenguajes,  '% Exigencia por Lenguaje de Programacion',        'heatmap_lenguajes.png',  'Blues')
    _heatmap(tools_bi_viz,     '% Exigencia por Herramienta BI / Visualizacion',  'heatmap_bi_viz.png',     'Oranges')
    _heatmap(tools_cloud_dw,   '% Exigencia por Plataforma Cloud / Data Warehouse','heatmap_cloud_dw.png',  'Purples')
    _heatmap(tools_ingenieria, '% Exigencia por Herramienta de Ingenieria de Datos','heatmap_ingenieria.png','Greens')
    _heatmap(tools_ml,         '% Exigencia por Libreria ML / Ciencia de Datos',  'heatmap_ml.png',         'Reds')
    _heatmap(tools_bbdd,       '% Exigencia por Base de Datos / Entorno',          'heatmap_bbdd.png',      'YlOrBr')

    # 10. Heatmap global
    pct_all = df_tools.groupby(cluster_col)[present_all].mean() * 100
    pct_all = pct_all.sort_index()
    plt.figure(figsize=(max(28, len(present_all) * 0.85), 6))
    sns.heatmap(pct_all, annot=True, cmap='Blues', fmt='.0f', linewidths=0.4)
    plt.title('% de Ofertas que Exigen Cada Herramienta (Vista Global)')
    plt.ylabel('Cluster')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/cluster_tools_heatmap.png')
    plt.close()

    # 11. Heatmap combinado herramientas + beneficios
    present_ben = [c for c in benefits if c in df.columns]
    df_ben = df[[cluster_col] + present_ben].copy()
    for col in present_ben:
        df_ben[col] = pd.to_numeric(df_ben[col], errors='coerce').fillna(0)
    pct_ben = df_ben.groupby(cluster_col)[present_ben].mean() * 100
    pct_ben = pct_ben.sort_index()
    combined = pd.concat([pct_all, pct_ben], axis=1)
    plt.figure(figsize=(max(36, len(combined.columns) * 0.85), 6))
    sns.heatmap(combined, annot=True, cmap='Greens', fmt='.0f', linewidths=0.4)
    plt.title('% de Aparicion de Herramientas y Beneficios (Perfil Completo)')
    plt.ylabel('Cluster')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/cluster_combined_heatmap.png')
    plt.close()

    # 12. Scatterplot Salario vs Rating
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='Rating (GPT)', y='avg_salary (GPT)',
                    hue=cluster_col, palette='viridis', alpha=0.7, s=60,
                    hue_order=cluster_order)
    plt.title('Segmentacion del Modelo: Salario vs Nota de la Empresa')
    plt.xlabel('Rating de Glassdoor')
    plt.ylabel('Salario Medio (EUR)')
    plt.legend(title=cluster_col)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/scatter_salary_rating.png')
    plt.close()

    # 13. Boxplot Salario vs Nº herramientas
    df['num_tools_requested'] = df_tools[present_all].sum(axis=1)
    plt.figure(figsize=(16, 6))
    sns.boxplot(data=df, x='num_tools_requested', y='avg_salary (GPT)',
                hue=cluster_col, palette='viridis', hue_order=cluster_order)
    plt.title('Impacto de la Exigencia Tecnica (No de herramientas) en el Salario por Cluster')
    plt.xlabel('Numero total de herramientas tecnologicas exigidas')
    plt.ylabel('Salario Medio (EUR)')
    plt.legend(title=cluster_col)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/boxplot_salary_vs_num_tools.png')
    plt.close()

    print(f"  -> Visualizaciones guardadas en '{output_dir}/'")
