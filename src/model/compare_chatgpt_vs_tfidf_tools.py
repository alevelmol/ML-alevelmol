import os

import pandas as pd


BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INPUT_CSV = os.path.join(BASE_DIR, "data", "JOBS_CON_HERRAMIENTAS_TFIDF.csv")
OUTPUT_TOOL_METRICS_CSV = os.path.join(BASE_DIR, "data", "chatgpt_vs_tfidf_tool_metrics.csv")
OUTPUT_GLOBAL_METRICS_CSV = os.path.join(BASE_DIR, "data", "chatgpt_vs_tfidf_global_metrics.csv")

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


def safe_div(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def main() -> None:
    print(f"Cargando CSV: {INPUT_CSV}")
    try:
        df = pd.read_csv(INPUT_CSV)
    except FileNotFoundError:
        print("Error: no se encontro el CSV de entrada.")
        return

    if "herramientas_tfidf" not in df.columns:
        print("Error: no existe la columna 'herramientas_tfidf' en el CSV.")
        return

    normalized_map = {str(col).strip().lower(): col for col in df.columns}
    available_tools = [tool for tool in TOOL_COLUMNS if tool in normalized_map]

    if not available_tools:
        print("Error: no se encontraron columnas 0/1 de herramientas en el CSV.")
        return

    print(f"Herramientas comparadas: {available_tools}")

    tfidf_sets = df["herramientas_tfidf"].apply(parse_tools)

    tool_rows = []
    total_tp = total_tn = total_fp = total_fn = 0

    row_has_error = pd.Series(False, index=df.index)

    for tool in available_tools:
        col = normalized_map[tool]

        gpt_pred = df[col].apply(to_binary)
        tfidf_truth = tfidf_sets.apply(lambda tools: 1 if tool in tools else 0)

        tp = int(((gpt_pred == 1) & (tfidf_truth == 1)).sum())
        tn = int(((gpt_pred == 0) & (tfidf_truth == 0)).sum())
        fp = int(((gpt_pred == 1) & (tfidf_truth == 0)).sum())
        fn = int(((gpt_pred == 0) & (tfidf_truth == 1)).sum())

        mismatches = (gpt_pred != tfidf_truth)
        row_has_error = row_has_error | mismatches

        total_tp += tp
        total_tn += tn
        total_fp += fp
        total_fn += fn

        total = tp + tn + fp + fn
        error_rate = safe_div(fp + fn, total)
        precision = safe_div(tp, tp + fp)
        recall = safe_div(tp, tp + fn)
        f1 = safe_div(2 * precision * recall, precision + recall)

        tool_rows.append(
            {
                "tool": tool,
                "tp": tp,
                "tn": tn,
                "fp": fp,
                "fn": fn,
                "error_rate": error_rate,
                "precision": precision,
                "recall": recall,
                "f1": f1,
            }
        )

    total_decisions = total_tp + total_tn + total_fp + total_fn
    global_error_rate = safe_div(total_fp + total_fn, total_decisions)
    global_accuracy = safe_div(total_tp + total_tn, total_decisions)
    global_precision = safe_div(total_tp, total_tp + total_fp)
    global_recall = safe_div(total_tp, total_tp + total_fn)
    global_f1 = safe_div(2 * global_precision * global_recall, global_precision + global_recall)

    rows_with_any_error = int(row_has_error.sum())
    row_error_rate = safe_div(rows_with_any_error, len(df))

    tool_metrics_df = pd.DataFrame(tool_rows).sort_values("error_rate", ascending=False)
    global_metrics_df = pd.DataFrame(
        [
            {
                "rows": len(df),
                "tools_compared": len(available_tools),
                "total_decisions": total_decisions,
                "tp": total_tp,
                "tn": total_tn,
                "fp": total_fp,
                "fn": total_fn,
                "global_error_rate": global_error_rate,
                "global_accuracy": global_accuracy,
                "global_precision": global_precision,
                "global_recall": global_recall,
                "global_f1": global_f1,
                "rows_with_any_error": rows_with_any_error,
                "row_error_rate": row_error_rate,
            }
        ]
    )

    tool_metrics_df.to_csv(OUTPUT_TOOL_METRICS_CSV, index=False)
    global_metrics_df.to_csv(OUTPUT_GLOBAL_METRICS_CSV, index=False)

    print("\n=== METRICAS GLOBALES (ChatGPT vs TF-IDF) ===")
    print(f"Filas: {len(df)}")
    print(f"Herramientas comparadas: {len(available_tools)}")
    print(f"Decisiones totales: {total_decisions}")
    print(f"TP: {total_tp} | TN: {total_tn} | FP: {total_fp} | FN: {total_fn}")
    print(f"Tasa de error global: {global_error_rate:.4f} ({global_error_rate * 100:.2f}%)")
    print(f"Accuracy global: {global_accuracy:.4f}")
    print(f"Precision global: {global_precision:.4f}")
    print(f"Recall global: {global_recall:.4f}")
    print(f"F1 global: {global_f1:.4f}")
    print(f"Filas con al menos 1 error: {rows_with_any_error} ({row_error_rate * 100:.2f}%)")

    print("\nTop 5 herramientas con mayor tasa de error:")
    print(tool_metrics_df[["tool", "error_rate", "fp", "fn"]].head(5).to_string(index=False))

    print(f"\nCSV metricas por herramienta: {OUTPUT_TOOL_METRICS_CSV}")
    print(f"CSV metricas globales: {OUTPUT_GLOBAL_METRICS_CSV}")


if __name__ == "__main__":
    main()
