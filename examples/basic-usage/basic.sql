-- Enable the extension (safe to run multiple times)
CREATE EXTENSION IF NOT EXISTS vectors;

-- Minimal schema for dense embeddings
DROP TABLE IF EXISTS items;
CREATE TABLE items (
  id bigserial PRIMARY KEY,
  embedding vector(3) NOT NULL,
  title text
);

INSERT INTO items (embedding, title)
VALUES
  ('[1,2,3]', 'Item A'),
  ('[4,5,6]', 'Item B');

-- Compare all distance operators
SELECT
  a.title AS left,
  b.title AS right,
  a.embedding <-> b.embedding AS l2_sq,
  a.embedding <#> b.embedding AS neg_dot,
  a.embedding <=> b.embedding AS cos_dist
FROM items a
CROSS JOIN items b
ORDER BY a.id, b.id;

-- Top-k similarity search
SELECT id, title, embedding <-> '[3,2,1]'::vector AS distance
FROM items
ORDER BY embedding <-> '[3,2,1]'::vector
LIMIT 5;
