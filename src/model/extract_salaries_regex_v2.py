import pandas as pd
import re
import numpy as np

def extract_salaries(description):
    if pd.isna(description):
        return None
    
    # Version 2: High Coverage Regex (23.36% coverage)
    num_pattern = r'(?:\d{1,3}(?:(?:[.,\s]|\\[.])+\d{3})*(?:[.,]\d{2})?|\d+(?:[.,]\d{2})?)'
    curr_pattern = r'(?:€|\$|£|USD|GBP|euros?|libras?|dollars?|EUR)'
    freq_pattern = r'(?:/hour|/hr|/h|/año|/year|/month|/mes|brutos?|netos?|b/a|/Yr\.?|annually|per\s+annum|per\s+month|/yr|/y|/mo|per\s+year|/day|/día)'
    range_conn = r'(?:-|to|/|y|—|and|a|hasta)'
    
    unit_pattern = rf'(?:{curr_pattern}|{freq_pattern}|{curr_pattern}\s*(?:/|per\s+)?{freq_pattern}|{freq_pattern}\s*{curr_pattern})'

    salary_pattern = rf'(?i)(?P<full>(?<![\d.,])(?:(?P<p_curr>{curr_pattern})\s*)?(?:between\s+)?(?:(?P<min>{num_pattern})\s*(?P<min_k>[kK])?\s*(?P<min_curr>{curr_pattern})?\s*{range_conn}\s*)?(?:(?P<m_curr>{curr_pattern})\s*)?(?P<max>{num_pattern})\s*(?P<max_k>[kK])?\s*(?P<unit>{unit_pattern})?)'
    
    matches = list(re.finditer(salary_pattern, description))
    results = []
    
    for m in matches:
        full_text = m.group('full').strip()
        has_curr = any(m.group(g) for g in ['p_curr', 'min_curr', 'm_curr']) or (m.group('unit') and re.search(curr_pattern, m.group('unit'), re.I))
        has_freq = m.group('unit') and re.search(freq_pattern, m.group('unit'), re.I)
        has_k = m.group('min_k') or m.group('max_k')
        
        start, end = m.span()
        pre_context = description[max(0, start-40):start].lower()
        has_salary_word = any(word in pre_context for word in ['salary', 'compensation', 'remuneración', 'banda', 'rango', 'pay', 'remuneration', 'ganar', 'sueldo', 'retribución', 'recompensa'])
        
        if not (has_curr or has_freq or has_k or has_salary_word): continue
        if re.fullmatch(r'401\(?k\)?', full_text, re.I): continue

        def parse_num(s, is_k, unit_text):
            if not s: return None
            s = s.replace('\\', '').replace(' ', '')
            if '.' in s and ',' in s:
                if s.find('.') < s.find(','): s = s.replace('.', '').replace(',', '.')
                else: s = s.replace(',', '')
            else:
                if re.search(r'[.,]\d{3}$', s): s = s.replace('.', '').replace(',', '')
                elif re.search(r'[.,]\d{1,2}$', s): s = s.replace(',', '.')
                else: s = s.replace('.', '').replace(',', '')
            try:
                val = float(s)
                if is_k or (val < 1000 and 'k' in unit_text.lower()): val *= 1000
                return val
            except: return None

        unit_str = (m.group('unit') or "").lower()
        n_max = parse_num(m.group('max'), m.group('max_k'), unit_str)
        n_min = parse_num(m.group('min'), m.group('min_k'), unit_str) if m.group('min') else n_max
        if not n_max: continue

        multiplier = 1
        if any(u in unit_str for u in ['hour', 'hr', '/h']): multiplier = 1760
        elif any(u in unit_str for u in ['month', 'mes', '/mo']): multiplier = 12
        elif any(u in unit_str for u in ['day', 'día']): multiplier = 220
        
        n_min *= multiplier
        n_max *= multiplier
        n_avg = (n_min + n_max) / 2
        
        if n_max < 5000 or n_max > 900000: continue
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
    output_path = 'docs/regex_comparison_v2_high_coverage.csv'
    
    comparison_df = df[mask][['Job', 'avg_salary (GPT)', 'avg_salary_regex', 'salary_text_found']].copy()
    
    # Calculate differences
    comparison_df['diff_abs'] = (comparison_df['avg_salary_regex'] - comparison_df['avg_salary (GPT)']).abs()
    comparison_df['diff_pct'] = (comparison_df['diff_abs'] / comparison_df['avg_salary (GPT)']) * 100
    
    comparison_df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"V2 (Alta Cobertura) - Cobertura: {mask.sum()/total_jobs:.2%} - Reporte: {output_path}")

if __name__ == "__main__":
    process_csv()
