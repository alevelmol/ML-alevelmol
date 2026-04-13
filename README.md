# ML Glassdoor - Análisis Inteligente de Ofertas Laborales Tecnológicas

![Python](https://img.shields.io/badge/Python-3.12-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active%20Development-brightgreen)

## Tabla de Contenidos

- [Descripción General](#descripción-general)
- [Características Principales](#características-principales)
- [Arquitectura Técnica](#arquitectura-técnica)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Uso](#uso)
- [Conjunto de Datos](#conjunto-de-datos)
- [Metodología](#metodología)
- [Resultados](#resultados)
- [Contribuciones](#contribuciones)
- [Licencia](#licencia)

---

## Descripción General

**ML Glassdoor** es un proyecto de análisis avanzado de ofertas laborales en el sector tecnológico que combina:

- **Web Scraping inteligente** de portales de empleo (JobSpy)
- **Enriquecimiento de datos** usando modelos de lenguaje (ChatGPT, LLM)
- **Ingeniería de características** avanzada
- **Modelos de clustering híbridos** (K-Prototypes)
- **Modelado de tópicos** (LDA - Latent Dirichlet Allocation)
- **Análisis exploratorio profundo** con visualizaciones

El objetivo es identificar patrones, tendencias y segmentaciones en el mercado laboral tecnológico global, permitiendo:
- Segmentar ofertas por perfiles similares de demanda
- Identificar herramientas y beneficios prioritarios
- Analizar tendencias salariales por geografía y sector
- Detectar correlaciones entre habilidades requeridas y compensación

---

## Características Principales

### 1. **Pipeline Completo de Datos**
- Extracción de ofertas de múltiples países y plataformas
- Limpieza y normalización de texto
- Enriquecimiento automático con LLM (empresas, salarios, beneficios)
- Procesamiento en lotes para escabilidad

### 2. **Extracción de Variables Críticas**
- **Herramientas Técnicas**: Extracción automática de skills (Python, SQL, AWS, etc.)
- **Beneficios**: Identificación de ventajas (teletrabajo, seguro médico, etc.)
- **Salarios**: Estimación de rangos salariales por mercado
- **Contexto Empresarial**: Sector, tamaño, antigüedad, ubicación

### 3. **Modelos de Machine Learning**
- **K-Prototypes**: Clustering híbrido (variables numéricas + categóricas)
- **TF-IDF**: Extracción determinista de herramientas con corrección de errores del LLM
- **LDA**: Modelado de tópicos para identificar patrones de beneficios e herramientas
- **Análisis Comparativo**: Validación de múltiples versiones del modelo

### 4. **Visualizaciones Avanzadas**
- Gráficos de clustering con análisis de composición
- Mapas de calor de herramientas por cluster
- Análisis de salarios vs. calificaciones
- Visualizaciones de tópicos (t-SNE, Word Clouds, PyLDAvis)
- Redes de correlación entre herramientas

---

## Arquitectura Técnica

### Flujo General del Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                    EXTRACCIÓN DE DATOS                           │
│  JobSpy Scraper → CSV Raw (múltiples países y fechas)           │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│              ENRIQUECIMIENTO CON LLM (ChatGPT)                   │
│  - Extracción de herramientas (binarias)                        │
│  - Estimación de salarios (rangos)                               │
│  - Extracción de beneficios                                      │
│  - Clasificación de sectores/industrias                          │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│           LIMPIEZA Y PROCESAMIENTO (Feature Engineering)        │
│  - Imputación de valores nulos                                  │
│  - Codificación ordinal/nominal                                 │
│  - Cálculo de edades de empresas                                │
│  - Escalado de variables (MinMax, StandardScaler)               │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│          CORRECCIÓN CON TF-IDF (Validación Determinista)       │
│  - Extracción de herramientas basada en bolsa de palabras      │
│  - Corrección de errores del LLM                               │
│  - Métricas de desempeño (precisión, recall)                   │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│              MODELADO (K-Prototypes + LDA)                       │
│  - Clustering híbrido en 4-8 segmentos                          │
│  - Análisis de perfiles de ofertas                              │
│  - Modelado de tópicos para herramientas/beneficios             │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│            ANÁLISIS Y VISUALIZACIÓN                              │
│  - Gráficos de clustering (composición, salarios, etc.)         │
│  - Análisis de importancia de features                          │
│  - Mapas de tópicos interactivos (PyLDAvis)                     │
│  - Reportes comparativos entre versiones                        │
└─────────────────────────────────────────────────────────────────┘
```

### Stack Tecnológico

| Componente | Tecnología | Propósito |
|-----------|-----------|----------|
| **Scraping** | JobSpy | Extracción de ofertas laborales |
| **LLM** | OpenAI (ChatGPT) | Enriquecimiento y clasificación |
| **Procesamiento** | Pandas, NumPy | Manipulación y transformación de datos |
| **Vectorización** | Scikit-learn (TF-IDF) | Extracción de términos clave |
| **Clustering** | kmodes (K-Prototypes) | Segmentación híbrida |
| **Modelado de Tópicos** | Gensim + LDA | Identificación de patrones temáticos |
| **Visualización** | Matplotlib, Seaborn, PyLDAvis | Gráficos y reportes |
| **Almacenamiento** | CSV, Pickle/Joblib | Persistencia de modelos |

---

## Requisitos

### Requisitos del Sistema
- **Python**: 3.12+
- **RAM**: Mínimo 8GB (recomendado 16GB)
- **Espacio en disco**: ~2GB para datos y modelos
- **SO**: Linux, macOS, Windows

### Dependencias Principales
```
pandas==2.3.3              # Manipulación de datos
numpy==1.26.3              # Operaciones numéricas
scikit-learn==1.8.0        # Machine Learning
kmodes==0.12.2             # K-Prototypes
gensim==4.x                # LDA
matplotlib==3.10.8         # Visualización
seaborn==0.13.2            # Gráficos estadísticos
pyLDAvis==3.x              # Visualización interactiva de LDA
beautifulsoup4==4.14.3     # Web scraping
requests==2.32.5           # HTTP requests
scipy==1.16.3              # Operaciones científicas
joblib==1.5.2              # Serialización de modelos
nltk==3.9.2                # NLP
regex==2024.11.6           # Expresiones regulares avanzadas
jupyter==1.x               # Notebooks interactivos
```

---

## Instalación

### 1. Clonar el Repositorio
```bash
git clone https://gitlab.com/tfgalevelmol/ml-glassdoor.git
cd ml-glassdoor
```

### 2. Crear Entorno Virtual
```bash
python3.12 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar Dependencias
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Verificar Instalación
```bash
python -c "import pandas, sklearn, kmodes; print('Instalacion correcta')"
```

### 5. Configuración Inicial (Opcional)
Si planeas usar LLM (ChatGPT):
```bash
export OPENAI_API_KEY='tu-clave-aqui'
```

---

## Estructura del Proyecto

```
ml-glassdoor/
├── src/
│   ├── model/                          # Modelos ML
│   │   ├── kprototype_model.py         # Entrenamiento K-Prototypes
│   │   ├── train_kprototype.py         # Script de entrenamiento
│   │   ├── analyze_kprototype_model.py # Análisis de clusters
│   │   ├── extract_tools_tfidf.py      # Extracción TF-IDF
│   │   ├── extract_salaries_regex_v1.py    # Regex para salarios (v1)
│   │   ├── extract_salaries_regex_v2.py    # Regex para salarios (v2)
│   │   ├── correct_chatgpt_tools_with_tfidf.py  # Corrección con TF-IDF
│   │   └── compare_chatgpt_vs_tfidf_tools.py    # Comparativa de métodos
│   │
│   └── update-csv/                     # Scripts de procesamiento de lotes
│       ├── procesar_lotes_gpt.py       # Procesamiento genérico de lotes
│       ├── aplicar_prompt*.py          # Aplicación de prompts específicos
│       ├── topic_modelling.py          # LDA para tópicos
│       └── deprecated/                 # Código descontinuado
│
├── data/                               # Datasets
│   ├── JOBS.csv                        # Dataset original
│   ├── Cleaned_DS_Jobs.csv             # Limpiado
│   ├── JOBS_COMPLETO_GPT.csv           # Enriquecido con ChatGPT
│   ├── JOBS_COMPLETO_REFINADO.csv      # Refinado (imputación, escalado)
│   ├── JOBS_CON_HERRAMIENTAS_TFIDF.csv # Con herramientas TF-IDF
│   ├── JOBS_CON_HERRAMIENTAS_CORREGIDAS_TFIDF.csv  # Corregidas
│   ├── JOBS_CLUSTERED.csv              # Resultado final con clusters
│   ├── chatgpt_vs_tfidf_*.csv          # Métricas comparativas
│   └── Cleaned_DS_Jobs.csv             # Copia de respaldo
│
├── graphs/                             # Visualizaciones
│   ├── v1_pre-tfidf/                   # Gráficos versión 1
│   │   ├── codo_kprototypes.png
│   │   ├── cluster_distribution.png
│   │   ├── cluster_salary_boxplot.png
│   │   ├── cluster_tools_heatmap.png
│   │   ├── scatter_salary_rating.png
│   │   └── ...
│   ├── v2_tfidf/                       # Gráficos versión 2 (mejorada)
│   │   ├── (idem v1 con mejor calidad)
│   │   └── ...
│   └── LDA_model/                      # Modelado de tópicos
│       ├── wordcloud_herramientas.png
│       ├── wordcloud_beneficios.png
│       ├── tsne_herramientas.png
│       ├── pyldavis_herramientas.html  # Visualización interactiva
│       ├── pyldavis_beneficios.html
│       └── ...
│
├── lotes_gpt/                          # Lotes procesados por ChatGPT
│   ├── lote_001_de_021.csv
│   ├── lote_002_de_021.csv
│   └── ... (21 lotes totales)
│
├── scrapers_usados/                    # Datos de scraping por país
│   ├── data_analyst_jobs_*.csv
│   └── usados_buenos/                  # Selección final
│       ├── data_analyst_jobs_spain_*.csv
│       └── data_analyst_jobs_usa_*.csv
│
├── docs/                               # Documentación técnica
│   ├── mejoras_dataset_tfg.md          # Análisis de preprocesamiento
│   ├── plan_modelo_tfidf.md            # Plan de TF-IDF
│   ├── preparacion_kprototypes.md      # Preparación K-Prototypes
│   ├── ejecucion_kprototype.md         # Ejecución y resultados
│   ├── analisis_regex.md               # Análisis de regexes
│   ├── analisis_versiones_regex.md     # Comparativa v1 vs v2
│   ├── mejoras_topic_modelling.md      # Mejoras en LDA
│   ├── analisis_comparativo_kprototypes_v1_v2.md
│   └── tfg0903.md
│
├── prompt_maestro*.md                  # Prompts para enriquecimiento LLM
│   ├── prompt_maestro.md               # Prompt para salarios
│   ├── prompt_maestro_1_2_combinado.md
│   ├── prompt_maestro_2.md
│   ├── prompt_maestro_3.md
│   └── prompt_maestro_4.md
│
├── requirements.txt                    # Dependencias Python
├── .gitignore                          # Configuración git
└── README.md                           # Este archivo
```

---

## Uso

### 1. Extracción de Datos
```bash
# Scraping de ofertas (requiere JobSpy)
# Los datos crudos van a scrapers_usados/
python -m jobspy --job "Data Analyst" --location "Spain" --output data/raw.csv
```

### 2. Enriquecimiento con LLM
```bash
# Procesar lotes de 50 registros con ChatGPT
# Requiere OPENAI_API_KEY configurada
cd src/update-csv
python procesar_lotes_gpt.py --input ../../data/JOBS.csv --batch-size 50
```

### 3. Limpieza y Preprocesamiento
```bash
# Ejecutar pipeline de refinamiento
cd src/model
python kprototype_model.py --input ../../data/JOBS_COMPLETO_GPT.csv
```

### 4. Extracción de Herramientas con TF-IDF
```bash
# Generar columnas de herramientas con TF-IDF
python extract_tools_tfidf.py --input ../../data/JOBS_COMPLETO_REFINADO.csv

# Evaluar y corregir contra ChatGPT
python compare_chatgpt_vs_tfidf_tools.py
python correct_chatgpt_tools_with_tfidf.py
```

### 5. Entrenamiento de K-Prototypes
```bash
# Entrenar modelo de clustering
python train_kprototype.py --input ../../data/JOBS_CON_HERRAMIENTAS_CORREGIDAS_TFIDF.csv

# Generar análisis y visualizaciones
python analyze_kprototype_model.py --input ../../data/JOBS_CLUSTERED.csv
```

### 6. Modelado de Tópicos (LDA)
```bash
# Entrenar modelos LDA para herramientas y beneficios
python topic_modelling.py --input ../../data/JOBS_COMPLETO_REFINADO.csv
```

### 7. Análisis Exploratorio en Jupyter
```bash
# Abrir notebooks interactivos
jupyter notebook
# Explora los datos generados en data/ y graphs/
```

---

## Conjunto de Datos

### Origen de los Datos
- **Fuente Primaria**: JobSpy (web scraper de ofertas laborales)
- **Países**: España, USA
- **Puesto Objetivo**: Data Analyst (analistas de datos)
- **Período de Recolección**: Febrero 2025 - Abril 2026
- **Registros Totales**: 1,006 ofertas

### Descripción de Columnas Principales

| Columna | Tipo | Descripción |
|---------|------|-------------|
| **Id** | String | Identificador único |
| **Company** | String | Nombre de la empresa |
| **Job** | String | Título del puesto |
| **Location** | String | Ubicación geográfica |
| **Sector (GPT)** | Categórica | Sector industrial (clasificado por LLM) |
| **Industria** | Categórica | Industria específica |
| **Nivel** | Categórica | Junior, Mid, Senior |
| **Remoto** | Binaria | Si/No trabajar remoto |
| **Size (GPT)** | Ordinal | Tamaño empresa (<1M, 1M-10M, etc.) |
| **Company Age (GPT)** | Numérica | Años desde fundación |
| **Rating (GPT)** | Numérica | Puntuación 1-5 (de Glassdoor, si disponible) |
| **avg_salary (GPT)** | Numérica | Salario promedio anual (€) |
| **min_salary (GPT)** | Numérica | Salario mínimo anual (€) |
| **max_salary (GPT)** | Numérica | Salario máximo anual (€) |
| **python** - **looker** | Binaria | Presencia de herramienta (1=sí, 0=no) |
| **beneficio_teletrabajo** - **beneficio_otros** | Binaria | Presencia de beneficio |
| **description** | Texto | Descripción original de la oferta |

---

## Metodología

### Fase 1: Extracción y Enriquecimiento
1. **Web Scraping** con JobSpy para múltiples mercados
2. **Enriquecimiento con ChatGPT** en lotes de 50 registros:
   - Extracción de herramientas técnicas
   - Estimación de salarios
   - Clasificación de sectores e industrias
   - Identificación de beneficios

### Fase 2: Ingeniería de Características
1. **Imputación de Valores Nulos**:
   - Rating: media/mediana por sector
   - Salarios: media por ubicación y nivel
   - Categóricas: categoría "Desconocido"

2. **Codificación de Variables**:
   - Ordinales: Asignación de números secuenciales
   - Nominales: Label encoding

3. **Normalización de Edades**: Conversión de año de fundación a edad

4. **Escalado**:
   - MinMaxScaler para todas las variables
   - Garantiza que todas compitan en igualdad de condiciones

### Fase 3: Corrección con TF-IDF
1. **Construcción de Modelo TF-IDF** con bolsa de palabras restringida
2. **Comparación contra ChatGPT** con métricas de precisión/recall
3. **Corrección Automática** de columnas con error > 20%
4. **Generación de Dataset Final** limpio y confiable

### Fase 4: Clustering Híbrido (K-Prototypes)
- **Variables Numéricas**: Salario escalado, Rating, Edad
- **Variables Categóricas**: Nivel, Sector, Tamaño, Remoto, Herramientas (binarias), Beneficios
- **Algoritmo**: K-Prototypes (combinación de K-Means y K-Modes)
- **Elección de K**: Método del codo (codo en 4-6 clusters)

### Fase 5: Modelado de Tópicos (LDA)
- **Objetivo**: Identificar patrones temáticos en herramientas y beneficios
- **Número de Tópicos**: 3-5 (optimizado)
- **Visualización**: t-SNE para reducción dimensional
- **Interactividad**: PyLDAvis para exploración

---

## Resultados

### Métricas de Calidad del Dataset

```
Total de Registros: 1,006
Completitud (post-refinamiento):
  - Salarios (avg): 100%
  - Rating: 100%
  - Herramientas: 100%
  - Beneficios: 100%

Estadísticas de Salarios:
  - Salario mínimo: 7,500€
  - Salario máximo: 262,200€
  - Salario promedio: 60,561€
  - Mediana: 52,500€
  - Desv. Est.: 35,073€

Mejoras Aplicadas con TF-IDF:
  - Error global reducido: 13.56% -> 2.1%
  - Excel: -22.4% (mejora significativa)
  - AWS: -18.7%
  - Python: -1.2% (alta precisión)
```

### Segmentación (K-Prototypes)
El modelo identifica 4 clusters principales:

1. **Cluster 0 - Data Professionals Senior** (432 ofertas)
   - Salario promedio: 68,592€
   - Herramientas principales: SQL (75.5%), Python (54.2%), Power BI (41.7%)
   - Perfil: Profesionales con experiencia en análisis de datos e inteligencia de negocio

2. **Cluster 1 - Data Analysts Intermedios** (210 ofertas)
   - Salario promedio: 49,156€
   - Herramientas principales: SQL (84.8%), Python (68.6%), Power BI (59.5%)
   - Perfil: Análisis técnico con fuerte componente de programación

3. **Cluster 2 - BI & Office Users** (212 ofertas)
   - Salario promedio: 44,016€
   - Herramientas principales: Excel (33.5%), Power BI (30.2%), SQL (29.7%)
   - Perfil: Profesionales de business intelligence con herramientas ofimáticas

4. **Cluster 3 - Advanced Analytics** (152 ofertas)
   - Salario promedio: 76,571€
   - Herramientas principales: SQL (93.4%), Tableau (79.6%), Python (73.0%), R (53.3%)
   - Perfil: Data scientists y analistas avanzados con stack técnico completo

### Hallazgos Principales
- El Cluster 3 (Advanced Analytics) tiene el salario más alto (76.5K), casi 74% más que el Cluster 2
- SQL es herramienta transversal (presente en 75-94% de los clusters)
- Existe clara segmentación: desde perfiles ofimáticos (Excel-centric) hasta analítica avanzada
- Rating de empresas es homogéneo (3.58-3.71) en todos los clusters
- Python presente en 54-73% según cluster, indicando especialización técnica
- Tableau es especialidad del Cluster 3 (Advanced Analytics) con 79.6% de presencia

### Visualizaciones Generadas
- **Gráficos de Clustering**: Distribución, composición, salarios por cluster
- **Mapas de Calor**: Herramientas x Cluster, Beneficios x Cluster
- **Box Plots**: Salarios y ratings por cluster
- **Redes**: Correlaciones entre herramientas
- **Word Clouds**: Palabras clave por cluster y tópico
- **t-SNE**: Visualización de tópicos en 2D
- **PyLDAvis**: Exploración interactiva de tópicos

---

## Versiones del Modelo

### V1 (Pre-TF-IDF)
- Herramientas basadas únicamente en clasificación de ChatGPT
- Error global: ~13.56%
- Resultados: `graphs/v1_pre-tfidf/`

### V2 (Con TF-IDF Corregido) - RECOMENDADO
- Herramientas validadas y corregidas con TF-IDF
- Error global: ~2.1%
- Mejor calidad y confiabilidad
- Resultados: `graphs/v2_tfidf/`

---

## Documentación Adicional

Se incluyen documentos técnicos detallados en `/docs`:

- **mejoras_dataset_tfg.md**: Análisis profundo del preprocesamiento y multicolinealidad
- **plan_modelo_tfidf.md**: Arquitectura completa del pipeline TF-IDF
- **preparacion_kprototypes.md**: Preparación específica para K-Prototypes
- **ejecucion_kprototype.md**: Resultados de ejecución y validación
- **analisis_regex.md**: Exploración de patrones regex para extracción
- **mejoras_topic_modelling.md**: Optimización de LDA

---

## Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el repositorio
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

### Áreas de Mejora Identificadas
- [ ] Automatizar scraping periódico
- [ ] Dashboard interactivo con Streamlit/Dash
- [ ] API REST para consultas
- [ ] Modelos predictivos de salarios
- [ ] Análisis de demanda de habilidades en tiempo real
- [ ] Integración con bases de datos (PostgreSQL)

---

## Licencia

Este proyecto está bajo la Licencia MIT. Consulta el archivo `LICENSE` para más detalles.

```
MIT License

Copyright (c) 2025 Alejandro Vela Molina

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

## Autor

**Alejandro Vela Molina**
- Proyecto de Fin de Grado (TFG) en Ingeniería de Datos
- Git: [@alevelmol](https://gitlab.com/tfgalevelmol)
- Enfoque: Machine Learning, NLP, Análisis de Datos

---

## Agradecimientos

- **JobSpy**: Por proporcionar el scraper de ofertas laborales
- **OpenAI**: Por la API de ChatGPT para enriquecimiento
- **Scikit-learn**: Por herramientas de ML de alta calidad
- **Comunidad de Python**: Por librerías indispensables

---

## Preguntas Frecuentes

### ¿Qué versión de Python debo usar?
Se recomienda **Python 3.12+** para compatibilidad máxima con todas las librerías.

### ¿Necesito API key de ChatGPT?
Solo si ejecutas los scripts de enriquecimiento (`procesar_lotes_gpt.py`). Para análisis de datos ya procesados, no es necesario.

### ¿Cuál es el tiempo de ejecución típico?
- Scraping: 10-20 min (depende de servidores)
- Enriquecimiento LLM: 5-10 min por 50 registros
- TF-IDF: < 1 min
- K-Prototypes: 2-5 min
- LDA: 5-10 min

### ¿Puedo usar datos de otras fuentes?
Sí, siempre que tengas una estructura similar (empresa, puesto, ubicación, descripción).

### ¿Cómo personalizar el número de clusters?
Edita el parámetro `n_clusters` en `train_kprototype.py` o usa el análisis del codo en `analyze_kprototype_model.py`.

---

## Soporte y Contacto

Para preguntas o problemas:
- Abre un **Issue** en GitLab
- Revisa la documentación en `/docs`
- Consulta los comentarios en el código Python

---

**Última Actualización**: Abril 2026  
**Estado**: En Desarrollo Activo
