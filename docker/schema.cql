CREATE KEYSPACE IF NOT EXISTS citysense
WITH replication = {'class': 'NetworkTopologyStrategy', 'datacenter1': 3};

USE citysense;

CREATE TABLE IF NOT EXISTS sensor_metadata_by_id (
    sensor_id text PRIMARY KEY,
    latitude double,
    longitude double,
    district text,
    operational_status text,
    updated_at timestamp
);

CREATE TABLE IF NOT EXISTS sensor_ids_by_catalog (
    catalog text,
    sensor_id text,
    PRIMARY KEY (catalog, sensor_id)
);

CREATE TABLE IF NOT EXISTS readings_by_sensor_day (
    sensor_id text,
    reading_day date,
    reading_time timestamp,
    reading_id uuid,
    district text,
    aqi int,
    pm25 double,
    co2_ppm double,
    PRIMARY KEY ((sensor_id, reading_day), reading_time, reading_id)
) WITH CLUSTERING ORDER BY (reading_time DESC, reading_id ASC)
  AND default_time_to_live = 2592000
  AND compaction = {'class': 'TimeWindowCompactionStrategy', 'compaction_window_unit': 'DAYS', 'compaction_window_size': '1'};

CREATE TABLE IF NOT EXISTS readings_by_district_day (
    district text,
    reading_day date,
    reading_time timestamp,
    sensor_id text,
    reading_id uuid,
    aqi int,
    pm25 double,
    co2_ppm double,
    PRIMARY KEY ((district, reading_day), reading_time, sensor_id, reading_id)
) WITH CLUSTERING ORDER BY (reading_time DESC, sensor_id ASC, reading_id ASC)
  AND default_time_to_live = 2592000
  AND compaction = {'class': 'TimeWindowCompactionStrategy', 'compaction_window_unit': 'DAYS', 'compaction_window_size': '1'};

CREATE TABLE IF NOT EXISTS active_districts_by_day (
    reading_day date,
    district text,
    discovered_at timestamp,
    PRIMARY KEY (reading_day, district)
) WITH default_time_to_live = 2678400;

CREATE TABLE IF NOT EXISTS sensor_district_events_by_day (
    sensor_id text,
    reading_day date,
    reading_time timestamp,
    reading_id uuid,
    district text,
    PRIMARY KEY ((sensor_id, reading_day), reading_time, reading_id)
) WITH CLUSTERING ORDER BY (reading_time DESC, reading_id ASC)
  AND default_time_to_live = 2592000
  AND compaction = {'class': 'TimeWindowCompactionStrategy', 'compaction_window_unit': 'DAYS', 'compaction_window_size': '1'};

CREATE TABLE IF NOT EXISTS spoofing_alerts_by_day (
    alert_day date,
    detected_at timestamp,
    sensor_id text,
    alert_id uuid,
    earlier_district text,
    later_district text,
    earlier_time timestamp,
    later_time timestamp,
    PRIMARY KEY ((alert_day), detected_at, sensor_id, alert_id)
) WITH CLUSTERING ORDER BY (detected_at DESC, sensor_id ASC, alert_id ASC)
  AND default_time_to_live = 2592000;

CREATE TABLE IF NOT EXISTS sensor_reading_count_by_minute (
    sensor_id text,
    reading_day date,
    minute_start timestamp,
    reading_count counter,
    PRIMARY KEY ((sensor_id, reading_day), minute_start)
) WITH CLUSTERING ORDER BY (minute_start DESC);

CREATE TABLE IF NOT EXISTS daily_aqi_by_district (
    report_day date,
    district text,
    average_aqi double,
    reading_count int,
    calculated_at timestamp,
    PRIMARY KEY (report_day, district)
);
