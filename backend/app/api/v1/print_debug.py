from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
from core.skill_registry import SkillRegistry
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


class TemplateUploadRequest(BaseModel):
    name: str
    paper_size: str = "100x50mm"
    template_type: str = "label"


class AdjustRequest(BaseModel):
    template_id: str
    adjustments: Dict[str, Any]


class CompareRequest(BaseModel):
    template_id: str
    result_id: str


@router.post("/template")
async def upload_template(
    file: UploadFile = File(...),
    name: str = "模板",
    paper_size: str = "100x50mm",
    template_type: str = "label"
):
    """上传票版模板"""
    try:
        skill = SkillRegistry.get("print_debug")
        if not skill:
            raise HTTPException(status_code=404, detail="PrintDebug skill not found")

        content = await file.read()
        result = await skill.execute({
            "action": "upload_template",
            "params": {
                "filename": file.filename,
                "content": content,
                "name": name,
                "paper_size": paper_size,
                "template_type": template_type
            }
        })

        return result
    except Exception as e:
        logger.error(f"Template upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/preview/{template_id}")
async def preview_template(template_id: str, data: str = "{}", dpi: int = 300):
    """预览模板"""
    try:
        skill = SkillRegistry.get("print_debug")
        if not skill:
            raise HTTPException(status_code=404, detail="PrintDebug skill not found")

        import json
        data_dict = json.loads(data) if data else {}

        result = await skill.execute({
            "action": "preview",
            "params": {
                "template_id": template_id,
                "data": data_dict,
                "dpi": dpi
            }
        })

        return result
    except Exception as e:
        logger.error(f"Preview failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/adjust")
async def adjust_position(request: AdjustRequest):
    """调整位置参数"""
    try:
        skill = SkillRegistry.get("print_debug")
        if not skill:
            raise HTTPException(status_code=404, detail="PrintDebug skill not found")

        result = await skill.execute({
            "action": "adjust",
            "params": {
                "template_id": request.template_id,
                "adjustments": request.adjustments
            }
        })

        return result
    except Exception as e:
        logger.error(f"Adjust failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare")
async def compare_print(request: CompareRequest):
    """对比分析"""
    try:
        skill = SkillRegistry.get("print_debug")
        if not skill:
            raise HTTPException(status_code=404, detail="PrintDebug skill not found")

        result = await skill.execute({
            "action": "compare",
            "params": {
                "template_id": request.template_id,
                "result_id": request.result_id
            }
        })

        return result
    except Exception as e:
        logger.error(f"Compare failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))