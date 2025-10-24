# Hybrid Retrieval (Fusion)

This example shows how to combine dense vector search (via `pgvecto.rs`) with PostgreSQL's `tsvector` full-text search to build a hybrid retriever. The provided Python script generates embeddings with OpenAI-compatible APIs (you can stub your own model) and fuses scores from both sources.

## Prerequisites

- Python 3.10+
- `pip install -r requirements.txt`
- Running PostgreSQL instance with the `pgvecto.rs` extension enabled

## Usage

1. Adjust connection settings and embedding model in [`fusion.py`](fusion.py).
2. Initialize the schema and demo data:
   ```sh
   psql $DATABASE_URL -f schema.sql
   ```
3. Run the hybrid query workflow:
   ```sh
   python fusion.py --query "how do I reset my NAS?"
   ```

The script will:

- Generate or load a dense embedding for the query.
- Retrieve the top-k rows using both vector search and BM25.
- Merge the candidates with reciprocal rank fusion (RRF).
- Print the fused ranked list.
