import streamlit as st

def apply_styles():
    st.markdown("""
        <style>
        .block-container { max-width: 450px; padding-top: 2rem; padding-bottom: 2rem; }
        .logo-circle {
            width: 110px; height: 110px; border: 3px solid #1E293B; border-radius: 50%;
            display: flex; align-items: center; justify-content: center;
            margin: 0 auto 12px auto; background-color: #F8FAFC;
            color: #2563EB; font-weight: bold; font-size: 20px;
        }
        .app-title { text-align: center; font-size: 32px; font-weight: 800; color: #0F172A; margin-bottom: 2px; }
        .app-subtitle { text-align: center; font-size: 14px; color: #475569; margin-bottom: 20px; }
        .screen-header { text-align: center; font-size: 24px; font-weight: 700; color: #0F172A; margin-bottom: 14px; }
        .welcome-text { text-align: left; font-size: 16px; font-weight: 600; color: #1E293B; margin-bottom: 12px; }
        .field-label { text-align: left; font-size: 15px; font-weight: 700; color: #1E293B; margin-top: 6px; margin-bottom: 4px; }
        .role-btn-container div.stButton > button {
            width: 100%; height: 125px; border: 2.5px solid #1E293B; border-radius: 10px;
            background-color: #FFFFFF; color: #0F172A; font-size: 22px; font-weight: 700;
            display: flex; flex-direction: column; align-items: center; justify-content: center; margin-bottom: 12px;
        }
        .role-btn-container div.stButton > button:hover { border-color: #16A34A; background-color: #F0FDF4; color: #15803D; }
        div[data-baseweb="input"] > div { border: 2px solid #1E293B !important; border-radius: 6px !important; }
        .submit-btn-container div.stButton > button {
            width: 190px; height: 44px; border: 2px solid #1E293B; border-radius: 6px;
            background-color: #FFFFFF; color: #0F172A; font-size: 16px; font-weight: 700; margin: 10px auto 0 auto; display: block;
        }
        .submit-btn-container div.stButton > button:hover { background-color: #16A34A; color: #FFFFFF; border-color: #16A34A; }
        </style>
    """, unsafe_allow_html=True)

def render_header():
    st.markdown('<div class="logo-circle">Logo</div>', unsafe_allow_html=True)
    st.markdown('<div class="app-title">PaddyCare</div>', unsafe_allow_html=True)
    st.markdown('<div class="app-subtitle">Smart Rice Plant Disease Detection</div>', unsafe_allow_html=True)