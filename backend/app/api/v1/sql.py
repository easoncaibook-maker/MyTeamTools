from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from core.skill_registry import SkillRegistry
from core import SkillInput
import logging
from datetime import datetime

router = APIRouter()
logger = logging.getLogger(__name__)


class LicenseGenerateRequest(BaseModel):
    cinema_name: str
    licence_issue_date: str
    licence_expiry_date: str
    licence_number: str


class SeatStatusRequest(BaseModel):
    seats: List[Dict[str, int]]


class SessionUpdateRequest(BaseModel):
    session_ids: str
    status: Optional[str] = None
    stop_sales: Optional[str] = None
    sales_channels: Optional[str] = None
    attributes: Optional[str] = None
    price_card: Optional[str] = None


class CustomSQLRequest(BaseModel):
    sql_type: str
    table_name: str
    fields: List[str] = []
    values: Dict[str, Any] = {}
    conditions: List[Dict[str, Any]] = []
    options: Optional[Dict[str, Any]] = None


class LicenseTextParseRequest(BaseModel):
    license_text: str


@router.post("/generate")
async def generate_sql(request: dict):
    try:
        skill = SkillRegistry.get("sql_generator")
        if not skill:
            raise HTTPException(status_code=404, detail="SQLGenerator skill not found")

        result = await skill.execute(SkillInput(
            action="generate",
            params=request
        ))

        return result
    except Exception as e:
        logger.error(f"SQL generate failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-license")
async def generate_license(request: LicenseGenerateRequest):
    try:
        skill = SkillRegistry.get("sql_generator")
        if not skill:
            raise HTTPException(status_code=404, detail="SQLGenerator skill not found")

        result = await skill.execute(SkillInput(
            action="generate_license",
            params=request.model_dump()
        ))

        return result
    except Exception as e:
        logger.error(f"License SQL generate failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/parse-license-text")
async def parse_license_text(request: LicenseTextParseRequest):
    try:
        skill = SkillRegistry.get("sql_generator")
        if not skill:
            raise HTTPException(status_code=404, detail="SQLGenerator skill not found")

        result = await skill.execute(SkillInput(
            action="parse_license_text",
            params={"license_text": request.license_text}
        ))

        return result
    except Exception as e:
        logger.error(f"License text parse failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/update-seat-status")
async def update_seat_status(request: SeatStatusRequest):
    try:
        skill = SkillRegistry.get("sql_generator")
        if not skill:
            raise HTTPException(status_code=404, detail="SQLGenerator skill not found")

        result = await skill.execute(SkillInput(
            action="update_seat_status",
            params=request.model_dump()
        ))

        return result
    except Exception as e:
        logger.error(f"Custom SQL generate failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/update-session")
async def update_session(request: SessionUpdateRequest):
    try:
        skill = SkillRegistry.get("sql_generator")
        if not skill:
            raise HTTPException(status_code=404, detail="SQLGenerator skill not found")

        result = await skill.execute(SkillInput(
            action="update_session",
            params=request.model_dump()
        ))

        return result
    except Exception as e:
        logger.error(f"Session update SQL generate failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/parse-seatmap")
async def parse_seatmap(file: UploadFile = File(...)):
    try:
        import io
        from openpyxl import load_workbook

        contents = await file.read()
        wb = load_workbook(io.BytesIO(contents))
        sheet = wb.active

        headers = [cell.value for cell in sheet[1]]

        status_columns = [h for h in headers if h and str(h).startswith('SessionRA_intSeatStatus')]

        data = []
        for row_idx in range(2, sheet.max_row + 1):
            row_data = {}
            for header in headers:
                if header:
                    row_data[header] = sheet.cell(row=row_idx, column=headers.index(header) + 1).value
            data.append(row_data)

        return {
            "success": True,
            "data": data,
            "columns": status_columns,
            "total_rows": len(data),
            "total_columns": len(status_columns)
        }
    except Exception as e:
        logger.error(f"Parse seatmap failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-seatmap-sql")
async def generate_seatmap_sql(request: dict):
    try:
        skill = SkillRegistry.get("sql_generator")
        if not skill:
            raise HTTPException(status_code=404, detail="SQLGenerator skill not found")

        result = await skill.execute(SkillInput(
            action="generate_seatmap",
            params=request
        ))

        return result
    except Exception as e:
        logger.error(f"Seatmap SQL generate failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-custom")
async def generate_custom_sql(request: CustomSQLRequest):
    try:
        skill = SkillRegistry.get("sql_generator")
        if not skill:
            raise HTTPException(status_code=404, detail="SQLGenerator skill not found")

        result = await skill.execute(SkillInput(
            action="generate_custom",
            params=request.model_dump()
        ))

        return result
    except Exception as e:
        logger.error(f"Custom SQL generate failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate")
async def validate_sql(request: dict):
    try:
        skill = SkillRegistry.get("sql_generator")
        if not skill:
            raise HTTPException(status_code=404, detail="SQLGenerator skill not found")

        result = await skill.execute(SkillInput(
            action="validate",
            params=request
        ))

        return result
    except Exception as e:
        logger.error(f"SQL validate failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch-from-excel")
async def batch_from_excel(
    file: UploadFile = File(...),
    script_type: str = "update",
    table_name: str = "",
    config: str = "{}"
):
    try:
        skill = SkillRegistry.get("sql_generator")
        if not skill:
            raise HTTPException(status_code=404, detail="SQLGenerator skill not found")

        content = await file.read()
        import json
        config_dict = json.loads(config)

        result = await skill.execute(SkillInput(
            action="batch_from_excel",
            params={
                "filename": file.filename,
                "content": content,
                "script_type": script_type,
                "table_name": table_name,
                "config": config_dict
            }
        ))

        return result
    except Exception as e:
        logger.error(f"Excel batch failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))