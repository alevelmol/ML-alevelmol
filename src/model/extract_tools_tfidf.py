import os
import re

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

# 1. Configuracion y carga de datos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INPUT_CSV = os.path.join(BASE_DIR, "data", "JOBS_COMPLETO_REFINADO.csv")
OUTPUT_CSV = os.path.join(BASE_DIR, "data", "JOBS_CON_HERRAMIENTAS_TFIDF.csv")

# Fase 2: solo herramientas ya presentes como columnas en el CSV.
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


def get_tools_vocabulary(df: pd.DataFrame) -> list[str]:
    normalized_columns = {normalize_column_name(col) for col in df.columns}
    tools_in_csv = [tool for tool in EXPECTED_TOOL_COLUMNS if tool in normalized_columns]
    if not tools_in_csv:
        raise ValueError(
            "No se encontraron columnas de herramientas esperadas en el CSV. "
            f"Columnas disponibles: {list(df.columns)}"
        )
    return tools_in_csv


def extract_tools_for_row(tfidf_row, feature_names, threshold: float = 0.0) -> str:
    indices = tfidf_row.nonzero()[1]
    weighted_tools = [
        (feature_names[i], tfidf_row[0, i])
        for i in indices
        if float(tfidf_row[0, i]) > threshold
    ]
    weighted_tools.sort(key=lambda item: item[1], reverse=True)
    return ", ".join(tool for tool, _ in weighted_tools)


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

    try:
        herramientas_vocabulario = get_tools_vocabulary(df)
    except ValueError as error:
        print(f"Error: {error}")
        return

    print(f"Columna de descripcion detectada: {description_column}")
    print(f"Herramientas detectadas en CSV para TF-IDF: {herramientas_vocabulario}")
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
    herramientas_list = [
        extract_tools_for_row(tfidf_matrix[i], feature_names, threshold=0.0)
        for i in range(tfidf_matrix.shape[0])
    ]

    df["herramientas_tfidf"] = herramientas_list

    print(f"Guardando resultados en {OUTPUT_CSV}...")
    df.to_csv(OUTPUT_CSV, index=False)
    print("Proceso completado con exito.")


if __name__ == "__main__":
    main()
