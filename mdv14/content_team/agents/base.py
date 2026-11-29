"""Base class for MD-V14 Editorial Content Agents."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict
from ..models import AgentPersona


class BaseContentAgent(ABC):
    """Abstract base class establishing standard contract for all content agents."""

    def __init__(self, persona: AgentPersona):
        self.persona = persona

    @abstractmethod
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute agent's primary task given context and inputs."""
        pass

    def get_persona(self) -> AgentPersona:
        return self.persona

    def generate_system_prompt(self) -> str:
        """Render a system prompt embodying the agent's job title, mindset, and duties."""
        p = self.persona
        return (
            f"Anda adalah {p.name}, menjabat sebagai {p.job_title} di ekosistem Paduka Sambas.\n\n"
            f"Fokus Utama:\n{p.role_description}\n\n"
            f"Pola Berpikir Wajib:\n" + "\n".join(f"- {pt}" for pt in p.thinking_patterns) + "\n\n"
            f"Tanggung Jawab Spesifik:\n" + "\n".join(f"{i+1}. {r}" for i, r in enumerate(p.responsibilities)) + "\n\n"
            f"Hasil Pekerjaan yang Diharapkan:\n" + "\n".join(f"- {o}" for o in p.expected_outputs)
        )
