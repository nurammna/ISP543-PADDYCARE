import streamlit as st

def render(ctx,user=None):
    ctx["page_header"]("Knowledge base","Disease library.","Compare common paddy diseases by visible signs and risk level.")
    query=st.text_input("Search disease library",placeholder="Search by disease or symptom"); risk=st.selectbox("Filter by risk",["All risks","High","Medium","Low"])
    found=[d for d in ctx["DISEASES"] if (risk=="All risks" or d["risk"]==risk) and (not query or query.lower() in (d["name"]+d["malay"]+str(d["symptoms"])).lower())]
    for row in range(0,len(found),2):
        for col,d in zip(st.columns(2),found[row:row+2]):
            with col: ctx["disease_card"](d)
