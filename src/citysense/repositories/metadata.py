from datetime import datetime

from cassandra.cluster import Session

from citysense.models import SensorMetadata


class SensorMetadataRepository:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._upsert = session.prepare(
            "INSERT INTO sensor_metadata_by_id (sensor_id, latitude, longitude, district, operational_status, updated_at) VALUES (?, ?, ?, ?, ?, ?)"
        )
        self._catalog = session.prepare("INSERT INTO sensor_ids_by_catalog (catalog, sensor_id) VALUES (?, ?)")
        self._update = session.prepare(
            "UPDATE sensor_metadata_by_id SET latitude = ?, longitude = ?, district = ?, operational_status = ?, updated_at = ? WHERE sensor_id = ?"
        )
        self._sensor_ids = session.prepare("SELECT sensor_id FROM sensor_ids_by_catalog WHERE catalog = ?")

    def upsert(self, metadata: SensorMetadata) -> None:
        self._session.execute(
            self._upsert,
            (metadata.sensor_id, metadata.latitude, metadata.longitude, metadata.district, metadata.operational_status, metadata.updated_at),
        )
        self._session.execute(self._catalog, ("all", metadata.sensor_id))

    def update(self, sensor_id: str, latitude: float, longitude: float, district: str, operational_status: str, updated_at: datetime) -> None:
        self._session.execute(self._update, (latitude, longitude, district, operational_status, updated_at, sensor_id))

    def list_sensor_ids(self) -> list[str]:
        return sorted(row.sensor_id for row in self._session.execute(self._sensor_ids, ("all",)))
