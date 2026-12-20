import streamlit as st

def render(ctx, user=None):
    disease = ctx["pick_disease"](st.session_state.get("uploaded_photo"), st.session_state.get("selected_symptoms", []))
    ctx["page_header"]("Step 2 of 2", "Your crop health result.", "This screening result guides your next field check.")
    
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
            f'<div class="result-head"><span class="confidence">{disease["risk"]} priority</span><h2>{disease["icon"]} {disease["name"]}</h2><div class="mono">{disease["malay"]}</div><p>{disease["causes"]}</p></div>',
            unsafe_allow_html=True
        )
        st.markdown(
            '<div class="card" style="margin-top:1rem"><h3>Signs to compare</h3>' + ''.join(f'<p>• {x}</p>' for x in disease["symptoms"]) + '</div>',
            unsafe_allow_html=True
        )

        # --- TAMBAHAN KAD RULES EXPLANATION ---
        fired_rules = st.session_state.get("fired_rules", [])
        if fired_rules:
            rules_html = ''.join(f'<p style="font-family:monospace;background:#f4f7f2;padding:0.45rem 0.7rem;border-radius:6px;margin:0.35rem 0;">{r}</p>' for r in fired_rules)
        else:
            rules_html = '<p style="color:#666;font-size:0.9rem;">No specific IF-THEN rule recorded for this check yet.</p>'

        st.markdown(
            f'<div class="card" style="margin-top:1rem"><h3>🧠 Rules explanation</h3><p style="font-size:0.9rem;margin-bottom:0.5rem;">Why PaddyCare suggested this diagnosis:</p>{rules_html}</div>',
            unsafe_allow_html=True
        )

    st.markdown(
        '<div class="section-label"><span class="eyebrow">Recommended next steps</span><h2>Act carefully.</h2></div>',
        unsafe_allow_html=True
    )
    for col, action in zip(st.columns(3), disease["actions"]):
        with col:
            st.markdown(f'<div class="card"><div class="icon-tile">✦</div><p><b>{action}</b></p></div>', unsafe_allow_html=True)
            
    st.warning("PaddyCare is an early screening guide, not laboratory confirmation.")
    if st.button("Check another field", use_container_width=True):
        st.session_state.screen = "SYMPTOMS_CHECKLIST"
        st.rerun()