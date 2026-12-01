from cassandra.cluster import Cluster, Session
from cassandra.policies import DCAwareRoundRobinPolicy, TokenAwarePolicy

from citysense.config import Settings


def create_cluster(settings: Settings) -> Cluster:
    return Cluster(
        contact_points=settings.contact_points,
        port=settings.port,
        load_balancing_policy=TokenAwarePolicy(DCAwareRoundRobinPolicy(local_dc="datacenter1")),
    )


def create_session(settings: Settings) -> tuple[Cluster, Session]:
    cluster = create_cluster(settings)
    return cluster, cluster.connect(settings.keyspace)
