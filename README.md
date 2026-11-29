# MD V14 — Global Intelligence & Public Data Analytics Framework

An open research and public data intelligence framework for monitoring macro-economic signals, regional statistics, commodity trends, and structured news syndication models.

---

## 🌐 Official Network & Publications

This repository powers data modeling and syndicated feeds for the **Paduka Sambas** information network. Official verified publications and digital media channels:

* **Official News Portal:** [Paduka Sambas Media](https://padukasambas.blogspot.com/)
* **Official Facebook Channel:** [Paduka Sambas on Facebook](https://www.facebook.com/128057603730117)
* **Public Trend Dashboard:** [MD-V14 Live Dashboard](https://paduksambas.github.io/MD-V14-PADUKA-SAMBAS/)
* **Vercel Edge Production Mirror:** [MD-V14 Vercel](https://md-v14-paduka-sambas.vercel.app/)
* **Live Automation Monitor:** [Paduka Sambas Bot Monitor](https://paduksambas.github.io/github-to-blogspot/)

---

## 🔬 Framework Architecture

MD V14 provides modular Python data adapters and deterministic analytic pipelines designed for:
- **Macroeconomic & Regional Intelligence:** Standardized connectors for BPS (Badan Pusat Statistik) regional dynamic tables, World Bank Indicators, and Frankfurter FX mid-market daily observations.
- **Commodity Price Discovery:** Nominal benchmark tracking from official World Bank Commodity Price Data (Pink Sheet).
- **Public Feed Normalization:** Schema version 1.0 JSON event registry with traceable provenance, URL hygiene, and multi-source corroboration metrics.
- **Offline Analytic Synthesis:** Deterministic knowledge graph linking and summary generation without unverified algorithmic assertions.

---

## 📁 Core Modules

- `mdv14/content_team/` — **8-Agent Editorial Content Engine**: Autonomous multi-agent production pipeline with 100% Quality Standard Gate.
- `mdv14/rss_collector.py` — Configurable RSS/Atom collection with URL hygiene and provenance validation.
- `mdv14/data_integration.py` — Versioned global record schema, source catalog validation, and metadata coverage.
- `mdv14/cross_source.py` — Exact-title grouping and entity tracking across source domains.
- `mdv14/trend_registry.py` — Signal normalization, stable IDs, and provenance preservation.
- `mdv14/economic_data.py` — Bounded World Bank Indicators API client with indicator allowlists.
- `mdv14/regional_intelligence.py` — BPS regional dynamic-table ingestion, indicator normalization, and descriptive spreads.
- `mdv14/commodity_data.py` — Monthly commodity benchmark parsing and normalization.
- `mdv14/dashboard.py` — Self-contained static HTML dashboard for data exploration.

---

## 🏛️ 8-Agent Editorial Newsroom Engine (`mdv14.content_team`)

MD-V14 features a dedicated 8-Agent team orchestrating content creation for Facebook, Social Media, and Blogger with auditable quality gates:

1. **Agen 01 — Marketing Assistant** (*Chief Content Strategy Officer*): Positioning, audience psychology, and content pillars.
2. **Agen 05 — News Reporter** (*Social Media Trend & News Intelligence Specialist*): Breaking issues, trend velocity, and news verification.
3. **Agen 02 — Research Assistant** (*Senior Content Researcher & Fact Verification*): Evidence gathering, data validation, and debunking misconceptions.
4. **Agen 03 — Writer** (*Senior Facebook Content Writer & Copywriter*): High-retention hooks, 3-act human storytelling, clean mobile formatting, and non-manipulative CTA.
5. **Agen 06 — Interviewer** (*Audience Psychology & Community Engagement*): Open discussion questions, citizen polling, and constructive moderation cues.
6. **Agen 04 — Visual Designer** (*Senior Facebook Visual Content Designer*): Mobile-first canvas specs (4:5 feed card & 9:16 story), brand palette (Navy & Gold), and AI asset prompts.
7. **Agen 07 — Daily Planner** (*Facebook Editorial & Publishing Manager*): Publishing rhythm, WIB time slots, and editorial balance.
8. **Agen 08 — Business Planner** (*Facebook Growth & Performance Analyst*): Organic reach projections, Meta Insights loops, and A/B test experiments.

### Content Quality Standard (100% Rubric):
* **Hook Appeal (15%)** • **Audience Relevance (15%)** • **Information Accuracy (15%)** • **Storytelling Quality (15%)**
* **Interaction Potential (15%)** • **Visual Quality (10%)** • **Originality (10%)** • **Call to Action (5%)**
* Minimum Passing Grade: **≥ 80.0% (`PUBLISH_READY`)**

### Quick CLI Usage:
```bash
# View all 8 agents and their mindsets
python -m mdv14.content_team.cli --list-agents

# Generate Facebook content package from topic
python -m mdv14.content_team.cli \
  --topic "Dampak Dinamika Tarif Impor Global Terhadap UMKM" \
  --format feed_card_4_5 \
  --output-md editorial_dossier.md
```

Detailed architectural specifications: [docs/CONTENT-TEAM-ARCHITECTURE.md](docs/CONTENT-TEAM-ARCHITECTURE.md).

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Standard library dependencies only (no mandatory third-party runtime frameworks required for core pipeline).

### Running Unit Tests
```bash
python -m unittest discover -s tests -v
```

### Running Local Pipeline
```bash
python -m mdv14 examples/signals.sample.json \
  --output build/latest-report.json \
  --dashboard build/monitoring-dashboard.html
```

---

## 📄 License & Attribution

Distributed under the [MIT License](LICENSE). Maintained for academic research, data verification, and public feed syndication.
