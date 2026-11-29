"""Unit and integration test suite for the Paduka Sambas 8-Agent Content Team."""
import json
import os
import tempfile
import unittest

from mdv14.content_team.models import (
    AgentPersona,
    ContentStrategy,
    NewsIntelligence,
    ResearchDossier,
    ContentDraft,
    BloggerArticleDraft,
    InteractionPlan,
    VisualDesignBrief,
    EditorialSchedule,
    QualityScorecard,
    PerformanceOptimizationPlan,
    ProductionPackage
)
from mdv14.content_team.quality_scorer import QualityScorer, RUBRIC_WEIGHTS
from mdv14.content_team.agents import (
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
from mdv14.content_team.pipeline import (
    FacebookContentProductionPipeline,
    BloggerContentProductionPipeline
)
from mdv14.content_team.orchestrator import ContentTeamOrchestrator
from mdv14.content_team.cli import main as cli_main


class TestContentTeamAgents(unittest.TestCase):
    """Test each of the 8 individual content agents."""

    def test_agent_01_marketing_assistant(self):
        agent = MarketingAssistantAgent()
        res = agent.execute({"topic": "Kebijakan Pangan Nasional"})
        self.assertIn("strategy", res)
        strat: ContentStrategy = res["strategy"]
        self.assertIsNotNone(strat.niche_positioning)
        self.assertTrue(len(strat.content_pillars) >= 3)
        self.assertTrue(len(strat.audience_profile.core_problems) >= 2)
        self.assertIn("Audience-first thinking", agent.get_persona().thinking_patterns)

    def test_agent_05_news_reporter(self):
        agent = NewsReporterAgent()
        res = agent.execute({"topic": "Lonjakan Investasi Sambas 2026"})
        self.assertIn("news_intelligence", res)
        intel: NewsIntelligence = res["news_intelligence"]
        self.assertEqual(intel.headline, "Lonjakan Investasi Sambas 2026")
        self.assertTrue(intel.verified_claim)
        self.assertEqual(agent.get_persona().job_title, "Social Media Trend & News Intelligence Specialist")

    def test_agent_02_research_assistant(self):
        agent = ResearchAssistantAgent()
        res = agent.execute({"topic": "Pengembangan Pelabuhan Sambas"})
        self.assertIn("research_dossier", res)
        dossier: ResearchDossier = res["research_dossier"]
        self.assertTrue(len(dossier.verified_facts) >= 2)
        self.assertTrue(len(dossier.common_misconceptions) >= 1)
        self.assertIn("fakta", dossier.fact_vs_opinion_breakdown)

    def test_agent_03_writer(self):
        agent = WriterAgent()
        res = agent.execute({"topic": "Pembaruan Transportasi Publik"})
        self.assertIn("content_draft", res)
        draft: ContentDraft = res["content_draft"]
        self.assertTrue(len(draft.headline_hook) > 10)
        self.assertTrue(draft.anti_machine_score >= 80.0)
        self.assertTrue(draft.clickbait_check_passed)
        self.assertIn("PadukaSambas", draft.formatted_caption)

    def test_agent_03b_blogger_writer(self):
        agent = BloggerWriterAgent()
        res = agent.execute({"topic": "Potensi Hilirisasi Perikanan Sambas"})
        self.assertIn("blogger_draft", res)
        draft: BloggerArticleDraft = res["blogger_draft"]
        self.assertTrue(draft.word_count >= 500)
        self.assertTrue(len(draft.subheadings) >= 3)
        self.assertIn("BPS", draft.bps_data_integration)
        self.assertTrue(draft.anti_machine_score >= 80.0)
        self.assertTrue(draft.inverted_pyramid_structure)
        self.assertEqual(agent.get_persona().job_title, "Senior Long-Form Investigative & SEO Journalist")
        self.assertIn("title: ", draft.markdown_article)
        self.assertIn("## ", draft.markdown_article)

    def test_agent_06_interviewer(self):
        agent = InterviewerAgent()
        res = agent.execute({"topic": "Efisiensi Energi Rumah Tangga"})
        self.assertIn("interaction_plan", res)
        plan: InteractionPlan = res["interaction_plan"]
        self.assertIn("?", plan.discussion_starter_question)
        self.assertTrue(len(plan.polling_options) >= 2)
        self.assertTrue(len(plan.healthy_debate_angles) >= 2)

    def test_agent_04_visual_designer(self):
        agent = VisualDesignerAgent()
        res = agent.execute({"topic": "Transformasi Digital Perbankan", "format_type": "feed_card_4_5"})
        self.assertIn("visual_brief", res)
        brief: VisualDesignBrief = res["visual_brief"]
        self.assertEqual(brief.canvas_ratio, "4:5")
        self.assertIn("#0f172a", brief.color_palette.values())
        self.assertTrue(len(brief.mobile_safe_zone_rules) >= 2)
        self.assertTrue("photojournalism" in brief.generated_asset_prompt.lower())

    def test_agent_07_daily_planner(self):
        agent = DailyPlannerAgent()
        res = agent.execute({"format_type": "feed_card_4_5"})
        self.assertIn("editorial_schedule", res)
        sched: EditorialSchedule = res["editorial_schedule"]
        self.assertIn("WIB", sched.scheduled_slot_wib)
        self.assertIn("P1", sched.editorial_priority)

    def test_agent_08_business_planner(self):
        agent = BusinessPlannerAgent()
        res = agent.execute({})
        self.assertIn("business_performance_plan", res)
        plan: PerformanceOptimizationPlan = res["business_performance_plan"]
        self.assertTrue(len(plan.ab_testing_recommendations) >= 2)
        self.assertIsNotNone(plan.projected_reach_tier)

    def test_agent_09_operations_sentinel(self):
        agent = OperationsSentinelAgent()
        res = agent.execute({"recent_run_status": "success"})
        self.assertEqual(res["status"], "COMPLETED")
        self.assertEqual(res["operational_state"], "SYSTEM_HEALTHY")
        self.assertTrue(res["auto_click_ready"])

        res_delayed = agent.execute({"recent_run_status": "delayed"})
        self.assertEqual(res_delayed["operational_state"], "DISPATCH_TRIGGERED")


class TestQualityScorer(unittest.TestCase):
    """Test the 100% Quality Standard Evaluation Engine."""

    def test_rubric_weights_sum_to_one(self):
        total = sum(RUBRIC_WEIGHTS.values())
        self.assertAlmostEqual(total, 1.0, places=4)

    def test_quality_scorer_evaluation(self):
        pipeline = FacebookContentProductionPipeline(minimum_quality_score=80.0)
        package = pipeline.produce({"topic": "Inovasi Pertanian Modern Kalimantan Barat"})
        scorecard = package.quality_scorecard

        self.assertIsInstance(scorecard, QualityScorecard)
        self.assertTrue(scorecard.total_score >= 80.0)
        self.assertEqual(scorecard.verdict, "PUBLISH_READY")
        self.assertEqual(len(scorecard.metrics), 8)

        # Check weights inside metrics
        self.assertEqual(scorecard.metrics["hook_appeal"].weight_percent, 15.0)
        self.assertEqual(scorecard.metrics["audience_relevance"].weight_percent, 15.0)
        self.assertEqual(scorecard.metrics["info_accuracy"].weight_percent, 15.0)
        self.assertEqual(scorecard.metrics["storytelling_quality"].weight_percent, 15.0)
        self.assertEqual(scorecard.metrics["interaction_potential"].weight_percent, 15.0)
        self.assertEqual(scorecard.metrics["visual_quality"].weight_percent, 10.0)
        self.assertEqual(scorecard.metrics["originality"].weight_percent, 10.0)
        self.assertEqual(scorecard.metrics["call_to_action"].weight_percent, 5.0)


class TestPipelineAndOrchestrator(unittest.TestCase):
    """Test full sequential pipeline execution and Markdown dossier rendering."""

    def setUp(self):
        self.orchestrator = ContentTeamOrchestrator()

    def test_sequential_pipeline_execution(self):
        package = self.orchestrator.run_on_topic(
            topic="Evaluasi Kebijakan Subsidi Pupuk Organik",
            category="Pertanian & Desa",
            format_type="feed_card_4_5"
        )
        self.assertIsInstance(package, ProductionPackage)
        self.assertTrue(package.production_id.startswith("PROD-"))
        self.assertIn("WIB", package.created_at_wib)
        self.assertEqual(package.editorial_schedule.content_format, "feed_card_4_5")

    def test_signal_based_execution(self):
        signal = {
            "title": "Perkembangan Harga Komoditas Global di Pasar Asia",
            "url": "https://news.google.com/sample",
            "publisher": "Bursa Ekonomi Regional",
            "published_at": "2026-11-29 10:00:00 WIB",
            "summary": "Analisis pergerakan komoditas ekspor andalan."
        }
        package = self.orchestrator.run_on_signal(signal, format_type="story_9_16")
        self.assertEqual(package.news_intelligence.headline, signal["title"])
        self.assertEqual(package.visual_brief.canvas_ratio, "9:16")

    def test_render_markdown_package(self):
        package = self.orchestrator.run_on_topic("Urgensi Perlindungan Data Pribadi Digital")
        md_text = self.orchestrator.render_markdown_package(package)
        self.assertIn("DOSSIER PRODUKSI KONTEN FACEBOOK", md_text)
        self.assertIn("LEMBAR AUDIT KUALITAS (STANDAR KONTEN 100%)", md_text)
        self.assertIn("Daya Tarik Hook", md_text)
        self.assertIn("Akurasi Informasi", md_text)

    def test_cli_execution(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "out.json")
            md_path = os.path.join(tmpdir, "out.md")
            code = cli_main([
                "--topic", "Pemberdayaan Nelayan Pesisir Sambas",
                "--output-json", json_path,
                "--output-md", md_path
            ])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(json_path))
            self.assertTrue(os.path.exists(md_path))

            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertIn("quality_scorecard", data)
            self.assertIn("marketing_strategy", data)

    def test_top_level_main_content_team_flags(self):
        from mdv14.__main__ import main as top_level_main
        import sys
        with tempfile.TemporaryDirectory() as tmpdir:
            out_report = os.path.join(tmpdir, "report.json")
            out_md = os.path.join(tmpdir, "content.md")
            old_argv = sys.argv
            try:
                sys.argv = [
                    "mdv14",
                    "--output", out_report,
                    "--content-team",
                    "--content-topic", "Peluang Hilirisasi Komoditas Sambas",
                    "--content-output-md", out_md
                ]
                ret = top_level_main()
                self.assertEqual(ret, 0)
                self.assertTrue(os.path.exists(out_report))
                self.assertTrue(os.path.exists(out_md))
                with open(out_report, "r", encoding="utf-8") as f:
                    rep_data = json.load(f)
                self.assertIn("content_team_package", rep_data)
            finally:
                sys.argv = old_argv

    def test_blogger_content_pipeline(self):
        pipeline = BloggerContentProductionPipeline(minimum_quality_score=80.0)
        pkg = pipeline.produce({"topic": "Pengembangan Sentra Jeruk Sambas Berbasis Riset"})
        self.assertEqual(pkg.channel, "blogger")
        self.assertIsNotNone(pkg.blogger_draft)
        self.assertEqual(pkg.visual_brief.canvas_ratio, "16:9")
        self.assertEqual(pkg.editorial_schedule.content_format, "blogger_article")
        self.assertTrue(pkg.quality_scorecard.total_score >= 80.0)
        self.assertEqual(pkg.quality_scorecard.verdict, "PUBLISH_READY")

    def test_blogger_orchestrator_and_markdown(self):
        package = self.orchestrator.run_on_topic(
            topic="Digitalisasi UMKM Sambas Menuju Pasar Global",
            channel="blogger"
        )
        self.assertEqual(package.channel, "blogger")
        self.assertIsNotNone(package.blogger_draft)
        dossier_md = self.orchestrator.render_markdown_package(package)
        self.assertIn("DOSSIER PRODUKSI ARTIKEL BLOGGER", dossier_md)
        self.assertIn("ARTIKEL JURNALISME PANJANG BLOGGER", dossier_md)

        article_md = self.orchestrator.render_blogger_post_markdown(package)
        self.assertIn("---", article_md)
        self.assertIn("title: ", article_md)
        self.assertIn("labels: ", article_md)
        self.assertIn("## Sorotan Statistik BPS", article_md)

    def test_cli_blogger_execution(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "blogger.json")
            md_path = os.path.join(tmpdir, "blogger_dossier.md")
            article_path = os.path.join(tmpdir, "blogger_article.md")
            code = cli_main([
                "--channel", "blogger",
                "--topic", "Strategi Peningkatan IPM Kabupaten Sambas",
                "--output-json", json_path,
                "--output-md", md_path,
                "--output-article-md", article_path
            ])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(json_path))
            self.assertTrue(os.path.exists(md_path))
            self.assertTrue(os.path.exists(article_path))

            with open(article_path, "r", encoding="utf-8") as f:
                art_content = f.read()
            self.assertIn("title: ", art_content)
            self.assertIn("BPS", art_content)

    def test_top_level_main_content_team_blogger(self):
        from mdv14.__main__ import main as top_level_main
        import sys
        with tempfile.TemporaryDirectory() as tmpdir:
            out_report = os.path.join(tmpdir, "report.json")
            out_md = os.path.join(tmpdir, "content.md")
            out_art = os.path.join(tmpdir, "article.md")
            old_argv = sys.argv
            try:
                sys.argv = [
                    "mdv14",
                    "--output", out_report,
                    "--content-team",
                    "--content-channel", "blogger",
                    "--content-topic", "Peluang Hilirisasi Komoditas Sambas",
                    "--content-output-md", out_md,
                    "--content-output-article-md", out_art
                ]
                ret = top_level_main()
                self.assertEqual(ret, 0)
                self.assertTrue(os.path.exists(out_report))
                self.assertTrue(os.path.exists(out_md))
                self.assertTrue(os.path.exists(out_art))
                with open(out_report, "r", encoding="utf-8") as f:
                    rep_data = json.load(f)
                self.assertEqual(rep_data["content_team_package"]["channel"], "blogger")
            finally:
                sys.argv = old_argv

    def test_cli_main_help_and_list_agents(self):
        import io
        import contextlib
        # Test --help does not raise ValueError
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                cli_main(["--help"])
            self.assertEqual(cm.exception.code, 0)

        # Test --list-agents prints all 9 personas
        f = io.StringIO()
        with contextlib.redirect_stdout(f):
            ret = cli_main(["--list-agents"])
            self.assertEqual(ret, 0)
        output = f.getvalue()
        self.assertIn("TIM KONTEN REDAKSI PADUKA SAMBAS", output)
        self.assertIn("Operations Sentinel", output)


if __name__ == "__main__":
    unittest.main()
