# CitySense - Big Data Project 03

CitySense is a runnable IoT ingestion and query backend for a city-wide air-quality network. It uses a three-node Apache Cassandra cluster for high-throughput, append-heavy sensor data, Apache Spark for the daily AQI batch report, and a pure-black Streamlit dashboard for live operational views.

## What is implemented

| Requirement | Implementation |
| --- | --- |
| Q1 - 100 high-rate inserts | `scripts/seed_data.py` creates 10 sensors × 10 consecutive minutes and performs 100 sensor-reading ingestions. |
| Q2 - last 20 sensor readings | `readings_by_sensor_day` is partitioned by sensor and day, with time-descending clustering. The read touches only one or two bounded partitions. |
| Q3 - metadata update | `sensor_metadata_by_id` is a small independent table with a targeted primary-key update. |
| Q4 - two districts in 5 minutes | A compact per-sensor/day event table is checked only for the five-minute window before an event is written. If the immediately previous district differs, one durable alert row is stored. |
| Q5 - daily average AQI | A Spark batch job reads the known daily district partitions in parallel and writes precomputed averages to `daily_aqi_by_district`. |
| Q6 - readings in the last hour | One counter is maintained per sensor per minute. The dashboard sums only the current 60 minute buckets, including at most two daily partitions. |
| 30-day expiry | Raw and derived raw-reading/event tables use Cassandra's `default_time_to_live = 2592000`; no cleanup process is needed. |

## Architecture

```mermaid
flowchart LR
    Sensors[IoT sensor readings] --> Ingest[Python ingestion service]
    Ingest --> Cassandra[(3-node Cassandra cluster)]
    Ingest --> Alerts[Spoofing alerts]
    Cassandra --> Spark[Spark AQI batch job]
    Spark --> Reports[Daily AQI reports]
    Cassandra --> Dashboard[Streamlit live dashboard]
    Reports --> Dashboard
```

## Why Cassandra

This workload is dominated by continuous, append-only writes and a small set of known read patterns. Cassandra is the strongest match among the course technologies because it is masterless, horizontally scalable, and lets the schema be designed around the exact queries rather than around joins or general ad-hoc exploration.

The three-node local cluster uses a `NetworkTopologyStrategy` keyspace with replication factor three in `datacenter1`. In a production deployment, use `LOCAL_QUORUM` for metadata and counter-sensitive operations when stronger consistency is needed; use `LOCAL_ONE` or asynchronous buffered ingestion only where the availability/latency trade-off is explicitly acceptable. A brief node failure can be tolerated because every partition has three replicas and the system has no single coordinator/master node.

### Alternatives considered

| Alternative | Why it was not selected as the primary store |
| --- | --- |
| MongoDB | Its document model and TTL indexes are useful, but this project is an append-heavy, fixed-query time-series workload where Cassandra's query-first wide rows and masterless writes are more appropriate. |
| Riak KV | Strong availability, but its key-value access pattern makes Q2, time windows, daily aggregation inputs, and operational dashboards more cumbersome. |
| Hadoop/HDFS | Good for durable large-scale batch analytics, but unsuitable for low-latency live ingestion and last-20 sensor queries. |
| Neo4j | The problem contains no graph traversal workload. |

## Query-first data model

Every table exists for a specific read or write pattern; the application intentionally duplicates each raw reading into the sensor and district views. Cassandra has no joins here.

| Table | Partition key and purpose |
| --- | --- |
| `readings_by_sensor_day` | `(sensor_id, reading_day)` - Q1/Q2 and TTL proof. Time is sorted newest first. |
| `readings_by_district_day` | `(district, reading_day)` - Spark reads the exact Q5 partitions. |
| `sensor_metadata_by_id` | `sensor_id` - Q3, rare targeted metadata changes. |
| `sensor_ids_by_catalog` | `catalog` - bounded sensor-ID dropdown source. |
| `sensor_district_events_by_day` | `(sensor_id, reading_day)` - bounded five-minute Q4 lookup. |
| `spoofing_alerts_by_day` | `alert_day` - dashboard alert table. |
| `sensor_reading_count_by_minute` | `(sensor_id, reading_day)` - Q6 minute-bucket counter lookup. |
| `active_districts_by_day` | `reading_day` - gives Spark a compact, known set of Q5 partitions. |
| `daily_aqi_by_district` | `report_day` - query-ready Spark output for the dashboard. |

The raw tables use TimeWindowCompactionStrategy with one-day windows. This suits time-series data that expires together after 30 days and helps Cassandra reclaim expired SSTables efficiently.

## Quick start

Prerequisites: Docker with Compose, Python 3.10+, and Java 17, 21, or 25 for PySpark.

```bash
cd "/home/alan/Desktop/BigData Project/Project_03"
docker compose up -d
docker compose logs -f cassandra-init
```

Wait for `CitySense schema is ready.` The first Cassandra cluster startup can take a few minutes. Verify all nodes are `UN` before loading data:

```bash
docker compose exec cassandra1 nodetool status
```

Create the virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The default configuration connects to the exposed first Cassandra node. Copy `.env.example` only if you need a different contact point or port:

```bash
cp .env.example .env
set -a
source .env
set +a
```

Load the mandatory data, run Q5, inspect Q2-Q6 output, and start the dashboard:

```bash
python scripts/seed_data.py
python scripts/run_analytics.py
python scripts/crud_demo.py
streamlit run src/citysense/dashboard/app.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`.

The seed script is intentionally idempotent. On later runs it prints `Seed data already exists; no readings were inserted.` This prevents a second run from incrementing the per-minute counters again.

## Dashboard

The dashboard reads live from Cassandra and provides every required view:

1. A sensor dropdown and last-20 reading panel.
2. A Spark-generated, district-level daily AQI bar chart.
3. An exact rolling one-hour reading-count gauge based on minute counters.
4. A spoofing alert table with sensor ID, both districts, and both timestamps.
5. A TTL metric for the newest raw reading, proving automatic expiry is active.

The interface uses a pure black background (`#000000`) with controlled grayscale contrasts. Chart geometry and visible values carry the information, so the dashboard does not depend on colour alone.

## Batch analytics details

`scripts/run_analytics.py` launches Spark locally. First it queries the small `active_districts_by_day` partition to get the known districts for the report day. Spark parallelizes those district/day jobs; each task reads only its matching `readings_by_district_day` partition, computes an average AQI and row count, and the driver saves the compact report rows.

This is deliberately not a whole-table scan. At production scale, keep the same partition shape and deploy executors close to Cassandra nodes, tune the number of Spark partitions to the district/day workload, and schedule the job daily after the reporting window closes.

## Project structure

```text
Project_03/
├── docker-compose.yml          # Three-node Cassandra runtime
├── docker/schema.cql           # Query-shaped Cassandra schema and TTL policy
├── docker/init-schema.sh       # One-purpose CQL bootstrap
├── scripts/                    # Thin executable entry points
├── src/citysense/
│   ├── models.py               # Input validation and time bucket rules
│   ├── repositories/           # One Cassandra concern per repository
│   ├── services/               # Ingestion orchestration and spoofing logic
│   ├── analytics/              # Spark Q5 job
│   └── dashboard/              # Live dashboard theme, charts, and panels
└── tests/                      # Fast unit tests with no database dependency
```

The code follows the Single Responsibility Principle: models validate data, repositories only access one persistence concern, services apply business rules, scripts only compose dependencies, and dashboard modules only render data.

## Tests and checks

```bash
PYTHONPATH=src pytest -q
python -m compileall -q src scripts tests
docker compose config
```

Useful operational checks:

```bash
docker compose exec cassandra1 nodetool status
docker compose exec cassandra1 cqlsh -e "CONSISTENCY;"
docker compose logs --no-color cassandra-init
```

To stop the cluster while keeping data:

```bash
docker compose down
```

To remove the local Cassandra volumes as well:

```bash
docker compose down --volumes
```

## Submission checklist

- [ ] Include the architecture diagram and Cassandra/CAP justification in the academic report.
- [ ] Capture `nodetool status` showing the three-node cluster.
- [ ] Include generated Q1 data plus `crud_demo.py` output for Q2-Q6.
- [ ] Screenshot the live dashboard after the Spark job completes.
- [ ] Explain why the duplicated query tables replace joins and table scans.
- [ ] Compare Cassandra against MongoDB and Riak KV in the report.
