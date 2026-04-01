import os

import pandas as pd


BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INPUT_CSV = os.path.join(BASE_DIR, "data", "JOBS_CON_HERRAMIENTAS_TFIDF.csv")
OUTPUT_CSV = os.path.join(BASE_DIR, "data", "JOBS_CON_HERRAMIENTAS_CORREGIDAS_TFIDF.csv")

TOOL_COLUMNS = [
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


def parse_tools(value: object) -> set[str]:
    if pd.isna(value):
        return set()
    parts = [item.strip().lower() for item in str(value).split(",")]
    return {item for item in parts if item}


def to_binary(value: object) -> int:
    if pd.isna(value):
        return 0
    text = str(value).strip().lower()
    if text in {"1", "1.0", "true", "yes", "si", "sí"}:
        return 1
    try:
        return 1 if float(text) > 0 else 0
    except ValueError:
        return 0


def main() -> None:
    print(f"Cargando CSV base: {INPUT_CSV}")
    try:
        df = pd.read_csv(INPUT_CSV)
    except FileNotFoundError:
        print("Error: no se encontro el CSV de entrada.")
        return

    if "herramientas_tfidf" not in df.columns:
        print("Error: no existe la columna 'herramientas_tfidf'.")
        return

    normalized_map = {str(col).strip().lower(): col for col in df.columns}
    available_tools = [tool for tool in TOOL_COLUMNS if tool in normalized_map]

    if not available_tools:
        print("Error: no se encontraron columnas de herramientas para corregir.")
        return

    print(f"Herramientas a corregir: {available_tools}")

    tfidf_sets = df["herramientas_tfidf"].apply(parse_tools)
    corrected_df = df.copy()

    error_counts = []
    total_replacements = 0

    for idx in corrected_df.index:
        tfidf_tools = tfidf_sets.iloc[idx]
        row_errors = 0

        for tool in available_tools:
            col = normalized_map[tool]

            original_value = to_binary(corrected_df.at[idx, col])
            tfidf_value = 1 if tool in tfidf_tools else 0

            if original_value != tfidf_value:
                corrected_df.at[idx, col] = tfidf_value
                row_errors += 1
                total_replacements += 1

        error_counts.append(row_errors)

    corrected_df["num_herramientas_falladas_chatgpt"] = error_counts

    corrected_df.to_csv(OUTPUT_CSV, index=False)

    rows_with_errors = int((corrected_df["num_herramientas_falladas_chatgpt"] > 0).sum())
    print("\nProceso completado.")
    print(f"Filas totales: {len(corrected_df)}")
    print(f"Filas con algun error de ChatGPT: {rows_with_errors}")
    print(f"Celdas de herramientas corregidas: {total_replacements}")
    print(f"CSV generado: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
