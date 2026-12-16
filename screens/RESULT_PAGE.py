import streamlit as st


def render(ctx, user=None):
    disease = ctx["pick_disease"](
        st.session_state.get("uploaded_photo"),
        st.session_state.get("selected_symptoms", [])
    )
    fired_rules = st.session_state.get("fired_rules", [])

    ctx["page_header"](
        "Step 2 of 2",
        "Your crop health result.",
        "This screening result guides your next field check."
    )

    photo = st.session_state.get("uploaded_photo")
    left, right = st.columns([1, 1.3])

    with left:
        if photo:
            st.image(photo, use_container_width=True)
        else:
            st.markdown(
                '<div class="card" style="height:280px;display:grid;place-items:center;font-size:7rem;background:#dfecc8">🌾</div>',
                unsafe_allow_html=True
            )

    with right:
        st.markdown(
            f'<div class="result-head"><span class="confidence">{disease["risk"]} priority</span>'
            f'<h2>{disease["icon"]} {disease["name"]}</h2>'
            f'<div class="mono">{disease["malay"]}</div>'
            f'<p>{disease["causes"]}</p></div>',
            unsafe_allow_html=True
        )
        st.markdown(
            '<div class="card" style="margin-top:1rem"><h3>Signs to compare</h3>'
            + ''.join(f'<p>• {x}</p>' for x in disease["symptoms"])
            + '</div>',
            unsafe_allow_html=True
        )

        # Explanation Facility (Rules Explanation)
        if fired_rules:
            rules_html = ''.join(
                f'<p class="mono" style="margin-bottom:.4rem"><b>[{r["rule_id"]}]</b> {r["explanation"]}</p>'
                for r in fired_rules
            )
        else:
            selected_ids = st.session_state.get("selected_symptoms", [])
            rules_html = (
                f'<p class="mono">IF observed symptoms ({", ".join(selected_ids) if selected_ids else "field image"}) '
                f'THEN {disease["name"]}</p>'
            )

        st.markdown(
            f'<div class="card" style="margin-top:1rem"><h3>Rules explanation</h3>{rules_html}</div>',
            unsafe_allow_html=True
        )

    st.markdown(
        '<div class="section-label"><span class="eyebrow">Recommended next steps</span><h2>Act carefully.</h2></div>',
        unsafe_allow_html=True
    )
    for col, action in zip(st.columns(3), disease["actions"]):
        with col:
            st.markdown(
                f'<div class="card"><div class="icon-tile">✦</div><p><b>{action}</b></p></div>',
                unsafe_allow_html=True
            )

    st.warning("PaddyCare is an early screening guide, not laboratory confirmation.")
    if st.button("Check another field", use_container_width=True):
        st.session_state.screen = "SYMPTOMS_CHECKLIST"
        st.rerun()