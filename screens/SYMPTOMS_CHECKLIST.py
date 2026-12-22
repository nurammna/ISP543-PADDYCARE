import csv
import json
import re
from datetime import datetime
from pathlib import Path

import streamlit as st


@st.cache_data
def load_dataset():
    dataset_path = Path(__file__).resolve().parents[1] / "DATASET_PADDYCARE.csv"
    with dataset_path.open(encoding="utf-8-sig", newline="") as dataset_file:
        rows = csv.DictReader(dataset_file)
        return [
            {key: (value or "").strip() for key, value in row.items() if key}
            for row in rows
        ]


def _normalise_disease_name(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _result_disease(ctx, matched_names, symptoms):
    aliases = {
        "leafblast": "riceblast",
        "neckblast": "riceblast",
        "bacterialleafblightblb": "bacterialleafblight",
    }
    known_diseases = {
        _normalise_disease_name(disease["name"]): disease
        for disease in ctx["DISEASES"]
    }

    if len(matched_names) == 1:
        name = matched_names[0]
        key = aliases.get(_normalise_disease_name(name), _normalise_disease_name(name))
        if key in known_diseases:
            return known_diseases[key]

    disease_name = ", ".join(matched_names) if matched_names else "Unidentified symptoms"
    return {
        "name": disease_name,
        "malay": "Dataset match; confirmation recommended",
        "risk": "Unrated",
        "icon": "🌾",
        "causes": "This is a screening match based on the selected crop and visible symptoms.",
        "symptoms": symptoms,
        "actions": [
            "Compare the symptoms with the field before taking action",
            "Monitor affected plants and record any changes",
            "Consult a local agricultural officer for confirmation",
        ],
    }


def render(ctx, user=None):
    dataset = load_dataset()
    required_fields = (
        "Paddy_Category",
        "Paddy_Variety",
        "Affected_Part",
        "Symptom_Color",
        "Symptom_Shape",
        "Disease",
    )
    dataset = [
        row for row in dataset
        if all(row.get(field) for field in required_fields)
    ]

    if "symptom_step" not in st.session_state:
        st.session_state.symptom_step = 1

    step = st.session_state.symptom_step
    _, progress_col, _ = st.columns([1, 4, 1])
    with progress_col:
        st.progress(step / 3, text=f"Step {step} of 3")

    if step == 1:
        ctx["page_header"](
            "Step 1 of 3",
            "What type of paddy are you growing?",
            "Choose the category and variety recorded for your crop.",
        )
        categories = sorted({row["Paddy_Category"] for row in dataset})
        if not categories:
            st.error("No paddy categories are available in the symptom dataset.")
            return

        selected_category = st.selectbox("Paddy Category", categories)
        varieties = sorted({
            row["Paddy_Variety"]
            for row in dataset
            if row["Paddy_Category"] == selected_category
        })
        selected_variety = st.selectbox("Paddy Variety", varieties)

        if st.button("Next: Affected Part →", type="primary", use_container_width=True):
            st.session_state.selected_cat = selected_category
            st.session_state.selected_var = selected_variety
            st.session_state.symptom_step = 2
            st.rerun()

    elif step == 2:
        selected_category = st.session_state.selected_cat
        selected_variety = st.session_state.selected_var
        ctx["page_header"](
            f"Step 2 of 3 · {selected_variety}",
            "Which part of the plant is affected?",
            "Only parts recorded for your paddy variety are shown.",
        )
        variety_rows = [
            row for row in dataset
            if row["Paddy_Category"] == selected_category
            and row["Paddy_Variety"] == selected_variety
        ]
        parts = sorted({row["Affected_Part"] for row in variety_rows})
        if not parts:
            st.error("No affected plant parts are recorded for this variety.")
            return

        previous_part = st.session_state.get("selected_part")
        selected_part = st.radio(
            "Affected Part",
            parts,
            index=parts.index(previous_part) if previous_part in parts else 0,
        )
        back_col, next_col = st.columns(2)
        with back_col:
            if st.button("← Back", use_container_width=True):
                st.session_state.symptom_step = 1
                st.rerun()
        with next_col:
            if st.button("Next: Symptom Details →", type="primary", use_container_width=True):
                st.session_state.selected_part = selected_part
                st.session_state.symptom_step = 3
                st.rerun()

    elif step == 3:
        selected_category = st.session_state.selected_cat
        selected_variety = st.session_state.selected_var
        selected_part = st.session_state.selected_part
        part_rows = [
            row for row in dataset
            if row["Paddy_Category"] == selected_category
            and row["Paddy_Variety"] == selected_variety
            and row["Affected_Part"] == selected_part
        ]
        ctx["page_header"](
            f"Step 3 of 3 · {selected_variety}",
            f"Describe the symptoms on {selected_part}.",
            "Select the colour and shape that best match what you see.",
        )
        colors = sorted({row["Symptom_Color"] for row in part_rows})
        if not colors:
            st.error("No symptom details are recorded for this plant part.")
            return

        previous_color = st.session_state.get("selected_color")
        selected_color = st.selectbox(
            "Symptom Color",
            colors,
            index=colors.index(previous_color) if previous_color in colors else 0,
        )
        color_rows = [
            row for row in part_rows
            if row["Symptom_Color"] == selected_color
        ]
        shapes = sorted({row["Symptom_Shape"] for row in color_rows})
        previous_shape = st.session_state.get("selected_shape")
        selected_shape = st.selectbox(
            "Symptom Shape / Pattern",
            shapes,
            index=shapes.index(previous_shape) if previous_shape in shapes else 0,
        )

        with st.expander("How to check"):
            st.write(
                f"Inspect the **{selected_part}** and compare its colour "
                f"(**{selected_color}**) and shape (**{selected_shape}**) with the options."
            )
        photo = st.file_uploader(
            "Upload field photo (optional)",
            type=["jpg", "jpeg", "png", "webp"],
        )

        back_col, submit_col = st.columns(2)
        with back_col:
            if st.button("← Back", use_container_width=True):
                st.session_state.selected_color = selected_color
                st.session_state.symptom_step = 2
                st.rerun()
        with submit_col:
            submitted = st.button(
                "Analyse Symptoms",
                type="primary",
                use_container_width=True,
            )

        if not submitted:
            return

        matches = [
            row for row in color_rows
            if row["Symptom_Shape"] == selected_shape
        ]
        matched_names = sorted({row["Disease"] for row in matches})
        selected_summary = [
            f"Category: {selected_category}",
            f"Variety: {selected_variety}",
            f"Part: {selected_part}",
            f"Color: {selected_color}",
            f"Shape: {selected_shape}",
        ]
        disease = _result_disease(ctx, matched_names, selected_summary)
        fired_rules = [
            {
                "rule_id": f"R{index:03d}",
                "explanation": (
                    f"If category is {row['Paddy_Category']}, variety is "
                    f"{row['Paddy_Variety']}, affected part is "
                    f"{row['Affected_Part']}, colour is {row['Symptom_Color']}, "
                    f"and shape is {row['Symptom_Shape']}, "
                    f"then the disease is {row['Disease']}."
                ),
            }
            for index, row in enumerate(matches, start=1)
        ]

        ctx["save_diagnosis"](
            email=st.session_state.email,
            disease_name=disease["name"],
            risk=disease["risk"],
            field=user["farm"] if user else "My field",
            timestamp=datetime.now().strftime("%d %b %Y, %I:%M %p"),
            symptoms_list=selected_summary,
            photo_uploaded=photo is not None,
            fired_rules=json.dumps(fired_rules),
            chaining_mode="Forward",
        )

        st.session_state.diagnosed_disease = disease
        st.session_state.selected_symptoms = selected_summary
        st.session_state.fired_rules = fired_rules
        st.session_state.uploaded_photo = photo
        st.session_state.symptom_step = 1
        st.session_state.screen = "RESULT_PAGE"
        st.rerun()
