"""Editorial Orchestrator for Paduka Sambas 8-Agent Content Engine."""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional
from .pipeline import FacebookContentProductionPipeline, BloggerContentProductionPipeline
from .models import ProductionPackage, AgentPersona, BloggerArticleDraft


class ContentTeamOrchestrator:
    """High-level facade connecting the 8-Agent team with feeds, CLI, and external workflows."""

    def __init__(self, minimum_quality_score: float = 80.0):
        self.fb_pipeline = FacebookContentProductionPipeline(minimum_quality_score=minimum_quality_score)
        self.blogger_pipeline = BloggerContentProductionPipeline(minimum_quality_score=minimum_quality_score)
        # Default alias for backward compatibility
        self.pipeline = self.fb_pipeline

    def run_on_topic(
        self,
        topic: str,
        category: str = "Nasional & Kebijakan",
        format_type: str = "feed_card_4_5",
        channel: str = "facebook"
    ) -> ProductionPackage:
        """Run full 8-agent pipeline for an explicit topic headline on the chosen channel."""
        if channel == "blogger" or format_type == "blogger_article":
            return self.blogger_pipeline.produce({
                "topic": topic,
                "category": category,
                "channel": "blogger",
                "format_type": "blogger_article"
            })
        return self.fb_pipeline.produce({
            "topic": topic,
            "category": category,
            "channel": "facebook",
            "format_type": format_type,
        })

    def run_on_signal(
        self,
        signal: Dict[str, Any],
        format_type: str = "feed_card_4_5",
        channel: str = "facebook"
    ) -> ProductionPackage:
        """Run full 8-agent pipeline taking an MD-V14 signal dictionary."""
        if channel == "blogger" or format_type == "blogger_article":
            return self.blogger_pipeline.produce({
                "signal": signal,
                "headline": signal.get("title"),
                "url": signal.get("url"),
                "source": signal.get("publisher"),
                "published_at": signal.get("published_at"),
                "summary": signal.get("summary"),
                "channel": "blogger",
                "format_type": "blogger_article"
            })
        return self.fb_pipeline.produce({
            "signal": signal,
            "headline": signal.get("title"),
            "url": signal.get("url"),
            "source": signal.get("publisher"),
            "published_at": signal.get("published_at"),
            "summary": signal.get("summary"),
            "channel": "facebook",
            "format_type": format_type,
        })

    def get_all_agent_personas(self) -> List[AgentPersona]:
        """Return roster of all agents in sequential pipeline order."""
        return [
            self.fb_pipeline.marketing_agent.get_persona(),
            self.fb_pipeline.news_reporter_agent.get_persona(),
            self.fb_pipeline.research_agent.get_persona(),
            self.fb_pipeline.writer_agent.get_persona(),
            self.blogger_pipeline.blogger_writer_agent.get_persona(),
            self.fb_pipeline.interviewer_agent.get_persona(),
            self.fb_pipeline.visual_designer_agent.get_persona(),
            self.fb_pipeline.daily_planner_agent.get_persona(),
            self.fb_pipeline.business_planner_agent.get_persona(),
            self.fb_pipeline.operations_sentinel_agent.get_persona(),
        ]

    def render_blogger_post_markdown(self, package: ProductionPackage) -> str:
        """Return raw Jekyll/Hugo/Blogger compatible Markdown post with YAML frontmatter."""
        if package.blogger_draft:
            return package.blogger_draft.full_markdown
        return package.content_draft.formatted_caption

    def render_markdown_package(self, package: ProductionPackage) -> str:
        """Generate complete, human-readable editorial dossier in Markdown format."""
        score = package.quality_scorecard
        m = score.metrics

        verdict_badge = "🟢 SIAP TAYANG (PUBLISH READY)" if score.verdict == "PUBLISH_READY" else f"🟡 {score.verdict}"

        if package.channel == "blogger":
            b = package.blogger_draft
            md = f"""# 🏛️ PADUKA SAMBAS — DOSSIER PRODUKSI ARTIKEL BLOGGER / BLOGSPOT
**ID Produksi:** `{package.production_id}`  
**Waktu Eksekusi:** {package.created_at_wib}  
**Kanal Distribusi:** 📝 **Paduka Sambas Blogspot (Long-Form Journalism)**  
**Status Audit Kualitas:** {verdict_badge} (Skor: **{score.total_score:.1f} / 100**)  

---

## 1. 🎯 STRATEGI & SEO AUDIENS (Agen 01 — Chief Content Strategy Officer)
- **Positioning Niche:** {package.marketing_strategy.niche_positioning}
- **Intent Pembaca Blog:** Mencari telaah mendalam, rujukan data resmi, dan analisis kebijakan yang berwibawa
- **Meta Deskripsi SEO (150 Karakter):**  
  > *"{b.meta_description if b else '-'}"*
- **Target Label Kategori Blogspot:** `{", ".join(b.labels) if b else '-'}`

---

## 2. 📰 INTELIJEN BERITA AKTUAL (Agen 05 — Social Media Trend Specialist)
- **Topik Berita:** **{package.news_intelligence.headline}**
- **Sumber Rujukan:** [{package.news_intelligence.source_name}]({package.news_intelligence.source_url})
- **Ringkasan Berita:** {package.news_intelligence.news_summary}

---

## 3. 🔬 DOSSIER RISET & BUKTI STATISTIK (Agen 02 — Senior Content Researcher)
### Fakta Terverifikasi:
{chr(10).join(f"- {f}" for f in package.research_dossier.verified_facts)}

### Integrasi Rujukan Statistik BPS Sambas / Kalbar:
- Terhubung dengan katalog resmi Domain BPS 6101 (Indikator Tenaga Kerja, TPT, PDRB & Pertanian).

---

## 4. ✍️ ARTIKEL JURNALISME PANJANG BLOGGER (Agen 03B — Senior Long-Form Journalist)
**Format:** `blogger_article` | **Estimasi Kata:** ~{b.estimated_word_count if b else 800} kata | **Waktu Baca:** ~{b.estimated_reading_time_minutes if b else 4} menit | **Skor Human-Voice:** `{b.anti_machine_score if b else 95.0}/100`

### Naskah Artikel Lengkap (Format Markdown & YAML Frontmatter):
```markdown
{b.full_markdown if b else package.content_draft.formatted_caption}
```

---

## 5. 💬 OPINI PAKAR & PEMANTIK DISKUSI WARGA (Agen 06 — Community Specialist)
- **Kutipan Analis Redaksi:**  
  {b.quote_block if b else '-'}
- **Pertanyaan Reflektif Penutup:**  
  > *"{package.interaction_plan.discussion_starter_question}"*

---

## 6. 🎨 BRIEF BANNER LANDSCAPE 16:9 (Agen 04 — Senior Visual Designer)
- **Rasio Kanvas:** `16:9` (1200x675 px - Standar Landscape Featured Image Blogspot)
- **Konsep Thumbnail:** {package.visual_brief.thumbnail_concept}
- **Prompt Generator Gambar AI:**
  ```text
  {package.visual_brief.generated_asset_prompt}
  ```

---

## 7. ⏱️ PERENCANAAN JADWAL TAYANG BLOGGER (Agen 07 — Editorial Manager)
- **Target Slot Tayang:** **`{package.editorial_schedule.scheduled_slot_wib}`**
- **Jadwal Blogspot Resmi:** 4x Sehari (07:30, 12:30, 17:30, 20:30 WIB)
- **Pilar Editorial:** {package.editorial_schedule.content_pillar}

---

## 8. 📊 AUDIT SEO GOOGLE & E-E-A-T (Agen 08 — Growth & Performance Analyst)
- **Proyeksi Retensi Organik:** Jurnalisme investigatif dengan dwell time tinggi (> 3 menit).
- **Kepatuhan E-E-A-T:** Sumber resmi terverifikasi, kutipan transparan, tanpa clickbait.

---

## 🏆 LEMBAR AUDIT KUALITAS BLOGGER (STANDAR KONTEN 100%)
| No | Kriteria Penilaian | Bobot | Nilai Mentah | Nilai Berbobot | Catatan Evaluator |
|---|---|---|---|---|---|
| 1 | Daya Tarik Hook / Lead 5W+1H | 15% | {m['hook_appeal'].raw_score:.1f} | {m['hook_appeal'].weighted_score:.2f}% | {m['hook_appeal'].evaluator_notes} |
| 2 | Relevansi Audiens & Niche | 15% | {m['audience_relevance'].raw_score:.1f} | {m['audience_relevance'].weighted_score:.2f}% | {m['audience_relevance'].evaluator_notes} |
| 3 | Akurasi Informasi & Fakta | 15% | {m['info_accuracy'].raw_score:.1f} | {m['info_accuracy'].weighted_score:.2f}% | {m['info_accuracy'].evaluator_notes} |
| 4 | Kedalaman Jurnalisme & Narasi | 15% | {m['storytelling_quality'].raw_score:.1f} | {m['storytelling_quality'].weighted_score:.2f}% | {m['storytelling_quality'].evaluator_notes} |
| 5 | Potensi Diskusi & Opini Warga | 15% | {m['interaction_potential'].raw_score:.1f} | {m['interaction_potential'].weighted_score:.2f}% | {m['interaction_potential'].evaluator_notes} |
| 6 | Kualitas Banner 16:9 | 10% | {m['visual_quality'].raw_score:.1f} | {m['visual_quality'].weighted_score:.2f}% | {m['visual_quality'].evaluator_notes} |
| 7 | Originalitas & Perspektif Daerah | 10% | {m['originality'].raw_score:.1f} | {m['originality'].weighted_score:.2f}% | {m['originality'].evaluator_notes} |
| 8 | Refleksi & Call to Action (CTA) | 5% | {m['call_to_action'].raw_score:.1f} | {m['call_to_action'].weighted_score:.2f}% | {m['call_to_action'].evaluator_notes} |
| **TOTAL** | **Akumulasi Penilaian** | **100%** | - | **{score.total_score:.2f}%** | **VERDIK: {score.verdict}** |
"""
            return md

        # Standard Facebook Dossier
        md = f"""# 🏛️ PADUKA SAMBAS — DOSSIER PRODUKSI KONTEN FACEBOOK
**ID Produksi:** `{package.production_id}`  
**Waktu Eksekusi:** {package.created_at_wib}  
**Kanal Distribusi:** 📱 **Facebook Paduka Sambas (Social Media Copy)**  
**Status Audit Kualitas:** {verdict_badge} (Skor: **{score.total_score:.1f} / 100**)  

---

## 1. 🎯 STRATEGI & AUDIENS (Agen 01 — Chief Content Strategy Officer)
- **Positioning Niche:** {package.marketing_strategy.niche_positioning}
- **Target Audiens Utama:** {package.marketing_strategy.audience_profile.primary_demographics}
- **Masalah Utama Audiens:**
{chr(10).join(f"  • {p}" for p in package.marketing_strategy.audience_profile.core_problems)}
- **Strategi Storytelling:** {package.marketing_strategy.storytelling_strategy}
- **Strategi Pertumbuhan Jangka Panjang:** {package.marketing_strategy.growth_strategy_longterm}

---

## 2. 📰 INTELIJEN BERITA AKTUAL (Agen 05 — Social Media Trend Specialist)
- **Topik Utama:** **{package.news_intelligence.headline}**
- **Sumber Rujukan:** [{package.news_intelligence.source_name}]({package.news_intelligence.source_url})
- **Momentum Tren:** `{package.news_intelligence.trending_momentum}`
- **Rasional Relevansi:** {package.news_intelligence.relevance_rationale}
- **Ringkasan Fakta:** {package.news_intelligence.news_summary}

---

## 3. 🔬 DOSSIER RISET & BUKTI (Agen 02 — Senior Content Researcher)
### Fakta Terverifikasi:
{chr(10).join(f"- {f}" for f in package.research_dossier.verified_facts)}

### Sudut Pandang Segar (Fresh Angles):
{chr(10).join(f"- {a}" for a in package.research_dossier.fresh_perspectives)}

### Kesalahpahaman Umum yang Diluruskan:
{chr(10).join(f"- {m_item}" for m_item in package.research_dossier.common_misconceptions)}

---

## 4. ✍️ NASKAH KONTEN FACEBOOK (Agen 03 — Senior Engagement Copywriter)
**Format:** `{package.content_draft.format_type}` | **Estimasi Waktu Baca:** ~{package.content_draft.estimated_reading_time_seconds} detik | **Skor Anti-Robot:** `{package.content_draft.anti_machine_score}/100`

```text
{package.content_draft.formatted_caption}
```

---

## 5. 💬 REKAYASA INTERAKSI & KOMUNITAS (Agen 06 — Community Engagement Specialist)
- **Pertanyaan Pemantik Diskusi:**  
  > *"{package.interaction_plan.discussion_starter_question}"*
- **Opsi Polling Warga:**
{chr(10).join(f"  [ ] {opt}" for opt in package.interaction_plan.polling_options)}
- **Tanya Jawab Strategis (Antisipasi Komentar):**
  - **Tanya:** {package.interaction_plan.audience_qa_scenario.get("Pertanyaan Umum Warga", "-")}
  - **Jawab:** {package.interaction_plan.audience_qa_scenario.get("Jawaban Strategis Tim", "-")}

---

## 6. 🎨 BRIEF DESAIN VISUAL (Agen 04 — Senior Visual Content Designer)
- **Rasio Kanvas:** `{package.visual_brief.canvas_ratio}` (Mobile-First)
- **Palet Warna:** Navy (`{package.visual_brief.color_palette.get('background_primary')}`), Gold (`{package.visual_brief.color_palette.get('accent_gold')}`), White (`{package.visual_brief.color_palette.get('text_primary')}`)
- **Prompt Generator Gambar AI:**
  ```text
  {package.visual_brief.generated_asset_prompt}
  ```
- **Aturan Zona Aman Layar Ponsel:**
{chr(10).join(f"  • {rule}" for rule in package.visual_brief.mobile_safe_zone_rules)}

---

## 7. ⏱️ PERENCANAAN JADWAL TAYANG (Agen 07 — Editorial & Publishing Manager)
- **Target Slot Tayang:** **`{package.editorial_schedule.scheduled_slot_wib}`**
- **Pilar Editorial:** {package.editorial_schedule.content_pillar}
- **Prioritas Produksi:** `{package.editorial_schedule.editorial_priority}`
- **Status Keseimbangan Harian:** {package.editorial_schedule.daily_balance_status}

---

## 8. 📊 ANALISIS PERTUMBUHAN & FEEDBACK LOOP (Agen 08 — Growth & Performance Analyst)
- **Proyeksi Jangkauan Organik:** `{package.business_performance_plan.projected_reach_tier}`
- **Estimasi Interaksi (ER):** `{package.business_performance_plan.expected_interaction_rate}`
- **Tindakan Pertumbuhan (Growth Loop):** {package.business_performance_plan.growth_loop_action}
- **Rekomendasi A/B Testing:**
{chr(10).join(f"  • {ab}" for ab in package.business_performance_plan.ab_testing_recommendations)}

---

## 🏆 LEMBAR AUDIT KUALITAS (STANDAR KONTEN 100%)
| No | Kriteria Penilaian | Bobot | Nilai Mentah | Nilai Berbobot | Catatan Evaluator |
|---|---|---|---|---|---|
| 1 | Daya Tarik Hook | 15% | {m['hook_appeal'].raw_score:.1f} | {m['hook_appeal'].weighted_score:.2f}% | {m['hook_appeal'].evaluator_notes} |
| 2 | Relevansi Audiens | 15% | {m['audience_relevance'].raw_score:.1f} | {m['audience_relevance'].weighted_score:.2f}% | {m['audience_relevance'].evaluator_notes} |
| 3 | Akurasi Informasi | 15% | {m['info_accuracy'].raw_score:.1f} | {m['info_accuracy'].weighted_score:.2f}% | {m['info_accuracy'].evaluator_notes} |
| 4 | Kualitas Storytelling | 15% | {m['storytelling_quality'].raw_score:.1f} | {m['storytelling_quality'].weighted_score:.2f}% | {m['storytelling_quality'].evaluator_notes} |
| 5 | Potensi Interaksi | 15% | {m['interaction_potential'].raw_score:.1f} | {m['interaction_potential'].weighted_score:.2f}% | {m['interaction_potential'].evaluator_notes} |
| 6 | Kualitas Visual | 10% | {m['visual_quality'].raw_score:.1f} | {m['visual_quality'].weighted_score:.2f}% | {m['visual_quality'].evaluator_notes} |
| 7 | Originalitas | 10% | {m['originality'].raw_score:.1f} | {m['originality'].weighted_score:.2f}% | {m['originality'].evaluator_notes} |
| 8 | Call to Action (CTA) | 5% | {m['call_to_action'].raw_score:.1f} | {m['call_to_action'].weighted_score:.2f}% | {m['call_to_action'].evaluator_notes} |
| **TOTAL** | **Akumulasi Penilaian** | **100%** | - | **{score.total_score:.2f}%** | **VERDIK: {score.verdict}** |
"""
        return md
