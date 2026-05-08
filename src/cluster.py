"""
DBSCAN-based clustering of damage reports.
Produces clusters with affected-population estimates pulled from BPS Sensus tiles.
"""
from dataclasses import dataclass
from typing import List
import numpy as np
from sklearn.cluster import DBSCAN


@dataclass
class DamageCluster:
    cluster_id: int
    centroid_lat: float
    centroid_lon: float
    report_count: int
    severity_max: str
    estimated_affected: int
    kecamatan: str | None = None
    kabupaten: str | None = None


SEVERITY_RANK = {"minor": 0, "moderate": 1, "severe": 2, "extreme": 3, "unknown": 0}
SEVERITY_INV = {v: k for k, v in SEVERITY_RANK.items()}


def cluster_reports(reports: list, eps_km: float = 5.0, min_samples: int = 3) -> List[DamageCluster]:
    if not reports:
        return []
    coords = np.array([[r.lat, r.lon] for r in reports])
    # convert eps from km to radians for haversine metric
    eps_rad = eps_km / 6371.0
    db = DBSCAN(eps=eps_rad, min_samples=min_samples, metric="haversine")
    labels = db.fit_predict(np.radians(coords))

    clusters: List[DamageCluster] = []
    for cid in set(labels):
        if cid == -1:
            continue
        mask = labels == cid
        cluster_coords = coords[mask]
        cluster_reports_ = [r for r, m in zip(reports, mask) if m]
        max_sev = max((SEVERITY_RANK.get(r.severity, 0) for r in cluster_reports_), default=0)
        clusters.append(DamageCluster(
            cluster_id=int(cid),
            centroid_lat=float(cluster_coords[:, 0].mean()),
            centroid_lon=float(cluster_coords[:, 1].mean()),
            report_count=len(cluster_reports_),
            severity_max=SEVERITY_INV[max_sev],
            estimated_affected=0,  # populated downstream by population overlay
        ))
    return clusters
