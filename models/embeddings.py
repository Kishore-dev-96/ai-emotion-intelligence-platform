import json
import math
import re
from collections import Counter
from pathlib import Path


class EmbeddingIndex:
    def __init__(self, knowledge_dir, vector_dir):
        self.knowledge_dir = Path(knowledge_dir)
        self.vector_dir = Path(vector_dir)
        self.vector_dir.mkdir(parents=True, exist_ok=True)
        self.documents = self._load_documents()
        self.backend = "tfidf"
        self.model = None
        self.index = None
        self.embeddings = []
        self._build()

    def search(self, query, limit=3):
        if self.backend == "faiss" and self.index is not None and self.model is not None:
            return self._faiss_search(query, limit)
        return self._tfidf_search(query, limit)

    def _build(self):
        try:
            import faiss
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer("all-MiniLM-L6-v2")
            corpus = [doc["content"] for doc in self.documents]
            vectors = self.model.encode(corpus, normalize_embeddings=True)
            index = faiss.IndexFlatIP(vectors.shape[1])
            index.add(vectors)
            self.index = index
            self.embeddings = vectors
            self.backend = "faiss"
            self._write_manifest()
        except Exception:
            self.embeddings = [self._tfidf_vector(doc["content"]) for doc in self.documents]
            self.backend = "tfidf"
            self._write_manifest()

    def _faiss_search(self, query, limit):
        query_vector = self.model.encode([query], normalize_embeddings=True)
        scores, indices = self.index.search(query_vector, min(limit, len(self.documents)))
        results = []
        for score, index in zip(scores[0], indices[0]):
            if index < 0:
                continue
            results.append({**self.documents[index], "score": round(float(score), 3)})
        return results

    def _tfidf_search(self, query, limit):
        query_vector = self._tfidf_vector(query)
        scored = []
        for doc, vector in zip(self.documents, self.embeddings):
            score = self._cosine(query_vector, vector)
            if score > 0:
                scored.append({**doc, "score": round(score, 3)})
        return sorted(scored, key=lambda item: item["score"], reverse=True)[:limit]

    def _load_documents(self):
        docs = []
        for path in sorted(self.knowledge_dir.glob("*.txt")):
            content = path.read_text(encoding="utf-8")
            sections = [chunk.strip() for chunk in re.split(r"\n\s*\n", content) if chunk.strip()]
            for index, section in enumerate(sections):
                docs.append({
                    "id": f"{path.stem}-{index + 1}",
                    "source": path.name,
                    "content": section,
                })
        return docs

    def _tokens(self, text):
        return re.findall(r"[a-zA-Z']+", (text or "").lower())

    def _tfidf_vector(self, text):
        counts = Counter(self._tokens(text))
        total = math.sqrt(sum(value * value for value in counts.values())) or 1.0
        return {word: count / total for word, count in counts.items() if len(word) > 2}

    def _cosine(self, left, right):
        if not left or not right:
            return 0.0
        return sum(left.get(word, 0.0) * right.get(word, 0.0) for word in left.keys() & right.keys())

    def _write_manifest(self):
        manifest = {
            "backend": self.backend,
            "documents": len(self.documents),
            "embedding_model": "all-MiniLM-L6-v2" if self.backend == "faiss" else "local-tfidf-fallback",
        }
        (self.vector_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

