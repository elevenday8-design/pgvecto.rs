CREATE EXTENSION IF NOT EXISTS vectors;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

DROP TABLE IF EXISTS kb CASCADE;
CREATE TABLE kb (
  id bigserial PRIMARY KEY,
  title text NOT NULL,
  body text NOT NULL,
  embedding vector(768) -- adjust to match your encoder
);

-- Build a tsvector column for BM25 via GIN index
ALTER TABLE kb ADD COLUMN search tsvector GENERATED ALWAYS AS (
  to_tsvector('english', coalesce(title,'') || ' ' || coalesce(body,''))
) STORED;

CREATE INDEX ON kb USING ivfflat (embedding vector_l2_ops) WITH (lists = 16);
CREATE INDEX ON kb USING gin (search);
