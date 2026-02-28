"""
Script que aplica la lógica del Prompt Maestro 4 (Herramientas y Beneficios)
automáticamente sobre JOBS.csv, buscando keywords en la columna Description.
"""

import pandas as pd
import re
import sys
import os

# ── Configuración de patterns ─────────────────────────────────────────────────

TOOLS_PATTERNS = {
    "python": [
        r'\bpython\b',
        r'\bpyspark\b',      # PySpark implica Python
        r'\bjupyter\b',       # Jupyter se asocia a Python
        r'\bpandas\b',
        r'\bnumpy\b',
        r'\bscipy\b',
        r'\bscikit[- ]?learn\b',
        r'\bmatplotlib\b',
        r'\bflask\b',
        r'\bdjango\b',
        r'\bfastapi\b',
    ],
    "excel": [
        r'\bexcel\b',
        r'\bmicrosoft\s+excel\b',
        r'\bhojas?\s+de\s+c[aá]lculo\b',
        r'\bspreadsheet\b',
        r'\bvba\b',
        r'\bxlsx?\b',
    ],
    "hadoop": [
        r'\bhadoop\b',
        r'\bhdfs\b',
        r'\bmap\s*reduce\b',
        r'\bhive\b',
        r'\bhbase\b',
        r'\bpig\b(?!\s+latin)',  # Apache Pig, no "pig latin"
    ],
    "spark": [
        r'\bspark\b',
        r'\bpyspark\b',
        r'\bapache\s+spark\b',
        r'\bspark\s*sql\b',
        r'\bspark\s*streaming\b',
        r'\bdatabricks\b',     # Databricks es Spark
    ],
    "tableau": [
        r'\btableau\b',
    ],
    "azure": [
        r'\bazure\b',
        r'\bmicrosoft\s+azure\b',
        r'\bazure\s+synapse\b',
        r'\bazure\s+data\s+factory\b',
        r'\bazure\s+databricks\b',
        r'\bazure\s+devops\b',
        r'\baz-\d+\b',          # certificaciones Azure
    ],
    "sql": [
        r'\bsql\b',
        r'\bmysql\b',
        r'\bpostgres(?:ql)?\b',
        r'\bt-sql\b',
        r'\bpl/?sql\b',
        r'\bsql\s*server\b',
        r'\bsqlite\b',
        r'\bmariadb\b',
        r'\bnosql\b',
        r'\bmongodb\b',
        r'\bcassandra\b',
        r'\bdynamodb\b',
        r'\boracle\s+(?:db|database)\b',
    ],
    "etl": [
        r'\betl\b',
        r'\belt\b',
        r'\bdata\s+pipeline[s]?\b',
        r'\bpipeline[s]?\s+de\s+datos\b',
        r'\bingesta\s+de\s+datos\b',
        r'\bdata\s+ingestion\b',
        r'\bdata\s+integration\b',
        r'\bintegraci[oó]n\s+de\s+datos\b',
        r'\btalend\b',
        r'\binformatica\s+(?:power\s*center|cloud)\b',
        r'\bssis\b',
    ],
    "snowflake": [
        r'\bsnowflake\b',
    ],
    "powerbi": [
        r'\bpower\s*bi\b',
        r'\bpowerbi\b',
        r'\bdax\b',
        r'\bpower\s*query\b',
    ],
    "aws": [
        r'\baws\b',
        r'\bamazon\s+web\s+services\b',
        r'\b(?:amazon\s+)?s3\b',
        r'\b(?:amazon\s+)?ec2\b',
        r'\b(?:amazon\s+)?redshift\b',
        r'\b(?:aws\s+)?lambda\b',
        r'\b(?:aws\s+)?glue\b',
        r'\b(?:amazon\s+)?emr\b',
        r'\b(?:amazon\s+)?athena\b',
        r'\b(?:amazon\s+)?sagemaker\b',
        r'\b(?:amazon\s+)?kinesis\b',
    ],
    "r": [
        # R es delicado: solo cuando es claramente el lenguaje
        r'\bR\s+programming\b',
        r'\bprogramming\s+in\s+R\b',
        r'\bRstudio\b',
        r'\btidyverse\b',
        r'\bggplot2?\b',
        r'\bdplyr\b',
        r'\bshiny\b(?=.*(?:dashboard|app|visualization))',
        r'\bcran\b',
        r'(?:python|sql|sas|stata|spss|matlab)\s*(?:/|,|and|y|or|o|&)\s*R\b',  # "Python and R", "SQL/R"
        r'\bR\s*(?:/|,|and|y|or|o|&)\s*(?:python|sql|sas|stata|spss|matlab)\b',  # "R and Python"
        r'\bexperience\s+(?:in|with)\s+R\b',
        r'\bexperiencia\s+(?:en|con)\s+R\b',
        r'\bknowledge\s+of\s+R\b',
        r'\bconocimientos?\s+de\s+R\b',
        r'\blanguages?\s*:.*\bR\b',
        r'\blenguajes?\s*:.*\bR\b',
        r'\bR\s+language\b',
        r'\blenguaje\s+R\b',
    ],
    "gcp": [
        r'\bgcp\b',
        r'\bgoogle\s+cloud\b',
        r'\bbigquery\b',
        r'\bgoogle\s+cloud\s+platform\b',
        r'\bdataflow\b',
        r'\bpub\s*/?\s*sub\b',
        r'\bcloud\s+dataproc\b',
        r'\blooker\s+studio\b',   # Looker Studio es GCP
    ],
    "airflow": [
        r'\bairflow\b',
        r'\bapache\s+airflow\b',
        r'\bdags?\b(?=.*(?:airflow|pipeline|orchestrat|workflow))',
    ],
    "looker": [
        r'\blooker\b',
        r'\blooker\s+studio\b',
        r'\blookml\b',
    ],
}

BENEFITS_PATTERNS = {
    "formacion": [
        r'\bformaci[oó]n\b',
        r'\btraining\b',
        r'\bdesarrollo\s+profesional\b',
        r'\bprofessional\s+development\b',
        r'\bplan\s+de\s+carrera\b',
        r'\bcareer\s+(?:development|growth|path|progression)\b',
        r'\bmentoring\b',
        r'\bmentor[ií]a\b',
        r'\bonboarding\b',
        r'\baprendizaje\s+continuo\b',
        r'\bcontinuous\s+learning\b',
        r'\blearning\s+(?:opportunities|environment|culture)\b',
        r'\bgrowth\s+opportunit(?:y|ies)\b',
    ],
    "familia": [
        r'\bconciliaci[oó]n\b',
        r'\bwork[\s-]+life\s+balance\b',
        r'\bpermisos?\s+parental(?:es)?\b',
        r'\bparental\s+leave\b',
        r'\bmaternidad\b',
        r'\bmaternity\b',
        r'\bpaternidad\b',
        r'\bpaternity\b',
        r'\bfamily[\s-]+friendly\b',
        r'\bd[ií]as?\s+(?:por\s+)?familia\b',
        r'\bfamily\s+(?:leave|days|support)\b',
        r'\bchildcare\b',
        r'\bchild\s+care\b',
    ],
    "seguro": [
        r'\bseguro\s+de\s+vida\b',
        r'\blife\s+insurance\b',
        r'\bseguro\s+de\s+accidente[s]?\b',
        r'\baccident\s+insurance\b',
        r'\bseguro\s+colectivo\b',
        r'\bgroup\s+insurance\b',
        r'\bdeath\s+in\s+service\b',
        r'\blife\s+(?:cover|assurance)\b',
        r'\bad&d\b',  # Accidental Death & Dismemberment
    ],
    "medico": [
        r'\bseguro\s+m[eé]dico\b',
        r'\bseguro\s+(?:de\s+)?salud\b',
        r'\bseguro\s+sanitario\b',
        r'\bhealth\s+insurance\b',
        r'\bmedical\s+insurance\b',
        r'\bcobertura\s+m[eé]dica\b',
        r'\bmedical\s+(?:cover|coverage|plan|benefits?)\b',
        r'\bhealth\s+(?:cover|coverage|plan|benefits?|care)\b',
        r'\brevisi[oó]n\s+m[eé]dica\b',
        r'\bdental\s+(?:insurance|cover|plan)\b',
        r'\bvision\s+(?:insurance|cover|plan)\b',
        r'\bseguro\s+dental\b',
        r'\bwellness\s+(?:program|benefit)\b',
        r'\bprivate\s+(?:medical|health)\b',
    ],
    "guarderia": [
        r'\bguarder[ií]a\b',
        r'\bcheque\s+guarder[ií]a\b',
        r'\bayuda\s+guarder[ií]a\b',
        r'\bcheque\s+beb[eé]\b',
        r'\bchildcare\b',
        r'\bchild\s*care\b',
        r'\bdaycare\b',
        r'\bnursery\b',
        r'\bkindergarten\b',
    ],
    "transporte": [
        r'\babono\s+(?:de\s+)?transporte\b',
        r'\btarjeta\s+(?:de\s+)?transporte\b',
        r'\bticket\s+transporte\b',
        r'\bayuda\s+(?:al?\s+)?transporte\b',
        r'\btransport\s+(?:allowance|benefit|subsidy|voucher)\b',
        r'\bcommut(?:ing|er)\s+(?:allowance|benefit|support)\b',
        r'\bparking\b',
        r'\bshuttle\b',
        r'\btransporte\s+(?:p[uú]blico|gratuito|empresa)\b',
        r'\btravel\s+allowance\b',
    ],
    "teletrabajo": [
        r'\bteletrabajo\b',
        r'\btrabajo\s+remoto\b',
        r'\bremote\s+work\b',
        r'\bwork\s+from\s+home\b',
        r'\bwfh\b',
        r'\bmodelo\s+h[ií]brido\b',
        r'\bhybrid\s+(?:work|model|role|position)\b',
        r'\bhome\s+office\b',
        r'\bflexible\s+(?:work|location)\b',
        r'\bremotely\b',
        r'\bremote[\s-]+first\b',
        r'\bfully\s+remote\b',
        r'\b100%?\s+remoto\b',
        r'\bremote\s+(?:position|role|opportunity)\b',
        r'\btrabajo\s+(?:en\s+)?casa\b',
        r'\bwork\s+anywhere\b',
    ],
    "curso": [
        r'\bcursos?\b',
        r'\bcertificaci(?:ones?|ón)\b',
        r'\bcertification[s]?\b',
        r'\bbudget\s+(?:de\s+)?formaci[oó]n\b',
        r'\btraining\s+budget\b',
        r'\blearning\s+budget\b',
        r'\budemy\b',
        r'\bcoursera\b',
        r'\blinkedin\s+learning\b',
        r'\bpluralsight\b',
        r'\beducation\s+(?:allowance|budget|stipend|reimbursement)\b',
        r'\btuition\s+(?:reimbursement|assistance)\b',
        r'\bcertification\s+(?:reimbursement|support|sponsorship)\b',
    ],
    "vehiculo": [
        r'\bcoche\s+(?:de\s+)?empresa\b',
        r'\bveh[ií]culo\s+(?:de\s+)?empresa\b',
        r'\bcompany\s+car\b',
        r'\bleasing\s+(?:de\s+)?coche\b',
        r'\bflota\s+(?:de\s+)?veh[ií]culos?\b',
        r'\bcar\s+(?:allowance|lease|scheme)\b',
        r'\brenting\s+(?:de\s+)?(?:coche|veh[ií]culo)\b',
    ],
    "comedor": [
        r'\bcomedor\b',
        r'\bcafeter[ií]a\b',
        r'\bticket\s+restaurante\b',
        r'\bcheque\s+(?:comida|gourmet|restaurante)\b',
        r'\bvale\s+(?:de\s+)?comida\b',
        r'\blunch\s+(?:voucher|allowance)\b',
        r'\bmeal\s+(?:voucher|allowance|benefit|subsidy)\b',
        r'\bticket\s+gourmet\b',
        r'\bfood\s+(?:allowance|voucher|subsidy)\b',
        r'\brestaurant\s+(?:ticket|voucher|card)\b',
        r'\btarjeta\s+restaurante\b',
        r'\bcanteen\b',
        r'\bsubsidized\s+(?:meals?|food|lunch|canteen)\b',
        r'\bfree\s+(?:meals?|food|lunch|snacks?|breakfast)\b',
        r'\bsnacks?\b(?=.*(?:free|office|kitchen|unlimited))',
    ],
}


def detect_keyword(text: str, patterns: list[str], case_sensitive: bool = False) -> int:
    """Devuelve 1 si algún patrón coincide en el texto, 0 si no."""
    if pd.isna(text) or not text:
        return 0
    flags = 0 if case_sensitive else re.IGNORECASE
    for pattern in patterns:
        if re.search(pattern, str(text), flags):
            return 1
    return 0


def detect_r_language(text: str) -> int:
    """
    Detección especial para R: necesita case-sensitive para los patterns
    que buscan 'R' en mayúscula y case-insensitive para los demás.
    """
    if pd.isna(text) or not text:
        return 0
    text = str(text)
    
    # Patterns case-insensitive (nombres propios de paquetes/herramientas)
    ci_patterns = [
        r'\brstudio\b',
        r'\br\s+studio\b',
        r'\btidyverse\b',
        r'\bggplot2?\b',
        r'\bdplyr\b',
        r'\bcran\b',
    ]
    for p in ci_patterns:
        if re.search(p, text, re.IGNORECASE):
            return 1
    
    # Patterns case-sensitive (distinguir R mayúscula de "r" genérica)
    cs_patterns = [
        r'\bR\s+programming\b',
        r'\bprogramming\s+in\s+R\b',
        # R junto a otros lenguajes (case-insensitive para el lenguaje, sensitive para R)
        r'(?i:python|sql|sas|stata|spss|matlab|scala|java|tableau|excel)\s*(?:/|,\s*|;\s*|and\s+|y\s+|or\s+|o\s+|&\s*)\s*R\b',
        r'\bR\s*(?:/|,\s*|;\s*|and\s+|y\s+|or\s+|o\s+|&\s*)\s*(?i:python|sql|sas|stata|spss|matlab|scala|java|tableau|excel)',
        # R for / in / with
        r'\bexperience\s+(?:in|with)\s+R\b',
        r'\bknowledge\s+of\s+R\b',
        r'\bR\s+language\b',
        # R para estadística/análisis
        r'\bR\s+(?:for|para)\s+(?i:statistical|statistic|data|análisis|estad[ií]stic)',
        # R u otros / R and other / R or similar
        r'\bR\s+(?:u\s+otros|and\s+(?:spreadsheet|other)|or\s+(?:similar|other|equivalent))',
        # R como skill en lista: "R, and spreadsheets" / "R,"
        r'\bR,\s+(?:and|or|y|o)\s+',
        # R al final de lista: "Python, R." / "SQL and R" / "Python or R" / "Python o R"
        r'(?i:python|sql|sas|stata|spss|matlab|scala|java|tableau|excel)\s+(?:and|or|y|o|u)\s+R\b',
        r'(?i:python|sql|sas|stata|spss|matlab|scala|java|tableau|excel),\s*R\b',
        # Listas separadas por comas con R: "Python, R, SQL" or "SQL, R,"
        r'(?i:python|sql|sas|stata|spss|matlab|scala|java|tableau|excel),\s*R[,;\s]',
        # "in R" / "en R" al final de frase o antes de puntuación
        r'\b(?:in|en|con)\s+R[.\s,;)\r\n]',
        # Language lists with colon
        r'(?i:languages?|lenguajes?|tools?|herramientas?)\s*:.*\bR\b',
        # "such as R" / "como R" / "including R" / "like R"
        r'(?i:such\s+as|como|including|like|incluyendo)\s+.*?\bR\b',
        # 'R' between quotes
        r"""['"]\s*R\s*['"]""",
        # "coding in R" / "programación en R"
        r'(?i:coding|programm?ing|programación)\s+(?:in|en|con)\s+R\b',
    ]
    for p in cs_patterns:
        if re.search(p, text):
            return 1
    
    # Pattern en español case-sensitive
    es_patterns = [
        r'\bexperiencia\s+(?:en|con)\s+R\b',
        r'\bconocimientos?\s+de\s+R\b',
        r'\blenguajes?\s*:.*\bR\b',
        r'\blenguaje\s+R\b',
        r'\bR\s+u\s+otros\s+lenguajes\b',
    ]
    for p in es_patterns:
        if re.search(p, text):
            return 1
    
    return 0


def aplicar_prompt4(archivo_csv: str, archivo_salida: str = None):
    """
    Aplica la lógica del Prompt Maestro 4 sobre el CSV completo.
    Lee descripciones y actualiza las 25 columnas de herramientas/beneficios.
    """
    print(f"📖 Leyendo {archivo_csv}...")
    df = pd.read_csv(archivo_csv)
    
    desc_col = ' Description'
    if desc_col not in df.columns:
        # Intentar sin espacio
        if 'Description' in df.columns:
            desc_col = 'Description'
        else:
            print("❌ No se encontró columna de descripción")
            return None
    
    total = len(df)
    print(f"📊 Total registros: {total}")
    
    # ── Aplicar detección de herramientas ──
    print("\n🔧 Detectando herramientas tecnológicas...")
    tools_cols = list(TOOLS_PATTERNS.keys())
    
    # Guardar valores originales para comparar
    original_tools = {}
    for col in tools_cols:
        if col in df.columns:
            original_tools[col] = df[col].copy()
    
    for col, patterns in TOOLS_PATTERNS.items():
        if col == "r":
            df[col] = df[desc_col].apply(detect_r_language)
        else:
            df[col] = df[desc_col].apply(lambda x: detect_keyword(x, patterns))
    
    # ── Aplicar detección de beneficios ──
    print("🎁 Detectando beneficios laborales...")
    benefits_cols = list(BENEFITS_PATTERNS.keys())
    
    original_benefits = {}
    for col in benefits_cols:
        if col in df.columns:
            original_benefits[col] = df[col].copy()
    
    for col, patterns in BENEFITS_PATTERNS.items():
        df[col] = df[desc_col].apply(lambda x: detect_keyword(x, patterns))
    
    # ── Estadísticas ──
    print("\n" + "="*60)
    print("📊 ESTADÍSTICAS DE HERRAMIENTAS")
    print("="*60)
    for col in tools_cols:
        count = df[col].sum()
        pct = count / total * 100
        changed = ""
        if col in original_tools:
            diff = (df[col] != original_tools[col]).sum()
            if diff > 0:
                changed = f"  (🔄 {diff} cambios)"
        print(f"  {col:12s}: {count:4d} ({pct:5.1f}%){changed}")
    
    print(f"\n  Sin ninguna herramienta: {(df[tools_cols].sum(axis=1) == 0).sum()}")
    
    print("\n" + "="*60)
    print("🎁 ESTADÍSTICAS DE BENEFICIOS")
    print("="*60)
    for col in benefits_cols:
        count = df[col].sum()
        pct = count / total * 100
        changed = ""
        if col in original_benefits:
            diff = (df[col] != original_benefits[col]).sum()
            if diff > 0:
                changed = f"  (🔄 {diff} cambios)"
        print(f"  {col:12s}: {count:4d} ({pct:5.1f}%){changed}")
    
    print(f"\n  Sin ningún beneficio: {(df[benefits_cols].sum(axis=1) == 0).sum()}")
    
    # Total cambios
    total_cambios = 0
    for col in tools_cols + benefits_cols:
        orig = original_tools.get(col, original_benefits.get(col))
        if orig is not None:
            total_cambios += (df[col] != orig).sum()
    print(f"\n✏️  Total de celdas modificadas: {total_cambios}")
    
    # ── Guardar ──
    if archivo_salida is None:
        archivo_salida = archivo_csv
    
    df.to_csv(archivo_salida, index=False)
    print(f"\n💾 Guardado en: {archivo_salida}")
    
    return df


if __name__ == "__main__":
    archivo = sys.argv[1] if len(sys.argv) > 1 else "data/JOBS.csv"
    salida = sys.argv[2] if len(sys.argv) > 2 else None
    aplicar_prompt4(archivo, salida)
