from __future__ import annotations
from typing import Dict, Any, Optional
from core import BaseSkill, SkillInfo, SkillInput, SkillOutput
from core.skill_registry import register_skill
import logging
import time
import os
import io
from pathlib import Path

logger = logging.getLogger(__name__)

SKILL_NAME = "doc_converter"

try:
    from markitdown import MarkItDown
    MARKITDOWN_AVAILABLE = True
except ImportError:
    MARKITDOWN_AVAILABLE = False
    logger.warning("markitdown not installed. Install with: pip install 'markitdown[all]'")


@register_skill(SKILL_NAME)
class DocConverterSkill(BaseSkill):
    """文档格式转换Skill - 基于MarkItDown"""

    def __init__(self):
        super().__init__()
        self._markitdown: Optional[MarkItDown] = None

    def _get_markitdown(self) -> MarkItDown:
        """获取或创建MarkItDown实例"""
        if self._markitdown is None:
            self._markitdown = MarkItDown()
        return self._markitdown

    def get_info(self) -> SkillInfo:
        return SkillInfo(
            name=SKILL_NAME,
            version="1.0.0",
            description="文档格式转换Skill，支持PDF/Word/Excel/PPT/HTML等转Markdown，基于Microsoft MarkItDown",
            author="运维团队",
            tags=["文档", "转换", "MarkItDown", "Markdown"]
        )

    async def execute(self, skill_input: SkillInput) -> SkillOutput:
        start_time = time.time()

        try:
            action = skill_input.action
            params = skill_input.params

            if action == "convert":
                result = await self._convert_document(params)
            elif action == "batch_convert":
                result = await self._batch_convert(params)
            elif action == "list_formats":
                result = self._list_supported_formats()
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
            logger.error(f"Execute failed: {e}", exc_info=True)
            return SkillOutput(
                success=False,
                task_id=skill_input.task_id,
                action=skill_input.action,
                error=str(e)
            )

    async def validate_params(self, params: Dict[str, Any]) -> tuple[bool, str]:
        if "filename" not in params and "file_path" not in params:
            return False, "filename or file_path is required"
        return True, ""

    def get_actions(self) -> list:
        return ["convert", "batch_convert", "list_formats"]

    def _list_supported_formats(self) -> Dict[str, Any]:
        """列出MarkItDown支持的文件格式"""
        return {
            "supported": [
                {
                    "format": "PDF",
                    "extensions": [".pdf"],
                    "description": "PDF文档"
                },
                {
                    "format": "Word",
                    "extensions": [".docx", ".doc"],
                    "description": "Word文档"
                },
                {
                    "format": "Excel",
                    "extensions": [".xlsx", ".xls", ".csv"],
                    "description": "Excel表格"
                },
                {
                    "format": "PowerPoint",
                    "extensions": [".pptx", ".ppt"],
                    "description": "演示文稿"
                },
                {
                    "format": "HTML",
                    "extensions": [".html", ".htm"],
                    "description": "网页"
                },
                {
                    "format": "Text",
                    "extensions": [".txt", ".md", ".json", ".xml"],
                    "description": "文本文件"
                },
                {
                    "format": "Image",
                    "extensions": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"],
                    "description": "图片（支持OCR）"
                },
                {
                    "format": "Audio",
                    "extensions": [".mp3", ".wav", ".m4a"],
                    "description": "音频（支持转录）"
                },
                {
                    "format": "EPUB",
                    "extensions": [".epub"],
                    "description": "电子书"
                },
                {
                    "format": "ZIP",
                    "extensions": [".zip"],
                    "description": "压缩包（遍历内容）"
                },
                {
                    "format": "YouTube",
                    "extensions": ["youtube_url"],
                    "description": "YouTube视频（支持字幕）"
                }
            ],
            "markitdown_version": "0.1.0+",
            "ocr_enabled": False,
            "note": "如需OCR支持，请安装: pip install 'markitdown[all]' 并安装 markitdown-ocr 插件"
        }

    async def _convert_document(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """转换单个文档"""
        if not MARKITDOWN_AVAILABLE:
            raise ImportError(
                "markitdown未安装。请运行: pip install 'markitdown[all]'"
            )

        filename = params.get("filename", "unknown")
        file_path = params.get("file_path")
        content = params.get("content")
        preserve_images = params.get("preserve_images", True)

        logger.info(f"Converting document: {filename}")

        if file_path and os.path.exists(file_path):
            return await self._convert_from_path(file_path, preserve_images)
        elif content:
            return await self._convert_from_content(filename, content, preserve_images)
        else:
            raise ValueError("必须提供 file_path 或 content")

    async def _convert_from_path(self, file_path: str, preserve_images: bool = True) -> Dict[str, Any]:
        """从文件路径转换"""
        md = self._get_markitdown()

        logger.info(f"Converting file from path: {file_path}")

        result = md.convert(file_path)

        markdown_content = result.text_content if hasattr(result, 'text_content') else str(result)

        word_count = len(markdown_content)

        return {
            "markdown": markdown_content,
            "metadata": {
                "file_path": file_path,
                "file_name": os.path.basename(file_path),
                "file_size": os.path.getsize(file_path) if os.path.exists(file_path) else 0,
                "word_count": word_count,
                "character_count": len(markdown_content),
                "converter": "markitdown",
                "preserve_images": preserve_images
            }
        }

    async def _convert_from_content(
        self,
        filename: str,
        content: bytes,
        preserve_images: bool = True
    ) -> Dict[str, Any]:
        """从文件内容转换"""
        md = self._get_markitdown()

        logger.info(f"Converting document from content: {filename}")

        file_obj = io.BytesIO(content)

        file_ext = Path(filename).suffix.lower()

        with open("/tmp/temp_markitdown_input" + file_ext, "wb") as f:
            f.write(content)

        try:
            result = md.convert("/tmp/temp_markitdown_input" + file_ext)
            markdown_content = result.text_content if hasattr(result, 'text_content') else str(result)
        finally:
            if os.path.exists("/tmp/temp_markitdown_input" + file_ext):
                os.remove("/tmp/temp_markitdown_input" + file_ext)

        word_count = len(markdown_content)

        return {
            "markdown": markdown_content,
            "metadata": {
                "filename": filename,
                "file_size": len(content),
                "word_count": word_count,
                "character_count": len(markdown_content),
                "converter": "markitdown",
                "preserve_images": preserve_images
            }
        }

    async def _batch_convert(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """批量转换文档"""
        if not MARKITDOWN_AVAILABLE:
            raise ImportError(
                "markitdown未安装。请运行: pip install 'markitdown[all]'"
            )

        files = params.get("files", [])

        logger.info(f"Batch converting {len(files)} files")

        md = self._get_markitdown()
        results = []

        for file_info in files:
            try:
                file_path = file_info.get("file_path")
                filename = file_info.get("filename", os.path.basename(file_path) if file_path else "unknown")

                if file_path and os.path.exists(file_path):
                    result = md.convert(file_path)
                    markdown_content = result.text_content if hasattr(result, 'text_content') else str(result)

                    results.append({
                        "filename": filename,
                        "status": "success",
                        "markdown": markdown_content,
                        "word_count": len(markdown_content)
                    })
                else:
                    results.append({
                        "filename": filename,
                        "status": "failed",
                        "error": "File not found"
                    })
            except Exception as e:
                logger.error(f"Failed to convert {filename}: {e}")
                results.append({
                    "filename": filename,
                    "status": "failed",
                    "error": str(e)
                })

        return {
            "results": results,
            "count": len(results),
            "success_count": sum(1 for r in results if r["status"] == "success"),
            "failed_count": sum(1 for r in results if r["status"] == "failed")
        }

    def register_tools(self) -> Dict[str, callable]:
        """注册工具方法供Agent调用"""
        return {
            "convert_document": self._convert_document,
            "batch_convert": self._batch_convert,
            "list_formats": self._list_supported_formats,
            "is_markitdown_available": lambda: MARKITDOWN_AVAILABLE
        }
