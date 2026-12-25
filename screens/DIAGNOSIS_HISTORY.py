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

    # Peta nama penyakit -> risk sebenar daripada Disease Library
    disease_risk_map = {
        d["name"].strip().lower(): d["risk"] for d in ctx["DISEASES"]
    }

    for record in records:
        risk = record.get("risk", "")
        if not risk or risk.strip().lower() == "unrated":
            risk = disease_risk_map.get(
                record["disease"].strip().lower(), "Unrated"
            )

        with st.container(border=True):
            title_col, risk_col = st.columns([3, 1])
            with title_col:
                st.subheader(f"🌾 {record['disease']}")
                st.caption(f"{record['field']} · {record['timestamp']}")
            with risk_col:
                st.markdown(
                    f'<span class="pill">{risk} risk</span>',
                    unsafe_allow_html=True,
                )

            if record["symptoms"]:
                with st.expander("Symptoms reported"):
                    for symptom in record["symptoms"]:
                        st.write(f"• {symptom}")
            if record.get("fired_rules"):
                with st.expander("Rules explanation"):
                    for rule in record["fired_rules"]:
                        if isinstance(rule, dict):
                            st.write(
                                f"**[{rule.get('rule_id', '')}]** "
                                f"{rule.get('explanation', '')}"
                            )
            if record["photo_uploaded"]:
                st.caption("A field photo was included.")