-- Top-k search restricted to troubleshooting articles
PREPARE filtered_search(real[]) AS
SELECT id, title, category, tags, metadata, embedding <-> $1::vector AS distance
FROM documents
WHERE category = 'troubleshooting'
ORDER BY embedding <-> $1::vector
LIMIT 5;

EXECUTE filtered_search(ARRAY[0.20,0.15,0.70,0.10,0.25,0.30]);

-- Filter by JSON metadata
SELECT id, title, metadata
FROM documents
WHERE metadata ->> 'language' = 'zh'
ORDER BY embedding <-> '[0.25,0.10,0.65,0.08,0.22,0.31]'::vector
LIMIT 5;

-- Blend recency with vector score
WITH ranked AS (
  SELECT
    id,
    title,
    embedding <-> '[0.11,0.30,0.60,0.40,0.18,0.12]'::vector AS l2_distance,
    EXTRACT(EPOCH FROM (now() - updated_at)) / 3600 AS hours_old
  FROM documents
  WHERE 'nas' = ANY(tags)
)
SELECT
  id,
  title,
  (1 / (1 + l2_distance)) + (1 / (1 + hours_old)) AS relevance
FROM ranked
ORDER BY relevance DESC
LIMIT 5;
