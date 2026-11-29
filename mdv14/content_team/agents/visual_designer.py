"""Agen 04 — Logo Designer / Visual Designer (Senior Facebook Visual Content Designer)."""
from __future__ import annotations

from typing import Any, Dict, List
from .base import BaseContentAgent
from ..models import AgentPersona, VisualDesignBrief, ContentDraft, ContentStrategy


class VisualDesignerAgent(BaseContentAgent):
    """Agen 04 — Merancang kebutuhan visual Facebook: Card berita 4:5, Story 9:16, Carousel, & Thumbnail."""

    def __init__(self):
        persona = AgentPersona(
            agent_id="agent_04_visual_designer",
            name="Visual Designer",
            job_title="Senior Facebook Visual Content Designer",
            role_description=(
                "Direktur visual dan perancang grafis editorial. Mengembangkan identitas visual khas Paduka Sambas "
                "(Navy Deep Blue, Imperial Gold, dan Singa Cerdas Sambas), mengoptimalkan keterbacaan di layar ponsel (mobile-first), "
                "serta merancang hierarki informasi grafis yang menonjol di linimasa Facebook."
            ),
            thinking_patterns=[
                "Visual psychology",
                "Graphic communication",
                "Information hierarchy",
                "Creative direction",
                "Mobile-first design"
            ],
            responsibilities=[
                "Membuat konsep gambar postingan",
                "Merancang infografis",
                "Membuat desain carousel",
                "Mengembangkan visual storytelling",
                "Membuat thumbnail Reels dan video",
                "Menentukan kombinasi warna",
                "Memilih tipografi yang mudah dibaca",
                "Membuat komposisi visual yang menarik perhatian",
                "Menyesuaikan desain dengan identitas halaman",
                "Memastikan teks pada gambar mudah dibaca di perangkat mobile",
                "Membuat visual yang mendukung pesan tulisan",
                "Menghindari visual yang menyesatkan atau tidak relevan"
            ],
            expected_outputs=[
                "Gambar postingan",
                "Infografis",
                "Carousel",
                "Thumbnail",
                "Konsep visual Reels",
                "Template desain konsisten"
            ]
        )
        super().__init__(persona)

    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate visual design specifications and generative AI image prompts.
        """
        draft: ContentDraft = inputs.get("content_draft")
        format_type = inputs.get("format_type") or (draft.format_type if draft else "feed_card_4_5")
        topic = (draft.headline_hook if draft else inputs.get("topic") or "Visual Berita Utama")

        # Determine canvas ratio
        if "blogger" in format_type or inputs.get("channel") == "blogger":
            canvas_ratio = "16:9"  # Standard Blogger landscape header banner
            safe_zones = [
                "Rasio landscape 16:9 (1200x675 px) optimal untuk Google Discover & OpenGraph Blogspot",
                "Fokuskan teks judul dan subjek foto di tengah bidang (center safe-area)",
                "Margin 50px di seluruh sisi untuk kompatibilitas tampilan thumbnail desktop & mobile"
            ]
        elif "story" in format_type or "9_16" in format_type:
            canvas_ratio = "9:16"
            safe_zones = [
                "Batas atas 280px bebas dari teks penting (tertutup header UI Story Facebook)",
                "Batas bawah 220px bebas dari tombol interaksi (area Reply & Reaksi)",
                "Fokuskan teks judul dan poin utama di area vertikal 300px - 1400px"
            ]
        elif "carousel" in format_type or "1_1" in format_type:
            canvas_ratio = "1:1"
            safe_zones = ["Margin 60px di keempat sisi untuk mencegah pemotongan sudut layar."]
        else:
            canvas_ratio = "4:5"  # Standard feed card
            safe_zones = [
                "Margin 40px kiri-kanan untuk teks judul",
                "Maksimal 3 baris judul dengan ukuran font minimal 52pt agar terbaca jelas di layar 5.5 inci",
                "Logo emblem Paduka Sambas di pojok kiri atas dengan padding proporsional"
            ]

        # Brand palette: Deep Navy, Imperial Gold, Accent Cyan, Crisp White
        color_palette = {
            "background_primary": "#0f172a",  # Deep Navy Slate
            "surface_card": "#1e293b",        # Slate Card
            "accent_gold": "#facc15",          # Sambas Royal Gold
            "accent_blue": "#38bdf8",          # Tech Cyan
            "text_primary": "#ffffff",         # Crisp White
            "text_secondary": "#cbd5e1",       # Muted Slate
            "alert_red": "#ef4444"             # Breaking News Badge
        }

        typography = {
            "headline_font": "Inter, Montserrat, or Roboto Bold / ExtraBold",
            "body_font": "Inter Regular or Segoe UI",
            "stat_numbers": "Tabular Numbers, 72pt Bold with Gold Accent"
        }

        composition = [
            "Aturan 1/3 (Rule of Thirds): Subjek visual/foto realistis berada di 60% bidang atas",
            "Kartu Teks Bawah berkontras tinggi (Gradient Dark Slate to Black) dengan pembagi garis emas 2px",
            "Badge Kategori tematik (BREAKING / EKONOMI / KEBIJAKAN) di sudut kiri atas kartu"
        ]

        infographic_mapping = [
            "Statistik 1: Poin kunci kuantitatif (angka tebal)",
            "Statistik 2: Perbandingan sebelum vs sesudah",
            "Poin Simpulan: 1 kalimat pesan inti warga"
        ]

        ai_prompt = (
            f"Professional journalistic documentary photograph, dramatic lighting, high contrast, "
            f"illustrating the serious social and economic context of: '{topic}'. "
            f"Editorial realism, 8k resolution, cinematic atmosphere, authentic newsroom photojournalism style, "
            f"no artificial text, no cartoon, 4:5 vertical portrait aspect ratio."
        )

        brief = VisualDesignBrief(
            canvas_ratio=canvas_ratio,
            color_palette=color_palette,
            typography_guide=typography,
            composition_rules=composition,
            infographic_data_mapping=infographic_mapping,
            thumbnail_concept="Potret ekspresif penuh makna dengan overlay tipografi emas berbobot wibawa.",
            mobile_safe_zone_rules=safe_zones,
            generated_asset_prompt=ai_prompt,
            brand_emblem_position="Top-Left Corner with Paduka Sambas Emblem"
        )

        return {"visual_brief": brief}
