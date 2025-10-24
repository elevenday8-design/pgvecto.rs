# Examples for `pgvecto.rs`

This directory contains end-to-end walkthroughs that demonstrate how to use the `pgvecto.rs` PostgreSQL extension from quick manual testing all the way to advanced Retrieval-Augmented Generation (RAG) pipelines.

The examples are organized by topic:

- [`basic-usage/`](basic-usage/): fast start guide that shows how to enable the extension, create tables, ingest data, and run similarity queries.
- [`rag-fusion/`](rag-fusion/): Python sample that performs hybrid retrieval (dense vectors + BM25) and fuses the results before ranking.
- [`metadata-filtering/`](metadata-filtering/): illustrates how to combine vector search with structured filters and JSON metadata.
- [`multi-route-rerank/`](multi-route-rerank/): demonstrates multi-route recall (dense + sparse collections) followed by an LLM-based reranker.

> [!NOTE]
> All scripts assume that a PostgreSQL 17+ server is running with the `pgvecto.rs` extension installed. The simplest way to follow along is to launch the Docker image described in the repository root [`README.md`](../README.md#quick-start).

Each subdirectory provides:

- A concise `README.md` that explains the scenario and key SQL commands.
- SQL snippets (`.sql`) you can run inside `psql`.
- Optional Python scripts that orchestrate multi-step workflows.

Feel free to mix-and-match parts from different examples to build your own pipeline.
