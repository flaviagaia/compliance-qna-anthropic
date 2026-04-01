from __future__ import annotations

from pathlib import Path

import streamlit as st

from src.agent import DEFAULT_QUESTION, answer_compliance_question


BASE_DIR = Path(__file__).resolve().parent


def main() -> None:
    st.set_page_config(page_title="Compliance Q&A Anthropic", layout="wide")
    st.title("Compliance Q&A Anthropic")
    st.caption(
        "MVP de perguntas e respostas de compliance com grounding em políticas internas, "
        "retrieval local e rota opcional para Anthropic."
    )

    question = st.text_area("Pergunta", value=DEFAULT_QUESTION, height=110)
    if st.button("Responder", use_container_width=True):
        result = answer_compliance_question(BASE_DIR, question)
        st.metric("Modo de execução", result["runtime_mode"])
        st.subheader("Resposta")
        st.write(result["answer"])
        st.subheader("Nota de limitação")
        st.info(result["limitation_note"])
        st.subheader("Políticas de suporte")
        for item in result["supporting_policies"]:
            with st.container(border=True):
                st.markdown(f"**{item['policy_title']}**")
                st.caption(f"{item['policy_id']} | {item['section']} | similarity={item['similarity']:.3f}")
                st.write(item["content"])


if __name__ == "__main__":
    main()

