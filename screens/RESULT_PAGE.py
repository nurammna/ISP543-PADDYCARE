from html import escape

import streamlit as st


def render(ctx, user=None):
    photo = st.session_state.get("uploaded_photo")
    disease = st.session_state.get("diagnosed_disease")
    if disease is None:
        disease = ctx["pick_disease"](
            photo,
            st.session_state.get("selected_symptoms", []),
        )
    fired_rules = st.session_state.get("fired_rules", [])

    ctx["page_header"](
        "Step 2 of 2",
        "Your crop health result.",
        "This screening result guides your next field check.",
    )

    left, right = st.columns([1, 1.3])
    with left:
        if photo:
            st.image(photo, use_container_width=True)
        else:
            st.markdown(
                '<div class="card" style="height:280px;display:grid;place-items:center;'
                'font-size:7rem;background:#dfecc8">🌾</div>',
                unsafe_allow_html=True,
            )

    with right:
        st.markdown(
            f'<div class="result-head"><span class="confidence">'
            f'{escape(str(disease["risk"]))} priority</span>'
            f'<h2>{escape(str(disease["icon"]))} {escape(str(disease["name"]))}</h2>'
            f'<div class="mono">{escape(str(disease["malay"]))}</div>'
            f'<p>{escape(str(disease["causes"]))}</p></div>',
            unsafe_allow_html=True,
        )
        symptoms_html = "".join(
            f"<p>• {escape(str(symptom))}</p>"
            for symptom in disease["symptoms"]
        )
        st.markdown(
            '<div class="card" style="margin-top:1rem">'
            f"<h3>Signs to compare</h3>{symptoms_html}</div>",
            unsafe_allow_html=True,
        )

        if fired_rules and all(isinstance(rule, dict) for rule in fired_rules):
            rules_html = "".join(
                f'<p class="mono" style="margin-bottom:.4rem">'
                f'<b>[{escape(str(rule.get("rule_id", "")))}]</b> '
                f'{escape(str(rule.get("explanation", "")))}</p>'
                for rule in fired_rules
            )
        else:
            selected = st.session_state.get("selected_symptoms", [])
            selected_text = ", ".join(str(item) for item in selected) or "field image"
            rules_html = (
                f'<p class="mono">Based on observed symptoms: '
                f'{escape(selected_text)}.</p>'
            )

        st.markdown(
            '<div class="card" style="margin-top:1rem">'
            f"<h3>Rules explanation</h3>{rules_html}</div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="section-label"><span class="eyebrow">Recommended next steps</span>'
        '<h2>Act carefully.</h2></div>',
        unsafe_allow_html=True,
    )
    for col, action in zip(st.columns(3), disease["actions"]):
        with col:
            st.markdown(
                f'<div class="card"><div class="icon-tile">✦</div>'
                f"<p><b>{escape(str(action))}</b></p></div>",
                unsafe_allow_html=True,
            )

    st.warning("PaddyCare is an early screening guide, not laboratory confirmation.")
    if st.button("Check another field", use_container_width=True):
        st.session_state.screen = "SYMPTOMS_CHECKLIST"
        st.rerun()
