"""Content Quality Assessment Engine based on Paduka Sambas 100% Standard."""
from __future__ import annotations

import re
from typing import Dict, List, Tuple
from .models import (
    ContentDraft,
    BloggerArticleDraft,
    ResearchDossier,
    InteractionPlan,
    VisualDesignBrief,
    ContentStrategy,
    QualityMetric,
    QualityScorecard
)

# Standard Weights totaling exactly 100%
RUBRIC_WEIGHTS = {
    "hook_appeal": 0.15,          # Daya tarik hook: 15%
    "audience_relevance": 0.15,   # Relevansi audiens: 15%
    "info_accuracy": 0.15,        # Akurasi informasi: 15%
    "storytelling_quality": 0.15, # Kualitas storytelling: 15%
    "interaction_potential": 0.15,# Potensi interaksi: 15%
    "visual_quality": 0.10,       # Kualitas visual: 10%
    "originality": 0.10,          # Originalitas: 10%
    "call_to_action": 0.05,       # CTA: 5%
}


class QualityScorer:
    """Evaluates content draft against the 8-metric quality rubric."""

    def __init__(self, minimum_publish_threshold: float = 80.0):
        self.minimum_publish_threshold = minimum_publish_threshold

    def evaluate(
        self,
        strategy: ContentStrategy,
        research: ResearchDossier,
        draft: ContentDraft | BloggerArticleDraft,
        interaction: InteractionPlan,
        visual: VisualDesignBrief
    ) -> QualityScorecard:
        """Execute comprehensive evaluation across all 8 criteria."""

        metrics: Dict[str, QualityMetric] = {}
        strengths: List[str] = []
        improvements: List[str] = []

        # 1. Daya Tarik Hook (15%)
        hook_score, hook_notes = self._score_hook(draft)
        metrics["hook_appeal"] = QualityMetric(
            name="Daya Tarik Hook",
            weight_percent=15.0,
            raw_score=hook_score,
            weighted_score=hook_score * RUBRIC_WEIGHTS["hook_appeal"],
            rubric_guideline="Memancing rasa penasaran, kuat, tidak klise, non-misleading",
            evaluator_notes=hook_notes
        )
        if hook_score >= 85:
            strengths.append(f"Hook kuat: {hook_notes}")
        elif hook_score < 75:
            improvements.append(f"Perkuat kalimat pembuka: {hook_notes}")

        # 2. Relevansi Audiens (15%)
        rel_score, rel_notes = self._score_relevance(strategy, draft)
        metrics["audience_relevance"] = QualityMetric(
            name="Relevansi Audiens",
            weight_percent=15.0,
            raw_score=rel_score,
            weighted_score=rel_score * RUBRIC_WEIGHTS["audience_relevance"],
            rubric_guideline="Sesuai target audiens, bahasa komunikatif, relevan dengan permasalahan",
            evaluator_notes=rel_notes
        )
        if rel_score >= 85:
            strengths.append(f"Relevansi tinggi: {rel_notes}")
        elif rel_score < 75:
            improvements.append(f"Tingkatkan relevansi audiens: {rel_notes}")

        # 3. Akurasi Informasi (15%)
        acc_score, acc_notes = self._score_accuracy(research, draft)
        metrics["info_accuracy"] = QualityMetric(
            name="Akurasi Informasi",
            weight_percent=15.0,
            raw_score=acc_score,
            weighted_score=acc_score * RUBRIC_WEIGHTS["info_accuracy"],
            rubric_guideline="Fakta terverifikasi, sumber terpercaya, pemisahan fakta vs opini",
            evaluator_notes=acc_notes
        )
        if acc_score >= 85:
            strengths.append(f"Akurasi terverifikasi: {acc_notes}")
        elif acc_score < 75:
            improvements.append(f"Perbaiki akurasi data: {acc_notes}")

        # 4. Kualitas Storytelling (15%)
        story_score, story_notes = self._score_storytelling(draft)
        metrics["storytelling_quality"] = QualityMetric(
            name="Kualitas Storytelling",
            weight_percent=15.0,
            raw_score=story_score,
            weighted_score=story_score * RUBRIC_WEIGHTS["storytelling_quality"],
            rubric_guideline="Alur emosional hidup, paragraf ringan, tidak kaku, human-first",
            evaluator_notes=story_notes
        )
        if story_score >= 85:
            strengths.append(f"Storytelling hidup: {story_notes}")
        elif story_score < 75:
            improvements.append(f"Perbaiki alur narasi: {story_notes}")

        # 5. Potensi Interaksi (15%)
        int_score, int_notes = self._score_interaction(interaction, draft)
        metrics["interaction_potential"] = QualityMetric(
            name="Potensi Interaksi",
            weight_percent=15.0,
            raw_score=int_score,
            weighted_score=int_score * RUBRIC_WEIGHTS["interaction_potential"],
            rubric_guideline="Pertanyaan diskusi pancing opini sehat, polling relevan, dorong komentar",
            evaluator_notes=int_notes
        )
        if int_score >= 85:
            strengths.append(f"Potensi interaksi tinggi: {int_notes}")
        elif int_score < 75:
            improvements.append(f"Tambahkan pemantik interaksi: {int_notes}")

        # 6. Kualitas Visual (10%)
        vis_score, vis_notes = self._score_visual(visual)
        metrics["visual_quality"] = QualityMetric(
            name="Kualitas Visual",
            weight_percent=10.0,
            raw_score=vis_score,
            weighted_score=vis_score * RUBRIC_WEIGHTS["visual_quality"],
            rubric_guideline="Komposisi mobile-first, kontras tinggi, identitas brand konsisten",
            evaluator_notes=vis_notes
        )
        if vis_score >= 85:
            strengths.append(f"Konsep visual matang: {vis_notes}")
        elif vis_score < 75:
            improvements.append(f"Optimalkan tata letak visual: {vis_notes}")

        # 7. Originalitas (10%)
        orig_score, orig_notes = self._score_originality(research, draft)
        metrics["originality"] = QualityMetric(
            name="Originalitas",
            weight_percent=10.0,
            raw_score=orig_score,
            weighted_score=orig_score * RUBRIC_WEIGHTS["originality"],
            rubric_guideline="Sudut pandang segar, fakta jarang diketahui, non-klise",
            evaluator_notes=orig_notes
        )
        if orig_score >= 85:
            strengths.append(f"Sudut pandang orisinal: {orig_notes}")
        elif orig_score < 75:
            improvements.append(f"Cari sudut pandang lebih unik: {orig_notes}")

        # 8. Call to Action / CTA (5%)
        cta_score, cta_notes = self._score_cta(draft)
        metrics["call_to_action"] = QualityMetric(
            name="Call to Action (CTA)",
            weight_percent=5.0,
            raw_score=cta_score,
            weighted_score=cta_score * RUBRIC_WEIGHTS["call_to_action"],
            rubric_guideline="Natural, tidak memaksa, jelas mengarahkan partisipasi",
            evaluator_notes=cta_notes
        )
        if cta_score >= 85:
            strengths.append(f"CTA natural: {cta_notes}")
        elif cta_score < 75:
            improvements.append(f"Perbaiki CTA agar tidak kaku: {cta_notes}")

        total_score = sum(m.weighted_score for m in metrics.values())
        passed = total_score >= self.minimum_publish_threshold

        if total_score >= 85.0:
            verdict = "PUBLISH_READY"
        elif total_score >= 75.0:
            verdict = "NEEDS_REVISION"
        else:
            verdict = "REJECTED"

        return QualityScorecard(
            metrics=metrics,
            total_score=total_score,
            verdict=verdict,
            passed_minimum_threshold=passed,
            strengths=strengths,
            improvement_notes=improvements
        )

    # ----------------- Scoring Heuristics -----------------

    def _score_hook(self, draft: ContentDraft | BloggerArticleDraft) -> Tuple[float, str]:
        score = 80.0
        notes = []

        if isinstance(draft, BloggerArticleDraft):
            hook = draft.lead_paragraph or draft.title
            clickbait_ok = True
        else:
            hook = draft.opening_hook or draft.headline_hook
            clickbait_ok = draft.clickbait_check_passed

        if not hook:
            return 40.0, "Hook / Lead tidak ditemukan."

        length = len(hook)
        max_ideal_len = 850 if isinstance(draft, BloggerArticleDraft) else 350
        if 20 <= length <= max_ideal_len:
            score += 10.0
            notes.append("Panjang hook/lead ideal untuk keterbacaan.")
        else:
            score -= 5.0
            notes.append("Panjang hook kurang optimal.")

        # Check curiosity keywords
        curiosity_markers = ["mengapa", "ternyata", "alasan", "fakta", "rahasia", "bagaimana", "siapa sangka", "terungkap", "angka", "lonjakan", "analisis", "sorotan", "isu"]
        if any(w in hook.lower() for w in curiosity_markers):
            score += 10.0
            notes.append("Memuat pemantik rasa ingin tahu.")

        # Check for deceptive clickbait
        if not clickbait_ok:
            score -= 25.0
            notes.append("Peringatan: Berpotensi clickbait menyesatkan.")

        score = max(30.0, min(100.0, score))
        return score, "; ".join(notes) or "Hook memadai."

    def _score_relevance(self, strategy: ContentStrategy, draft: ContentDraft | BloggerArticleDraft) -> Tuple[float, str]:
        score = 85.0
        notes = []

        if strategy.audience_profile and strategy.audience_profile.core_problems:
            score += 5.0
            notes.append("Selaras dengan isu dan kebutuhan audiens.")

        # Check communication tone
        content_text = draft.full_markdown if isinstance(draft, BloggerArticleDraft) else draft.formatted_caption
        if "\n" in content_text and len(content_text.split("\n\n")) >= 2:
            score += 5.0
            notes.append("Struktur teks renggang dan nyaman dibaca.")
        else:
            score -= 8.0
            notes.append("Teks terlalu padat, kurang pemisah paragraf.")

        if strategy.audience_profile and (strategy.audience_profile.aspirations or strategy.audience_profile.primary_demographics):
            score += 5.0
            notes.append("Menyasar profil demografi dan aspirasi pembaca secara tepat.")

        score = max(30.0, min(100.0, score))
        return score, "; ".join(notes)

    def _score_accuracy(self, research: ResearchDossier, draft: ContentDraft | BloggerArticleDraft) -> Tuple[float, str]:
        score = 85.0
        notes = []

        if research.verified_facts and len(research.verified_facts) >= 2:
            score += 5.0
            notes.append(f"{len(research.verified_facts)} fakta terverifikasi.")
        else:
            score -= 10.0
            notes.append("Minim fakta terverifikasi.")

        if research.trusted_references and len(research.trusted_references) >= 1:
            score += 5.0
            notes.append(f"{len(research.trusted_references)} sumber referensi resmi dicantumkan.")

        if research.common_misconceptions:
            score += 5.0
            notes.append("Mengklarifikasi kesalahpahaman umum.")

        score = max(30.0, min(100.0, score))
        return score, "; ".join(notes)

    def _score_storytelling(self, draft: ContentDraft | BloggerArticleDraft) -> Tuple[float, str]:
        score = 85.0
        notes = []

        if draft.anti_machine_score >= 80.0:
            score += 10.0
            notes.append("Gaya penulisan natural, mengalir, dan bernyawa (anti-robot).")
        else:
            score -= 10.0
            notes.append("Terlalu kaku atau terasa seperti terjemahan mesin.")

        # Check length
        content_text = draft.full_markdown if isinstance(draft, BloggerArticleDraft) else draft.formatted_caption
        words = len(content_text.split())
        if isinstance(draft, BloggerArticleDraft):
            if 300 <= words <= 2500:
                score += 5.0
                notes.append(f"Panjang artikel mendalam ({words} kata) standar jurnalisme Blog.")
            elif words < 250:
                score -= 8.0
                notes.append(f"Artikel terlalu pendek ({words} kata) untuk analisis Blog.")
        else:
            if 80 <= words <= 450:
                score += 5.0
                notes.append(f"Panjang ideal ({words} kata) untuk engagement Facebook.")
            elif words < 50:
                score -= 8.0
                notes.append(f"Terlalu singkat ({words} kata) untuk storytelling mendalam.")

        score = max(30.0, min(100.0, score))
        return score, "; ".join(notes)

    def _score_interaction(self, interaction: InteractionPlan, draft: ContentDraft | BloggerArticleDraft) -> Tuple[float, str]:
        score = 80.0
        notes = []

        q = interaction.discussion_starter_question
        if q and ("?" in q or any(w in q.lower() for w in ["bagaimana", "apakah", "menurut", "pernahkah"])):
            score += 10.0
            notes.append("Pertanyaan pemantik diskusi terdefinisi dengan jelas.")
        else:
            score -= 10.0
            notes.append("Pertanyaan pemantik diskusi kurang kuat.")

        if interaction.polling_options and len(interaction.polling_options) >= 2:
            score += 5.0
            notes.append(f"Tersedia {len(interaction.polling_options)} opsi polling partisipatif.")

        if interaction.healthy_debate_angles or interaction.community_experience_prompt:
            score += 5.0
            notes.append("Memuat ruang debat sehat dan berbagi pengalaman komunitas.")

        score = max(30.0, min(100.0, score))
        return score, "; ".join(notes)

    def _score_visual(self, visual: VisualDesignBrief) -> Tuple[float, str]:
        score = 85.0
        notes = []

        if visual.canvas_ratio in ["4:5", "9:16", "1:1", "16:9", "carousel"]:
            score += 5.0
            notes.append(f"Format rasio kanvas ({visual.canvas_ratio}) standar publikasi.")

        if visual.mobile_safe_zone_rules:
            score += 5.0
            notes.append("Pemeriksaan zona aman teks mobile disertakan.")

        if visual.color_palette:
            score += 5.0
            notes.append("Palet warna konsisten terstandarisasi.")

        score = max(30.0, min(100.0, score))
        return score, "; ".join(notes)

    def _score_originality(self, research: ResearchDossier, draft: ContentDraft | BloggerArticleDraft) -> Tuple[float, str]:
        score = 85.0
        notes = []

        if research.fresh_perspectives:
            score += 10.0
            notes.append("Mengangkat sudut pandang unik/berbeda.")

        if research.common_misconceptions or (hasattr(draft, "regional_sambas_context") and draft.regional_sambas_context):
            score += 5.0
            notes.append("Menyertakan konteks orisinal daerah dan pelurusan miskonsepsi.")

        score = max(30.0, min(100.0, score))
        return score, "; ".join(notes)

    def _score_cta(self, draft: ContentDraft | BloggerArticleDraft) -> Tuple[float, str]:
        score = 85.0
        notes = []

        cta = draft.conclusion_and_cta if isinstance(draft, BloggerArticleDraft) else draft.call_to_action
        if not cta:
            return 50.0, "Call to action tidak ditemukan."

        # Avoid aggressive hard-selling
        aggressive_words = ["wajib beli", "buru-buru", "jangan sampai ketinggalan sekarang juga"]
        if any(w in cta.lower() for w in aggressive_words):
            score -= 15.0
            notes.append("CTA terkesan memaksa (hard-sell).")
        else:
            score += 15.0
            notes.append("CTA santun, jelas, mengundang partisipasi wajar.")

        score = max(30.0, min(100.0, score))
        return score, "; ".join(notes)
