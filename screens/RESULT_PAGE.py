from html import escape

import streamlit as st


def _disease_from_history(ctx, record):
    disease_name = str(record.get("disease") or "Unidentified")
    disease = next(
        (
            item.copy()
            for item in ctx["DISEASES"]
            if item["name"].strip().lower() == disease_name.strip().lower()
        ),
        {
            "name": disease_name,
            "malay": "",
            "icon": "🌾",
            "causes": "This is a screening match based on the selected crop and visible symptoms.",
            "symptoms": record.get("symptoms") or [],
            "actions": [],
        },
    )
    disease["risk"] = record.get("risk") or "Unrated"
    if ctx["risk_label"](disease["risk"]) == "Unrated":
        disease["actions"] = list(ctx["UNRATED_ACTIONS"])
    elif not disease.get("actions"):
        disease["actions"] = [
            "Recheck the symptoms and compare them with the Disease Library.",
            "Avoid applying treatments until the cause is better identified.",
            "Ask a local agricultural extension officer for advice if symptoms spread.",
        ]
    return disease


def _input_profile(selected_symptoms):
    labels = {
        "category": "Category",
        "variety": "Variety",
        "part": "Affected Part",
        "color": "Symptom Color",
        "shape": "Symptom Shape",
    }
    profile = {}
    if isinstance(selected_symptoms, (list, tuple)):
        for item in selected_symptoms:
            if not isinstance(item, str) or ":" not in item:
                continue
            key, value = item.split(":", 1)
            normalized_key = key.strip().lower()
            if normalized_key in labels and value.strip():
                profile[normalized_key] = value.strip()
    return profile


def render(ctx, user=None):
    photo = st.session_state.get("uploaded_photo")
    disease = st.session_state.get("diagnosed_disease")
    result_record = None
    email = st.session_state.get("email", "")
    if disease is None:
        records = ctx["diagnosis_history"](email)
        if records:
            result_record = records[0]
            disease = _disease_from_history(ctx, result_record)
        else:
            ctx["page_header"](
                "Your results",
                "No diagnosis yet.",
                "Complete a symptom check to see a result here.",
            )
            if st.button(
                "Start a symptom check",
                type="primary",
                use_container_width=True,
            ):
                st.session_state.symptom_step = 1
                st.session_state.screen = "SYMPTOMS_CHECKLIST"
                st.rerun()
            return
    fired_rules = (
        result_record.get("fired_rules", [])
        if result_record
        else st.session_state.get("fired_rules", [])
    )
    selected_symptoms = (
        result_record.get("symptoms", [])
        if result_record
        else st.session_state.get("selected_symptoms", [])
    )
    profile = _input_profile(selected_symptoms)
    status_class = ctx["risk_class"](disease.get("risk"))
    risk = ctx["risk_label"](disease.get("risk"))
    rule_items = (
        [rule for rule in fired_rules if isinstance(rule, dict)]
        if isinstance(fired_rules, list)
        else []
    )
    if rule_items:
        rules_html = "".join(
            f'<div class="result-rule"><span class="result-rule-id">'
            f'[{escape(str(rule.get("rule_id", "")))}]</span> '
            f'{escape(str(rule.get("explanation", "")))}</div>'
            for rule in rule_items
        )
    else:
        selected_text = ", ".join(str(item) for item in selected_symptoms)
        rules_html = (
            f'<div class="result-rule">'
            f'{escape(selected_text or "No rule details were saved for this check.")}'
            f"</div>"
        )

    metadata = []
    if profile.get("category"):
        metadata.append(f"Category: {profile['category']}")
    if profile.get("variety"):
        metadata.append(f"Variety: {profile['variety']}")
    metadata_html = (
        '<div class="result-head-meta">'
        + "".join(f"<span>{escape(item)}</span>" for item in metadata)
        + "</div>"
        if metadata
        else ""
    )

    input_tiles = []
    for key, label in (
        ("category", "Category"),
        ("variety", "Variety"),
        ("part", "Affected Part"),
        ("color", "Symptom Color"),
        ("shape", "Symptom Shape"),
    ):
        value = profile.get(key)
        if value:
            input_tiles.append(
                f'<div class="result-input-tile">'
                f'<span>{label}</span><strong>{escape(value)}</strong></div>'
            )
    tiles_html = "".join(input_tiles) or (
        '<p class="result-empty-profile">No structured input details were saved.</p>'
    )
    if profile.get("category") and profile.get("variety"):
        match_summary = (
            f"Your {escape(profile['category'])} ({escape(profile['variety'])}) "
            f"input matched the symptom pattern for {escape(str(disease['name']))}."
        )
    elif profile:
        match_summary = (
            f"Your selected symptoms matched the recorded pattern for "
            f"{escape(str(disease['name']))}."
        )
    else:
        match_summary = (
            f"This result is based on the available information for "
            f"{escape(str(disease['name']))}."
        )
    cause = str(disease.get("causes") or "").strip()
    cause_html = (
        f'<p class="result-cause"><b>About this match:</b> {escape(cause)}</p>'
        if cause
        else ""
    )
    rule_count = len(rule_items)
    rule_badge = (
        f"{rule_count} Rule{'s' if rule_count != 1 else ''} Matched"
        if rule_count
        else "Rule details unavailable"
    )
    symptom_context = []
    for label, key in (
        ("affected part", "part"),
        ("color", "color"),
        ("shape", "shape"),
    ):
        if profile.get(key):
            symptom_context.append(f"{label}: {profile[key].lower()}")
    rule_context = (
        "System matched based on " + ", ".join(symptom_context) + "."
        if symptom_context
        else "The explanation below shows the saved rules used for this screening."
    )

    st.markdown(
        f'<div class="result-head"><div class="result-head-top">'
        f'<div><h2>{escape(str(disease["icon"]))} '
        f'{escape(str(disease["name"]))}</h2>'
        f'<div class="mono">{escape(str(disease["malay"]))}</div></div>'
        f'<span class="risk-badge {status_class}">{escape(risk)} risk</span>'
        f'</div>{metadata_html}'
        f'<p>This screening match is based on the selected crop and visible symptoms.</p>'
        f"</div>",
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.05, 0.95], gap="large")
    with left:
        with st.container(border=True):
            st.markdown("<h3>Photo</h3>", unsafe_allow_html=True)
            if photo:
                st.image(photo, use_container_width=True)
            else:
                st.markdown(
                    '<div class="result-photo-placeholder">'
                    '<span>🌾</span>'
                    '<p>No field photo was included in this check.</p></div>',
                    unsafe_allow_html=True,
                )
                uploaded_photo = st.file_uploader(
                    "Add Field Photo",
                    type=["jpg", "jpeg", "png"],
                    key="result_field_photo",
                )
                if uploaded_photo:
                    st.session_state.uploaded_photo = uploaded_photo
                    ctx["mark_latest_diagnosis_photo"](email)
                    st.rerun()

    with right:
        st.markdown(
            '<div class="card result-card result-input-card">'
            '<h3>🔎 Signs to Compare</h3>'
            f'<div class="result-input-grid">{tiles_html}</div>'
            '<div class="result-match-profile">'
            '<h4>📝 Matching Input Profile</h4>'
            f'<p>{match_summary}</p>{cause_html}'
            "</div></div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="card result-card result-rules-card">'
        '<div class="result-rules-heading"><h3>📋 Rules Explanation</h3>'
        f'<span class="result-rules-badge">{escape(rule_badge)}</span></div>'
        f'<p class="result-rules-context">{escape(rule_context)}</p>'
        f'<div class="result-rule-list">{rules_html}</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-label result-section"><span class="eyebrow">Recommended next steps</span>'
        '<h2>Act carefully.</h2></div>',
        unsafe_allow_html=True,
    )
    actions = (
        ctx["UNRATED_ACTIONS"]
        if risk == "Unrated"
        else disease.get("actions", [])
    )
    if actions:
        for col, action in zip(
            st.columns(min(3, len(actions)), gap="medium"),
            actions,
        ):
            with col:
                st.markdown(
                    f'<div class="card result-action-card"><div class="icon-tile">✦</div>'
                    f"<p><b>{escape(str(action))}</b></p></div>",
                    unsafe_allow_html=True,
                )

    st.warning("PaddyCare is an early screening guide, not laboratory confirmation.")
    if st.button("Check another field", use_container_width=True):
        st.session_state.screen = "SYMPTOMS_CHECKLIST"
        st.rerun()
