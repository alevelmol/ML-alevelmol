import os
import re

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

# 1. Configuracion y carga de datos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INPUT_CSV = os.path.join(BASE_DIR, "data", "JOBS_CON_HERRAMIENTAS_CORREGIDAS_TFIDF.csv")
OUTPUT_CSV = os.path.join(BASE_DIR, "data", "JOBS_CON_HERRAMIENTAS_TFIDF_EXPANDIDAS.csv")

# Herramientas existentes ya presentes como columnas en el CSV.
EXPECTED_TOOL_COLUMNS = [
    "python",
    "excel",
    "hadoop",
    "spark",
    "tableau",
    "azure",
    "sql",
    "etl",
    "snowflake",
    "powerbi",
    "aws",
    "r",
    "gcp",
    "airflow",
    "looker",
]

# Lista expandida de herramientas orientadas al análisis de datos
DATA_ANALYSIS_TOOLS = [
    "python",
    "r",
    "scala",
    "java",
    "sql",
    "postgresql",
    "mysql",
    "mongodb",
    "oracle",
    "hive",
    "cassandra",
    "elasticsearch",
    "dynamodb",
    "redis",
    "hadoop",
    "spark",
    "flink",
    "kafka",
    "airflow",
    "luigi",
    "prefect",
    "dbt",
    "etl",
    "jenkins",
    "snowflake",
    "bigquery",
    "redshift",
    "teradata",
    "databricks",
    "aws",
    "azure",
    "gcp",
    "tableau",
    "powerbi",
    "looker",
    "grafana",
    "metabase",
    "qlik",
    "superset",
    "mode",
    "pandas",
    "numpy",
    "scikit learn",
    "sklearn",
    "tensorflow",
    "pytorch",
    "keras",
    "matplotlib",
    "seaborn",
    "plotly",
    "ggplot",
    "jupyter",
    "anaconda",
    "spss",
    "sas",
    "minitab",
    "stata",
    "docker",
    "kubernetes",
    "git",
    "linux",
    "excel",
    "powerpoint",
    "powerquery",
    "vba",
    "c++",
    "c#",
    "javascript",
    "rest api",
    "api",
    "json",
    "xml",
    "html",
    "css",
]

TEXT_COLUMNS_CANDIDATES = ["description", "job_description", "job description"]

# Stop words basicas para ingles y espanol.
STOP_WORDS = {
    "a",
    "about",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "with",
    "de",
    "del",
    "el",
    "en",
    "es",
    "la",
    "las",
    "los",
    "para",
    "por",
    "un",
    "una",
    "y",
}


def normalize_column_name(column_name: str) -> str:
    return re.sub(r"\s+", "_", str(column_name).strip().lower())


def clean_text(text: str) -> str:
    if pd.isna(text):
        return ""

    normalized = str(text).lower()

    # Unificacion de variantes frecuentes para mejorar recall del diccionario.
    replacements = {
        r"\bpower\s*bi\b": "powerbi",
        r"\bpowerbi\b": "powerbi",
        r"\bamazon\s+web\s+services?\b": "aws",
        r"\bscikit\s*\-\s*learn\b": "scikit learn",
        r"\bgoogle\s+cloud\s+platform\b": "gcp",
        r"\bmicrosoft\s+excel\b": "excel",
    }
    for pattern, replacement in replacements.items():
        normalized = re.sub(pattern, replacement, normalized)

    # Mantener letras, espacios y los simbolos +/# para C++ y C#.
    normalized = re.sub(r"[^a-z\s\+#]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def custom_tokenizer(text: str) -> list[str]:
    # Este patron conserva tokens con + y # (ej: c++ y c#).
    tokens = re.findall(r"[a-z]+(?:[\+#][a-z0-9]*)*", text)
    return [token for token in tokens if token not in STOP_WORDS]


def get_description_column(df: pd.DataFrame) -> str:
    normalized_map = {normalize_column_name(col): col for col in df.columns}
    for candidate in TEXT_COLUMNS_CANDIDATES:
        if candidate in normalized_map:
            return normalized_map[candidate]
    raise ValueError(
        "No se encontro una columna de descripcion valida. "
        f"Columnas disponibles: {list(df.columns)}"
    )


def get_tools_vocabulary() -> list[str]:
    return DATA_ANALYSIS_TOOLS


def extract_tools_for_row(tfidf_row, feature_names, threshold: float = 0.0) -> str:
    indices = tfidf_row.nonzero()[1]
    weighted_tools = [
        (feature_names[i], tfidf_row[0, i])
        for i in indices
        if float(tfidf_row[0, i]) > threshold
    ]
    weighted_tools.sort(key=lambda item: item[1], reverse=True)
    return ", ".join(tool for tool, _ in weighted_tools)


def extract_tools_list(tfidf_row, feature_names, threshold: float = 0.0) -> list[str]:
    indices = tfidf_row.nonzero()[1]
    weighted_tools = [
        (feature_names[i], tfidf_row[0, i])
        for i in indices
        if float(tfidf_row[0, i]) > threshold
    ]
    weighted_tools.sort(key=lambda item: item[1], reverse=True)
    return [tool for tool, _ in weighted_tools]


def main() -> None:
    print(f"Cargando dataset desde {INPUT_CSV}...")
    try:
        df = pd.read_csv(INPUT_CSV)
    except FileNotFoundError:
        print(f"Error: No se encontro el archivo {INPUT_CSV}.")
        return

    print(f"Dataset cargado con {len(df)} registros.")

    try:
        description_column = get_description_column(df)
    except ValueError as error:
        print(f"Error: {error}")
        return

    herramientas_vocabulario = get_tools_vocabulary()
    print(f"Columna de descripcion detectada: {description_column}")
    print(f"Herramientas para TF-IDF: {len(herramientas_vocabulario)} herramientas de analisis de datos")
    print("Limpiando descripciones...")
    cleaned_text = df[description_column].apply(clean_text)

    print("Vectorizando texto con TF-IDF...")
    vectorizer = TfidfVectorizer(
        vocabulary=herramientas_vocabulario,
        tokenizer=custom_tokenizer,
        preprocessor=None,
        token_pattern=None,
        ngram_range=(1, 2),
        min_df=5,
        max_df=0.85,
        lowercase=False,
    )

    tfidf_matrix = vectorizer.fit_transform(cleaned_text)
    feature_names = vectorizer.get_feature_names_out()

    print("Extrayendo herramientas por oferta...")
    herramientas_por_fila = [
        extract_tools_list(tfidf_matrix[i], feature_names, threshold=0.0)
        for i in range(tfidf_matrix.shape[0])
    ]

    herramientas_encontradas = set()
    for tools in herramientas_por_fila:
        herramientas_encontradas.update(tools)
    herramientas_encontradas = sorted(list(herramientas_encontradas))
    print(f"Herramientas encontradas: {len(herramientas_encontradas)}")

    # Filtrar herramientas que ya existen como columnas en el CSV
    columnas_existentes = set(df.columns)
    herramientas_nuevas = [h for h in herramientas_encontradas if h not in columnas_existentes]
    print(f"Herramientas nuevas a agregar: {len(herramientas_nuevas)}")

    # Encontrar la posicion donde insertar las nuevas columnas (despues de columnas existentes de herramientas)
    existing_tool_cols = [col for col in df.columns if col in EXPECTED_TOOL_COLUMNS]
    if existing_tool_cols:
        insert_position = df.columns.get_loc(existing_tool_cols[-1]) + 1
    else:
        insert_position = len(df.columns)

    # Crear nuevas columnas binarias para herramientas nuevas
    print("Creando columnas binarias para herramientas nuevas...")
    new_columns = {}
    for tool in herramientas_nuevas:
        new_columns[tool] = [1 if tool in tools else 0 for tools in herramientas_por_fila]

    # Insertar las nuevas columnas en la posicion correcta
    for i, tool in enumerate(herramientas_nuevas):
        df.insert(insert_position + i, tool, new_columns[tool])

    print(f"Guardando resultados en {OUTPUT_CSV}...")
    df.to_csv(OUTPUT_CSV, index=False)
    print("Proceso completado con exito.")
    print(f"Se agregaron {len(herramientas_nuevas)} nuevas columnas de herramientas.")


if __name__ == "__main__":
    main()
