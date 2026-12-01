from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    contact_points: tuple[str, ...]
    port: int
    keyspace: str
    spark_master: str


def load_settings() -> Settings:
    contact_points = tuple(point.strip() for point in os.getenv("CASSANDRA_CONTACT_POINTS", "127.0.0.1").split(",") if point.strip())
    return Settings(
        contact_points=contact_points,
        port=int(os.getenv("CASSANDRA_PORT", "9042")),
        keyspace=os.getenv("CASSANDRA_KEYSPACE", "citysense"),
        spark_master=os.getenv("SPARK_MASTER", "local[*]"),
    )
