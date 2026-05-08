"""
Sitrep drafter — generates a 1-page situation report in Bahasa Indonesia.
Uses an LLM with strict structure constraints and reads only from the latest
ingested data, never from training corpus.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import List


SYSTEM_PROMPT = """Kamu adalah penulis situation report (sitrep) untuk koordinator posko-induk bencana di Indonesia.

Tulis 1 halaman dengan struktur:
1. RINGKASAN (3 kalimat)
2. KORBAN — meninggal, luka, hilang, mengungsi (gunakan angka resmi BNPB jika tersedia)
3. KLASTER KERUSAKAN — daftar lokasi terdampak per kecamatan dengan severity
4. GAP LOGISTIK — kebutuhan vs pasokan saat ini
5. REKOMENDASI TINDAKAN 6 JAM KE DEPAN — 3 butir maksimal

Aturan ketat:
- Jangan menyebut angka apa pun yang tidak ada di data input.
- Jika data tidak tersedia, tulis "Data belum dilaporkan".
- Bahasa formal pemerintahan, bukan bahasa media sosial.
- Maksimal 350 kata.
"""


@dataclass
class SitrepInput:
    timestamp: datetime
    event_name: str
    casualty_data: dict
    clusters: List[dict]
    logistics_gap: dict
    previous_recommendations: List[str]


def draft(payload: SitrepInput, llm_call) -> str:
    user_msg = (
        f"Waktu: {payload.timestamp.isoformat()}\n"
        f"Bencana: {payload.event_name}\n"
        f"Data korban: {payload.casualty_data}\n"
        f"Klaster kerusakan: {payload.clusters}\n"
        f"Gap logistik: {payload.logistics_gap}\n"
        f"Rekomendasi sitrep sebelumnya: {payload.previous_recommendations}\n"
    )
    return llm_call(SYSTEM_PROMPT, user_msg)
