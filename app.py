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
custom_css = """
<style>
/* Hide Streamlit header, menu, deploy button, Manage App button, and footer */
#MainMenu {visibility: hidden !important; display: none !important;}
header {visibility: hidden !important; display: none !important;}
footer {visibility: hidden !important; display: none !important;}
.stDeployButton {display: none !important;}
.viewerBadge_container__1QSob,
.viewerBadge_link__qRIco,
.viewerBadge_text__1JaDK,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stHeader"],
[data-testid="manage-app-button"],
[data-testid="stFooter"] {
    display: none !important;
    visibility: hidden !important;
    height: 0 !important;
    width: 0 !important;
}

/* Global App Background & Font */
.stApp {
    background: linear-gradient(145deg, #0b1120 0%, #0f172a 50%, #111827 100%);
    color: #f8fafc;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* Main container spacing (clean on desktop & mobile) */
.block-container {
    max-width: 720px;
    padding-top: 2rem !important;
    padding-bottom: 2.5rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
}

/* Hero Card */
.hero-card {
    background: rgba(30, 41, 59, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 18px;
    padding: 1.6rem 1.5rem;
    margin-bottom: 1.5rem;
    text-align: center;
    backdrop-filter: blur(12px);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.28);
}

.hero-badge {
    display: inline-block;
    background: rgba(56, 189, 248, 0.12);
    color: #38bdf8;
    border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 999px;
    padding: 0.25rem 0.85rem;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin-bottom: 0.75rem;
}

.hero-title {
    font-size: 1.95rem;
    font-weight: 800;
    color: #f8fafc;
    margin: 0 0 0.45rem 0;
    line-height: 1.2;
}

.hero-subtitle {
    font-size: 0.96rem;
    color: #94a3b8;
    margin: 0;
    line-height: 1.5;
}

/* Text Area Styling */
.stTextArea textarea {
    background-color: rgba(15, 23, 42, 0.85) !important;
    color: #f1f5f9 !important;
    border: 1px solid rgba(148, 163, 184, 0.28) !important;
    border-radius: 14px !important;
    padding: 0.95rem !important;
    font-size: 0.96rem !important;
    line-height: 1.5 !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.stTextArea textarea:focus {
    border-color: #38bdf8 !important;
    box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.18) !important;
}

.stTextArea label {
    color: #cbd5e1 !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
}

/* Primary Analyze Button */
div.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #0284c7 0%, #2563eb 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.72rem 1.4rem !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.01em;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.35);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}

div.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 8px 22px rgba(37, 99, 235, 0.5);
}

/* Secondary Clear Button */
div.stButton > button[kind="secondary"] {
    background: rgba(30, 41, 59, 0.8) !important;
    color: #cbd5e1 !important;
    border: 1px solid rgba(148, 163, 184, 0.25) !important;
    border-radius: 12px !important;
    padding: 0.72rem 1rem !important;
    font-size: 0.95rem !important;
    font-weight: 500 !important;
}

/* Result Cards */
.result-card {
    border-radius: 16px;
    padding: 1.25rem 1.35rem;
    margin-top: 1.25rem;
    margin-bottom: 1rem;
    border: 1px solid transparent;
}

.result-safe {
    background: rgba(16, 185, 129, 0.12);
    border-color: rgba(16, 185, 129, 0.35);
}

.result-warn {
    background: rgba(245, 158, 11, 0.12);
    border-color: rgba(245, 158, 11, 0.35);
}

.result-danger {
    background: rgba(239, 68, 68, 0.12);
    border-color: rgba(239, 68, 68, 0.38);
}

.result-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 0.65rem;
}

.result-title {
    font-size: 1.15rem;
    font-weight: 700;
    margin: 0;
}

.result-score {
    font-size: 0.88rem;
    font-weight: 700;
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
    background: rgba(15, 23, 42, 0.
