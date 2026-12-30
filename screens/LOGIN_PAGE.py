import streamlit as st


def render(ctx):
    intro_col, login_col = st.columns([1.1, 0.9], gap="large")

    with intro_col:
        st.markdown(
            """
            <div class="login-intro">
                <div class="eyebrow">Your field companion</div>
                <h1>More confidence in every field check.</h1>
                <p>
                    PaddyCare helps paddy farmers make sense of crop symptoms,
                    learn about common diseases, and keep their field checks organised.
                </p>
                <div class="login-intro-features">
                    <div class="login-intro-feature">
                        <span>01</span>
                        <div>
                            <strong>Check symptoms</strong>
                            <small>Record what you see and get a useful starting point.</small>
                        </div>
                    </div>
                    <div class="login-intro-feature">
                        <span>02</span>
                        <div>
                            <strong>Learn about diseases</strong>
                            <small>Compare visible signs and practical next steps.</small>
                        </div>
                    </div>
                    <div class="login-intro-feature">
                        <span>03</span>
                        <div>
                            <strong>Keep track</strong>
                            <small>Review your previous crop-health checks.</small>
                        </div>
                    </div>
                </div>
                <div class="login-intro-note">
                    An early screening guide, not a laboratory diagnosis.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with login_col:
        with st.container(border=True, key="login-card"):
            ctx["auth_header"]()

            st.markdown(
                """
                <div class="auth-copy">
                    <div class="eyebrow">Sign in to your account</div>
                    <h2>Welcome back</h2>
                    <p>Continue to your PaddyCare dashboard.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.form("login_form"):
                email = st.text_input(
                    "Email address",
                    placeholder="you@gmail.com",
                    key="login_email",
                )
                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password",
                    key="login_password",
                )
                submitted = st.form_submit_button("Log in", use_container_width=True)

            if submitted:
                user = ctx["login"](email, password)

                if user:
                    st.session_state.authenticated = True
                    st.session_state.user = user
                    st.session_state.email = email.strip().lower()
                    for key in (
                        "diagnosed_disease",
                        "selected_symptoms",
                        "fired_rules",
                        "uploaded_photo",
                        "selected_cat",
                        "selected_var",
                        "selected_part",
                        "selected_color",
                        "symptom_step",
                        "checklist_field_photo",
                        "result_field_photo",
                    ):
                        st.session_state.pop(key, None)
                    st.session_state.screen = "FARMER_HOME"
                    st.session_state.screen_navigation = None
                    st.session_state.home_section = None
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

            st.markdown(
                """
                <div class="auth-signup">
                    <span class="mono">New to PaddyCare?</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button("Create a farmer account", use_container_width=True):
                st.session_state.auth_screen = "SIGNUP_PAGE"
                st.rerun()
