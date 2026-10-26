from typing import Dict, Any
from core import BaseSkill, SkillInfo, SkillInput, SkillOutput
from core.skill_registry import register_skill
import logging
import time

logger = logging.getLogger(__name__)

SKILL_NAME = "print_debug"


@register_skill(SKILL_NAME)
class PrintDebugSkill(BaseSkill):
    """打印模板调试Skill"""

    def __init__(self):
        super().__init__()

    def get_info(self) -> SkillInfo:
        return SkillInfo(
            name=SKILL_NAME,
            version="1.0.0",
            description="打印模板调试Skill，支持位置调整和效果对比",
            author="运维团队",
            tags=["打印", "调试", "模板"]
        )

    async def execute(self, skill_input: SkillInput) -> SkillOutput:
        start_time = time.time()

        try:
            action = skill_input.action
            params = skill_input.params

            if action == "upload_template":
                result = await self._upload_template(params)
            elif action == "preview":
                result = await self._preview_template(params)
            elif action == "adjust":
                result = await self._adjust_position(params)
            elif action == "compare":
                result = await self._compare_print(params)
            else:
                return SkillOutput(
                    success=False,
                    task_id=skill_input.task_id,
                    action=action,
                    error=f"Unknown action: {action}"
                )

            execution_time = time.time() - start_time
            return SkillOutput(
                success=True,
                task_id=skill_input.task_id,
                action=action,
                result=result,
                execution_time=execution_time
            )

        except Exception as e:
            logger.error(f"Execute failed: {e}")
            return SkillOutput(
                success=False,
                task_id=skill_input.task_id,
                action=skill_input.action,
                error=str(e)
            )

    async def validate_params(self, params: Dict[str, Any]) -> tuple[bool, str]:
        if "template_id" in params or "filename" in params:
            return True, ""
        return False, "template_id or filename is required"

    def get_actions(self) -> list:
        return ["upload_template", "preview", "adjust", "compare"]

    async def _upload_template(self, params: Dict[str, Any]) -> Dict[str, Any]:
        filename = params.get("filename")
        name = params.get("name", "模板")
        paper_size = params.get("paper_size", "100x50mm")

        logger.info(f"Uploading template: {filename}")

        template_id = f"tpl_{int(time.time())}"

        return {
            "template_id": template_id,
            "name": name,
            "paper_size": paper_size,
            "preview_url": f"/api/print/preview/{template_id}"
        }

    async def _preview_template(self, params: Dict[str, Any]) -> Dict[str, Any]:
        template_id = params.get("template_id")
        data = params.get("data", {})

        logger.info(f"Preview template: {template_id}")

        return {
            "preview_url": f"/uploads/preview_{template_id}.png",
            "dimensions": {"width": 100, "height": 50}
        }

    async def _adjust_position(self, params: Dict[str, Any]) -> Dict[str, Any]:
        template_id = params.get("template_id")
        adjustments = params.get("adjustments", {})

        logger.info(f"Adjusting template: {template_id}")

        return {
            "adjusted_preview_url": f"/uploads/preview_{template_id}_adjusted.png",
            "adjustments": adjustments
        }

    async def _compare_print(self, params: Dict[str, Any]) -> Dict[str, Any]:
        template_id = params.get("template_id")
        result_id = params.get("result_id")

        logger.info(f"Comparing print: {template_id} vs {result_id}")

        return {
            "diff_image_url": f"/uploads/diff_{template_id}_{result_id}.png",
            "suggestions": [
                {"element": "文字", "current": "偏左", "suggestion": "右移"}
            ],
            "auto_adjust": {"margin_left": 0, "margin_top": 0}
        }