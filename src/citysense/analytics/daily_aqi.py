from datetime import date, datetime, timezone
from statistics import fmean

from pyspark import SparkContext
from pyspark.sql import SparkSession

from citysense.config import Settings
from citysense.database import create_session
from citysense.repositories.districts import DistrictReadingRepository
from citysense.repositories.reports import DailyAqiReportRepository


def create_spark_session(settings: Settings) -> SparkSession:
    session = (
        SparkSession.builder.appName("citysense-daily-aqi")
        .master(settings.spark_master)
        .config("spark.sql.warehouse.dir", "/tmp/citysense-spark-warehouse")
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
    session.sparkContext.setLogLevel("ERROR")
    return session


def average_aqi_for_district(district: str, report_day: date, settings: Settings) -> tuple[str, float, int] | None:
    cluster, session = create_session(settings)
    try:
        values = DistrictReadingRepository(session).daily_aqi_values(district, report_day)
    finally:
        cluster.shutdown()
    if not values:
        return None
    return district, fmean(values), len(values)


def _partition_averages(partitions, settings: Settings):
    for district, report_day_iso in partitions:
        result = average_aqi_for_district(district, date.fromisoformat(report_day_iso), settings)
        if result is not None:
            yield result


def run_daily_aqi_job(settings: Settings, report_day: date) -> int:
    cluster, session = create_session(settings)
    try:
        districts = DistrictReadingRepository(session).list_districts(report_day)
        reports = DailyAqiReportRepository(session)
        if not districts:
            return 0
        spark = create_spark_session(settings)
        try:
            partitions = [(district, report_day.isoformat()) for district in districts]
            results = spark.sparkContext.parallelize(partitions, len(partitions)).mapPartitions(lambda items: _partition_averages(items, settings)).collect()
        finally:
            spark.stop()
        calculated_at = datetime.now(timezone.utc)
        for district, average_aqi, reading_count in results:
            reports.upsert(report_day, district, average_aqi, reading_count, calculated_at)
        return len(results)
    finally:
        cluster.shutdown()
