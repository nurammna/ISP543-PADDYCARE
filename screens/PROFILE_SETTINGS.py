import streamlit as st


def render(ctx, user):
    ctx["page_header"](
        "Account",
        "Profile & settings.",
        "Manage your farmer details, notifications, and preferences."
    )
    st.markdown(
        f'<div class="card"><div style="font-size:3rem">👨🏽‍🌾</div>'
        f'<h2>{user["name"]}</h2><p>{user["role"]} · {user["farm"]}</p></div>',
        unsafe_allow_html=True
    )

    languages = ["English", "Bahasa Melayu"]
    current_lang = user.get("language", "English")
    lang_index = languages.index(current_lang) if current_lang in languages else 0

    with st.form("profile_form"):
        new_name = st.text_input("Full name", value=user["name"])
        new_farm = st.text_input("Farm / field name", value=user["farm"])
        new_phone = st.text_input("Phone number", value=user.get("phone", "+60 12 345 6789"))
        new_lang = st.selectbox("Language", languages, index=lang_index)

        if st.form_submit_button("Save changes", use_container_width=True):
            if not new_name.strip() or not new_farm.strip():
                st.warning("Name and farm/field name cannot be empty.")
            else:
                updated_user = ctx["update_user_profile"](
                    email=st.session_state.email,
                    name=new_name,
                    farm=new_farm,
                    phone=new_phone,
                    language=new_lang
                )
                if updated_user:
                    st.session_state.user = updated_user
                    st.success("Profile updated and saved!")
                    st.rerun()

    st.toggle("Disease alerts", value=True)
    st.caption("Notify me about high-risk reports in my area.")
    st.toggle("Weekly field reminder", value=True)