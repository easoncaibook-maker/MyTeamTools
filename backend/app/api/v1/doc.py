from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from core.skill_registry import SkillRegistry
import logging
import io
import os

router = APIRouter()
logger = logging.getLogger(__name__)


class ConvertOptions(BaseModel):
    ocr_enabled: bool = True
    preserve_images: bool = True
    extract_metadata: bool = True


class ConvertRequest(BaseModel):
    options: Optional[ConvertOptions] = None


class BatchConvertRequest(BaseModel):
    files: List[str]
    options: Optional[ConvertOptions] = None


@router.post("/convert")
async def convert_document(
    file: UploadFile = File(...),
    ocr_enabled: bool = True,
    preserve_images: bool = True
):
    """单文件转换 - 使用 MarkItDown"""
    try:
        skill = SkillRegistry.get("doc_converter")
        if not skill:
            raise HTTPException(status_code=404, detail="DocConverter skill not found")

        from core import SkillInput

        content = await file.read()
        skill_input = SkillInput(
            action="convert",
            params={
                "filename": file.filename,
                "content": content,
                "ocr_enabled": ocr_enabled,
                "preserve_images": preserve_images
            }
        )

        result = await skill.execute(skill_input)

        return {
            "success": result.success,
            "task_id": result.task_id,
            "markdown": result.result.get("markdown") if result.success else None,
            "metadata": result.result.get("metadata") if result.success else None,
            "error": result.error
        }
    except Exception as e:
        logger.error(f"Convert failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch-convert")
async def batch_convert(request: BatchConvertRequest, background_tasks: BackgroundTasks):
    """批量转换 - 使用 MarkItDown"""
    try:
        skill = SkillRegistry.get("doc_converter")
        if not skill:
            raise HTTPException(status_code=404, detail="DocConverter skill not found")

        from core import SkillInput

        task_id = f"batch_{id(request)}"
        skill_input = SkillInput(
            task_id=task_id,
            action="batch_convert",
            params={
                "files": request.files,
                "options": request.options.dict() if request.options else {}
            }
        )

        result = await skill.execute(skill_input)

        return {
            "task_id": task_id,
            "success": result.success,
            "status": "completed" if result.success else "failed",
            "result": result.result,
            "error": result.error
        }
    except Exception as e:
        logger.error(f"Batch convert failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/task/{task_id}")
async def get_task_status(task_id: str):
    """获取任务状态"""
    return {
        "task_id": task_id,
        "status": "processing",
        "progress": 50
    }


@router.get("/formats")
async def list_supported_formats():
    """列出 MarkItDown 支持的所有文件格式"""
    try:
        skill = SkillRegistry.get("doc_converter")
        if not skill:
            raise HTTPException(status_code=404, detail="DocConverter skill not found")

        from core import SkillInput

        skill_input = SkillInput(
            action="list_formats",
            params={}
        )

        result = await skill.execute(skill_input)

        return {
            "success": result.success,
            "formats": result.result if result.success else None,
            "error": result.error
        }
    except Exception as e:
        logger.error(f"List formats failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/markitdown-status")
async def get_markitdown_status():
    """检查 MarkItDown 是否可用"""
    try:
        from app.skills.doc_converter.skill import MARKITDOWN_AVAILABLE

        return {
            "available": MARKITDOWN_AVAILABLE,
            "message": "MarkItDown is installed and ready to use" if MARKITDOWN_AVAILABLE else "MarkItDown is not installed. Run: pip install 'markitdown[all]'"
        }
    except Exception as e:
        logger.error(f"Check markitdown status failed: {e}", exc_info=True)
        return {
            "available": False,
            "error": str(e)
        }


@router.post("/convert-upload")
async def convert_upload(
    files: List[UploadFile] = File(...),
    ocr_enabled: bool = True,
    preserve_images: bool = True
):
    """文件上传并转换 - 单个或多个文件"""
    try:
        skill = SkillRegistry.get("doc_converter")
        if not skill:
            raise HTTPException(status_code=404, detail="DocConverter skill not found")

        from core import SkillInput

        results = []

        for file in files:
            try:
                content = await file.read()
                skill_input = SkillInput(
                    action="convert",
                    params={
                        "filename": file.filename or "unknown",
                        "content": content,
                        "ocr_enabled": ocr_enabled,
                        "preserve_images": preserve_images
                    }
                )

                result = await skill.execute(skill_input)

                if result.success:
                    results.append({
                        "success": True,
                        "filename": file.filename,
                        "markdown": result.result.get("markdown"),
                        "metadata": result.result.get("metadata"),
                        "error": None
                    })
                else:
                    results.append({
                        "success": False,
                        "filename": file.filename,
                        "markdown": None,
                        "metadata": None,
                        "error": result.error
                    })
            except Exception as e:
                logger.error(f"Convert failed for {file.filename}: {e}", exc_info=True)
                results.append({
                    "success": False,
                    "filename": file.filename,
                    "markdown": None,
                    "metadata": None,
                    "error": str(e)
                })

        success_count = sum(1 for r in results if r["success"])
        failed_count = len(results) - success_count

        return {
            "success": True,
            "count": len(results),
            "success_count": success_count,
            "failed_count": failed_count,
            "results": results
        }

    except Exception as e:
        logger.error(f"Convert upload failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download/{filename}")
async def download_markdown(filename: str):
    """下载转换后的 Markdown 文件"""
    try:
        markdown_dir = os.path.join(os.getcwd(), "data", "converted")
        if not os.path.exists(markdown_dir):
            os.makedirs(markdown_dir, exist_ok=True)

        file_path = os.path.join(markdown_dir, filename)

        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        return Response(
            content=content,
            media_type="text/markdown",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{filename}"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Download failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/save-converted")
async def save_converted_file(
    filename: str,
    markdown: str
):
    """保存转换后的文件到服务器"""
    try:
        markdown_dir = os.path.join(os.getcwd(), "data", "converted")
        os.makedirs(markdown_dir, exist_ok=True)

        safe_filename = "".join(c for c in filename if c.isalnum() or c in "._-")
        if not safe_filename.endswith(".md"):
            safe_filename += ".md"

        file_path = os.path.join(markdown_dir, safe_filename)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(markdown)

        return {
            "success": True,
            "filename": safe_filename,
            "path": file_path,
            "download_url": f"/api/v1/doc/download/{safe_filename}"
        }

    except Exception as e:
        logger.error(f"Save failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
