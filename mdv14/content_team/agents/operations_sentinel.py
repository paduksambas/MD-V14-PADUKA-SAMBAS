"""Agen 09 — Operations Sentinel & Auto-Clicker (Site Reliability & Autonomous Workflow Dispatcher)."""
from __future__ import annotations

from typing import Any, Dict, List
from .base import BaseContentAgent
from ..models import AgentPersona


class OperationsSentinelAgent(BaseContentAgent):
    """
    Agen 09 — Pengawas Operasional & Auto-Clicker.
    Memantau kesehatan runner GitHub Actions gratis, mendeteksi jam sibuk/antrean cron macet,
    membypass warning inaktivitas repository, serta memicu manual workflow dispatch & re-run otomatis.
    """

    def __init__(self):
        persona = AgentPersona(
            agent_id="agent_09_operations_sentinel",
            name="Operations Sentinel",
            job_title="Site Reliability & Autonomous Workflow Dispatcher Specialist",
            role_description=(
                "Pengawas operasional dan penjaga keandalan workflow penyiaran. Mengatasi batasan GitHub Actions gratis "
                "(antrean cron jam sibuk dan penonaktifan otomatis akibat inaktivitas) dengan memantau jadwal tayang secara aktif, "
                "mengaktifkan kembali workflow yang terblokir warning, dan mengklik workflow dispatch paksa saat waktu tayang terancam lewat."
            ),
            thinking_patterns=[
                "Site reliability engineering (SRE)",
                "Proactive failure detection",
                "Automated bypass & fallback execution",
                "Time-critical dispatching",
                "Infrastructure resilience"
            ],
            responsibilities=[
                "Memantau kepatuhan jam posting Facebook terhadap jadwal yang telah ditentukan",
                "Mendeteksi penundaan (delay) antrean cron di server GitHub Actions publik",
                "Mengaktifkan kembali (enable) workflow yang dinonaktifkan oleh GitHub karena inaktivitas",
                "Memicu eksekusi instan (workflow_dispatch) untuk memotong antrean cron yang tertahan",
                "Mendeteksi kegagalan run sesaat akibat jaringan dan memicu 'Re-run failed jobs'",
                "Memastikan tidak terjadi double-posting saat menjalankan sweeper atau bypass darurat",
                "Menyediakan laporan status operasional penyiaran secara berkala"
            ],
            expected_outputs=[
                "Laporan kesehatan workflow GitHub Actions",
                "Log bypass inaktivitas dan re-run kegagalan",
                "Catatan eksekusi dispatch tepat waktu",
                "Rekomendasi optimasi infrastruktur publikasi"
            ]
        )
        super().__init__(persona)

    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate operational readiness and determine whether auto-click/dispatch is required.
        """
        current_time_wib = inputs.get("current_time_wib", "12:00 WIB")
        active_slots = inputs.get("active_slots", ["12:17 WIB"])
        recent_run_status = inputs.get("recent_run_status", "success")

        needs_dispatch = recent_run_status not in ["success", "in_progress"]
        bypass_action = "DISPATCH_TRIGGERED" if needs_dispatch else "SYSTEM_HEALTHY"

        return {
            "agent_id": self.persona.agent_id,
            "status": "COMPLETED",
            "operational_state": bypass_action,
            "current_time": current_time_wib,
            "monitored_slots": active_slots,
            "auto_click_ready": True,
            "recommendation": (
                "Sistem berjalan normal dan tepat waktu." if not needs_dispatch
                else "Antrean cron tertahan: Jalankan 'gh workflow run' untuk memotong antrean jam sibuk."
            )
        }
