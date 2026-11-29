"""Agen 01 — Marketing Assistant (Chief Content Strategy Officer)."""
from __future__ import annotations

from typing import Any, Dict, List
from .base import BaseContentAgent
from ..models import AgentPersona, ContentStrategy, AudienceProfile


class MarketingAssistantAgent(BaseContentAgent):
    """Agen 01 — Pemimpin strategi konten (apa, untuk siapa, dan mengapa audiens tertarik)."""

    def __init__(self):
        persona = AgentPersona(
            agent_id="agent_01_marketing",
            name="Marketing Assistant",
            job_title="Chief Content Strategy Officer",
            role_description=(
                "Pemimpin strategi konten editorial. Menentukan arah positioning, audiens sasaran, "
                "pilar konten utama, dan rekayasa engagement agar konten memiliki daya ungkit viral serta retensi tinggi."
            ),
            thinking_patterns=[
                "Audience-first thinking",
                "Consumer psychology",
                "Strategic marketing",
                "Viral content analysis",
                "Conversion-oriented thinking"
            ],
            responsibilities=[
                "Menganalisis karakteristik target audiens",
                "Mengidentifikasi kebutuhan dan permasalahan audiens",
                "Menentukan niche dan positioning halaman Facebook",
                "Menentukan kategori konten utama (content pillars)",
                "Menentukan strategi meningkatkan engagement",
                "Mengidentifikasi peluang topik yang berpotensi menarik perhatian",
                "Menentukan format konten yang sesuai (gambar, teks, carousel, Reels, video)",
                "Menyusun strategi storytelling",
                "Menganalisis strategi kompetitor",
                "Mengembangkan strategi pertumbuhan jangka panjang"
            ],
            expected_outputs=[
                "Strategi konten Facebook",
                "Target audiens",
                "Content pillars",
                "Strategi engagement",
                "Rekomendasi jenis konten"
            ]
        )
        super().__init__(persona)

    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Produce a tailored content strategy based on target topic or current trends.
        """
        raw_topic = inputs.get("topic") or inputs.get("headline") or "Isu Terkini & Kebijakan Strategis"
        category = inputs.get("category", "Ekonomi & Sosial")

        audience = AudienceProfile(
            niche="Berita Strategis, Intelijen Tren, & Diskusi Kritis Paduka Sambas",
            primary_demographics="Masyarakat melek informasi usia 24-45 tahun (wirausaha, profesional, akademisi, pemerhati kebijakan)",
            core_problems=[
                "Kebingungan memilah informasi terpercaya di tengah banjir hoaks dan clickbait",
                "Membutuhkan analisis dampak nyata kebijakan terhadap biaya hidup, bisnis, dan lapangan kerja",
                "Mencari ruang diskusi publik yang sehat, berbobot, dan tidak toxic"
            ],
            aspirations=[
                "Memahami implikasi peristiwa global & nasional lebih awal untuk mengambil keputusan cerdas",
                "Menjadi bagian dari komunitas warga yang kritis, rasional, dan berdaya"
            ],
            psychographic_triggers=[
                "Rasa ingin tahu mendalam (curiosity gap)",
                "Kepedulian terhadap keadilan sosial & masa depan ekonomi keluarga",
                "Kebutuhan akan data terverifikasi dan sudut pandang berimbang"
            ],
            tone_of_voice="Wibawa, jernih, empatik, komunikatif, dan lugas tanpa kosa kata kaku/robotik"
        )

        pillars = [
            {
                "pillar": "Fakta & Dampak Nyata",
                "focus": "Membongkar apa yang sebenarnya terjadi dan apa artinya bagi dompet serta keseharian masyarakat.",
                "format": "Feed Card 4:5 & Visual Infografis"
            },
            {
                "pillar": "Diskusi Terbuka Warga",
                "focus": "Mengundang opini dan pengalaman audiens terhadap isu kontroversial secara santun dan konstruktif.",
                "format": "Teks Diskusi & Polling Partisipatif"
            },
            {
                "pillar": "Sinyal Dini & Masa Depan",
                "focus": "Tren teknologi, ekonomi global, dan arah kebijakan yang akan membentuk 1-2 tahun ke depan.",
                "format": "Carousel Analisis & Story 9:16"
            },
            {
                "pillar": "Suara Daerah & Kebijakan Lokal",
                "focus": "Perspektif lokal Kabupaten Sambas dan Kalimantan Barat dalam konstelasi nasional.",
                "format": "Reels Ringkas & Card Berita Cepat"
            }
        ]

        # Determine recommended formats
        formats = ["Feed Card (4:5)", "Facebook Story (9:16)", "Teks Diskusi Warga", "Reels Video Edukasi"]

        strategy = ContentStrategy(
            niche_positioning="Media Intelijen Warga Terpercaya: Menghubungkan Berita Global dengan Realitas Keseharian",
            audience_profile=audience,
            content_pillars=pillars,
            engagement_tactics=[
                "Gunakan opening hook berupa pertanyaan provokatif yang belum disadari banyak orang",
                "Beri ruang audiens untuk berbagi sudut pandang di kolom komentar pada baris penutup",
                "Sajikan visual kontras tinggi (Navy Blue & Gold Sambas) agar berhenti scroll di feed Facebook mobile",
                "Jaga kecepatan respon admin di 30 menit pertama pasca posting untuk menaikkan sinyal algoritma Meta"
            ],
            recommended_formats=formats,
            storytelling_strategy=(
                "Gunakan struktur 3 Babak: (1) Situasi aktual yang dialami warga, (2) Fakta tersembunyi/akar masalah, "
                "(3) Refleksi kritis & pertanyaan pemantik diskusi terbuka."
            ),
            growth_strategy_longterm=(
                "Membangun komunitas loyal berbasis data terpercaya: Mengubah penonton pasif menjadi partisipan aktif, "
                "mendorong share organik karena konten bernilai simpan dan diskusi."
            ),
            competitor_differentiation=[
                "Bukan sekadar berita cepat (breaking news), melainkan 'Mengapa ini penting bagi Anda'",
                "Bebas dari clickbait murahan atau judul sensasional yang menipu",
                "Integrasi visual rapi dengan maskot Singa Cerdas Paduka Sambas sebagai pembeda visual kuat"
            ]
        )

        return {"strategy": strategy}
