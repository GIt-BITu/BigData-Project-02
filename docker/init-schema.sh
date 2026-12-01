#!/usr/bin/env bash
set -euo pipefail

echo "Waiting for Cassandra CQL service..."
until cqlsh cassandra1 9042 -e "DESCRIBE CLUSTER" >/dev/null 2>&1; do
  sleep 5
done

echo "Applying CitySense schema..."
cqlsh cassandra1 9042 -f /scripts/schema.cql
echo "CitySense schema is ready."
