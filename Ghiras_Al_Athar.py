
import streamlit as st
from openai import OpenAI

# 1. إعداد الاتصال
client = OpenAI(
    api_key="sk-7p8P9Ebrc_--3jmkE5Em4A", 
    base_url="https://elmodels.ngrok.app/v1"
)

# 2. إعدادات الصفحة
st.set_page_config(page_title="غِراس الأثر", layout="wide")

# 3. التنسيق الجمالي المصحح (بدون شاشة سوداء)
st.markdown("""
    <style>
    /* إعداد الخلفية الأساسية */
    .stApp {
        background-color: #f4f7f5;
        background-image: 
            radial-gradient(circle at 20% 30%, rgba(74, 222, 128, 0.05) 0%, transparent 40%),
            radial-gradient(circle at 80% 70%, rgba(27, 48, 34, 0.05) 0%, transparent 40%);
    }

    /* إضافة التموجات بطريقة آمنة لا تغطي الشاشة */
    .stApp [data-testid="stHeader"] { background: transparent; }
    
    /* حركة الوميض للحاويات الممتلئة */
    @keyframes blink {
        0% { border-color: #dc2626; box-shadow: 0 0 10px #dc2626; }
        50% { border-color: transparent; box-shadow: none; }
        100% { border-color: #dc2626; box-shadow: 0 0 10px #dc2626; }
    }
    .full-bin-blink {
        animation: blink 1s linear infinite;
        border: 6px solid #dc2626 !important;
    }

    /* تنسيق السلوقن كشعار */
    .brand-slogan {
        display: flex; align-items: center; justify-content: center; gap: 15px; margin-bottom: 40px;
    }
    .slogan-line { height: 2px; width: 60px; background: #2d5a27; opacity: 0.3; }
    .slogan-text { color: #2d5a27; font-weight: 700; font-size: 1.3rem; }

    /* بطاقات التصميم الزجاجي */
    .glass-card {
        background: rgba(255, 255, 255, 0.9);
        padding: 20px;
        border-radius: 25px;
        border: 1px solid rgba(27, 48, 34, 0.1);
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.05);
        text-align: center;
        margin-bottom: 25px;
    }
    .header-text { color: #000000 !important; font-weight: 900 !important; font-size: 1.5rem !important; }
    
    /* الحاويات */
    .bin-container {
        border: 5px solid #1e293b; border-radius: 30px; height: 220px; width: 110px;
        margin: auto; position: relative; background: white; overflow: hidden;
    }
    .bin-fill { position: absolute; bottom: 0; width: 100%; transition: height 1s ease-in-out; }
    
    /* النتائج */
    .result-card {
        background: #ffffff;
        border-right: 8px solid #1b3022;
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin-top: 15px;
        text-align: right;
    }
    
    p, span, label, [data-testid="stMetricValue"] { color: #000000 !important; font-weight: 800 !important; }
    
    /* الأزرار */
    div.stButton > button { background-color: #1b3022 !important; border-radius: 12px; height: 3.5em; width: 100%; border: none; }
    div.stButton > button p, div[data-testid="stFileUploader"] p, div[data-testid="stFileUploader"] span {
        color: #ffffff !important; font-weight: 900 !important;
    }
    div[data-testid="stFileUploader"] section {
        background-color: #1b3022 !important; border: 2px dashed #4ade80 !important; border-radius: 15px;
    }
    .reset-btn button { background-color: #dc2626 !important; margin-top: 20px; }
    </style>
    """, unsafe_allow_html=True)

# 4. إدارة الحالة
if 'org_lv' not in st.session_state: st.session_state.org_lv = 10
if 'pla_lv' not in st.session_state: st.session_state.pla_lv = 10
if 'stats' not in st.session_state: st.session_state.stats = {"org": 0, "pla": 0}
if 'last_txt' not in st.session_state: st.session_state.last_txt = ""
if 'result_label' not in st.session_state: st.session_state.result_label = ""
if 'target_color' not in st.session_state: st.session_state.target_color = "#ffffff"
if 'border_color' not in st.session_state: st.session_state.border_color = "#1b3022"

# 5. التنبيهات
if st.session_state.org_lv >= 100: st.warning("⚠️ تنبيه: الحاوية العضوية ممتلئة!")
if st.session_state.pla_lv >= 100: st.warning("⚠️ تنبيه: حاوية البلاستيك ممتلئة!")

# العنوان والسلوقن
st.markdown('<h1 style="text-align:center; color:#1b3022; font-weight:900; margin-bottom:10px;">🌱 غِراس الأثر</h1>', unsafe_allow_html=True)
st.markdown('<div class="brand-slogan"><div class="slogan-line"></div><div class="slogan-text">مِنَ الهَدَر نَزرع الأثر</div><div class="slogan-line"></div></div>', unsafe_allow_html=True)

col1, col2 = st.columns([1, 1.2], gap="large")

with col1:
    st.markdown('<div class="glass-card"><p class="header-text">🎤 مركز التحكم الصوتي</p></div>', unsafe_allow_html=True)
    up = st.file_uploader("ارفع الصوت", type=['wav'], label_visibility="collapsed")
    if up: st.audio(up)
    
    if st.button("بدء التحليل والفرز"):
        if up:
            try:
                with st.spinner('جاري التحليل...'):
                    up.seek(0)
                    res = client.audio.transcriptions.create(model="elm-asr", language="ar", file=("audio.wav", up.read()))
                    text = res.text.strip()
                    st.session_state.last_txt = text
                    
                    if any(x in text for x in ["خبز", "أكل", "طعام", "عضوي", "تمر", "فواكه", "خضار", "اكل"]):
                        st.session_state.org_lv = min(100, st.session_state.org_lv + 20)
                        st.session_state.stats['org'] += 1
                        st.session_state.result_label = "تم التوجيه إلى: الحاوية العضوية ✅"
                        st.session_state.target_color = "#f0fff4"; st.session_state.border_color = "#22c55e"
                    elif any(x in text for x in ["بلاستيك", "علبة", "علبه", "كيس", "قارورة", "مويه", "بلاستك", "قاروره", "صحن"]):
                        st.session_state.pla_lv = min(100, st.session_state.pla_lv + 20)
                        st.session_state.stats['pla'] += 1
                        st.session_state.result_label = "تم التوجيه إلى: حاوية البلاستيك 🥤"
                        st.session_state.target_color = "#eff6ff"; st.session_state.border_color = "#3b82f6"
                    else:
                        st.session_state.result_label = "عذراً، لم يتم التعرف على نوع النفايات ⚠️"
                        st.session_state.target_color = "#f9fafb"; st.session_state.border_color = "#9ca3af"
                st.rerun()
            except Exception as e: st.error(f"خطأ: {e}")

    if st.session_state.last_txt:
        st.markdown(f'<div class="result-card"><p style="margin:0; font-size:0.9rem; color:#666 !important;">🔍 النص المكتشف:</p><p style="margin:0; font-size:1.1rem;">{st.session_state.last_txt}</p></div><div class="result-card" style="border-right-color: {st.session_state.border_color}; background: {st.session_state.target_color};"><p style="margin:0; font-size:0.9rem; color:#666 !important;">🎯 النتيجة النهائية:</p><p style="margin:0; font-size:1.1rem; color:#1b3022 !important;">{st.session_state.result_label}</p></div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="glass-card"><p class="header-text">🚮 مراقبة الحاويات الحية</p></div>', unsafe_allow_html=True)
    b1, b2 = st.columns(2)
    org_class = "full-bin-blink" if st.session_state.org_lv >= 100 else ""
    pla_class = "full-bin-blink" if st.session_state.pla_lv >= 100 else ""
    
    with b1:
        st.markdown(f'<div style="text-align:center;"><div class="bin-container {org_class}"><div class="bin-fill" style="height:{st.session_state.org_lv}%; background:#22c55e;"></div></div><p>عضوي<br>{st.session_state.org_lv}%</p></div>', unsafe_allow_html=True)
    with b2:
        st.markdown(f'<div style="text-align:center;"><div class="bin-container {pla_class}"><div class="bin-fill" style="height:{st.session_state.pla_lv}%; background:#3b82f6;"></div></div><p>بلاستيك<br>{st.session_state.pla_lv}%</p></div>', unsafe_allow_html=True)

st.markdown('<div class="glass-card" style="margin-top:20px;"><p class="header-text">📊 مؤشرات الأداء البيئي</p></div>', unsafe_allow_html=True)
m1, m2, m3 = st.columns(3)
m1.metric("إجمالي العضوي", st.session_state.stats['org'])
m2.metric("إجمالي البلاستيك", st.session_state.stats['pla'])
m3.metric("العمليات الكلية", sum(st.session_state.stats.values()))

_, reset_col, _ = st.columns([1, 1, 1])
with reset_col:
    st.markdown('<div class="reset-btn">', unsafe_allow_html=True)
    if st.button("♻️ تصفير البيانات"):
        st.session_state.org_lv = 10; st.session_state.pla_lv = 10; st.session_state.stats = {"org": 0, "pla": 0}
        st.session_state.last_txt = ""; st.session_state.result_label = ""; st.session_state.target_color = "#ffffff"; st.session_state.border_color = "#1b3022"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
