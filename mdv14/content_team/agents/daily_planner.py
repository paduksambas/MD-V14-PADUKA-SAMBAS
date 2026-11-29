"""Agen 07 — Daily Planner (Facebook Editorial & Publishing Manager)."""
from __future__ import annotations

from typing import Any, Dict, List
from .base import BaseContentAgent
from ..models import AgentPersona, EditorialSchedule, ContentDraft, ContentStrategy


class DailyPlannerAgent(BaseContentAgent):
    """Agen 07 — Menjaga ritme publikasi yang terencana, konsisten, dan bebas benturan jadwal."""

    def __init__(self):
        persona = AgentPersona(
            agent_id="agent_07_daily_planner",
            name="Daily Planner",
            job_title="Facebook Editorial & Publishing Manager",
            role_description=(
                "Manajer editorial dan perencana distribusi. Mengatur slot tayang optimal (WIB), "
                "menjaga keseimbangan pilar konten (edukasi, data, diskusi, inspirasi), dan mengamankan jeda antar-postingan agar performa jangkauan maksimal."
            ),
            thinking_patterns=[
                "Editorial planning",
                "Content distribution",
                "Time optimization",
                "Consistency management",
                "Workflow management"
            ],
            responsibilities=[
                "Membuat kalender konten",
                "Mengatur jadwal publikasi",
                "Menentukan variasi jenis konten",
                "Menyeimbangkan konten edukasi, hiburan, dan promosi",
                "Menghindari pengulangan topik berlebihan",
                "Mengatur urutan publikasi",
                "Membuat rencana konten mingguan dan bulanan",
                "Menentukan prioritas produksi",
                "Menyiapkan jadwal konten khusus hari besar",
                "Memantau konten yang sudah dan belum diterbitkan"
            ],
            expected_outputs=[
                "Kalender editorial",
                "Jadwal posting",
                "Daftar tugas produksi",
                "Rencana konten mingguan",
                "Laporan status publikasi"
            ]
        )
        super().__init__(persona)

    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assign editorial slot and publishing timing based on content type and daily schedule.
        """
        draft: ContentDraft = inputs.get("content_draft")
        format_type = inputs.get("format_type") or (draft.format_type if draft else "feed_card_4_5")

        # Optimal slots in WIB:
        # Feed News Card 4:5: 06:17, 08:17, 10:17, 12:17, 14:17, 16:17, 18:17, 20:17, 22:17
        # Story 9:16: 08:12, 21:12
        # Text Discussion: 19:15
        # Reels: 11:30, 16:30
        if "blogger" in format_type or inputs.get("channel") == "blogger":
            target_slot = inputs.get("slot_wib", "12:30 WIB")
            pillar_name = "Jurnalisme Mendalam & Analisis Kebijakan Blogspot (Slot: 07:30, 12:30, 17:30, 20:30 WIB)"
            priority = "P1_URGENT"
        elif "story" in format_type or "9_16" in format_type:
            target_slot = "21:12 WIB"
            pillar_name = "Kilas Cepat 24 Jam"
            priority = "P1_URGENT"
        elif "text" in format_type or "discussion" in format_type:
            target_slot = "19:15 WIB"
            pillar_name = "Diskusi Terbuka Warga (Prime Time)"
            priority = "P2_NORMAL"
        elif "reels" in format_type:
            target_slot = "16:30 WIB"
            pillar_name = "Edukasi Visual Dinamis"
            priority = "P2_NORMAL"
        else:
            target_slot = inputs.get("slot_wib", "20:17 WIB")
            pillar_name = "Fakta & Dampak Nyata (Master Card 4:5)"
            priority = "P1_URGENT"

        schedule = EditorialSchedule(
            scheduled_slot_wib=target_slot,
            content_format=format_type,
            content_pillar=pillar_name,
            editorial_priority=priority,
            daily_balance_status="Seimbang (Memenuhi kuota edukasi & keterlibatan warga tanpa spam)",
            conflict_risk_with_recent_posts=False,
            weekly_calendar_placement="Slot Harian Terverifikasi - Kalender Editorial Paduka Sambas"
        )

        return {"editorial_schedule": schedule}
