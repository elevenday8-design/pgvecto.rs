# Basic Usage

This walkthrough mirrors the minimum steps required to load the extension, ingest sample vectors, and issue your first similarity search.

## 1. Start PostgreSQL with `pgvecto.rs`

```sh
docker run \
  --name pgvecto-rs-demo \
  -e POSTGRES_PASSWORD=mysecretpassword \
  -p 5432:5432 \
  -d ghcr.io/tensorchord/pgvecto-rs:pg17-v0.4.0
```

## 2. Create the extension and a table

```sh
psql postgresql://postgres:mysecretpassword@localhost:5432/postgres -f basic.sql
```

The `basic.sql` script will:

1. Enable the extension.
2. Create an `items` table with a `vector(3)` column.
3. Insert two example rows.
4. Run three distance functions and a nearest-neighbor query.

You can tweak the INSERT statements and rerun the script without recreating the extension.
