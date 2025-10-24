CREATE EXTENSION IF NOT EXISTS vectors;

DROP TABLE IF EXISTS documents;
CREATE TABLE documents (
  id bigserial PRIMARY KEY,
  title text NOT NULL,
  body text NOT NULL,
  embedding vector(6) NOT NULL,
  category text NOT NULL,
  tags text[] DEFAULT '{}',
  metadata jsonb DEFAULT '{}',
  updated_at timestamptz DEFAULT now()
);

-- Demo data (replace with your own embeddings in production)
INSERT INTO documents (title, body, embedding, category, tags, metadata)
VALUES
  (
    'Install NAS firmware',
    'Step-by-step instructions for upgrading the firmware on a home NAS.',
    '[0.12,0.34,0.56,0.42,0.15,0.08]',
    'guide',
    ARRAY['nas', 'firmware'],
    '{"language": "en", "product": "home-nas"}'
  ),
  (
    '故障排查：硬盘离线',
    '介绍在 NAS 中处理硬盘离线告警的流程。',
    '[0.22,0.18,0.79,0.05,0.19,0.33]',
    'troubleshooting',
    ARRAY['nas', 'disk'],
    '{"language": "zh", "product": "enterprise-nas"}'
  );
