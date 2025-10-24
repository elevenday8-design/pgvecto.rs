# Multi-route Recall with LLM Reranking

This example sketches a production-style RAG query pipeline:

1. Recall dense vector candidates from a knowledge base.
2. Recall keyword matches from a separate FAQ table.
3. Union both result sets and rerank with an LLM scoring function.

The Python script uses OpenAI's `gpt-4o-mini` API for reranking. If no API key is available, it falls back to a simple cosine similarity reranker based on deterministic embeddings.

## Steps

```sh
psql $DATABASE_URL -f schema.sql
python rerank.py --question "如何在NAS上扩容存储池？"
```

Review the script to customize table names, prompt templates, or scoring logic.
