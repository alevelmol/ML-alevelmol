import pandas as pd
import re
import numpy as np

def extract_salaries(description):
    if pd.isna(description):
        return None
    
    # Improved Regex:
    # 1. Allow escaped dots (\.), spaces, commas as separators
    # 2. Allow "between" prefix
    # 3. Allow "and" as range connector
    num_pattern = r'(?:\d{1,3}(?:(?:[.,\s]|\\[.])+\d{3})*(?:[.,]\d{2})?|\d+(?:[.,]\d{2})?)'
    range_conn = r'(?:-|to|/|y|—|and|a|hasta)'
    
    salary_pattern = rf'(?i)(?P<full>(?<![\d.,])(?:between\s+)?(?:(?P<min>{num_pattern})\s*(?P<min_k>[kK])?\s*{range_conn}\s*)?(?P<max>{num_pattern})\s*(?P<max_k>[kK])?\s*(?P<unit>€|\$|£|USD|GBP|euros?|libras?|dollars?|/hour|/hr|/h|/año|/year|/month|/mes|brutos?|netos?|b/a|/Yr\.?|annually|per annum))'
    
    matches = list(re.finditer(salary_pattern, description))
    
    results = []
    for m in matches:
        full_text = m.group('full').strip()
        
        # Post-filtering: ignore common false positives
        start, end = m.span()
        context = description[max(0, start-40):min(len(description), end+40)].lower()
        if any(word in context for word in ['raised', 'funding', 'valuation', '401k', 'stars', 'revenue']):
             continue

        # Extract numbers
        val_min = m.group('min')
        val_max = m.group('max')
        is_min_k = m.group('min_k')
        is_max_k = m.group('max_k')
        unit = m.group('unit').lower() if m.group('unit') else ""

        def parse_num(s, is_k):
            if not s: return None
            # Normalize: remove backslashes, spaces, dots (as thousand separators)
            s = s.replace('\\', '').replace(' ', '')
            
            # If both . and , are present: 1,234.56 or 1.234,56
            if '.' in s and ',' in s:
                if s.find('.') < s.find(','): # 1.234,56
                    s = s.replace('.', '').replace(',', '.')
                else: # 1,234.56
                    s = s.replace(',', '')
            else:
                # Only one separator. If it's dot/comma followed by 3 digits, it's thousand
                if re.search(r'[.,]\d{3}$', s):
                    s = s.replace('.', '').replace(',', '')
                else:
                    s = s.replace(',', '.')
            
            try:
                val = float(s)
                if is_k: val *= 1000
                elif val < 1000 and any(kw in unit for kw in ['k', 'k€', 'k$']):
                    val *= 1000
                return val
            except:
                return None

        n_max = parse_num(val_max, is_max_k)
        n_min = parse_num(val_min, is_min_k) if val_min else n_max
        
        # Adjust for period
        multiplier = 1
        if any(u in unit for u in ['hour', 'hr', '/h']):
            multiplier = 1760 
        elif any(u in unit for u in ['month', 'mes']):
            multiplier = 12
        
        if n_min: n_min *= multiplier
        if n_max: n_max *= multiplier
        
        # Validation
        if n_max and (n_max < 5000 or n_max > 800000):
            continue

        results.append((n_min, n_max, full_text))
    
    return results

def process_csv():
    df = pd.read_csv('data/JOBS_COMPLETO_GPT.csv')
    df.columns = df.columns.str.strip()
    total_jobs = len(df)
    
    extracted = df['Description'].apply(extract_salaries)
    
    df['min_salary_regex'] = extracted.apply(lambda x: x[0][0] if x and len(x) > 0 else np.nan)
    df['max_salary_regex'] = extracted.apply(lambda x: x[0][1] if x and len(x) > 0 else np.nan)
    df['salary_text_found'] = extracted.apply(lambda x: x[0][2] if x and len(x) > 0 else "")

    mask = df['min_salary_regex'].notna()
    count_explicit = mask.sum()
    percentage = (count_explicit / total_jobs) * 100

    print("\n" + "="*60)
    print(f"ANÁLISIS DE SALARIOS EXPLÍCITOS (REGEX)")
    print("="*60)
    print(f"Total de ofertas analizadas: {total_jobs}")
    print(f"Ofertas con salario explícito detectado: {count_explicit}")
    print(f"Porcentaje de cobertura: {percentage:.2f}%")
    print("-" * 60)

    # Compare with GPT
    comparison = df[mask][['Job', 'min_salary (GPT)', 'min_salary_regex', 'salary_text_found']]
    
    print("\nSample of extractions:")
    print(comparison.head(30))
    
    print("\n[INFO] El análisis ha terminado correctamente en memoria. No se ha generado ningún archivo nuevo.")

if __name__ == "__main__":
    process_csv()
