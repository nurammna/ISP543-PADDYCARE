from datetime import datetime
<<<<<<< HEAD
import pandas as pd
import streamlit as st


@st.cache_data
def load_dataset():
    df = pd.read_csv("DATASET_PADDYCARE.csv")
    # Buang space untuk awal and hujung teks
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = df[col].astype(str).str.strip()
   
    return df
=======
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
>>>>>>> 3c81b006c47c82a10ac89eacf7a8e6ccdd1718a6

def render(ctx, user=None):
    with st.container(key="symptom-checklist-page"):
        st.markdown(
            """
            <style>
                .st-key-symptom-checklist-page > div[data-testid="stVerticalBlock"] {
                    max-width: 900px;
                    margin: 0 auto;
                    padding: clamp(1.25rem, 3vw, 2.5rem);
                    border: 1px solid var(--line);
                    border-radius: 24px;
                    background: var(--paper);
                    box-shadow: 0 12px 32px rgba(27, 56, 47, .07);
                }
                .st-key-symptom-checklist-page [data-testid="stMarkdownContainer"]:has(h1) {
                    text-align: center;
                }
                .st-key-symptom-checklist-page [data-testid="stMarkdownContainer"]:has(h1) .eyebrow {
                    color: var(--muted);
                    font-family: inherit;
                    font-size: .95rem;
                    font-weight: 400;
                    letter-spacing: normal;
                    text-transform: none;
                }
                .st-key-symptom-checklist-page [data-testid="stMarkdownContainer"]:has(h1) p {
                    max-width: 42rem;
                    margin: .5rem auto 1.5rem;
                    font-size: .9rem;
                    line-height: 1.6;
                }
                .st-key-symptom-checklist-page [data-testid="stProgress"] {
                    max-width: 680px;
                    margin: 0 auto;
                }
                .st-key-symptom-checklist-page [data-testid="stElementContainer"]:has([data-testid="stRadio"]) {
                    width: 100%;
                }
                .st-key-symptom-checklist-page [data-testid="stRadio"] {
                    width: 100%;
                    max-width: 720px;
                    margin: 0 auto;
                }
                .st-key-symptom-checklist-page [data-testid="stRadio"] > div[role="radiogroup"] {
                    width: 100%;
                    justify-content: center;
                    flex-wrap: wrap;
                    gap: .55rem;
                    padding: 0;
                    border: 0;
                    background: transparent;
                }
                .st-key-symptom-checklist-page [data-testid="stRadio"] label[data-baseweb="radio"] {
                    flex: 0 1 auto;
                    min-height: 2.8rem;
                    justify-content: center;
                    padding: .65rem 1rem !important;
                    border: 1px solid var(--line);
                    border-radius: 999px;
                    background: #f8faf5;
                    color: var(--ink) !important;
                    transition: background-color .18s ease, border-color .18s ease, color .18s ease;
                }
                .st-key-symptom-checklist-page [data-testid="stRadio"] label[data-baseweb="radio"]:hover {
                    border-color: #b9cbb0;
                    background: #edf5dd;
                }
                .st-key-symptom-checklist-page [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
                    border-color: var(--moss);
                    background: var(--moss);
                    color: #fff !important;
                    box-shadow: 0 3px 10px rgba(40, 97, 73, .18);
                }
                .st-key-symptom-checklist-page [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p {
                    color: #fff !important;
                }
                .st-key-symptom-checklist-page [data-testid="stRadio"] > label,
                .st-key-symptom-checklist-page [data-testid="stSelectbox"] > label {
                    width: 100%;
                    text-align: center;
                }
                .st-key-symptom-checklist-page [data-testid="stSelectbox"] {
                    max-width: 560px;
                    margin: 0 auto;
                }
                .st-key-symptom-checklist-page [data-testid="stSelectbox"] [role="combobox"] {
                    min-height: 3rem;
                    border: 1px solid var(--line);
                    border-radius: 14px;
                    background: #f8faf5;
                    transition: border-color .18s ease, box-shadow .18s ease;
                }
                .st-key-symptom-checklist-page [data-testid="stSelectbox"] [role="combobox"]:hover {
                    border-color: #b9cbb0;
                }
                .st-key-symptom-checklist-page [data-testid="stFileUploader"],
                .st-key-symptom-checklist-page [data-testid="stExpander"] {
                    max-width: 720px;
                    margin-right: auto;
                    margin-left: auto;
                }
            </style>
            """,
            unsafe_allow_html=True,
        )
        _render_checklist(ctx, user)


<<<<<<< HEAD
def _render_checklist(ctx, user=None):
    df = load_dataset()

    # Set step bermula dari 1
    if "symptom_step" not in st.session_state:
        st.session_state.symptom_step = 1

    step = st.session_state.symptom_step

    _, progress_col, _ = st.columns([1, 4, 1])
    with progress_col:
        st.progress(step / 3, text=f"Step {step} of 3")

    # ==========================================================
    # PAGE 1: PADDY CATEGORY & VARIETY
    # ==========================================================
    if step == 1:
        ctx["page_header"](
            f"Select your paddy category and variety.",
            "What type of paddy are you growing?",
        )

        categories = sorted(df["Paddy_Category"].dropna().unique())
        default_cat_idx = (
            categories.index(st.session_state.selected_cat)
            if "selected_cat" in st.session_state and st.session_state.selected_cat in categories
            else 0
        )
        selected_cat = st.radio("Paddy Category:", categories, index=default_cat_idx, horizontal=True)

        df_cat = df[df["Paddy_Category"] == selected_cat]
        varieties = sorted(df_cat["Paddy_Variety"].dropna().unique())
        default_var_idx = (
            varieties.index(st.session_state.selected_var)
            if "selected_var" in st.session_state and st.session_state.selected_var in varieties
            else 0
        )
        _, variety_col, _ = st.columns([1, 2, 1])
        with variety_col:
            selected_var = st.selectbox("Paddy Variety:", varieties, index=default_var_idx)

        st.write("")
        _, action_col, _ = st.columns([1, 2, 1])
        with action_col:
            if st.button("Next: Affected Part →", type="primary", use_container_width=True):
                st.session_state.selected_cat = selected_cat
                st.session_state.selected_var = selected_var
                st.session_state.symptom_step = 2
                st.rerun()

    # ==========================================================
    # PAGE 2: AFFECTED PART
    # ==========================================================
    elif step == 2:
        selected_cat = st.session_state.selected_cat
        selected_var = st.session_state.selected_var

        ctx["page_header"](
            f"Showing plant parts recorded for {selected_var} ({selected_cat}).",
            "Which part of the plant is affected?",
        )

        df_var = df[(df["Paddy_Category"] == selected_cat) & (df["Paddy_Variety"] == selected_var)]
        parts = sorted(df_var["Affected_Part"].dropna().unique())
        default_part_idx = (
            parts.index(st.session_state.selected_part)
            if "selected_part" in st.session_state and st.session_state.selected_part in parts
            else 0
        )
        selected_part = st.radio("Affected Part:", parts, index=default_part_idx)

        st.write("")
        _, navigation_col, _ = st.columns([1, 3, 1])
        with navigation_col:
            col1, col2 = st.columns(2)
            with col1:
                if st.button("← Back", use_container_width=True):
                    st.session_state.symptom_step = 1
                    st.rerun()
            with col2:
                if st.button("Next: Symptom Details →", type="primary", use_container_width=True):
                    st.session_state.selected_part = selected_part
                    st.session_state.symptom_step = 3
                    st.rerun()

    # ==========================================================
    # PAGE 3: SYMPTOM COLOR, SHAPE & PHOTO UPLOAD
    # ==========================================================
    elif step == 3:
        selected_cat = st.session_state.selected_cat
        selected_var = st.session_state.selected_var
        selected_part = st.session_state.selected_part

        ctx["page_header"](
            f"Variety: {selected_var} • Only matching colors and shapes are shown.",
            f"Describe the symptoms on {selected_part}",
        )

        df_part = df[
            (df["Paddy_Category"] == selected_cat)
            & (df["Paddy_Variety"] == selected_var)
            & (df["Affected_Part"] == selected_part)
        ]

        col1, col2 = st.columns(2)
        with col1:
            colors = sorted(df_part["Symptom_Color"].dropna().unique())
            selected_color = st.selectbox("Symptom Color:", colors)

        df_color = df_part[df_part["Symptom_Color"] == selected_color]

        with col2:
            shapes = sorted(df_color["Symptom_Shape"].dropna().unique())
            selected_shape = st.selectbox("Symptom Shape / Pattern:", shapes)

        with st.expander("How to check"):
            st.write(
                f"Look closely at the **{selected_part}** and make sure the color "
                f"(**{selected_color}**) and shape (**{selected_shape}**) match your crop."
            )

        photo = st.file_uploader("Upload field photo (optional)", type=["jpg", "jpeg", "png", "webp"])

        st.write("")
        _, navigation_col, _ = st.columns([1, 3, 1])
        with navigation_col:
            b1, b2 = st.columns(2)
            with b1:
                if st.button("← Back", use_container_width=True):
                    st.session_state.symptom_step = 2
                    st.rerun()
            with b2:
                submitted = st.button("Analyse Symptoms", type="primary", use_container_width=True)

        if not submitted:
            return

        # match penyakit dari dataset
        match = df_color[df_color["Symptom_Shape"] == selected_shape]
        matched_diseases = match["Disease"].dropna().unique().tolist()

        selected_summary = [
            f"Category: {selected_cat}",
            f"Variety: {selected_var}",
            f"Part: {selected_part}",
            f"Color: {selected_color}",
            f"Shape: {selected_shape}",
        ]

        if matched_diseases:
            disease_name = ", ".join(matched_diseases)
            disease = {
                "name": disease_name,
                "risk": "High" if "Blast" in disease_name or "Blight" in disease_name else "Medium",
            }
        else:
            disease = ctx["pick_disease"](photo, selected_summary)

        history = ctx["diagnosis_history"](st.session_state.email)
        history.insert(
            0,
            {
                "disease": disease["name"],
                "risk": disease["risk"],
                "field": user["farm"] if user else "My field",
                "timestamp": datetime.now().strftime("%d %b %Y, %I:%M %p"),
                "symptoms": selected_summary,
                "photo_uploaded": photo is not None,
            },
        )

        # Reset step balik ke 1 s0 bila user masuk semula, mula balik dari awal
        st.session_state.symptom_step = 1
        st.session_state.selected_symptoms = selected_summary
        st.session_state.uploaded_photo = photo
        st.session_state.screen = "RESULT_PAGE"
        st.rerun()
=======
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
>>>>>>> 3c81b006c47c82a10ac89eacf7a8e6ccdd1718a6
