import pandas as pd
import re
import numpy as np

def extract_salaries(description):
    if pd.isna(description):
        return None
    
    # Version 1: Conservative Regex (7.46% coverage)
    num_pattern = r'(?:\d{1,3}(?:(?:[.,\s]|\\[.])+\d{3})*(?:[.,]\d{2})?|\d+(?:[.,]\d{2})?)'
    range_conn = r'(?:-|to|/|y|—|and|a|hasta)'
    
    salary_pattern = rf'(?i)(?P<full>(?<![\d.,])(?:between\s+)?(?:(?P<min>{num_pattern})\s*(?P<min_k>[kK])?\s*{range_conn}\s*)?(?P<max>{num_pattern})\s*(?P<max_k>[kK])?\s*(?P<unit>€|\$|£|USD|GBP|euros?|libras?|dollars?|/hour|/hr|/h|/año|/year|/month|/mes|brutos?|netos?|b/a|/Yr\.?|annually|per annum))'
    
    matches = list(re.finditer(salary_pattern, description))
    
    results = []
    for m in matches:
        full_text = m.group('full').strip()
        
        start, end = m.span()
        context = description[max(0, start-40):min(len(description), end+40)].lower()
        if any(word in context for word in ['raised', 'funding', 'valuation', '401k', 'stars', 'revenue']):
             continue

        val_min = m.group('min')
        val_max = m.group('max')
        is_min_k = m.group('min_k')
        is_max_k = m.group('max_k')
        unit = m.group('unit').lower() if m.group('unit') else ""

        def parse_num(s, is_k):
            if not s: return None
            s = s.replace('\\', '').replace(' ', '')
            if '.' in s and ',' in s:
                if s.find('.') < s.find(','): s = s.replace('.', '').replace(',', '.')
                else: s = s.replace(',', '')
            else:
                if re.search(r'[.,]\d{3}$', s): s = s.replace('.', '').replace(',', '')
                else: s = s.replace(',', '.')
            try:
                val = float(s)
                if is_k: val *= 1000
                elif val < 1000 and any(kw in unit for kw in ['k', 'k€', 'k$']): val *= 1000
                return val
            except: return None

        n_max = parse_num(val_max, is_max_k)
        n_min = parse_num(val_min, is_min_k) if val_min else n_max
        
        multiplier = 1
        if any(u in unit for u in ['hour', 'hr', '/h']): multiplier = 1760 
        elif any(u in unit for u in ['month', 'mes']): multiplier = 12
        
        if n_min: n_min *= multiplier
        if n_max: n_max *= multiplier
        n_avg = (n_min + n_max) / 2 if (n_min and n_max) else (n_min or n_max)

        if n_max and (n_max < 5000 or n_max > 800000): continue
        results.append((n_min, n_max, n_avg, full_text))
    
    return results

def process_csv():
    df = pd.read_csv('data/JOBS_COMPLETO_GPT.csv')
    df.columns = df.columns.str.strip()
    total_jobs = len(df)
    extracted = df['Description'].apply(extract_salaries)
    
    df['avg_salary_regex'] = extracted.apply(lambda x: x[0][2] if x and len(x) > 0 else np.nan)
    df['salary_text_found'] = extracted.apply(lambda x: x[0][3] if x and len(x) > 0 else "")

    mask = df['avg_salary_regex'].notna()
    output_path = 'docs/regex_comparison_v1_conservative.csv'
    
    comparison_df = df[mask][['Job', 'avg_salary (GPT)', 'avg_salary_regex', 'salary_text_found']].copy()
    
    # Calculate differences
    comparison_df['diff_abs'] = (comparison_df['avg_salary_regex'] - comparison_df['avg_salary (GPT)']).abs()
    comparison_df['diff_pct'] = (comparison_df['diff_abs'] / comparison_df['avg_salary (GPT)']) * 100
    
    comparison_df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"V1 (Conservador) - Cobertura: {mask.sum()/total_jobs:.2%} - Reporte: {output_path}")

if __name__ == "__main__":
    process_csv()
