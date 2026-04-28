import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import json
import glob
import os

# הגדרות עמוד רחבות - דגם ישראל 2027
st.set_page_config(page_title="בגרות הייטק 360", layout="wide", initial_sidebar_state="collapsed")

def normalize_columns(df):
    """מנרמל שמות עמודות כדי שהמערכת תזהה נתונים מקבצי משרד החינוך השונים"""
    mapping = {
        'סמל מוסד': ['סמל מוסד', 'סמל בית ספר', 'סמל', 'School ID', 'סמל מוסד  '],
        'שם מוסד': ['שם מוסד', 'שם בית הספר', 'School Name'],
        'מחוז': ['מחוז', 'מחוז תקשוב', 'District', 'מחוז תקשוב '],
        'רשות': ['רשות', 'שם רשות', 'Authority', 'שם רשות '],
        'מחזור סיום': ['מחזור סיום', 'שנה', 'Year'],
        'לומדים בי"ב': ['לומדים בי"ב', 'סה"כ בשכבה', 'Cohort', 'לומדים בי""ב'],
        'בגרוטק ללא אנגלית': [
            'בגרוטק (ללא אנגלית)', 
            'בגרוטק ללא אנגלית', 
            'זכאים לבגרוטק ללא אנגלית',
            'שיעור הזכאים לבגרות שנבחנו במתמטיקה 5 ומדעי המחשב 5 יח"ל או פיסיקה 5 יח"ל'
        ],
        'בגרוטק כיתה י': ['בגרוטק כיתה י', 'בגרוטק י', 'בנים בכיתה י רשומים', 'כמה בנים בכיתה י רשומים למסלול בגרות הייטק'],
        'בגרוטק כיתה יא': ['בגרוטק כיתה יא', 'בגרוטק יא', 'בנים בכיתה יא רשומים', 'כמה בנים בכיתה יא רשומים למסלול בגרות הייטק'],
        'עוברים מתמטיקה 5': ['עוברים מתמטיקה 5', 'מתמטיקה 5 עוברים', 'עוברים במתמטיקה ברמה של 5 יח"ל'],
        'נכשלים מתמטיקה 5': ['נכשלים מתמטיקה 5', 'מתמטיקה 5 נכשלים', 'לא עברו מתמטיקה 5'],
        'עוברים פיסיקה 5': ['עוברים פיסיקה 5', 'פיסיקה 5 עוברים', 'עוברים בפיסיקה ברמה של 5 יח"ל'],
        'עוברים מדעי המחשב 5': ['עוברים מדעי המחשב 5', 'מדמ"ח 5 עוברים', 'עוברים במדעי המחשב ברמה של 5 יח"ל'],
        'שם המפקח': ['שם המפקח', 'מפקח', 'Supervisor']
    }
    
    new_cols = {}
    for standard, aliases in mapping.items():
        for alias in aliases:
            for col in df.columns:
                if alias.strip() == str(col).strip() or alias in str(col):
                    new_cols[col] = standard
                    break
    return df.rename(columns=new_cols)

def load_smart_engine():
    """מנוע הסריקה של כלל קבצי ה-CSV בתיקייה"""
    historical_frames = []
    flow_frames = []
    
    csv_files = glob.glob("*.csv")
    
    for file in csv_files:
        try:
            try:
                df = pd.read_csv(file, encoding='utf-8-sig')
            except:
                df = pd.read_csv(file, encoding='cp1255')
            
            df = normalize_columns(df)
            cols = df.columns.tolist()
            
            if 'מחזור סיום' in cols:
                historical_frames.append(df)
            if 'בגרוטק כיתה י' in cols or 'בגרוטק כיתה יא' in cols:
                flow_frames.append(df)
        except:
            continue
            
    hist_all = pd.concat(historical_frames, ignore_index=True) if historical_frames else pd.DataFrame()
    flow_all = pd.concat(flow_frames, ignore_index=True) if flow_frames else pd.DataFrame()
    
    if not hist_all.empty and 'סמל מוסד' in hist_all.columns:
        hist_all['סמל מוסד'] = hist_all['סמל מוסד'].astype(str).str.split('.').str[0]
    if not flow_all.empty and 'סמל מוסד' in flow_all.columns:
        flow_all['סמל מוסד'] = flow_all['סמל מוסד'].astype(str).str.split('.').str[0]
        
    return {
        "historical": hist_all.fillna(0).to_dict(orient='records'),
        "flow": flow_all.fillna(0).to_dict(orient='records')
    }

# הפעלת המנוע והזרקת הנתונים ל-React
try:
    data_payload = load_smart_engine()
except Exception as e:
    st.error(f"שגיאה בטעינת הנתונים: {e}")
    data_payload = {"historical": [], "flow": []}

try:
    with open("bagrut_tech_dashboard.jsx", "r", encoding="utf-8") as f:
        react_code = f.read()
except:
    react_code = "// Interface logic not found"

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
        body {{ background-color: #f8fafc; margin: 0; padding: 0; overflow-x: hidden; }}
    </style>
</head>
<body>
    <div id="root"></div>
    <script type="text/babel">
        const GLOBAL_RAW_DATA = {json.dumps(data_payload, ensure_ascii=False)};
        {react_code}
        const root = ReactDOM.createRoot(document.getElementById('root'));
        root.render(<App />);
    </script>
</body>
</html>
"""

components.html(html_code, height=4500, scrolling=True)