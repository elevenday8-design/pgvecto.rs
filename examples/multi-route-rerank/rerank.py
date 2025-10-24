import argparse
import hashlib
import json
import os
from dataclasses import dataclass
from typing import Dict, List, Optional

import numpy as np
import psycopg
from dotenv import load_dotenv
from openai import OpenAI
from psycopg.rows import dict_row

EMBED_DIM = 8
load_dotenv()


def deterministic_embedding(text: str) -> np.ndarray:
    seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest(), 16) % (2**32)
    rng = np.random.default_rng(seed)
    return rng.standard_normal(EMBED_DIM).astype(np.float32)


def parse_vector(literal: str) -> np.ndarray:
    values = [float(x) for x in literal.strip("[]").split(",") if x]
    return np.array(values, dtype=np.float32)


@dataclass
class Candidate:
    id: int
    title: str
    content: str
    source: str
    embedding: np.ndarray
    distance: float


class Pipeline:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url
        self.client = self._build_client()

    @staticmethod
    def _build_client() -> Optional[OpenAI]:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return None
        return OpenAI(api_key=api_key)

    def _question_embedding(self, question: str) -> np.ndarray:
        if self.client is None:
            return deterministic_embedding(question)
        response = self.client.embeddings.create(model="text-embedding-3-large", input=question)
        return np.array(response.data[0].embedding[:EMBED_DIM], dtype=np.float32)

    @staticmethod
    def _vector_literal(embedding: np.ndarray) -> str:
        return "[" + ",".join(f"{v:.6f}" for v in embedding) + "]"

    def _fetch_route(
        self,
        query_embedding: np.ndarray,
        table: str,
        title_column: str,
        content_column: str,
        limit: int,
    ) -> List[Candidate]:
        literal = self._vector_literal(query_embedding)
        sql = f"""
            SELECT id,
                   {title_column} AS title,
                   {content_column} AS content,
                   embedding::text AS embedding_text,
                   embedding <-> %s::vector AS distance
            FROM {table}
            ORDER BY embedding <-> %s::vector
            LIMIT %s
        """
        with psycopg.connect(self.database_url, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (literal, literal, limit))
                return [
                    Candidate(
                        id=row["id"],
                        title=row["title"],
                        content=row["content"],
                        source=table,
                        embedding=parse_vector(row["embedding_text"]),
                        distance=row["distance"],
                    )
                    for row in cur
                ]

    def retrieve(self, question: str, limit: int) -> tuple[List[Candidate], np.ndarray]:
        query_embedding = self._question_embedding(question)
        kb_docs = self._fetch_route(query_embedding, "kb", "title", "content", limit)
        faq_docs = self._fetch_route(query_embedding, "faq", "question", "answer", limit)
        return kb_docs + faq_docs, query_embedding

    def rerank(
        self,
        question: str,
        candidates: List[Candidate],
        query_embedding: np.ndarray,
    ) -> List[Candidate]:
        if not candidates:
            return []

        if self.client is not None:
            llm_scores = self._llm_rerank(question, candidates)
            if llm_scores is not None:
                return sorted(
                    (
                        Candidate(
                            id=c.id,
                            title=c.title,
                            content=c.content,
                            source=c.source,
                            embedding=c.embedding,
                            distance=llm_scores.get(c.id, 0.0),
                        )
                        for c in candidates
                    ),
                    key=lambda c: c.distance,
                    reverse=True,
                )

        # Fallback: cosine similarity with deterministic query embedding
        query_vec = query_embedding if query_embedding is not None else deterministic_embedding(question)
        norm_q = np.linalg.norm(query_vec)
        scored: List[Candidate] = []
        for c in candidates:
            norm_c = np.linalg.norm(c.embedding)
            if norm_q == 0 or norm_c == 0:
                cos = 0.0
            else:
                cos = float(query_vec.dot(c.embedding) / (norm_q * norm_c))
            scored.append(Candidate(**{**c.__dict__, "distance": cos}))
        return sorted(scored, key=lambda c: c.distance, reverse=True)

    def _llm_rerank(self, question: str, candidates: List[Candidate]) -> Optional[Dict[int, float]]:
        if self.client is None:
            return None

        docs = [
            {
                "id": c.id,
                "source": c.source,
                "title": c.title,
                "content": c.content,
            }
            for c in candidates
        ]
        payload = json.dumps(docs, ensure_ascii=False, indent=2)
        schema = {
            "name": "rerank_result",
            "schema": {
                "type": "object",
                "properties": {
                    "results": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "integer"},
                                "score": {"type": "number"},
                            },
                            "required": ["id", "score"],
                        },
                    }
                },
                "required": ["results"],
            },
        }
        try:
            response = self.client.responses.create(
                model="gpt-4o-mini",
                input=[
                    {"role": "system", "content": "You rate documents for answering the user's NAS question."},
                    {
                        "role": "user",
                        "content": (
                            "Question:\n" + question + "\n\n" +
                            "Documents (JSON):\n" + payload + "\n\n" +
                            "Return a JSON object with a 'results' array. Each element must contain the document id and a score between 0 and 1 indicating relevance."
                        ),
                    },
                ],
                response_format={"type": "json_schema", "json_schema": schema},
            )
            content = response.output[0].content[0].text  # type: ignore[index]
            parsed = json.loads(content)
            return {int(item["id"]): float(item["score"]) for item in parsed["results"]}
        except Exception as exc:
            print(f"LLM reranker unavailable ({exc}); falling back to cosine similarity.")
            return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-route retrieval with reranking")
    parser.add_argument("--question", required=True)
    parser.add_argument("--limit", type=int, default=4)
    parser.add_argument(
        "--database-url",
        default=os.getenv("DATABASE_URL", "postgresql://postgres:mysecretpassword@localhost:5432/postgres"),
    )
    args = parser.parse_args()

    pipeline = Pipeline(args.database_url)
    candidates, query_embedding = pipeline.retrieve(args.question, args.limit)

    print("Retrieved candidates:")
    for c in candidates:
        print(f"- ({c.source}) id={c.id} distance={c.distance:.4f} title={c.title}")

    reranked = pipeline.rerank(args.question, candidates, query_embedding)

    print("\nReranked:")
    for rank, c in enumerate(reranked, start=1):
        print(f"#{rank:02d} score={c.distance:.4f} source={c.source} title={c.title}")


if __name__ == "__main__":
    main()
