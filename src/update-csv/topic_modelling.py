"""Módulo de análisis de tópicos mediante LDA (Latent Dirichlet Allocation).

Este script implementa dos análisis LDA independientes sobre las descripciones
de ofertas de empleo del dataset de Glassdoor:

1. Análisis de HERRAMIENTAS TECNOLÓGICAS: identifica los clusters de tecnologías
   más demandadas en el mercado laboral (lenguajes, cloud, BI, ML, etc.).

2. Análisis de BENEFICIOS LABORALES: identifica los tópicos de beneficios y
   ventajas para empleados más frecuentes en las ofertas (salud, formación,
   flexibilidad, etc.).

Para cada análisis se generan visualizaciones avanzadas: gráficos de distribución,
heatmaps, t-SNE, WordCloud, grafos de red (NetworkX) y mapas interactivos
(pyLDAvis).

Uso como módulo:
    from topic_modelling import run_tools_lda, run_benefits_lda
    run_tools_lda("data/JOBS_CON_HERRAMIENTAS_CORREGIDAS_TFIDF.csv")

Uso como script:
    python topic_modelling.py
"""

# packages to store and manipulate data
import pandas as pd
import numpy as np
import math
from collections import defaultdict

# plotting packages
import matplotlib.pyplot as plt
import seaborn as sns

# model building package
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.decomposition import LatentDirichletAllocation

# package to clean text
import re
from nltk.corpus import stopwords
import nltk

# paquetes de visualización avanzada
from sklearn.manifold import TSNE
from wordcloud import WordCloud
import networkx as nx
import pyLDAvis
import pyLDAvis.sklearn

# Descargar stopwords en español
nltk.download('stopwords', quiet=True)

# Diccionario de herramientas/tecnologías a buscar
herramientas_tech = {
    # Lenguajes de programación
    'python', 'r', 'java', 'scala', 'sql', 'javascript', 'c#', 'c++', 'php', 'ruby',
    'golang', 'rust', 'kotlin', 'swift', 'objective-c',

    # Bases de datos
    'postgresql', 'mysql', 'mongodb', 'cassandra', 'redis', 'elasticsearch',
    'dynamodb', 'oracle', 'sqlserver', 'sqlite', 'mariadb', 'hbase',

    # Big Data / Procesamiento
    'spark', 'hadoop', 'hive', 'pig', 'kafka', 'airflow', 'nifi', 'flink',
    'storm', 'beam', 'presto',

    # Cloud
    'aws', 'azure', 'gcp', 'google cloud', 'aws lambda', 'ec2', 's3',
    'cloudwatch', 'rds', 'elasticache', 'databricks', 'snowflake',

    # BI / Visualización
    'powerbi', 'power bi', 'tableau', 'looker', 'qlik', 'microstrategy',
    'grafana', 'kibana', 'splunk', 'superset',

    # Herramientas de datos
    'excel', 'powerpoint', 'word', 'sheets', 'drive', 'notion',

    # Machine Learning / Estadística
    'tensorflow', 'keras', 'pytorch', 'scikit-learn', 'sklearn', 'xgboost',
    'lightgbm', 'catboost', 'statsmodels', 'numpy', 'pandas', 'scipy',
    'matplotlib', 'seaborn', 'plotly', 'nltk', 'spacy',

    # Contenedores / Orquestación
    'docker', 'kubernetes', 'docker-compose', 'helm', 'openshift',

    # Control de versiones / CI-CD
    'git', 'github', 'gitlab', 'bitbucket', 'jenkins', 'gitlab-ci',
    'github actions', 'circleci', 'travis', 'gitlab-runner',

    # Otros
    'linux', 'windows', 'unix', 'bash', 'powershell', 'shell',
    'json', 'xml', 'yaml', 'rest', 'graphql', 'api',
    'etl', 'erp', 'crm', 'sap', 'salesforce'
}

# Diccionario de beneficios/ventajas para empleados (español e inglés)
beneficios_dict = {
    # Tiempo libre y descanso (Español)
    'vacaciones', 'permiso', 'días libres', 'día de descanso', 'flexible', 'flexibilidad',
    'teletrabajo', 'remoto', 'home office', 'presencial', 'híbrido',

    # Tiempo libre y descanso (Inglés)
    'vacation', 'vacations', 'leave', 'free days', 'day off', 'flexible', 'flexibility',
    'remote work', 'remote', 'work from home', 'on-site', 'hybrid',

    # Compensación económica (Español)
    'bonus', 'bonificación', 'retribución', 'plus', 'complemento',
    'incentivos', 'comisiones', 'gratificación', 'aguinaldo',

    # Compensación económica (Inglés)
    'bonus', 'bonuses', 'bonification', 'retribution', 'incentive', 'incentives',
    'commission', 'commissions', 'gratification', 'christmas bonus',

    # Alimentación y transporte (Español)
    'comida', 'almuerzo', 'ticket', 'restaurante', 'comedor', 'cafetería',
    'transporte', 'bono', 'gasolina', 'metro', 'autobús',

    # Alimentación y transporte (Inglés)
    'meal', 'meals', 'lunch', 'ticket', 'restaurant', 'cafeteria',
    'food allowance', 'transport', 'transportation', 'gas allowance', 'public transport',

    # Salud y bienestar (Español)
    'seguro', 'médico', 'medicina', 'dental', 'oftalmológico', 'salud',
    'gimnasio', 'fitness', 'bienestar', 'psicólogo', 'psicología',

    # Salud y bienestar (Inglés)
    'insurance', 'medical', 'health', 'dental', 'eye care', 'gym',
    'fitness', 'wellness', 'psychologist', 'mental health', 'health benefits',

    # Educación y desarrollo (Español)
    'formación', 'capacitación', 'curso', 'máster', 'posgrado', 'estudios',
    'aprendizaje', 'desarrollo profesional', 'becas', 'planes de carrera',

    # Educación y desarrollo (Inglés)
    'training', 'education', 'course', 'courses', 'master', 'postgraduate',
    'learning', 'professional development', 'scholarships', 'career development',
    'continuous learning', 'upskilling',

    # Descuentos y convenios (Español)
    'descuento', 'convenios', 'acuerdos', 'empresa', 'productos', 'servicios',

    # Descuentos y convenios (Inglés)
    'discount', 'discounts', 'agreements', 'partnerships', 'employee benefits',
    'company perks', 'perks',

    # Familia (Español)
    'maternidad', 'paternidad', 'familia', 'hijos', 'baja', 'guardería',

    # Familia (Inglés)
    'maternity', 'paternity', 'family', 'children', 'parental leave', 'daycare',
    'childcare',

    # Otro (Español)
    'plan de pensiones', 'jubilación', 'retiro', 'fondo', 'stock options', 'acciones',

    # Otro (Inglés)
    'pension plan', 'retirement', 'stock options', 'shares', 'equity',
    '401k', 'ira', 'savings plan'
}


# Función para limpiar texto
def limpiar_texto(texto):
    # Convertir a minúsculas
    texto = texto.lower()
    # Eliminar caracteres especiales y números
    texto = re.sub(r'[^a-záéíóúñ\s]', '', texto)
    return texto


def custom_tokenizer(text):
    # Patrón que captura términos con caracteres especiales propios de nombres técnicos
    # (c#, c++, docker-compose, scikit-learn, gitlab-ci, etc.)
    words = re.findall(r'[a-zA-Z][a-zA-Z0-9#\+\-\.]*', text)
    return [w.lower() for w in words if w.lower() in herramientas_tech]


def custom_tokenizer_beneficios(text):
    # Mismo patrón corregido: preservar caracteres especiales relevantes
    words = re.findall(r'[a-zA-Z][a-zA-Z0-9#\+\-\.]*(?:\s+[a-zA-Z][a-zA-Z0-9\-\.]*)*', text.lower())
    return [w.lower() for w in words if w.lower() in beneficios_dict]


def run_tools_lda(df_path: str, output_dir: str = "graphs/LDA_model") -> None:
    """Ejecuta el análisis LDA sobre herramientas tecnológicas de las ofertas de empleo.

    Lee el dataset de empleos, vectoriza las descripciones usando un vocabulario
    de herramientas tecnológicas (lenguajes, cloud, BI, ML, etc.) y entrena un
    modelo LDA buscando el número óptimo de tópicos entre 2 y 10. Genera
    visualizaciones avanzadas: gráficos 2x2, ranking de herramientas, t-SNE,
    WordCloud, grafo NetworkX y mapa interactivo pyLDAvis.

    Args:
        df_path: Ruta al CSV con la columna 'Description' que contiene las
                 descripciones de las ofertas de empleo.
        output_dir: Directorio de salida donde se guardarán las imágenes y
                    el HTML interactivo. Se crea automáticamente si no existe.

    Returns:
        None. Los resultados se guardan en disco en output_dir.
    """
    import os
    os.makedirs(output_dir, exist_ok=True)

    stop_words = set(stopwords.words('spanish'))

    df = pd.read_csv(df_path, encoding='utf-8')
    df.columns = df.columns.str.strip()

    # Extraer solo las descripciones
    descripciones = df['Description'].dropna().astype(str)

    # Limpiar descripciones (para análisis de beneficios que usan palabras comunes)
    descripciones_limpias = descripciones.apply(limpiar_texto)  # noqa: F841 (usado en run_benefits_lda si se llama juntos)

    # Para herramientas técnicas usamos solo lowercase sin limpiar caracteres especiales,
    # ya que herramientas como c#, c++, docker-compose o scikit-learn los necesitan.
    descripciones_para_tools = descripciones.str.lower()

    # Crear vectorizador enfocado en herramientas técnicas
    vectorizer = CountVectorizer(
        max_features=100,
        stop_words=list(stop_words),
        min_df=2,  # min_df=1 incluía términos de un solo documento (ruido)
        max_df=0.9,
        tokenizer=custom_tokenizer
    )

    # Crear matriz documento-término usando texto con caracteres especiales preservados
    doc_term_matrix = vectorizer.fit_transform(descripciones_para_tools)

    # Iterar sobre diferentes números de tópicos para encontrar el más coherente
    print("Buscando el número óptimo de tópicos para HERRAMIENTAS (iterando de 2 a 10)...\n")
    mejor_num_topics = 2
    mejor_coherencia = -float('inf')
    mejor_lda_model = None

    for n_topics in range(2, 11):
        lda_temp = LatentDirichletAllocation(
            n_components=n_topics,
            random_state=42,
            max_iter=50,  # aumentado de 20 para garantizar convergencia, especialmente con más tópicos
            learning_method='online'
        )
        lda_temp.fit(doc_term_matrix)

        # Calcular una pseudo-coherencia basada en la varianza de los pesos de las palabras top
        # y penalizar la superposición de palabras entre tópicos para asegurar "sentido en el mercado"
        coherencias = []
        top_words_sets = []
        for topic in lda_temp.components_:
            top_words_idx = topic.argsort()[-10:]
            coherencias.append(np.std(topic[top_words_idx]))
            top_words_sets.append(set(top_words_idx))

        # Penalización por superposición normalizada por número de pares.
        # Con la penalización absoluta anterior (overlap * 0.5), añadir más tópicos
        # acumulaba más pares y penalizaba artificialmente, sesgando la selección a 2 tópicos.
        overlap = 0
        for i in range(len(top_words_sets)):
            for j in range(i + 1, len(top_words_sets)):
                overlap += len(top_words_sets[i].intersection(top_words_sets[j]))

        n_pairs = max(n_topics * (n_topics - 1) / 2, 1)
        avg_overlap_per_par = overlap / n_pairs  # overlap promedio por par de tópicos

        avg_coherencia = np.mean(coherencias)
        score_final = avg_coherencia - (avg_overlap_per_par * 0.5)  # penalización justa e independiente del nº de tópicos

        print(f"Probando con {n_topics} tópicos -> Score: {score_final:.4f} (Coherencia: {avg_coherencia:.4f}, Overlap/par: {avg_overlap_per_par:.2f})")

        if score_final > mejor_coherencia:
            mejor_coherencia = score_final
            mejor_num_topics = n_topics
            mejor_lda_model = lda_temp

    num_topics = mejor_num_topics
    lda_model = mejor_lda_model
    print(f"\n=> Seleccionado modelo óptimo con {num_topics} tópicos para HERRAMIENTAS.\n")

    # Obtener palabras para cada tópico
    feature_names = np.array(vectorizer.get_feature_names_out())
    n_top_words = 15

    print("=" * 80)
    print(f"TÓPICOS ENCONTRADOS (LDA con {num_topics} tópicos)")
    print("=" * 80)

    for topic_idx, topic in enumerate(lda_model.components_):
        top_words_idx = topic.argsort()[-n_top_words:][::-1]
        top_words = feature_names[top_words_idx]
        weights = topic[top_words_idx]

        print(f"\nTÓPICO {topic_idx + 1}:")
        print("-" * 80)
        for word, weight in zip(top_words, weights):
            print(f"  {word:20s} (peso: {weight:.4f})")

    # Visualizar distribución de tópicos en documentos
    doc_topic_dist = lda_model.transform(doc_term_matrix)

    # Crear figura con subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Análisis de Tópicos (LDA) - Descripciones de Empleos', fontsize=16, fontweight='bold')

    # Gráfico 1: Distribución promedio de tópicos
    ax1 = axes[0, 0]
    avg_topic_dist = doc_topic_dist.mean(axis=0)
    ax1.bar(range(num_topics), avg_topic_dist, color='steelblue')
    ax1.set_xlabel('Tópico')
    ax1.set_ylabel('Distribución Promedio')
    ax1.set_title('Distribución Promedio de Tópicos')
    ax1.set_xticks(range(num_topics))

    # Crear etiquetas con las top 3 palabras para cada tópico de herramientas
    topic_labels_tools = []
    for i, topic in enumerate(lda_model.components_):
        top_words_idx = topic.argsort()[-3:][::-1]
        top_words = feature_names[top_words_idx]
        label = f'T{i+1}\n({", ".join(top_words)})'
        topic_labels_tools.append(label)

    ax1.set_xticklabels(topic_labels_tools, rotation=45, ha='right', fontsize=9)
    # Adjust bottom margin to make room for rotated labels
    plt.subplots_adjust(bottom=0.2)

    # Gráfico 2: Heatmap de palabras por tópico
    ax2 = axes[0, 1]
    top_indices = []
    for topic in lda_model.components_:
        top_indices.append(topic.argsort()[-5:][::-1])

    topic_term_matrix = lda_model.components_[:, np.unique(np.concatenate(top_indices))]
    sns.heatmap(topic_term_matrix, cmap='YlOrRd', ax=ax2, cbar_kws={'label': 'Peso'})
    ax2.set_xlabel('Términos')
    ax2.set_ylabel('Tópicos')
    ax2.set_title('Heatmap de Pesos: Tópicos vs Términos')
    ax2.set_yticklabels([f'T{i+1}' for i in range(num_topics)], rotation=0)

    # Gráfico 3: Top palabras del tópico más dominante
    ax3 = axes[1, 0]
    top_topic_idx = avg_topic_dist.argmax()
    top_topic_words = lda_model.components_[top_topic_idx].argsort()[-10:][::-1]
    words = feature_names[top_topic_words]
    weights = lda_model.components_[top_topic_idx][top_topic_words]
    ax3.barh(words, weights, color='coral')
    ax3.set_xlabel('Peso')
    ax3.set_title(f'Top 10 Palabras - Tópico Dominante (T{top_topic_idx+1})')

    # Gráfico 4: Coherencia de tópicos
    ax4 = axes[1, 1]
    coherence_scores = []
    for i, topic in enumerate(lda_model.components_):
        top_words = topic.argsort()[-10:]
        coherence_scores.append(np.std(topic[top_words]))

    ax4.plot(range(num_topics), coherence_scores, marker='o', color='green', linewidth=2, markersize=8)
    ax4.set_xlabel('Tópico')
    ax4.set_ylabel('Coherencia (Varianza de Top Words)')
    ax4.set_title('Coherencia de Tópicos')
    ax4.set_xticks(range(num_topics))
    ax4.set_xticklabels([f'T{i+1}' for i in range(num_topics)])
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(f'{output_dir}/lda_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()

    print("\n" + "=" * 80)
    print("Análisis completado. Gráfico guardado como 'lda_analysis.png'")
    print("=" * 80)

    # ANÁLISIS ADICIONAL: Ranking de herramientas BASADO EN LDA
    print("\n\n" + "=" * 80)
    print("RANKING GLOBAL DE HERRAMIENTAS (Basado en LDA)")
    print("=" * 80)

    # Extraer ranking de herramientas desde LDA
    herramientas_ranking = {}

    for topic_idx, topic in enumerate(lda_model.components_):
        top_words_idx = topic.argsort()[-n_top_words:][::-1]
        top_words = feature_names[top_words_idx]
        weights = topic[top_words_idx]

        # Agregar al ranking global ponderado
        for word, weight in zip(top_words, weights):
            if word not in herramientas_ranking:
                herramientas_ranking[word] = 0
            herramientas_ranking[word] += weight

    # Ordenar herramientas por peso acumulado del LDA
    herramientas_ordenadas_lda = sorted(herramientas_ranking.items(), key=lambda x: x[1], reverse=True)

    print(f"\nTotal de herramientas únicas encontradas: {len(herramientas_ordenadas_lda)}\n")
    print("TOP 30 HERRAMIENTAS SEGÚN LDA:\n")
    for i, (herramienta, peso) in enumerate(herramientas_ordenadas_lda[:30], 1):
        print(f"{i:2d}. {herramienta:20s} - peso LDA: {peso:8.4f}")

    # Gráfico de herramientas más comunes (basado en LDA)
    if len(herramientas_ordenadas_lda) > 0:
        top_herramientas = herramientas_ordenadas_lda[:15]
        herr_nombres, herr_pesos = zip(*top_herramientas)

        fig, ax = plt.subplots(figsize=(12, 8))
        ax.barh(herr_nombres, herr_pesos, color='#2ecc71')
        ax.set_xlabel('Peso LDA', fontsize=12, fontweight='bold')
        ax.set_ylabel('Herramientas/Tecnologías', fontsize=12, fontweight='bold')
        ax.set_title('Top 15 Herramientas/Tecnologías - Ranking Basado en Pesos LDA',
                     fontsize=14, fontweight='bold')
        ax.invert_yaxis()

        for i, (nombre, peso) in enumerate(top_herramientas):
            ax.text(peso + 0.005, i, f'{peso:.4f}', va='center', fontweight='bold', fontsize=9)

        plt.tight_layout()
        plt.savefig('herramientas_lda_ranking.png', dpi=300, bbox_inches='tight')
        plt.show()

        print("\nGráfico de herramientas (LDA) guardado como 'herramientas_lda_ranking.png'")

    # ============================================================================
    # NUEVAS VISUALIZACIONES: T-SNE, WordCloud, NetworkX y pyLDAvis (Herramientas)
    # ============================================================================

    print("\n" + "=" * 80)
    print("GENERANDO VISUALIZACIONES AVANZADAS PARA HERRAMIENTAS...")
    print("=" * 80)

    # 1. t-SNE (Mapa de agrupciones 2D)
    print("1. Mapas de Agrupaciones 2D (t-SNE)...")
    tsne_model = TSNE(n_components=2, verbose=0, random_state=42, init='pca')
    tsne_lda = tsne_model.fit_transform(doc_topic_dist)
    dominant_topic = np.argmax(doc_topic_dist, axis=1)

    plt.figure(figsize=(12, 8))
    scatter = plt.scatter(tsne_lda[:, 0], tsne_lda[:, 1], c=dominant_topic, cmap='tab10', alpha=0.6, s=15)
    plt.legend(handles=scatter.legend_elements()[0], labels=[f'Tópico {i+1}' for i in range(num_topics)], title="Tópicos", loc="best")
    plt.title('T-SNE: Agrupación de Ofertas de Empleo según Tópicos de Herramientas', fontsize=14, fontweight='bold')
    plt.xlabel('Dimensión 1 (t-SNE)')
    plt.ylabel('Dimensión 2 (t-SNE)')
    plt.savefig(f'{output_dir}/tsne_herramientas.png', dpi=300, bbox_inches='tight')
    plt.close()

    # 2. WordCloud (Nubes de palabras)
    print("2. Generando Nubes de Palabras (WordCloud)...")
    num_filas_wc = (num_topics + 1) // 2
    fig, axes = plt.subplots(num_filas_wc, 2, figsize=(15, 6 * num_filas_wc))
    axes = axes.flatten() if num_topics > 1 else [axes]

    for i in range(num_topics):
        topic_words = dict(zip(feature_names, lda_model.components_[i]))
        wc = WordCloud(width=800, height=400, background_color='white', colormap='viridis', max_words=50).generate_from_frequencies(topic_words)
        axes[i].imshow(wc, interpolation='bilinear')
        axes[i].set_title(f'Tópico {i+1}', fontsize=14, fontweight='bold')
        axes[i].axis('off')

    # Ocultar ejes sobrantes
    for j in range(num_topics, len(axes)):
        axes[j].axis('off')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/wordcloud_herramientas.png', dpi=300, bbox_inches='tight')
    plt.close()

    # 3. Grafo de red (NetworkX)
    print("3. Generando Grafo de Red (NetworkX)...")

    # Paleta de colores para los tópicos
    TOPIC_PALETTE = [
        '#E74C3C', '#3498DB', '#2ECC71', '#9B59B6',
        '#F39C12', '#1ABC9C', '#E91E63', '#FF5722', '#607D8B', '#795548'
    ]
    TOP_N_WORDS = 7  # palabras por tópico para no saturar

    G = nx.Graph()
    topic_nodes = []
    word_nodes_set = set()

    for i, topic in enumerate(lda_model.components_):
        top_words_idx = topic.argsort()[-TOP_N_WORDS:][::-1]
        topic_node = f"Tópico {i+1}"
        topic_color = TOPIC_PALETTE[i % len(TOPIC_PALETTE)]
        G.add_node(topic_node, tipo="topic", color=topic_color, topic_idx=i)
        topic_nodes.append(topic_node)

        for word_idx in top_words_idx:
            word = feature_names[word_idx]
            peso = topic[word_idx]
            word_nodes_set.add(word)
            if not G.has_node(word):
                G.add_node(word, tipo="word")
            G.add_edge(topic_node, word, weight=peso, topic_color=topic_color, topic_idx=i)

    # Calcular importancia de cada palabra (suma de pesos de sus aristas)
    word_importance = {}
    for word in word_nodes_set:
        total = sum(data['weight'] for _, _, data in G.edges(word, data=True))
        word_importance[word] = total

    # Posicionamiento: tópicos en círculo exterior, herramientas agrupadas alrededor de su tópico dominante

    # Centro y radio del círculo de tópicos
    radius_topics = 2.5
    pos = {}

    angle_step = 2 * math.pi / num_topics
    for i, t_node in enumerate(topic_nodes):
        angle = i * angle_step - math.pi / 2
        pos[t_node] = np.array([radius_topics * math.cos(angle), radius_topics * math.sin(angle)])

    # Posicionar cada herramienta cerca de su tópico dominante con dispersión
    radius_words = 1.2
    np.random.seed(42)
    word_to_dominant_topic = {}
    for word in word_nodes_set:
        edges_w = [(data['topic_idx'], data['weight']) for _, _, data in G.edges(word, data=True) if 'topic_idx' in data]
        dominant_idx = max(edges_w, key=lambda x: x[1])[0]
        word_to_dominant_topic[word] = dominant_idx

    # Agrupar palabras por tópico dominante y distribuirlas en abanico
    topic_word_groups = defaultdict(list)
    for word, t_idx in word_to_dominant_topic.items():
        topic_word_groups[t_idx].append(word)

    for t_idx, words_in_group in topic_word_groups.items():
        t_node = topic_nodes[t_idx]
        t_angle = t_idx * angle_step - math.pi / 2
        fan_spread = math.pi * 0.5
        n = len(words_in_group)
        for j, word in enumerate(words_in_group):
            if n == 1:
                w_angle = t_angle
            else:
                w_angle = t_angle - fan_spread / 2 + j * fan_spread / (n - 1)
            r = radius_words + np.random.uniform(-0.15, 0.15)
            t_pos = pos[t_node]
            pos[word] = t_pos + np.array([r * math.cos(w_angle), r * math.sin(w_angle)])

    # --- Figura ---
    fig, ax = plt.subplots(figsize=(18, 14))
    fig.patch.set_facecolor('#0F1117')
    ax.set_facecolor('#0F1117')

    # Dibujar aristas con color del tópico y grosor según peso
    all_edges = list(G.edges(data=True))
    max_weight = max(d['weight'] for _, _, d in all_edges) if all_edges else 1

    for u, v, data in all_edges:
        if 'topic_color' not in data:
            continue
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        norm_w = data['weight'] / max_weight
        lw = 0.8 + norm_w * 4.0
        alpha = 0.25 + norm_w * 0.55
        ax.plot([x0, x1], [y0, y1], color=data['topic_color'], linewidth=lw, alpha=alpha, zorder=1)

    # Dibujar nodos de herramientas
    word_list = list(word_nodes_set)
    max_importance = max(word_importance.values()) if word_importance else 1
    for word in word_list:
        x, y = pos[word]
        norm_imp = word_importance[word] / max_importance
        size = 120 + norm_imp * 350
        dominant_t = word_to_dominant_topic[word]
        color = TOPIC_PALETTE[dominant_t % len(TOPIC_PALETTE)]
        ax.scatter(x, y, s=size, c=color, alpha=0.85, edgecolors='white', linewidths=0.6, zorder=3)
        ax.text(x, y - 0.18, word, ha='center', va='top', fontsize=7.5, color='white',
                fontweight='bold', zorder=4,
                bbox=dict(boxstyle='round,pad=0.15', facecolor='#0F1117', alpha=0.5, linewidth=0))

    # Dibujar nodos de tópicos (encima de todo)
    for i, t_node in enumerate(topic_nodes):
        x, y = pos[t_node]
        color = TOPIC_PALETTE[i % len(TOPIC_PALETTE)]
        ax.scatter(x, y, s=1800, c=color, edgecolors='white', linewidths=2.0, zorder=5)
        ax.text(x, y, t_node, ha='center', va='center', fontsize=9, color='white',
                fontweight='bold', zorder=6)
        # Anotar las top 3 palabras del tópico como subtítulo
        top3_idx = lda_model.components_[i].argsort()[-3:][::-1]
        top3_str = ', '.join(feature_names[top3_idx])
        ax.text(x, y - 0.38, f'({top3_str})', ha='center', va='top', fontsize=6.5,
                color=color, style='italic', zorder=6)

    # Leyenda de tópicos
    legend_handles = [
        plt.scatter([], [], s=200, c=TOPIC_PALETTE[i % len(TOPIC_PALETTE)],
                    edgecolors='white', linewidths=1, label=f'Tópico {i+1}')
        for i in range(num_topics)
    ]
    legend = ax.legend(
        handles=legend_handles, title='Tópicos LDA',
        loc='lower left', framealpha=0.2, facecolor='#1a1d27',
        edgecolor='white', labelcolor='white', fontsize=9, title_fontsize=10
    )
    legend.get_title().set_color('white')

    ax.set_title('Red de Tópicos y Herramientas Tecnológicas', fontsize=18,
                 fontweight='bold', color='white', pad=20)
    ax.axis('off')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/network_herramientas.png', dpi=300, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close()

    # 4. pyLDAvis (Mapa Interactivo)
    print("4. Generando Mapa Interactivo (pyLDAvis)...")
    try:
        # pyLDAvis llama internamente a get_feature_names(), eliminado en sklearn moderno.
        # Se añade el alias para mantener compatibilidad sin modificar la librería.
        vectorizer.get_feature_names = vectorizer.get_feature_names_out
        panel = pyLDAvis.sklearn.prepare(lda_model, doc_term_matrix, vectorizer, mds='mmds')
        pyLDAvis.save_html(panel, f'{output_dir}/pyldavis_herramientas.html')
        print(f"   -> Mapa interactivo guardado como '{output_dir}/pyldavis_herramientas.html'")
    except Exception as e:
        print(f"   -> Advertencia: No se pudo generar pyLDAvis. Error: {str(e)}")

    print("\nTodas las visualizaciones gráficas de herramientas han sido completadas.")
    print("\n" + "=" * 80)


def run_benefits_lda(df_path: str, output_dir: str = "graphs/LDA_model") -> None:
    """Ejecuta el análisis LDA sobre beneficios laborales de las ofertas de empleo.

    Lee el dataset de empleos, vectoriza las descripciones usando un vocabulario
    de beneficios y ventajas para empleados (salud, formación, flexibilidad,
    familia, etc.) y entrena un modelo LDA buscando el número óptimo de tópicos
    entre 2 y 8. Genera visualizaciones: gráficos 2x2, ranking de beneficios,
    t-SNE, WordCloud y mapa interactivo pyLDAvis.

    Args:
        df_path: Ruta al CSV con la columna 'Description' que contiene las
                 descripciones de las ofertas de empleo.
        output_dir: Directorio de salida donde se guardarán las imágenes y
                    el HTML interactivo. Se crea automáticamente si no existe.

    Returns:
        None. Los resultados se guardan en disco en output_dir.
    """
    import os
    os.makedirs(output_dir, exist_ok=True)

    stop_words = set(stopwords.words('spanish'))

    df = pd.read_csv(df_path, encoding='utf-8')
    df.columns = df.columns.str.strip()

    descripciones = df['Description'].dropna().astype(str)

    print("\n\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 15 + "ANÁLISIS LDA DE BENEFICIOS Y VENTAJAS LABORALES" + " " * 18 + "║")
    print("╚" + "=" * 78 + "╝")

    # Crear vectorizador para beneficios con LDA
    vectorizer_beneficios = CountVectorizer(
        max_features=50,
        stop_words=list(stop_words),
        min_df=2,  # min_df=1 incluía términos de un solo documento (ruido)
        max_df=0.9,
        tokenizer=custom_tokenizer_beneficios
    )

    # Crear matriz documento-término para beneficios
    doc_term_matrix_beneficios = vectorizer_beneficios.fit_transform(descripciones)

    # Iterar sobre diferentes números de tópicos para encontrar el más coherente
    print("Buscando el número óptimo de tópicos para BENEFICIOS (iterando de 2 a 8)...\n")
    mejor_num_topics_ben = 2
    mejor_coherencia_ben = -float('inf')
    mejor_lda_beneficios = None

    for n_topics in range(2, 9):
        lda_temp = LatentDirichletAllocation(
            n_components=n_topics,
            random_state=42,
            max_iter=50,  # aumentado de 20 para garantizar convergencia
            learning_method='online'
        )
        lda_temp.fit(doc_term_matrix_beneficios)

        coherencias = []
        top_words_sets = []
        for topic in lda_temp.components_:
            top_words_idx = topic.argsort()[-10:]
            coherencias.append(np.std(topic[top_words_idx]))
            top_words_sets.append(set(top_words_idx))

        overlap = 0
        for i in range(len(top_words_sets)):
            for j in range(i + 1, len(top_words_sets)):
                overlap += len(top_words_sets[i].intersection(top_words_sets[j]))

        # Penalización normalizada por número de pares (corrige sesgo hacia menos tópicos)
        n_pairs = max(n_topics * (n_topics - 1) / 2, 1)
        avg_overlap_per_par = overlap / n_pairs

        avg_coherencia = np.mean(coherencias)
        score_final = avg_coherencia - (avg_overlap_per_par * 0.5)

        print(f"Probando con {n_topics} tópicos -> Score: {score_final:.4f} (Coherencia: {avg_coherencia:.4f}, Overlap/par: {avg_overlap_per_par:.2f})")

        if score_final > mejor_coherencia_ben:
            mejor_coherencia_ben = score_final
            mejor_num_topics_ben = n_topics
            mejor_lda_beneficios = lda_temp

    num_topics_beneficios = mejor_num_topics_ben
    lda_beneficios = mejor_lda_beneficios
    print(f"\n=> Seleccionado modelo óptimo con {num_topics_beneficios} tópicos para BENEFICIOS.\n")

    # Obtener palabras para cada tópico de beneficios
    feature_names_beneficios = np.array(vectorizer_beneficios.get_feature_names_out())
    n_top_words_beneficios = 12

    print("=" * 80)
    print(f"TÓPICOS DE BENEFICIOS ENCONTRADOS (LDA con {num_topics_beneficios} tópicos)")
    print("=" * 80)

    # Extraer ranking de beneficios desde LDA
    beneficios_ranking = {}

    for topic_idx, topic in enumerate(lda_beneficios.components_):
        top_words_idx = topic.argsort()[-n_top_words_beneficios:][::-1]
        top_words = feature_names_beneficios[top_words_idx]
        weights = topic[top_words_idx]

        print(f"\nTÓPICO {topic_idx + 1}:")
        print("-" * 80)
        for word, weight in zip(top_words, weights):
            print(f"  {word:25s} (peso: {weight:.4f})")
            # Agregar al ranking global ponderado
            if word not in beneficios_ranking:
                beneficios_ranking[word] = 0
            beneficios_ranking[word] += weight

    # Ordenar beneficios por peso acumulado del LDA
    beneficios_ordenados_lda = sorted(beneficios_ranking.items(), key=lambda x: x[1], reverse=True)

    print("\n" + "=" * 80)
    print("RANKING GLOBAL DE BENEFICIOS (Basado en LDA)\n")
    print("TOP 25 BENEFICIOS SEGÚN LDA:\n")
    for i, (beneficio, peso) in enumerate(beneficios_ordenados_lda[:25], 1):
        print(f"{i:2d}. {beneficio:30s} - peso LDA: {peso:8.4f}")

    # Visualizar distribución de tópicos de beneficios
    doc_topic_dist_beneficios = lda_beneficios.transform(doc_term_matrix_beneficios)

    # Crear figura con subplots para beneficios
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Análisis LDA de Beneficios Laborales', fontsize=16, fontweight='bold')

    # Gráfico 1: Distribución promedio de tópicos de beneficios
    ax1 = axes[0, 0]
    avg_topic_dist_ben = doc_topic_dist_beneficios.mean(axis=0)
    colors_beneficios = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#9B59B6', '#3498DB', '#F1C40F', '#E74C3C'][:num_topics_beneficios]
    ax1.bar(range(num_topics_beneficios), avg_topic_dist_ben, color=colors_beneficios)
    ax1.set_ylabel('Distribución Promedio', fontsize=11, fontweight='bold')
    ax1.set_title('Distribución de Tópicos de Beneficios')
    ax1.set_xticks(range(num_topics_beneficios))

    # Crear etiquetas con las top 3 palabras para cada tópico de beneficios
    topic_labels_benefits = []
    for i, topic in enumerate(lda_beneficios.components_):
        top_words_idx = topic.argsort()[-3:][::-1]
        top_words = feature_names_beneficios[top_words_idx]
        label = f'T{i+1}\n({", ".join(top_words)})'
        topic_labels_benefits.append(label)

    ax1.set_xticklabels(topic_labels_benefits, rotation=45, ha='right', fontsize=9)
    # Adjust bottom margin to make room for rotated labels
    plt.subplots_adjust(bottom=0.2)

    # Gráfico 2: Heatmap de beneficios por tópico
    ax2 = axes[0, 1]
    top_indices_ben = []
    for topic in lda_beneficios.components_:
        top_indices_ben.append(topic.argsort()[-5:][::-1])

    topic_term_matrix_ben = lda_beneficios.components_[:, np.unique(np.concatenate(top_indices_ben))]
    sns.heatmap(topic_term_matrix_ben, cmap='YlGnBu', ax=ax2, cbar_kws={'label': 'Peso'})
    ax2.set_xlabel('Beneficios')
    ax2.set_ylabel('Tópicos')
    ax2.set_title('Heatmap de Pesos: Tópicos vs Beneficios')
    ax2.set_yticklabels([f'T{i+1}' for i in range(num_topics_beneficios)], rotation=0)

    # Gráfico 3: Top beneficios del ranking LDA
    ax3 = axes[1, 0]
    top_15_beneficios = beneficios_ordenados_lda[:15]
    ben_nombres, ben_pesos = zip(*top_15_beneficios)
    ax3.barh(ben_nombres, ben_pesos, color='#2ecc71')
    ax3.set_xlabel('Peso LDA', fontsize=11, fontweight='bold')
    ax3.set_title('Top 15 Beneficios - Ranking Basado en Pesos LDA')
    ax3.invert_yaxis()

    # Gráfico 4: Coherencia de tópicos de beneficios
    ax4 = axes[1, 1]
    coherence_scores_ben = []
    for i, topic in enumerate(lda_beneficios.components_):
        top_words = topic.argsort()[-10:]
        coherence_scores_ben.append(np.std(topic[top_words]))

    ax4.plot(range(num_topics_beneficios), coherence_scores_ben, marker='o', color='#FF6B6B', linewidth=2, markersize=8)
    ax4.set_xlabel('Tópico', fontweight='bold')
    ax4.set_ylabel('Coherencia (Varianza)', fontweight='bold')
    ax4.set_title('Coherencia de Tópicos de Beneficios')
    ax4.set_xticks(range(num_topics_beneficios))
    ax4.set_xticklabels([f'T{i+1}' for i in range(num_topics_beneficios)])
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('lda_beneficios_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()

    print("\nAnálisis LDA de beneficios guardado como 'lda_beneficios_analysis.png'")
    print("=" * 80)

    # Gráfico separado de beneficios según peso LDA
    if len(beneficios_ordenados_lda) > 0:
        top_beneficios_lda = beneficios_ordenados_lda[:15]
        ben_nombres_sep, ben_pesos_sep = zip(*top_beneficios_lda)

        fig, ax = plt.subplots(figsize=(12, 8))
        ax.barh(ben_nombres_sep, ben_pesos_sep, color='#FF6B6B')
        ax.set_xlabel('Peso LDA', fontsize=12, fontweight='bold')
        ax.set_ylabel('Beneficios/Ventajas', fontsize=12, fontweight='bold')
        ax.set_title('Top 15 Beneficios - Ranking Basado en Pesos LDA',
                     fontsize=14, fontweight='bold')
        ax.invert_yaxis()

        for i, (nombre, peso) in enumerate(top_beneficios_lda):
            ax.text(peso + 0.005, i, f'{peso:.4f}', va='center', fontweight='bold', fontsize=9)

        plt.tight_layout()
        plt.savefig('beneficios_lda_ranking.png', dpi=300, bbox_inches='tight')
        plt.show()

        print("\nGráfico de beneficios (LDA) guardado como 'beneficios_lda_ranking.png'")

    # ============================================================================
    # NUEVAS VISUALIZACIONES: T-SNE, WordCloud, NetworkX y pyLDAvis (Beneficios)
    # ============================================================================

    print("\n" + "=" * 80)
    print("GENERANDO VISUALIZACIONES AVANZADAS PARA BENEFICIOS...")
    print("=" * 80)

    # 1. t-SNE
    print("1. Mapas de Agrupaciones 2D (t-SNE)...")
    tsne_model = TSNE(n_components=2, verbose=0, random_state=42, init='pca')
    tsne_ben = tsne_model.fit_transform(doc_topic_dist_beneficios)
    dominant_topic_ben = np.argmax(doc_topic_dist_beneficios, axis=1)

    plt.figure(figsize=(12, 8))
    scatter_ben = plt.scatter(tsne_ben[:, 0], tsne_ben[:, 1], c=dominant_topic_ben, cmap='tab10', alpha=0.6, s=15)
    plt.legend(handles=scatter_ben.legend_elements()[0], labels=[f'Tópico {i+1}' for i in range(num_topics_beneficios)], title="Tópicos", loc="best")
    plt.title('T-SNE: Agrupación de Ofertas de Empleo según Tópicos de Beneficios', fontsize=14, fontweight='bold')
    plt.xlabel('Dimensión 1 (t-SNE)')
    plt.ylabel('Dimensión 2 (t-SNE)')
    plt.savefig('tsne_beneficios.png', dpi=300, bbox_inches='tight')
    plt.close()

    # 2. WordCloud
    print("2. Generando Nubes de Palabras (WordCloud)...")
    num_filas_wc_ben = (num_topics_beneficios + 1) // 2
    fig, axes = plt.subplots(num_filas_wc_ben, 2, figsize=(15, 6 * num_filas_wc_ben))
    axes = axes.flatten() if num_topics_beneficios > 1 else [axes]

    for i in range(num_topics_beneficios):
        topic_words = dict(zip(feature_names_beneficios, lda_beneficios.components_[i]))
        wc = WordCloud(width=800, height=400, background_color='white', colormap='magma', max_words=50).generate_from_frequencies(topic_words)
        axes[i].imshow(wc, interpolation='bilinear')
        axes[i].set_title(f'Tópico {i+1}', fontsize=14, fontweight='bold')
        axes[i].axis('off')

    for j in range(num_topics_beneficios, len(axes)):
        axes[j].axis('off')

    plt.tight_layout()
    plt.savefig('wordcloud_beneficios.png', dpi=300, bbox_inches='tight')
    plt.close()

    # 3. pyLDAvis
    print("3. Generando Mapa Interactivo (pyLDAvis)...")
    try:
        # Mismo alias de compatibilidad que en el bloque de herramientas
        vectorizer_beneficios.get_feature_names = vectorizer_beneficios.get_feature_names_out
        panel_ben = pyLDAvis.sklearn.prepare(lda_beneficios, doc_term_matrix_beneficios, vectorizer_beneficios, mds='mmds')
        pyLDAvis.save_html(panel_ben, 'pyldavis_beneficios.html')
        print("   -> Mapa interactivo guardado como 'pyldavis_beneficios.html'")
    except Exception as e:
        print(f"   -> Advertencia: No se pudo generar pyLDAvis para Beneficios. Error: {str(e)}")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    import os
    df_path = "data/JOBS_CON_HERRAMIENTAS_CORREGIDAS_TFIDF.csv"
    if not os.path.exists(df_path):
        df_path = "../../data/JOBS_CON_HERRAMIENTAS_CORREGIDAS_TFIDF.csv"
    run_tools_lda(df_path)
