import streamlit as st

# Page configuration
st.set_page_config(
    page_title="PaddyCare - Smart Rice Plant Disease Detection",
    page_icon="🌾",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS styled for a wider landscape container
st.markdown("""
    <style>
    /* Widen the main container for a landscape desktop view */
    .block-container {
        max-width: 900px;
        padding-top: 3rem;
        padding-bottom: 3rem;
    }

    /* Circular Logo Placeholder */
    .logo-circle {
        width: 110px;
        height: 110px;
        border: 3px solid #1E293B;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 15px auto;
        background-color: #F8FAFC;
        color: #2563EB;
        font-weight: bold;
        font-size: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
    }

    /* App Title & Subtitle */
    .app-title {
        text-align: center;
        font-size: 36px;
        font-weight: 800;
        color: #0F172A;
        margin-bottom: 2px;
    }
    .app-subtitle {
        text-align: center;
        font-size: 16px;
        color: #475569;
        margin-bottom: 32px;
    }

    /* Welcome Prompt (centered to balance the landscape layout) */
    .welcome-text {
        text-align: center;
        font-size: 18px;
        font-weight: 600;
        color: #1E293B;
        margin-bottom: 20px;
    }

    /* Large Rectangular Role Buttons */
    div.stButton > button {
        width: 100%;
        height: 160px;
        border: 2.5px solid #1E293B;
        border-radius: 12px;
        background-color: #FFFFFF;
        color: #0F172A;
        font-size: 22px;
        font-weight: 700;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        transition: all 0.2s ease;
        margin-bottom: 12px;
    }

    div.stButton > button:hover {
        border-color: #16A34A;
        background-color: #F0FDF4;
        color: #15803D;
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.08);
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state for navigation between screens
if "page" not in st.session_state:
    st.session_state.page = "role_selection"

# --- SCREEN 1: ROLE SELECTION PAGE ---
if st.session_state.page == "role_selection":
    with st.container(border=True):
        # 1. Circular Logo
        st.markdown('<div class="logo-circle">Logo</div>', unsafe_allow_html=True)

        # 2. Title and Subtitle
        st.markdown('<div class="app-title">PaddyCare</div>', unsafe_allow_html=True)
        st.markdown('<div class="app-subtitle">Smart Rice Plant Disease Detection</div>', unsafe_allow_html=True)

        # 3. Welcome Text
        st.markdown('<div class="welcome-text">Welcome! Choose your role.</div>', unsafe_allow_html=True)

        # 4. Side-by-side Role Buttons for Landscape View
        col1, col2 = st.columns(2, gap="large")

        with col1:
            if st.button("🌱\n\nFarmer", key="btn_farmer"):
                st.session_state.page = "farmer_screen"
                st.rerun()

        with col2:
            if st.button("🛡️\n\nAdmin", key="btn_admin"):
                st.session_state.page = "admin_screen"
                st.rerun()

# --- PLACEHOLDER FOR NEXT SCREENS (Farmer) ---
elif st.session_state.page == "farmer_screen":
    with st.container(border=True):
        st.subheader("🌱 Farmer Portal")
        st.info("Ready for Screen 2 of your storyboard (e.g., Farmer Login / Leaf Image Upload).")
        if st.button("⬅ Back to Role Selection"):
            st.session_state.page = ""