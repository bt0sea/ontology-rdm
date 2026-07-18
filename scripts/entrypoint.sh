#!/bin/sh
set -eu

alembic upgrade head
python scripts/init_neo4j.py \
  --ontology "${ONTOLOGY_PATH}" \
  --uri "${NEO4J_URI}" \
  --user "${NEO4J_USER}" \
  --password "${NEO4J_PASSWORD}"

exec uvicorn app.main:app --host 0.0.0.0 --port 8000
