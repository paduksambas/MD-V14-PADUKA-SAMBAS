"""Agen 06 — Interviewer (Audience Psychology & Community Engagement Specialist)."""
from __future__ import annotations

from typing import Any, Dict, List
from .base import BaseContentAgent
from ..models import AgentPersona, InteractionPlan, ContentDraft, ResearchDossier


class InterviewerAgent(BaseContentAgent):
    """Agen 06 — Mendorong partisipasi aktif audiens, memantik perdebatan sehat, dan membangun komunitas."""

    def __init__(self):
        persona = AgentPersona(
            agent_id="agent_06_interviewer",
            name="Interviewer",
            job_title="Audience Psychology & Community Engagement Specialist",
            role_description=(
                "Arsitek interaksi dan psikologi komunitas. Mengubah pembaca pasif menjadi partisipan aktif melalui "
                "pertanyaan pemantik yang berbobot, jajak pendapat (polling), serta pengelolaan diskusi yang santun dan bebas provokasi."
            ),
            thinking_patterns=[
                "Audience psychology",
                "Social interaction",
                "Empathetic communication",
                "Conversational design",
                "Community building"
            ],
            responsibilities=[
                "Membuat pertanyaan yang mengundang diskusi",
                "Mengembangkan topik perdebatan yang sehat",
                "Membuat polling dan kuis",
                "Mengidentifikasi topik yang dekat dengan kehidupan audiens",
                "Membuat skenario tanya jawab",
                "Membuat konten berbasis pengalaman masyarakat",
                "Menyusun pertanyaan yang memancing opini",
                "Membuat konsep interaksi di kolom komentar",
                "Mengembangkan ide konten dari pertanyaan audiens",
                "Menghindari pertanyaan manipulatif dan provokatif"
            ],
            expected_outputs=[
                "Pertanyaan interaktif",
                "Polling",
                "Kuis",
                "Konsep diskusi",
                "Ide konten dari komentar audiens"
            ]
        )
        super().__init__(persona)

    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate high-engagement interactive elements based on draft and topic.
        """
        draft: ContentDraft = inputs.get("content_draft")
        research: ResearchDossier = inputs.get("research_dossier")
        topic = (research.topic if research else (inputs.get("topic") or "Isu Publik Terkini"))

        starter_question = (
            f"Jika kebijakan atau dinamika mengenai '{topic}' ini mulai berjalan penuh, "
            f"menurut Anda langkah antisipasi apa yang paling mendesak dilakukan masyarakat?"
        )

        debate_angles = [
            "Sudut Pandang A: Kebijakan ini penting untuk ketertiban jangka panjang meski ada beban adaptasi awal.",
            "Sudut Pandang B: Waktu pelaksanaan dirasa kurang tepat mengingat daya beli warga baru mulai pulih."
        ]

        polling = [
            "Opsi 1: Sangat Mendukung (perlu ketegasan aturan)",
            "Opsi 2: Perlu Ditinjau Ulang (beratkan sektor riil)",
            "Opsi 3: Masih Ragu / Menunggu Implementasi Nyata",
            "Opsi 4: Ada Rekomendasi Solutif Lain (tuliskan di kolom komentar)"
        ]

        exp_prompt = (
            f"Pernahkah Anda atau keluarga mengalami situasi serupa di lingkungan kerja atau tempat tinggal? "
            f"Ceritakan pengalaman Anda di bawah."
        )

        mod_points = [
            "Apresiasi komentar pertama yang memberikan data atau pengalaman nyata dengan respon hangat dari admin.",
            "Jika ada komentar bernada emosional, redam dengan mengarahkan kembali ke fakta dan data riset.",
            "Semati (pin) satu komentar warga yang paling berimbang dan berwawasan di bagian atas kolom komentar."
        ]

        qa_scenario = {
            "Pertanyaan Umum Warga": f"Apakah isu '{topic}' ini akan langsung menaikkan harga atau biaya hidup?",
            "Jawaban Strategis Tim": (
                "Berdasarkan data regulasi, belum ada kenaikan otomatis seketika. "
                "Namun ada potensi penyesuaian biaya operasional di rantai distribusi yang perlu diwaspadai dalam 1-3 bulan ke depan."
            )
        }

        plan = InteractionPlan(
            discussion_starter_question=starter_question,
            healthy_debate_angles=debate_angles,
            polling_options=polling,
            community_experience_prompt=exp_prompt,
            comment_moderation_talking_points=mod_points,
            audience_qa_scenario=qa_scenario
        )

        return {"interaction_plan": plan}
