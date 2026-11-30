import streamlit as st

def render(ctx,user):
    ctx["page_header"]("Account","Profile & settings.","Manage your farmer details, notifications, and preferences.")
    st.markdown(f'<div class="card"><div style="font-size:3rem">👨🏽‍🌾</div><h2>{user["name"]}</h2><p>{user["role"]} · {user["farm"]}</p></div>',unsafe_allow_html=True)
    with st.form("profile_form"):
        st.text_input("Full name",value=user["name"]); st.text_input("Farm / field name",value=user["farm"]); st.text_input("Phone number",value="+60 12 345 6789"); st.selectbox("Language",["English","Bahasa Melayu"])
        if st.form_submit_button("Save changes",use_container_width=True): st.success("Profile updated for this demo.")
    st.toggle("Disease alerts",value=True); st.caption("Notify me about high-risk reports in my area."); st.toggle("Weekly field reminder",value=True)
