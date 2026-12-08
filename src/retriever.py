"""100% offline BM25 retriever over active policy chunks."""

from collections import Counter
import math
import re
from typing import List, Tuple

from src.ingest import PolicyChunk

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "if", "in", "is", "it", "many", "may", "me",
    "my", "of", "on", "or", "our", "per", "the", "this", "to", "what", "when",
    "where", "which", "who", "will", "with", "would", "you", "your",
}


def tokenize(text: str) -> List[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


class BM25Retriever:
    """Lightweight BM25 retriever requiring zero external dependencies."""

    def __init__(self, chunks: List[PolicyChunk], k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.doc_tokens: List[List[str]] = []
        self.doc_freqs: Counter = Counter()
        self.doc_lens: List[int] = []

        for chunk in chunks:
            # Index section title (2x) and section body so unrelated sections
            # don't inherit keywords from the parent policy title.
            searchable = f"{chunk.section_title} {chunk.section_title} {chunk.text}"
            tokens = tokenize(searchable)
            self.doc_tokens.append(tokens)
            self.doc_lens.append(len(tokens))
            for tok in set(tokens):
                self.doc_freqs[tok] += 1

        self.num_docs = len(chunks)
        self.avg_dl = (sum(self.doc_lens) / self.num_docs) if self.num_docs else 1.0

    def _idf(self, term: str) -> float:
        df = self.doc_freqs.get(term, 0)
        return math.log(1.0 + (self.num_docs - df + 0.5) / (df + 0.5))

    def search(self, query: str, top_k: int = 3) -> List[Tuple[PolicyChunk, float]]:
        q_tokens = tokenize(query)
        if not q_tokens or not self.chunks:
            return []

        scores: List[Tuple[PolicyChunk, float]] = []
        for idx, chunk in enumerate(self.chunks):
            tf_counts = Counter(self.doc_tokens[idx])
            dl = self.doc_lens[idx]
            score = 0.0
            for term in q_tokens:
                tf = tf_counts.get(term, 0)
                if tf == 0:
                    continue
                idf = self._idf(term)
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / self.avg_dl))
                score += idf * ((tf * (self.k1 + 1.0)) / denom)
            if score > 0:
                scores.append((chunk, round(score, 4)))

        scores.sort(key=lambda item: item[1], reverse=True)
        return scores[:top_k]
