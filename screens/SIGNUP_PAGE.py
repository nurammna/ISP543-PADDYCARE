import streamlit as st


def render(ctx):
    _, col, _ = st.columns([1, 1.4, 1])

    with col:
        with st.container(border=True):
            ctx["auth_header"]()
            st.markdown(
                """
                <div class="auth-copy">
                    <div class="eyebrow">Join the field network</div>
                    <h2>Create your account</h2>
                    <p>Set up your farmer profile to record paddy health observations.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Outside the form so selecting "Other" immediately shows the text box
            state = st.selectbox(
                "State / district",
                ["Select location", "Selangor", "Perak", "Kedah", "Kelantan", "Johor", "Other"],
            )
            custom_state = ""
            if state == "Other":
                custom_state = st.text_input(
                    "Enter your state / district",
                    placeholder="e.g. Pahang / Melaka",
                )
            final_state = custom_state.strip() if state == "Other" else state

            with st.form("signup_form"):
                name = st.text_input("Full name")
                email = st.text_input("Email address")
                farm = st.text_input("Farm or field name")
                password = st.text_input("Create password", type="password")
                agree = st.checkbox("I agree to the terms")
                submitted = st.form_submit_button("Create account", use_container_width=True)

            if submitted:
                if (
                    not all([name.strip(), email.strip(), farm.strip(), password])
                    or state == "Select location"
                    or (state == "Other" and not final_state)
                    or not agree
                ):
                    st.warning("Please complete all fields.")
                else:
                    success, msg = ctx["register_user"](
                        email.strip(), password, name.strip(), farm.strip(), final_state
                    )
                    if success:
                        st.success(msg)
                    else:
                        st.error(msg)

            if st.button("Back to login", use_container_width=True):
                st.session_state.auth_screen = "LOGIN_PAGE"
                st.rerun()