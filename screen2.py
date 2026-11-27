import streamlit as st
from screens.styles import render_header

def show():
    with st.container(border=True):
        render_header()
        st.markdown('<div class="screen-header">Login</div>', unsafe_allow_html=True)

        st.markdown('<div class="field-label">Username</div>', unsafe_allow_html=True)
        login_username = st.text_input("Username", placeholder="Enter your username", label_visibility="collapsed")

        st.markdown('<div class="field-label">Password</div>', unsafe_allow_html=True)
        login_password = st.text_input("Password", placeholder="Enter your password", type="password", label_visibility="collapsed")

        col_rem, col_forgot = st.columns([1.2, 1])
        with col_rem:
            st.checkbox("Remember me")
        with col_forgot:
            st.markdown('<div style="display:flex; justify-content:flex-end;">', unsafe_allow_html=True)
            if st.button("Forgot password?", key="btn_forgot", type="tertiary"):
                st.info("Demo account: `farmer1` / `123`")
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="submit-btn-container">', unsafe_allow_html=True)
        login_clicked = st.button("Login", key="btn_login_submit")
        st.markdown('</div>', unsafe_allow_html=True)

        if login_clicked:
            matched = next(
                (u for u in st.session_state.users_db if u["username"] == login_username and u["password"] == login_password),
                None
            )
            if matched:
                st.session_state.current_user = matched
                st.session_state.page = "farmer_dashboard"
                st.rerun()
            else:
                st.error("Invalid username or password.")

        st.write("")
        c1, c2 = st.columns([1.8, 1])
        with c1:
            st.markdown("<p style='font-size:13px; text-align:right; padding-top:6px; margin:0;'>Don't have account?</p>", unsafe_allow_html=True)
        with c2:
            if st.button("Sign Up", key="link_signup", type="tertiary"):
                st.session_state.page = "screen3_signup"
                st.rerun()

        if st.button("← Change Role", key="back_role_login", type="tertiary"):
            st.session_state.page = "screen1_role"
            st.rerun()