from html import escape

import streamlit as st


def render(ctx, user=None):
    ctx["page_header"](
        "Your records",
        "Diagnosis history.",
        "Review previous crop health checks and follow up on issues.",
    )
    records = ctx["diagnosis_history"](st.session_state.email)

    if not records:
        st.info("No diagnoses yet. Complete a symptom check to add your first record.")
        return

    disease_map = {
        d["name"].strip().lower(): d for d in ctx["DISEASES"]
    }

    for record in records:
        disease_name = str(record.get("disease") or "Unidentified")
        disease = disease_map.get(disease_name.strip().lower())
        risk_value = record.get("risk")
        risk = ctx["risk_label"](risk_value)
        status_class = ctx["risk_class"](risk_value)
        if risk == "Unrated":
            actions = ctx["UNRATED_ACTIONS"]
        else:
            actions = disease.get("actions", []) if disease else []
        if not actions:
            actions = [
                "Recheck the symptoms and compare them with the Disease Library.",
                "Avoid applying treatments until the cause is better identified.",
                "Ask a local agricultural extension officer for advice if symptoms spread.",
            ]

        with st.container(border=True):
            title_col, risk_col = st.columns([3, 1])
            with title_col:
                st.subheader(f"🌾 {disease_name}")
                st.caption(
                    f"{record.get('field') or 'Field'} · "
                    f"{record.get('timestamp') or 'Date unavailable'}"
                )
            with risk_col:
                st.markdown(
                    f'<span class="risk-badge {status_class}">'
                    f'{escape(risk)} risk</span>',
                    unsafe_allow_html=True,
                )

            if record.get("symptoms"):
                with st.expander("Symptoms reported"):
                    for symptom in record["symptoms"]:
                        st.write(f"• {symptom}")
            with st.expander("Rules explanation"):
                fired_rules = record.get("fired_rules") or []
                if fired_rules and all(
                    isinstance(rule, dict) for rule in fired_rules
                ):
                    for rule in record["fired_rules"]:
                        st.write(
                            f"**[{rule.get('rule_id', '')}]** "
                            f"{rule.get('explanation', '')}"
                        )
                else:
                    selected = record.get("symptoms", [])
                    selected_text = ", ".join(str(item) for item in selected) or "field image"
                    st.write(f"Based on observed symptoms: {selected_text}.")
            with st.expander("Actions"):
                for action in actions:
                    st.write(f"• {action}")
            if record.get("photo_uploaded"):
                st.caption("A field photo was included.")