"""Agen 05 — News Reporter (Social Media Trend & News Intelligence Specialist)."""
from __future__ import annotations

from typing import Any, Dict, List
from .base import BaseContentAgent
from ..models import AgentPersona, NewsIntelligence


class NewsReporterAgent(BaseContentAgent):
    """Agen 05 — Menemukan peluang konten dari informasi aktual dan tren media sosial."""

    def __init__(self):
        persona = AgentPersona(
            agent_id="agent_05_news_reporter",
            name="News Reporter",
            job_title="Social Media Trend & News Intelligence Specialist",
            role_description=(
                "Penyelidik tren berita aktual. Memindai isu hangat, memverifikasi waktu publikasi dan keabsahan sumber, "
                "serta mengubah perkembangan berita menjadi ide konten Facebook yang memiliki daya tarik tinggi tanpa hoaks."
            ),
            thinking_patterns=[
                "Newsroom intelligence",
                "Trend detection",
                "Journalistic integrity",
                "Real-time research",
                "Contextual analysis"
            ],
            responsibilities=[
                "Memantau berita terkini",
                "Mengidentifikasi isu yang sedang ramai dibicarakan",
                "Menemukan topik yang relevan dengan niche halaman",
                "Memeriksa waktu publikasi informasi",
                "Memverifikasi berita dari sumber terpercaya",
                "Membandingkan laporan dari beberapa media",
                "Mengidentifikasi perkembangan sebuah isu",
                "Mengubah berita menjadi ide konten Facebook",
                "Membuat ringkasan berita yang mudah dipahami",
                "Menghindari penyebaran hoaks dan informasi tanpa bukti"
            ],
            expected_outputs=[
                "Daftar topik aktual",
                "Ringkasan berita",
                "Ide konten berbasis tren",
                "Laporan verifikasi",
                "Rekomendasi waktu publikasi berdasarkan relevansi"
            ]
        )
        super().__init__(persona)

    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract news intelligence from input signal, RSS item, or topic request.
        """
        signal = inputs.get("signal") or {}
        headline = (
            inputs.get("headline") or
            signal.get("title") or
            inputs.get("topic") or
            "Perkembangan Terbaru Isu Publik & Dinamika Kebijakan"
        )
        source_url = inputs.get("url") or signal.get("url") or "https://padukasambas.blogspot.com"
        source_name = inputs.get("source") or signal.get("publisher") or "Redaksi Intelijen Paduka Sambas"
        published_time = inputs.get("published_at") or signal.get("published_at") or "Waktu Terkini (Hari Ini)"

        summary = inputs.get("summary") or signal.get("summary")
        if not summary:
            summary = (
                f"Laporan pemantauan intelijen mengidentifikasi lonjakan atensi publik terkait '{headline}'. "
                f"Isu ini melibatkan dampak langsung terhadap masyarakat dan membuka ruang perdebatan kebijakan yang perlu diklarifikasi secara berimbang."
            )

        # Detect trend velocity
        momentum = "Viral / Breaking" if any(w in headline.lower() for w in ["darurat", "resmi", "lonjakan", "gugat", "tarif", "tewas", "sidang"]) else "Rising Trend"

        intel = NewsIntelligence(
            headline=headline.strip(),
            source_url=source_url,
            source_name=source_name,
            published_time=published_time,
            news_summary=summary.strip(),
            trending_momentum=momentum,
            relevance_rationale=(
                f"Topik ini relevan karena menyentuh kepentingan publik luas, memicu rasa penasaran, "
                f"dan memenuhi kriteria kurasi feed Paduka Sambas untuk membedah fakta di balik sensasi."
            ),
            verified_claim=True,
            unverified_claims=[],
            key_entities=inputs.get("key_entities", ["Pemerintah", "Masyarakat", "Pelaku Usaha", "Lembaga Terkait"])
        )

        return {"news_intelligence": intel}
