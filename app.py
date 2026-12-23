import streamlit as st
import joblib
import os
from google import genai

# 1. Page Configuration
st.set_page_config(
    page_title="Scam Triage AI",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# 2. Modern Mobile & Web Responsive UI + Hide Streamlit Chrome/Icons
custom_css = (
    "<style>"
    "#MainMenu {visibility: hidden !important; display: none !important;}"
    "header {visibility: hidden !important; display: none !important;}"
    "footer {visibility: hidden !important; display: none !important;}"
    ".stDeployButton {display: none !important;}"
    ".viewerBadge_container__1QSob, .viewerBadge_link__qRIco, .viewerBadge_text__1JaDK,"
    "[data-testid='stToolbar'], [data-testid='stDecoration'], [data-testid='stStatusWidget'],"
    "[data-testid='stHeader'], [data-testid='manage-app-button'], [data-testid='stFooter']"
    " {display: none !important; visibility: hidden !important; height: 0 !important; width: 0 !important;}"
    ".stApp {background: linear-gradient(145deg, #0b1120 0%, #0f172a 50%, #111827 100%);"
    " color: #f8fafc; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;}"
    ".block-container {max-width: 720px; padding-top: 2rem !important; padding-bottom: 2.5rem !important;"
    " padding-left: 1.25rem !important; padding-right: 1.25rem !important;}"
    ".hero-card {background: rgba(30, 41, 59, 0.65); border: 1px solid rgba(148, 163, 184, 0.18);"
    " border-radius: 18px; padding: 1.6rem 1.5rem; margin-bottom: 1.5rem; text-align: center;"
    " backdrop-filter: blur(12px); box-shadow: 0 12px 32px rgba(0, 0, 0, 0.28);}"
    ".hero-badge {display: inline-block; background: rgba(56, 189, 248, 0.12); color: #38bdf8;"
    " border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 999px; padding: 0.25rem 0.85rem;"
    " font-size: 0.78rem; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase; margin-bottom: 0.75rem;}"
    ".hero-title {font-size: 1.95rem; font-weight: 800; color: #f8fafc; margin: 0 0 0.45rem 0; line-height: 1.2;}"
    ".hero-subtitle {font-size: 0.96rem; color: #94a3b8; margin: 0; line-height: 1.5;}"
    ".stTextArea textarea {background-color: rgba(15, 23, 42, 0.85) !important; color: #f1f5f9 !important;"
    " border: 1px solid rgba(148, 163, 184, 0.28) !important; border-radius: 14px !important;"
    " padding: 0.95rem !important; font-size: 0.96rem !important; line-height: 1.5 !important;}"
    ".stTextArea textarea:focus {border-color: #38bdf8 !important; box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.18) !important;}"
    ".stTextArea label {color: #cbd5e1 !important; font-weight: 600 !important; font-size: 0.92rem !important;}"
    "div.stButton > button[kind='primary'] {background: linear-gradient(90deg, #0284c7 0%, #2563eb 100%) !important;"
    " color: #ffffff !important; border: none !important; border-radius: 12px !important;"
    " padding: 0.72rem 1.4rem !important; font-size: 1rem !important; font-weight: 600 !important;"
    " box-shadow: 0 6px 18px rgba(37, 99, 235, 0.35);}"
    "div.stButton > button[kind='secondary'] {background: rgba(30, 41, 59, 0.8) !important;"
    " color: #cbd5e1 !important; border: 1px solid rgba(148, 163, 184, 0.25) !important;"
    " border-radius: 12px !important; padding: 0.72rem 1rem !important; font-size: 0.95rem !important; font-weight: 500 !important;}"
    ".result-card {border-radius: 16px; padding: 1.25rem 1.35rem; margin-top: 1.25rem; margin-bottom: 1rem; border: 1px solid transparent;}"
    ".result-safe {background: rgba(16, 185, 129, 0.12); border-color: rgba(16, 185, 129, 0.35);}"
    ".result-warn {background: rgba(245, 158, 11, 0.12); border-color: rgba(245, 158, 11, 0.35);}"
    ".result-danger {background: rgba(239, 68, 68, 0.12); border-color: rgba(239, 68, 68, 0.38);}"
    ".result-header {display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.65rem;}"
    ".result-title {font-size: 1.15rem; font-weight: 700; margin: 0;}"
    ".result-score {font-size: 0.88rem; font-weight: 700; padding: 0.25rem 0.7rem; border-radius: 999px; background: rgba(15, 23, 42, 0.55);}"
    ".progress-track {width: 100%; height: 8px; background: rgba(15, 23, 42, 0.65); border-radius: 999px; overflow: hidden;}"
    ".progress-fill {height: 100%; border-radius: 999px;}"
    ".ai-card {background: rgba(30, 41, 59, 0.7); border: 1px solid rgba(148, 163, 184, 0.2);"
    " border-radius: 16px; padding: 1.25rem 1.35rem; margin-top: 0.75rem; color: #e2e8f0; line-height: 1.6;}"
    ".ai-card-label {font-size: 0.78rem; font-weight: 700; text-transform: uppercase;"
    " letter-spacing: 0.05em; color: #38bdf8; margin-bottom: 0.6rem;}"
    "@media (max-width: 640px) {"
    " .block-container {padding-top: 1.1rem !important; padding-left: 0.85rem !important; padding-right: 0.85rem !important;}"
    " .hero-card {padding: 1.25rem 1rem; border-radius: 14px;}"
    " .hero-title {font-size: 1.48rem;}"
    " .hero-subtitle {font-size: 0.88rem;}"
    " .result-card, .ai-card {padding: 1rem;}"
    " .result-title {font-size: 1.02rem;}"
    "}"
    "</style>"
)
st.markdown(custom_css, unsafe_allow_html=True)

# 3. Hero Header
hero_html = (
    '<div class="hero-card">'
    '<div class="hero-badge">ML + AI Security Screening</div>'
    '<h1 class="hero-title">🛡️ Smart Scam &amp; Phishing Triage</h1>'
    '<p class="hero-subtitle">Paste any suspicious SMS, WhatsApp, or email message '
    'to check its risk score and uncover hidden red flags.</p>'
    '</div>'
)
st.markdown(hero_html, unsafe_allow_html=True)

# 4. Load Trained ML Model & Vectorizer
@st.cache_resource
def load_artifacts():
    model = joblib.load("model.pkl")
    vectorizer = joblib.load("vectorizer.pkl")
    return model, vectorizer

model, vectorizer = load_artifacts()

# 5. Configure Gemini API Client (Works on Render & Streamlit Cloud)
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    try:
        api_key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        api_key = None

client = genai.Client(api_key=api_key) if api_key else None

# 6. Input State Management
if "msg_input" not in st.session_state:
    st.session_state.msg_input = ""

message = st.text_area(
    "Paste the message to analyze",
    key="msg_input",
    height=145,
    placeholder="Example: Dear Customer, your bank account will be restricted within 2 hours. Verify at https://sbi-yono-verify.in..."
)

# Responsive Button Row
col1, col2 = st.columns([3, 1])
with col1:
    analyze_clicked = st.button("Analyze Message", type="primary", use_container_width=True)
with col2:
    if st.button("Clear", type="secondary", use_container_width=True):
        st.session_state.msg_input = ""
        st.rerun()

# 7. Analysis Logic
if analyze_clicked:
    if not message.strip():
        st.warning("Please paste a message before clicking Analyze.")
    else:
        cleaned_text = message.strip().lower()
        vec = vectorizer.transform([cleaned_text])
        scam_index = list(model.classes_).index("scam")
        prob_scam = float(model.predict_proba(vec)[0][scam_index])
        pct = int(round(prob_scam * 100))

        if prob_scam < 0.40:
            card_class = "result-safe"
            title = "✅ Looks Safe"
            color = "#10b981"
        elif prob_scam < 0.70:
            card_class = "result-warn"
            title = "⚠️ Suspicious Message"
            color = "#f59e0b"
        else:
            card_class = "result-danger"
            title = "🚨 High-Risk Scam"
            color = "#ef4444"

        result_html = (
            f'<div class="result-card {card_class}">'
            f'<div class="result-header">'
            f'<p class="result-title" style="color: {color};">{title}</p>'
            f'<span class="result-score" style="color: {color};">Risk Score: {pct}%</span>'
            f'</div>'
            f'<div class="progress-track">'
            f'<div class="progress-fill" style="width: {pct}%; background-color: {color};"></div>'
            f'</div>'
            f'</div>'
        )
        st.markdown(result_html, unsafe_allow_html=True)

        if prob_scam < 0.40:
            st.caption("No high-risk scam patterns detected. Deep AI analysis was skipped to keep responses fast.")
        else:
            if client:
                with st.spinner("Analyzing manipulation tactics and red flags..."):
                    prompt = (
                        "You are a cybersecurity assistant. Analyze the suspicious message below "
                        "and respond strictly in clear, concise English.\n\n"
                        f'Message: "{message}"\n\n'
                        "Format your response with these three sections:\n"
                        "1. **Likely Scam Category** (e.g., Bank/KYC Phishing, Fake Job Offer, OTP Fraud, "
                        "Lottery/Prize Scam, Utility Threat, Delivery Scam).\n"
                        "2. **Red Flags Detected** (bullet points of only the tactics actually present in the text).\n"
                        "3. **Recommended Safe Action** (what the user should do right now)."
                    )
                    try:
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt,
                        )
                        st.markdown(
                            '<div class="ai-card"><div class="ai-card-label">AI Threat Breakdown</div>',
                            unsafe_allow_html=True
                        )
                        st.markdown(response.text)
                        st.markdown('</div>', unsafe_allow_html=True)
                    except Exception as e:
                        st.error(f"Could not generate AI explanation: {e}")
            else:
                st.warning("Missing GEMINI_API_KEY. Add it in Render Environment Variables to enable the AI threat breakdown.")
