from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class PolicyRetriever:
    def __init__(self, dataframe: pd.DataFrame) -> None:
        self.dataframe = dataframe.copy()
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        corpus = (
            self.dataframe["policy_title"].fillna("")
            + " "
            + self.dataframe["section"].fillna("")
            + " "
            + self.dataframe["content"].fillna("")
        )
        self.matrix = self.vectorizer.fit_transform(corpus)

    def search(self, query: str, top_k: int = 2) -> pd.DataFrame:
        query_vector = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.matrix)[0]
        ranked = similarities.argsort()[::-1]
        filtered = [idx for idx in ranked if similarities[idx] > 0][:top_k]
        if not filtered:
            filtered = list(ranked[:top_k])
        result = self.dataframe.iloc[filtered].copy()
        result["similarity"] = similarities[filtered]
        return result


def load_retriever(base_dir: str | Path) -> PolicyRetriever:
    csv_path = Path(base_dir) / "data" / "raw" / "policy_corpus.csv"
    dataframe = pd.read_csv(csv_path)
    return PolicyRetriever(dataframe)
