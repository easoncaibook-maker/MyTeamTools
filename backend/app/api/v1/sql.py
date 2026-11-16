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
    script: str
    params: List[Dict[str, Any]] = []
    rows: List[Dict[str, Any]] = []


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

        session_col = 'Session_lngSessionId'
        sessions: list = []
        seen = set()
        for row_data in data:
            sid = row_data.get(session_col)
            if sid is None or sid == '':
                continue
            sid_val = int(sid) if isinstance(sid, (int, float)) else sid
            if sid_val not in seen:
                seen.add(sid_val)
                sessions.append(sid_val)

        return {
            "success": True,
            "data": data,
            "columns": status_columns,
            "total_rows": len(data),
            "total_columns": len(status_columns),
            "sessions": sessions,
            "session_count": len(sessions)
        }
    except Exception as e:
        logger.error(f"Parse seatmap failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/parse-params-excel")
async def parse_params_excel(file: UploadFile = File(...)):
    """解析参数 Excel:首行为参数名,每行一组参数值"""
    try:
        import io
        from openpyxl import load_workbook

        filename = (file.filename or "").lower()
        if not filename.endswith((".xlsx", ".xlsm")):
            raise HTTPException(status_code=400, detail="仅支持 .xlsx / .xlsm 文件")

        contents = await file.read()
        wb = load_workbook(io.BytesIO(contents), data_only=True)
        sheet = wb.active

        headers = [cell.value for cell in sheet[1]]
        param_names: List[str] = []
        for h in headers:
            if h is None:
                continue
            name = str(h).strip()
            if name and name not in param_names:
                param_names.append(name)

        if not param_names:
            raise HTTPException(status_code=400, detail="Excel 首行没有可用的参数名")

        rows: List[Dict[str, Any]] = []
        for row_idx in range(2, sheet.max_row + 1):
            row_data: Dict[str, Any] = {}
            has_value = False
            for col_idx, name in enumerate(headers, start=1):
                if not name:
                    continue
                name = str(name).strip()
                if not name:
                    continue
                value = sheet.cell(row=row_idx, column=col_idx).value
                if isinstance(value, datetime):
                    value = value.strftime("%Y-%m-%d")
                elif isinstance(value, float) and value.is_integer():
                    value = int(value)
                row_data[name] = value
                if value not in (None, ""):
                    has_value = True
            if has_value:
                rows.append(row_data)

        if not rows:
            raise HTTPException(status_code=400, detail="Excel 中没有数据行")

        return {
            "success": True,
            "param_names": param_names,
            "rows": rows,
            "row_count": len(rows)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Parse params excel failed: {e}", exc_info=True)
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
