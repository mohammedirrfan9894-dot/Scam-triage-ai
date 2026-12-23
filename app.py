import streamlit as st
import joblib
import os
from google import genai

# 1. Page Configuration
st.set_page_config(
    page_title="Scam Triage AI",
    page_icon="🛡️",
    layout="centered"
)

# 2. Hide Streamlit menu, header, footer, deploy button, and badges
hide_st_style = """
<style>
#MainMenu {visibility: hidden;}
header {visibility: hidden;}
footer {visibility: hidden;}
.stDeployButton {display: none;}
.viewerBadge_container__1QSob,
.viewerBadge_link__qRIco,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="manage-app-button"] {
    display: none !important;
    visibility: hidden !important;
}
</style>
"""
st.markdown(hide_st_style, unsafe_allow_html=True)

# 3. App Title & Description
st.title("🛡️ Smart Scam & Phishing Triage")
st.write("Paste any SMS, WhatsApp, or email message below to analyze its risk level and detect scam red flags.")

# 4. Load Trained ML Model & Vectorizer
@st.cache_resource
def load_artifacts():
    model = joblib.load("model.pkl")
    vectorizer = joblib.load("vectorizer.pkl")
    return model, vectorizer

model, vectorizer = load_artifacts()

# 5. Configure Gemini API Client
api_key = st.secrets.get("GEMINI_API_KEY", os.environ.get("GEMINI_API_KEY"))
client = genai.Client(api_key=api_key) if api_key else None

# 6. User Input Section
message = st.text_area(
    "Paste the message to analyze:",
    height=140,
    placeholder="Example: Urgent! Your bank KYC has expired. Click bit.ly/kyc-fix within 2 hours to avoid account suspension."
)

if st.button("Analyze Message", type="primary", use_container_width=True):
    if not message.strip():
        st.warning("Please enter a message before clicking Analyze.")
    else:
        # Step A: Fast Local ML Screening
        cleaned_text = message.strip().lower()
        vec = vectorizer.transform([cleaned_text])
        scam_index = list(model.classes_).index("scam")
        prob_scam = model.predict_proba(vec)[0][scam_index]

        if prob_scam < 0.40:
            st.success(f"✅ **Looks Safe** — Scam probability: {prob_scam:.0%}")
            st.caption("No high-risk scam patterns detected. Gemini API call skipped to save quota and latency.")
        else:
            risk_label = "🚨 High-Risk Scam" if prob_scam >= 0.70 else "⚠️ Suspicious Message"
            st.error(f"**{risk_label}** — Scam probability: {prob_scam:.0%}")

            # Step B: Gemini AI Explanation (only triggered for flagged messages)
            if client:
                with st.spinner("Analyzing red flags with Gemini..."):
                    prompt = f"""
                    You are a cybersecurity assistant. Analyze the suspicious message below and respond strictly in clear, plain English.

                    Message: "{message}"

                    Provide a short, structured response with these three sections:
                    1. **Likely Scam Category** (e.g., Bank/KYC Phishing, Fake Job Offer, OTP Fraud, Lottery/Prize Scam, Utility Threat, Delivery Scam).
                    2. **Red Flags Detected** (list only the manipulation tactics actually present in the text, such as fake urgency, suspicious links, requests for OTP/PIN, or threats of account suspension).
                    3. **Recommended Safe Action** (clear next step the user should take right now).
                    """
                    try:
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt,
                        )
                        st.markdown(response.text)
                    except Exception as e:
                        st.error(f"Could not generate AI explanation: {e}")
            else:
                st.warning("Missing GEMINI_API_KEY. Add it to .streamlit/secrets.toml to enable AI explanations.")