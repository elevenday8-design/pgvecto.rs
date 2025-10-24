CREATE EXTENSION IF NOT EXISTS vectors;

DROP TABLE IF EXISTS kb;
CREATE TABLE kb (
  id bigserial PRIMARY KEY,
  title text NOT NULL,
  content text NOT NULL,
  embedding vector(8) NOT NULL
);

DROP TABLE IF EXISTS faq;
CREATE TABLE faq (
  id bigserial PRIMARY KEY,
  question text NOT NULL,
  answer text NOT NULL,
  embedding vector(8) NOT NULL
);

INSERT INTO kb (title, content, embedding) VALUES
  (
    'Expand storage pool',
    'Use the NAS web console to add new disks and rebalance the pool.',
    '[0.31,0.22,0.58,0.09,0.11,0.44,0.26,0.15]'
  ),
  (
    'Configure RAID migration',
    'Supports RAID5 to RAID6 live migration with background parity rebuild.',
    '[0.05,0.80,0.14,0.33,0.27,0.42,0.19,0.07]'
  );

INSERT INTO faq (question, answer, embedding) VALUES
  (
    'How to add disks to my NAS?',
    'Shut down the NAS, insert disks, then expand the volume from Storage Manager.',
    '[0.29,0.20,0.54,0.12,0.17,0.39,0.28,0.13]'
  ),
  (
    'What RAID levels can be migrated online?',
    'RAID1, RAID5, and RAID6 support live expansion in the enterprise tier.',
    '[0.07,0.76,0.20,0.29,0.24,0.38,0.16,0.10]'
  );
