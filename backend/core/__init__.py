"""Skill core abstractions shared across all skills."""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class SkillInfo:
    name: str
    version: str = "1.0.0"
    description: str = ""
    author: str = ""
    tags: list = field(default_factory=list)


@dataclass
class SkillInput:
    action: str
    params: Dict[str, Any] = field(default_factory=dict)
    task_id: Optional[str] = None


@dataclass
class SkillOutput:
    success: bool
    action: str = ""
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    task_id: Optional[str] = None
    execution_time: float = 0.0


class BaseSkill:
    """Base class for all skills."""

    def get_info(self) -> SkillInfo:
        raise NotImplementedError

    async def execute(self, skill_input: SkillInput) -> SkillOutput:
        raise NotImplementedError

    async def validate_params(self, params: Dict[str, Any]) -> "tuple[bool, str]":
        return True, ""

    def get_actions(self) -> list:
        return []

    def register_tools(self) -> Dict[str, Any]:
        return {}
