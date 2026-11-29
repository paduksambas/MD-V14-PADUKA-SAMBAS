"""Domain models and data schemas for the MD-V14 Paduka Sambas 8-Agent Content Team."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


@dataclass
class AgentPersona:
    """Metadata describing each specialist agent in the editorial team."""
    agent_id: str
    name: str
    job_title: str
    role_description: str
    thinking_patterns: List[str]
    responsibilities: List[str]
    expected_outputs: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AudienceProfile:
    """Audience analysis from Marketing Assistant."""
    niche: str
    primary_demographics: str
    core_problems: List[str]
    aspirations: List[str]
    psychographic_triggers: List[str]
    tone_of_voice: str


@dataclass
class ContentStrategy:
    """Agent 01 (Marketing Assistant) output."""
    niche_positioning: str
    audience_profile: AudienceProfile
    content_pillars: List[Dict[str, str]]
    engagement_tactics: List[str]
    recommended_formats: List[str]
    storytelling_strategy: str
    growth_strategy_longterm: str
    competitor_differentiation: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "niche_positioning": self.niche_positioning,
            "audience_profile": asdict(self.audience_profile),
            "content_pillars": self.content_pillars,
            "engagement_tactics": self.engagement_tactics,
            "recommended_formats": self.recommended_formats,
            "storytelling_strategy": self.storytelling_strategy,
            "growth_strategy_longterm": self.growth_strategy_longterm,
            "competitor_differentiation": self.competitor_differentiation,
        }


@dataclass
class NewsIntelligence:
    """Agent 05 (News Reporter) output."""
    headline: str
    source_url: str
    source_name: str
    published_time: str
    news_summary: str
    trending_momentum: str  # e.g. "Viral / Breaking", "Rising", "Steady"
    relevance_rationale: str
    verified_claim: bool
    unverified_claims: List[str] = field(default_factory=list)
    key_entities: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ResearchDossier:
    """Agent 02 (Research Assistant) output."""
    topic: str
    verified_facts: List[str]
    supporting_data: List[str]
    trusted_references: List[Dict[str, str]]
    fresh_perspectives: List[str]
    common_misconceptions: List[str]
    fact_vs_opinion_breakdown: Dict[str, List[str]]
    frequently_asked_questions: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ContentDraft:
    """Agent 03 (Writer) output for Facebook social copy."""
    headline_hook: str
    opening_hook: str
    narrative_body: str
    formatted_caption: str
    call_to_action: str
    format_type: str  # "feed_card_4_5", "story_9_16", "discussion_text", "reels_script"
    estimated_reading_time_seconds: int
    anti_machine_score: float  # Scale 0-100 indicating natural human flow
    clickbait_check_passed: bool

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class BloggerArticleDraft:
    """Agent 03 (Writer) output specifically for long-form Blogger/Blogspot journalism."""
    title: str
    slug: str
    labels: List[str]
    meta_description: str
    status: str  # "draft" or "publish"
    date_str: str  # "YYYY-MM-DD"
    thumbnail_url: str
    lead_paragraph: str
    sections: List[Dict[str, str]]  # List of {"heading": "## ...", "content": "..."}
    quote_block: str
    regional_sambas_context: str
    conclusion_and_cta: str
    reference_sources: List[str]
    full_markdown: str
    estimated_word_count: int
    estimated_reading_time_minutes: int
    anti_machine_score: float

    @property
    def word_count(self) -> int:
        return self.estimated_word_count

    @property
    def markdown_article(self) -> str:
        return self.full_markdown

    @property
    def subheadings(self) -> List[str]:
        return [sec.get("heading", "") for sec in self.sections]

    @property
    def bps_data_integration(self) -> str:
        return self.regional_sambas_context

    @property
    def inverted_pyramid_structure(self) -> bool:
        return True

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class InteractionPlan:
    """Agent 06 (Interviewer) output."""
    discussion_starter_question: str
    healthy_debate_angles: List[str]
    polling_options: List[str]
    community_experience_prompt: str
    comment_moderation_talking_points: List[str]
    audience_qa_scenario: Dict[str, str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class VisualDesignBrief:
    """Agent 04 (Visual Designer) output."""
    canvas_ratio: str  # "4:5", "9:16", "1:1", "carousel"
    color_palette: Dict[str, str]
    typography_guide: Dict[str, str]
    composition_rules: List[str]
    infographic_data_mapping: List[str]
    thumbnail_concept: str
    mobile_safe_zone_rules: List[str]
    generated_asset_prompt: str
    brand_emblem_position: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class EditorialSchedule:
    """Agent 07 (Daily Planner) output."""
    scheduled_slot_wib: str
    content_format: str
    content_pillar: str
    editorial_priority: str  # "P1_URGENT", "P2_NORMAL", "P3_FLEXIBLE"
    daily_balance_status: str
    conflict_risk_with_recent_posts: bool
    weekly_calendar_placement: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class QualityMetric:
    """Individual item in the 100% Quality Standard."""
    name: str
    weight_percent: float
    raw_score: float  # 0 to 100
    weighted_score: float
    rubric_guideline: str
    evaluator_notes: str


@dataclass
class QualityScorecard:
    """Quality Evaluation according to user specification (Total 100%)."""
    metrics: Dict[str, QualityMetric]
    total_score: float
    verdict: str  # "PUBLISH_READY", "NEEDS_REVISION", "REJECTED"
    passed_minimum_threshold: bool
    strengths: List[str]
    improvement_notes: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "metrics": {k: asdict(v) for k, v in self.metrics.items()},
            "total_score": round(self.total_score, 2),
            "verdict": self.verdict,
            "passed_minimum_threshold": self.passed_minimum_threshold,
            "strengths": self.strengths,
            "improvement_notes": self.improvement_notes,
        }


@dataclass
class PerformanceOptimizationPlan:
    """Agent 08 (Business Planner) output."""
    projected_reach_tier: str  # "Viral (>50k)", "High (20k-50k)", "Standard (5k-20k)"
    expected_interaction_rate: str
    historical_benchmark_comparison: str
    ab_testing_recommendations: List[str]
    growth_loop_action: str
    reels_expansion_potential: str
    weekly_retrospective_notes: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ProductionPackage:
    """Complete deliverable uniting all 8 agents and the Quality Scorecard."""
    production_id: str
    created_at_wib: str
    topic_headline: str
    marketing_strategy: ContentStrategy
    news_intelligence: NewsIntelligence
    research_dossier: ResearchDossier
    content_draft: ContentDraft
    interaction_plan: InteractionPlan
    visual_brief: VisualDesignBrief
    editorial_schedule: EditorialSchedule
    quality_scorecard: QualityScorecard
    business_performance_plan: PerformanceOptimizationPlan
    channel: str = "facebook"  # "facebook" or "blogger"
    blogger_draft: Optional[BloggerArticleDraft] = None

    def to_dict(self) -> Dict[str, Any]:
        res = {
            "production_id": self.production_id,
            "created_at_wib": self.created_at_wib,
            "channel": self.channel,
            "topic_headline": self.topic_headline,
            "marketing_strategy": self.marketing_strategy.to_dict(),
            "news_intelligence": self.news_intelligence.to_dict(),
            "research_dossier": self.research_dossier.to_dict(),
            "content_draft": self.content_draft.to_dict(),
            "interaction_plan": self.interaction_plan.to_dict(),
            "visual_brief": self.visual_brief.to_dict(),
            "editorial_schedule": self.editorial_schedule.to_dict(),
            "quality_scorecard": self.quality_scorecard.to_dict(),
            "business_performance_plan": self.business_performance_plan.to_dict(),
        }
        if self.blogger_draft:
            res["blogger_draft"] = self.blogger_draft.to_dict()
        return res
