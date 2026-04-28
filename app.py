import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import json
import glob
import os

# הגדרות עמוד - ישראל 2027
st.set_page_config(page_title="בגרות הייטק 360", layout="wide", initial_sidebar_state="collapsed")

def normalize_columns(df):
    """מנוע נרמול עמודות חכם - מזהה מדד 'בגרוטק ללא אנגלית'"""
    mapping = {
        'סמל_מוסד': ['סמל מוסד', 'סמל בית ספר', 'סמל', 'סמל מוסד  '],
        'שם_מוסד': ['שם מוסד', 'שם בית הספר', 'School Name'],
        'מחוז': ['מחוז', 'מחוז תקשוב', 'District', 'מחוז תקשוב '],
        'רשות': ['רשות', 'שם רשות', 'Authority', 'שם רשות '],
        'מחזור_סיום': ['מחזור סיום', 'שנה', 'Year'],
        'לומדים_יב': ['לומדים בי"ב', 'סה"כ בשכבה', 'Cohort', 'לומדים בי""ב'],
        'בגרוטק_ללא_אנגלית': [
            'בגרוטק (ללא אנגלית)', 
            'בגרוטק ללא אנגלית', 
            'זכאים לבגרוטק ללא אנגלית',
            'שיעור הזכאים לבגרות שנבחנו במתמטיקה 5 ומדעי המחשב 5 יח"ל או פיסיקה 5 יח"ל',
            'בגרוטק 2024' # תמיכה בקבצי רשות
        ],
        'bt_grade_10': ['בגרוטק כיתה י', 'בגרוטק י', 'בנים בכיתה י רשומים למסלול בגרות הייטק', 'בגרוטק 2028'],
        'bt_grade_11': ['בגרוטק כיתה יא', 'בגרוטק יא', 'בנים בכיתה יא רשומים למסלול בגרות הייטק', 'בגרוטק 2027'],
        'math_pass': ['עוברים מתמטיקה 5', 'מתמטיקה 5 עוברים', 'עוברים במתמטיקה ברמה של 5 יח"ל'],
        'math_fail': ['נכשלים מתמטיקה 5', 'מתמטיקה 5 נכשלים', 'לא עברו מתמטיקה 5'],
        'supervisor': ['שם המפקח', 'מפקח', 'Supervisor']
    }
    
    new_cols = {}
    for standard, aliases in mapping.items():
        for alias in aliases:
            for col in df.columns:
                if alias.strip() == str(col).strip() or alias in str(col):
                    new_cols[col] = standard
                    break
    return df.rename(columns=new_cols)

def load_data_engine():
    """סורק את כל קבצי ה-CSV ומבצע Join"""
    historical_frames = []
    flow_frames = []
    
    csv_files = glob.glob("*.csv")
    
    for file in csv_files:
        try:
            # טעינה גמישה של קידודים
            try:
                df = pd.read_csv(file, encoding='utf-8-sig')
            except:
                df = pd.read_csv(file, encoding='cp1255')
            
            df = normalize_columns(df)
            cols = df.columns.tolist()
            
            if 'מחזור_סיום' in cols:
                historical_frames.append(df)
            if 'bt_grade_10' in cols or 'bt_grade_11' in cols:
                flow_frames.append(df)
        except:
            continue
            
    hist_all = pd.concat(historical_frames, ignore_index=True) if historical_frames else pd.DataFrame()
    flow_all = pd.concat(flow_frames, ignore_index=True) if flow_frames else pd.DataFrame()
    
    if not hist_all.empty and 'סמל_מוסד' in hist_all.columns:
        hist_all['סמל_מוסד'] = hist_all['סמל_מוסד'].astype(str).str.split('.').str[0]
    if not flow_all.empty and 'סמל_מוסד' in flow_all.columns:
        flow_all['סמל_מוסד'] = flow_all['סמל_מוסד'].astype(str).str.split('.').str[0]
        
    return {
        "historical": hist_all.fillna(0).to_dict(orient='records'),
        "flow": flow_all.fillna(0).to_dict(orient='records')
    }

# עיבוד נתונים
data_payload = load_data_engine()

# טעינת קוד ה-JSX
try:
    with open("bagrut_tech_dashboard.jsx", "r", encoding="utf-8") as f:
        react_code = f.read()
except:
    react_code = "// JSX File Missing"

# יצירת ה-HTML (מטפל בבעיית המסך הלבן ע"י טעינה בטוחה)
html_code = f"""
<!DOCTYPE html>
<html dir="rtl">
<head>
    <meta charset="UTF-8">
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
    <script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
    <script src="https://unpkg.com/recharts/umd/Recharts.js"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Assistant:wght@200;400;700;800&display=swap');
        * {{ font-family: 'Assistant', sans-serif; }}
        body {{ background-color: #f8fafc; margin: 0; padding: 0; }}
    </style>
</head>
<body>
    <div id="root"></div>
    <script type="text/babel">
        const GLOBAL_DATA = {json.dumps(data_payload, ensure_ascii=False)};
        {react_code}
        const root = ReactDOM.createRoot(document.getElementById('root'));
        root.render(<App />);
    </script>
</body>
</html>
"""

components.html(html_code, height=4500, scrolling=True)
