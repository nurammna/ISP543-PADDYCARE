import streamlit as st


def render(ctx, user=None):
    ctx["page_header"](
        "Knowledge base",
        "Disease library.",
        "Compare all paddy diseases and pests from our dataset by visible signs and risk level.",
    )

    search_col, risk_col = st.columns([2, 1])
    with search_col:
        query = st.text_input(
            "Search disease library",
            placeholder="Search by disease name, Malay name, or symptom...",
        )
    with risk_col:
        risk = st.selectbox("Filter by risk", ["All risks", "High", "Medium", "Low"])

    found = [
        d for d in ctx["DISEASES"]
        if (risk == "All risks" or d["risk"] == risk)
        and (
            not query
            or query.lower() in (
                d["name"] + " " + d["malay"] + " " + str(d["symptoms"]) + " " + d["causes"]
            ).lower()
        )
    ]

    st.caption(f"Showing {len(found)} of {len(ctx['DISEASES'])} diseases")

    if not found:
        st.info("No matching diseases found. Try a different keyword or risk filter.")
        return

    for row in range(0, len(found), 2):
        for col, d in zip(st.columns(2, gap="medium"), found[row:row + 2]):
            with col:
                ctx["disease_card"](d)