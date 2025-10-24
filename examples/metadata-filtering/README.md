# Metadata Filtering with Structured + JSON Fields

This recipe demonstrates how to attach structured metadata to embeddings and combine vector similarity with SQL filters. It uses a JSONB column to store arbitrary attributes and shows several query patterns.

## Setup

```sh
psql $DATABASE_URL -f schema.sql
```

The schema creates a `documents` table with:

- `embedding vector(6)` for dense embeddings
- `category text` and `tags text[]` for categorical filters
- `metadata jsonb` for free-form key/value annotations

## Sample queries

Use `psql -f queries.sql` to execute the prepared statements, or open the file and copy/paste the snippets you need.

Highlights include:

- Filtering by category and tags while ordering by vector distance
- Applying JSON path filters (e.g., only documents with `{"language": "zh"}`)
- Mixing scalar relevance (e.g., `updated_at` recency) with vector similarity by combining scores in a CTE
