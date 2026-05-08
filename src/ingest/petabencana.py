"""
Pulls latest damage reports from PetaBencana CAP feed.
PetaBencana publishes Common Alerting Protocol (CAP) XML.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
import xml.etree.ElementTree as ET
import requests


CAP_NS = {"cap": "urn:oasis:names:tc:emergency:cap:1.2"}


@dataclass
class DamageReport:
    report_id: str
    issued_at: datetime
    event_type: str  # banjir, gempa, longsor, etc.
    severity: str  # minor, moderate, severe, extreme
    lat: float
    lon: float
    description: str
    source_url: str


def fetch_recent(feed_url: str = "https://api.petabencana.id/cap/list") -> List[DamageReport]:
    r = requests.get(feed_url, timeout=30)
    r.raise_for_status()
    root = ET.fromstring(r.content)

    reports: List[DamageReport] = []
    for alert in root.findall("cap:alert", CAP_NS):
        identifier = alert.findtext("cap:identifier", default="", namespaces=CAP_NS)
        sent = alert.findtext("cap:sent", default="", namespaces=CAP_NS)
        info = alert.find("cap:info", CAP_NS)
        if info is None:
            continue
        event = info.findtext("cap:event", default="", namespaces=CAP_NS)
        severity = info.findtext("cap:severity", default="Unknown", namespaces=CAP_NS)
        desc = info.findtext("cap:description", default="", namespaces=CAP_NS)
        area = info.find("cap:area", CAP_NS)
        circle = area.findtext("cap:circle", default="", namespaces=CAP_NS) if area is not None else ""
        if not circle:
            continue
        coords, _ = circle.split(" ", 1)
        lat_s, lon_s = coords.split(",")
        reports.append(DamageReport(
            report_id=identifier,
            issued_at=datetime.fromisoformat(sent.replace("Z", "+00:00")),
            event_type=event.lower(),
            severity=severity.lower(),
            lat=float(lat_s),
            lon=float(lon_s),
            description=desc,
            source_url=f"https://petabencana.id/report/{identifier}",
        ))
    return reports
