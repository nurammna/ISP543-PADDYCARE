from datetime import datetime
import streamlit as st


def render(ctx, user=None):
    ctx["page_header"](
        "Step 1 of 2",
        "What can you see in the field?",
        "Tick every symptom that matches your crop. Select How to check for guidance."
    )
    with st.form("symptoms_form"):
        selected = []
        for item in ctx["CHECKLIST"]:
            if st.checkbox(item["title"], key=item["id"]):
                selected.append(item["id"])
            with st.expander("How to check"):
                st.write(item["help"])
        photo = st.file_uploader("Upload field photo", type=["jpg", "jpeg", "png", "webp"])
        submitted = st.form_submit_button("Analyse symptoms", use_container_width=True)

    if not submitted:
        return

    if not selected and not photo:
        st.warning("Select at least one symptom or upload a field photo to continue.")
        return

    disease = ctx["pick_disease"](photo, selected)
    
    symptom_titles = [
        item["title"]
        for item in ctx["CHECKLIST"]
        if item["id"] in selected
    ]
    field_name = user["farm"] if user else "My field"
    now_str = datetime.now().strftime("%d %b %Y, %I:%M %p")

    # Simpan terus ke SQLite database
    ctx["save_diagnosis"](
        email=st.session_state.email,
        disease_name=disease["name"],
        risk=disease["risk"],
        field=field_name,
        timestamp=now_str,
        symptoms_list=symptom_titles,
        photo_uploaded=(photo is not None),
    )

    st.session_state.selected_symptoms = selected
    st.session_state.uploaded_photo = photo
    st.session_state.screen = "RESULT_PAGE"
    st.rerun()