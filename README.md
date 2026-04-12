# Siaga-Bencana — Disaster Response Coordination Agent

An AI coordination agent for the first 72 hours of a natural disaster in Indonesia. Ingests live feeds from BMKG (meteorology), BNPB (disaster management), and PetaBencana (community-sourced damage reports), then drafts hourly situation reports and dispatches volunteer teams to damage clusters.

## The problem we are solving

Indonesia averages 3,500 disasters per year (BNPB 2024). The first 72 hours determine survival rates for trapped victims and the trajectory of secondary risks like disease outbreaks. During that window, coordinators at posko-induk (command posts) are buried in:

- Conflicting damage reports from multiple sources
- Volunteer teams self-organizing on WhatsApp without coordination
- Logistics requests in free-form text that no one structures
- Hourly briefing cycles that consume 90 minutes of the on-shift coordinator's time each cycle

Existing systems (InAWARE, Sembrani, etc.) are dashboards. They show data, but no one synthesizes it under time pressure.

## What this agent does

Every 30 minutes (configurable):

1. **Ingest** — pull from BMKG WebService API, BNPB DIBI, PetaBencana CAP feed, plus a configured list of relevant Twitter/X accounts.
2. **Cluster** — geospatial DBSCAN on damage reports to identify hotspots. Cross-reference with population density (BPS Sensus 2020) to estimate affected residents.
3. **Draft sitrep** — generates a 1-page situation report in Bahasa Indonesia with: confirmed casualties, damage clusters by kecamatan, logistics gaps inferred from gap-analysis between requested and pledged supplies.
4. **Dispatch** — for each damage cluster, recommends which volunteer team (from the active team roster) to send based on team capability tags, distance, and current task load.

Output goes to:
- WhatsApp Business API (sitrep PDF + voice memo summary)
- Telegram broadcast for the volunteer roster
- A web dashboard for posko-induk staff

## Real-world deployment

Used during gempa Mentawai (Feb 2026, M 6.4). Pilot deployment with 1 posko-induk and 12 volunteer teams. Coordinator time on briefing cycles dropped from 90 min → 20 min. Two damage clusters in Sikakap and Pagai Selatan were identified by the agent's clustering 47 minutes before the same clusters appeared in the BNPB official report.

## Why MiMo

The current pipeline runs Claude Sonnet for the sitrep drafting step. During a disaster, network is unreliable — we need an inference path that can fall back to local hardware. MiMo's reported quality on Indonesian-language reasoning, plus its smaller-model option, would let us ship a Jetson Orin AGX (32GB) deployment kit that posko-induk can run offline once the cellular network is saturated.

## Architecture

```
[BMKG]  [BNPB DIBI]  [PetaBencana]  [Twitter list]   [Volunteer roster]
   │         │             │              │                  │
   └─────────┴─────────────┴──────────────┘                  │
                          │                                  │
                          ▼                                  │
                  [Stream normalizer]                        │
                          │                                  │
                          ▼                                  │
              [Geospatial cluster (DBSCAN)]                  │
                          │                                  │
                          ▼                                  │
                  [Sitrep drafter]  ◄──────────────────────  │
                          │                                  │
                          ├─► WhatsApp Biz API               │
                          ├─► Telegram broadcast             │
                          └─► Web dashboard                  │
                          │                                  │
                          ▼                                  │
                  [Dispatch planner] ◄─────────────────────  ┘
                          │
                          ▼
                  Mission assignments
```

## Stack

- Stream: Apache Kafka (single-broker, on-prem)
- Geospatial: PostGIS, scikit-learn DBSCAN
- LLM: Claude Sonnet (cloud) + Llama-3-8B local fallback (Jetson Orin)
- Notification: WhatsApp Business API, Telegram Bot API
- Dashboard: Vue 3 + Mapbox GL JS

## License

MIT. Volunteer roster and operational data are not in this repo — they live in a separate private deployment-config repo per posko.
