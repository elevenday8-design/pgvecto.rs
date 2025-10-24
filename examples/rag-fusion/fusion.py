import argparse
import hashlib
import os
from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import psycopg
from dotenv import load_dotenv
from openai import OpenAI
from psycopg.rows import dict_row

EMBED_DIM = 768
load_dotenv()


def deterministic_embedding(text: str) -> np.ndarray:
    """Fallback embedding generator for offline testing."""
    seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest(), 16) % (2**32)
    rng = np.random.default_rng(seed)
    return rng.standard_normal(EMBED_DIM).astype(np.float32)


def build_client() -> OpenAI | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def embed_query(client: OpenAI | None, text: str) -> np.ndarray:
    if client is None:
        return deterministic_embedding(text)

    response = client.embeddings.create(model="text-embedding-3-large", input=text)
    return np.array(response.data[0].embedding, dtype=np.float32)


@dataclass
class Candidate:
    id: int
    title: str
    body: str
    source: str
    score: float


def to_vector_literal(vector: np.ndarray) -> str:
    return "[" + ",".join(f"{v:.6f}" for v in vector) + "]"


def reciprocal_rank_fusion(candidates: Dict[str, List[Candidate]], k: float = 60.0) -> List[Candidate]:
    fused: Dict[int, Candidate] = {}
    scores: Dict[int, float] = {}

    for ranked in candidates.values():
        for rank, item in enumerate(ranked, start=1):
            weight = 1.0 / (k + rank)
            scores[item.id] = scores.get(item.id, 0.0) + weight
            fused[item.id] = item

    return sorted(
        (Candidate(id=cid, title=fused[cid].title, body=fused[cid].body, source="fused", score=score)
         for cid, score in scores.items()),
        key=lambda c: c.score,
        reverse=True,
    )


def query_dense(cur: psycopg.Cursor, embedding: np.ndarray, limit: int) -> List[Candidate]:
    literal = to_vector_literal(embedding)
    cur.execute(
        """
        SELECT id, title, body, - (embedding <#> %s::vector) AS score
        FROM kb
        ORDER BY embedding <-> %s::vector
        LIMIT %s
        """,
        (literal, literal, limit),
    )
    return [Candidate(row["id"], row["title"], row["body"], "dense", row["score"]) for row in cur]


def query_bm25(cur: psycopg.Cursor, text: str, limit: int) -> List[Candidate]:
    cur.execute(
        """
        SELECT id, title, body, ts_rank_cd(search, plainto_tsquery('english', %s)) AS score
        FROM kb
        WHERE search @@ plainto_tsquery('english', %s)
        ORDER BY score DESC
        LIMIT %s
        """,
        (text, text, limit),
    )
    return [Candidate(row["id"], row["title"], row["body"], "bm25", row["score"]) for row in cur]


def main() -> None:
    parser = argparse.ArgumentParser(description="Hybrid retrieval with reciprocal rank fusion")
    parser.add_argument("--query", required=True)
    parser.add_argument("--limit", type=int, default=8, help="Number of candidates per modality")
    parser.add_argument("--database-url", default=os.getenv("DATABASE_URL", "postgresql://postgres:mysecretpassword@localhost:5432/postgres"))
    args = parser.parse_args()

    client = build_client()
    embedding = embed_query(client, args.query)

    with psycopg.connect(args.database_url, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            dense = query_dense(cur, embedding, args.limit)
            bm25 = query_bm25(cur, args.query, args.limit)

    fused = reciprocal_rank_fusion({"dense": dense, "bm25": bm25})

    print("Dense candidates:\n")
    for item in dense:
        print(f"[dense] score={item.score:.4f} title={item.title}")

    print("\nBM25 candidates:\n")
    for item in bm25:
        print(f"[bm25] score={item.score:.4f} title={item.title}")

    print("\nFused ranking:\n")
    for rank, item in enumerate(fused, start=1):
        print(f"#{rank:02d} score={item.score:.4f} title={item.title}")


if __name__ == "__main__":
    main()
