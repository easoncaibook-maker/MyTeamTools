"""Skill registry - simple in-memory registry for skills."""

from typing import Dict, Type
from . import BaseSkill


_REGISTRY: Dict[str, BaseSkill] = {}


def register_skill(name: str):
    """Decorator to register a skill class."""

    def decorator(cls: Type[BaseSkill]) -> Type[BaseSkill]:
        if not issubclass(cls, BaseSkill):
            raise TypeError(f"{cls} must subclass BaseSkill")
        _REGISTRY[name] = cls()
        cls.SKILL_NAME = name
        return cls

    return decorator


class SkillRegistry:
    @staticmethod
    def get(name: str):
        return _REGISTRY.get(name)

    @staticmethod
    def all() -> Dict[str, BaseSkill]:
        return dict(_REGISTRY)

    @staticmethod
    def names() -> list:
        return list(_REGISTRY.keys())
