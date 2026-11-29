"""Sequential 8-Agent Production Pipeline for Paduka Sambas Facebook Content Engine."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, Optional

from .agents import (
    MarketingAssistantAgent,
    NewsReporterAgent,
    ResearchAssistantAgent,
    WriterAgent,
    BloggerWriterAgent,
    InterviewerAgent,
    VisualDesignerAgent,
    DailyPlannerAgent,
    BusinessPlannerAgent,
    OperationsSentinelAgent
)
from .models import ProductionPackage, ContentDraft
from .quality_scorer import QualityScorer


def get_wib_now_str() -> str:
    tz = timezone(timedelta(hours=7))
    return datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S WIB")


class FacebookContentProductionPipeline:
    """
    Sequential pipeline orchestrating all 8 agents according to the Paduka Sambas workflow:
    1. Marketing Assistant (Strategi & Positioning)
    2. News Reporter (Peluang Aktual & Tren)
    3. Research Assistant (Verifikasi & Bukti)
    4. Writer (Pembuatan Konten & Storytelling)
    5. Interviewer (Optimasi Interaksi & Komunitas)
    6. Visual Designer (Konsep Visual & Template)
    7. Daily Planner (Pengaturan Publikasi & Kalender)
    8. Business Planner (Evaluasi, Audit Scoring & Rekomendasi)
    """

    def __init__(self, minimum_quality_score: float = 80.0):
        self.marketing_agent = MarketingAssistantAgent()
        self.news_reporter_agent = NewsReporterAgent()
        self.research_agent = ResearchAssistantAgent()
        self.writer_agent = WriterAgent()
        self.interviewer_agent = InterviewerAgent()
        self.visual_designer_agent = VisualDesignerAgent()
        self.daily_planner_agent = DailyPlannerAgent()
        self.business_planner_agent = BusinessPlannerAgent()
        self.operations_sentinel_agent = OperationsSentinelAgent()

        self.quality_scorer = QualityScorer(minimum_publish_threshold=minimum_quality_score)

    def produce(self, input_context: Dict[str, Any]) -> ProductionPackage:
        """
        Execute the full 8-step sequential production flow.
        """
        production_id = f"PROD-{uuid.uuid4().hex[:8].upper()}"
        created_at = get_wib_now_str()
        pipeline_context: Dict[str, Any] = dict(input_context)

        # ----------------------------------------------------
        # Step 1: Marketing Assistant — Menentukan Strategi
        # ----------------------------------------------------
        mkt_res = self.marketing_agent.execute(pipeline_context)
        strategy = mkt_res["strategy"]
        pipeline_context["strategy"] = strategy

        # ----------------------------------------------------
        # Step 2: News Reporter — Mencari Peluang Aktual
        # ----------------------------------------------------
        news_res = self.news_reporter_agent.execute(pipeline_context)
        news_intel = news_res["news_intelligence"]
        pipeline_context["news_intelligence"] = news_intel

        # ----------------------------------------------------
        # Step 3: Research Assistant — Memverifikasi Informasi
        # ----------------------------------------------------
        res_res = self.research_agent.execute(pipeline_context)
        research = res_res["research_dossier"]
        pipeline_context["research_dossier"] = research

        # ----------------------------------------------------
        # Step 4: Writer — Membuat Konten
        # ----------------------------------------------------
        writer_res = self.writer_agent.execute(pipeline_context)
        draft = writer_res["content_draft"]
        pipeline_context["content_draft"] = draft

        # ----------------------------------------------------
        # Step 5: Interviewer — Mengoptimalkan Interaksi
        # ----------------------------------------------------
        interviewer_res = self.interviewer_agent.execute(pipeline_context)
        interaction = interviewer_res["interaction_plan"]
        pipeline_context["interaction_plan"] = interaction

        # ----------------------------------------------------
        # Step 6: Visual Designer — Membuat Visual
        # ----------------------------------------------------
        visual_res = self.visual_designer_agent.execute(pipeline_context)
        visual = visual_res["visual_brief"]
        pipeline_context["visual_brief"] = visual

        # ----------------------------------------------------
        # Quality Gate — Standar Penilaian Konten 100%
        # ----------------------------------------------------
        scorecard = self.quality_scorer.evaluate(
            strategy=strategy,
            research=research,
            draft=draft,
            interaction=interaction,
            visual=visual
        )
        pipeline_context["quality_scorecard"] = scorecard

        # ----------------------------------------------------
        # Step 7: Daily Planner — Mengatur Publikasi
        # ----------------------------------------------------
        planner_res = self.daily_planner_agent.execute(pipeline_context)
        schedule = planner_res["editorial_schedule"]
        pipeline_context["editorial_schedule"] = schedule

        # ----------------------------------------------------
        # Step 8: Business Planner — Mengevaluasi Hasil
        # ----------------------------------------------------
        biz_res = self.business_planner_agent.execute(pipeline_context)
        biz_plan = biz_res["business_performance_plan"]
        pipeline_context["business_performance_plan"] = biz_plan

        # Assemble unified Production Package
        package = ProductionPackage(
            production_id=production_id,
            created_at_wib=created_at,
            topic_headline=news_intel.headline,
            marketing_strategy=strategy,
            news_intelligence=news_intel,
            research_dossier=research,
            content_draft=draft,
            interaction_plan=interaction,
            visual_brief=visual,
            editorial_schedule=schedule,
            quality_scorecard=scorecard,
            business_performance_plan=biz_plan,
            channel="facebook"
        )

        return package


class BloggerContentProductionPipeline:
    """
    Dedicated Sequential 8-Agent Production Pipeline for Paduka Sambas Blogger / Blogspot:
    1. Marketing Assistant (Strategi SEO & Niche Targeting)
    2. News Reporter (Investigasi Isu Aktual 5W+1H)
    3. Research Assistant (Riset Fakta, Regulasi & Statistik BPS Sambas)
    4. Blogger Writer (Penulisan Artikel Panjang Jurnalisme 600-1200 kata berstruktur H2/H3)
    5. Interviewer (Opini Pakar, Perspektif Publik & Analisis Solutif)
    6. Visual Designer (Desain Banner Landscape 16:9 & Rencana Infografis)
    7. Daily Planner (Penjadwalan Slot Tayang Blogspot 4x Sehari)
    8. Business Planner (Audit Kualitas Google E-E-A-T & Retensi Organik)
    9. Operations Sentinel (Pengawasan Keandalan Publisher Blogspot)
    """

    def __init__(self, minimum_quality_score: float = 80.0):
        self.marketing_agent = MarketingAssistantAgent()
        self.news_reporter_agent = NewsReporterAgent()
        self.research_agent = ResearchAssistantAgent()
        self.blogger_writer_agent = BloggerWriterAgent()
        self.interviewer_agent = InterviewerAgent()
        self.visual_designer_agent = VisualDesignerAgent()
        self.daily_planner_agent = DailyPlannerAgent()
        self.business_planner_agent = BusinessPlannerAgent()
        self.operations_sentinel_agent = OperationsSentinelAgent()

        self.quality_scorer = QualityScorer(minimum_publish_threshold=minimum_quality_score)

    def produce(self, input_context: Dict[str, Any]) -> ProductionPackage:
        """Execute the dedicated 8-step production pipeline for Blogger articles."""
        production_id = f"BLOG-{uuid.uuid4().hex[:8].upper()}"
        created_at = get_wib_now_str()
        pipeline_context: Dict[str, Any] = dict(input_context)
        pipeline_context["channel"] = "blogger"
        pipeline_context["format_type"] = "blogger_article"

        # Step 1: Marketing Assistant
        mkt_res = self.marketing_agent.execute(pipeline_context)
        strategy = mkt_res["strategy"]
        pipeline_context["strategy"] = strategy

        # Step 2: News Reporter
        news_res = self.news_reporter_agent.execute(pipeline_context)
        news_intel = news_res["news_intelligence"]
        pipeline_context["news_intelligence"] = news_intel

        # Step 3: Research Assistant
        res_res = self.research_agent.execute(pipeline_context)
        research = res_res["research_dossier"]
        pipeline_context["research_dossier"] = research

        # Step 4: Blogger Writer (Dedicated Long-Form Journalist)
        writer_res = self.blogger_writer_agent.execute(pipeline_context)
        blogger_draft = writer_res["blogger_draft"]
        pipeline_context["blogger_draft"] = blogger_draft

        # Create proxy ContentDraft for seamless integration
        draft = ContentDraft(
            headline_hook=blogger_draft.title,
            opening_hook=blogger_draft.lead_paragraph[:120],
            narrative_body=blogger_draft.lead_paragraph,
            formatted_caption=blogger_draft.full_markdown,
            call_to_action=blogger_draft.conclusion_and_cta,
            format_type="blogger_article",
            estimated_reading_time_seconds=blogger_draft.estimated_reading_time_minutes * 60,
            anti_machine_score=blogger_draft.anti_machine_score,
            clickbait_check_passed=True
        )
        pipeline_context["content_draft"] = draft

        # Step 5: Interviewer
        interviewer_res = self.interviewer_agent.execute(pipeline_context)
        interaction = interviewer_res["interaction_plan"]
        pipeline_context["interaction_plan"] = interaction

        # Step 6: Visual Designer (16:9 Banner)
        visual_res = self.visual_designer_agent.execute(pipeline_context)
        visual = visual_res["visual_brief"]
        pipeline_context["visual_brief"] = visual

        # Quality Gate — Standar Penilaian Konten 100%
        scorecard = self.quality_scorer.evaluate(
            strategy=strategy,
            research=research,
            draft=blogger_draft,
            interaction=interaction,
            visual=visual
        )
        pipeline_context["quality_scorecard"] = scorecard

        # Step 7: Daily Planner
        planner_res = self.daily_planner_agent.execute(pipeline_context)
        schedule = planner_res["editorial_schedule"]
        pipeline_context["editorial_schedule"] = schedule

        # Step 8: Business Planner
        biz_res = self.business_planner_agent.execute(pipeline_context)
        biz_plan = biz_res["business_performance_plan"]
        pipeline_context["business_performance_plan"] = biz_plan

        package = ProductionPackage(
            production_id=production_id,
            created_at_wib=created_at,
            topic_headline=blogger_draft.title,
            marketing_strategy=strategy,
            news_intelligence=news_intel,
            research_dossier=research,
            content_draft=draft,
            interaction_plan=interaction,
            visual_brief=visual,
            editorial_schedule=schedule,
            quality_scorecard=scorecard,
            business_performance_plan=biz_plan,
            channel="blogger",
            blogger_draft=blogger_draft
        )

        return package
