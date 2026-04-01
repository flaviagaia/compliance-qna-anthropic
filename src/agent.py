from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

from src.retrieval import load_retriever
from src.sample_data import ensure_policy_csv


DEFAULT_QUESTION = "Qual é o prazo para enviar recibos de viagem e quando é necessária aprovação do gestor?"


def _build_fallback_answer(question: str, retrieved: pd.DataFrame) -> dict:
    top_row = retrieved.iloc[0]
    supporting = retrieved[["policy_id", "policy_title", "section", "content", "similarity"]].to_dict(orient="records")
    answer = (
        f"Com base em {top_row['policy_title']} - {top_row['section']}, {top_row['content']}"
    )
    limitation = (
        "A resposta foi gerada a partir do corpus disponível neste MVP. Em um ambiente real, seria necessário validar versão, vigência e escopo da política."
    )
    return {
        "runtime_mode": "deterministic_fallback",
        "question": question,
        "answer": answer,
        "limitation_note": limitation,
        "supporting_policies": supporting,
    }


def answer_compliance_question(base_dir: str | Path, question: str = DEFAULT_QUESTION) -> dict:
    ensure_policy_csv(base_dir)
    retriever = load_retriever(base_dir)
    retrieved = retriever.search(question, top_k=2)

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return _build_fallback_answer(question, retrieved)

    try:
        from anthropic import Anthropic
    except Exception:
        return _build_fallback_answer(question, retrieved)

    client = Anthropic(api_key=api_key)
    context = "\n\n".join(
        [
            f"{row.policy_title} | {row.section}\n{row.content}"
            for row in retrieved.itertuples(index=False)
        ]
    )
    prompt = (
        "You are a compliance policy assistant. Answer only from the provided policy excerpts. "
        "If the answer is partially supported, say so clearly.\n\n"
        f"Question: {question}\n\nPolicy excerpts:\n{context}"
    )
    response = client.messages.create(
        model="claude-3-5-sonnet-latest",
        max_tokens=500,
        temperature=0.1,
        messages=[{"role": "user", "content": prompt}],
    )
    answer_text = "".join(
        block.text for block in response.content if getattr(block, "type", "") == "text"
    )
    return {
        "runtime_mode": "anthropic_api",
        "question": question,
        "answer": answer_text.strip(),
        "limitation_note": "Resposta gerada com grounding no corpus recuperado localmente.",
        "supporting_policies": retrieved[["policy_id", "policy_title", "section", "content", "similarity"]].to_dict(orient="records"),
    }
