# packages to store and manipulate data
import pandas as pd
import numpy as np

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

# Descargar stopwords en español
nltk.download('stopwords', quiet=True)

df = pd.read_csv("scrap/data_analyst_jobs_spain_12_12_2025.csv")

# Extraer solo las descripciones
descripciones = df['description'].dropna().astype(str)

# Obtener stopwords en español
stop_words = set(stopwords.words('spanish'))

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

# Función para limpiar texto
def limpiar_texto(texto):
    # Convertir a minúsculas
    texto = texto.lower()
    # Eliminar caracteres especiales y números
    texto = re.sub(r'[^a-záéíóúñ\s]', '', texto)
    return texto

# Limpiar descripciones
descripciones_limpias = descripciones.apply(limpiar_texto)

# Crear vectorizador enfocado en herramientas técnicas
def custom_tokenizer(text):
    words = re.findall(r'\b\w+(?:-\w+)*\b', text)
    return [w.lower() for w in words if w.lower() in herramientas_tech]

vectorizer = CountVectorizer(
    max_features=100,
    stop_words=list(stop_words),
    min_df=1,
    max_df=0.9,
    tokenizer=custom_tokenizer
)

# Crear matriz documento-término
doc_term_matrix = vectorizer.fit_transform(descripciones_limpias)

# Número de tópicos a descubrir
num_topics = 5

# Aplicar LDA
print("Aplicando LDA (Latent Dirichlet Allocation) enfocado en HERRAMIENTAS/TECNOLOGÍAS...\n")
lda_model = LatentDirichletAllocation(
    n_components=num_topics,
    random_state=42,
    max_iter=20,
    learning_method='online'
)

lda_model.fit(doc_term_matrix)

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
ax1.set_xticklabels([f'T{i+1}' for i in range(num_topics)])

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
plt.savefig('lda_analysis.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n" + "=" * 80)
print("✓ Análisis completado. Gráfico guardado como 'lda_analysis.png'")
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
    
    print("\n✓ Gráfico de herramientas (LDA) guardado como 'herramientas_lda_ranking.png'")

print("\n" + "=" * 80)


# ============================================================================
# ANÁLISIS 2: BENEFICIOS Y VENTAJAS PARA EMPLEADOS (CON LDA)
# ============================================================================

print("\n\n")
print("╔" + "=" * 78 + "╗")
print("║" + " " * 15 + "ANÁLISIS LDA DE BENEFICIOS Y VENTAJAS LABORALES" + " " * 18 + "║")
print("╚" + "=" * 78 + "╝")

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

# Función para limpiar y tokenizar beneficios
def custom_tokenizer_beneficios(text):
    words = re.findall(r'\b\w+(?:\s+\w+)*\b', text.lower())
    return [w.lower() for w in words if w.lower() in beneficios_dict]

# Crear vectorizador para beneficios con LDA
vectorizer_beneficios = CountVectorizer(
    max_features=50,
    stop_words=list(stop_words),
    min_df=1,
    max_df=0.9,
    tokenizer=custom_tokenizer_beneficios
)

# Crear matriz documento-término para beneficios
doc_term_matrix_beneficios = vectorizer_beneficios.fit_transform(descripciones)

# Número de tópicos de beneficios
num_topics_beneficios = 4

# Aplicar LDA para beneficios
print(f"Aplicando LDA (Latent Dirichlet Allocation) para beneficios...\n")
lda_beneficios = LatentDirichletAllocation(
    n_components=num_topics_beneficios,
    random_state=42,
    max_iter=20,
    learning_method='online'
)

lda_beneficios.fit(doc_term_matrix_beneficios)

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
labels_beneficios = [
    'Tiempo Libre &\nFlexibilidad',
    'Salud &\nBienestar',
    'Desarrollo\nProfesional',
    'Compensación\nEconómica'
]
colors_beneficios = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']
ax1.bar(range(num_topics_beneficios), avg_topic_dist_ben, color=colors_beneficios)
ax1.set_ylabel('Distribución Promedio', fontsize=11, fontweight='bold')
ax1.set_title('Distribución de Tópicos de Beneficios')
ax1.set_xticks(range(num_topics_beneficios))
ax1.set_xticklabels([f'T{i+1}' for i in range(num_topics_beneficios)])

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

print("\n✓ Análisis LDA de beneficios guardado como 'lda_beneficios_analysis.png'")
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
    
    print("\n✓ Gráfico de beneficios (LDA) guardado como 'beneficios_lda_ranking.png'")

print("\n" + "=" * 80)