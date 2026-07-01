import os

import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Health RAG Assistant", page_icon="🩺")
st.title("🩺 Assistant santé (RAG)")
st.caption(
    "Démo pédagogique — répond uniquement à partir de documents indexés. "
    "Ne constitue pas un avis médical."
)

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input("Posez une question santé...")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Recherche dans les documents... (peut prendre plusieurs minutes en CPU)"):
            try:
                resp = requests.post(f"{API_URL}/query", json={"question": question}, timeout=600)
                resp.raise_for_status()
                data = resp.json()
                answer = data["answer"]
                sources = data["sources"]
            except requests.RequestException as exc:
                answer = f"Erreur lors de l'appel à l'API : {exc}"
                sources = []

        st.markdown(answer)
        if sources:
            with st.expander("Sources"):
                for i, s in enumerate(sources, start=1):
                    st.markdown(f"[{i}] **{s['title']}** ({s['source']}) — score {s['score']:.2f}")

    st.session_state.messages.append({"role": "assistant", "content": answer})
