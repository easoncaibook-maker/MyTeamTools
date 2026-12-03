"""
排期检查器后端代理
POST /api/v1/schedule/check

前端不直接访问外部 API（避免 CORS），由后端 httpx 代理转发到：
  https://projection.ves.vistacloud.cn/Service.asmx/getSchedulesEx?TheatreCode=...&Token=...&BeginDate=...&EndDate=...

外部 API 返回可能是 SOAP XML 或 JSON，后端会尝试解析成结构化列表，
同时保留原始返回供前端在表格无法展示时查看。
"""

import json
import logging
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter()
logger = logging.getLogger(__name__)

EXTERNAL_API_URL = "http://projection.ves.vistacloud.cn/service.asmx/getSchedulesEx"
HTTP_TIMEOUT_SECONDS = 15


class ScheduleCheckRequest(BaseModel):
    token: str = Field(..., min_length=1, description="API Token")
    theatre_code: str = Field(..., min_length=1, description="影城编码")
    begin_date: str = Field(..., min_length=10, description="开始日期, YYYY-MM-DD")
    end_date: str = Field(..., min_length=10, description="结束日期, YYYY-MM-DD")


def _parse_soap_xml(text: str) -> List[Dict[str, Any]]:
    """
    解析 SOAP XML 返回。

    已知结构（影院排期 ASMX）：
      <scheduleEXResponse>
        <schedule theatrecode="...">
          <scheduleday date="2026-12-02">
            <film code="..." title="...">
              <performances>
                <performance auditorium="2" showtime="19:00:00" seatssold="4">
                  <attribute>IMAX2D</attribute>
                  <attribute>英语</attribute>
                </performance>
                ...
              </performances>
            </film>
          </scheduleday>
        </schedule>
      </scheduleEXResponse>

    策略：
      1. 先尝试按 <performance> 挖 —— 这是最精确的一条排期。
         每挖一个 performance，向上走取 film / scheduleday 继承过来。
      2. 挖不到再走旧的"同类子元素容器"兜底。
    """
    try:
        root = ET.fromstring(text)
    except Exception as e:
        logger.debug(f"SOAP XML parse failed: {e}")
        return []

    def _tag_name(tag: str) -> str:
        return tag.split("}")[-1].lower() if "}" in tag else tag.lower()

    # ---------- 策略 1: 精准挖 <performance> ----------
    performances = [elem for elem in root.iter() if _tag_name(elem.tag) == "performance"]
    if performances:
        schedules: List[Dict[str, Any]] = []
        for perf in performances:
            row: Dict[str, Any] = {}
            # performance 自身属性
            for k, v in perf.attrib.items():
                row[_tag_name(k)] = v.strip() if v else ""
            # 子节点 attribute 聚合成字符串
            attrs = []
            for child in perf:
                if _tag_name(child.tag) == "attribute" and child.text:
                    attrs.append(child.text.strip())
            if attrs:
                row["attribute"] = "; ".join(attrs)
            # 父节点 <film> 的 code / title
            parent = perf
            while parent is not None:
                parent = next((p for p in root.iter()
                               if any(c is parent for c in p)), None)
                if parent is None:
                    break
                tag = _tag_name(parent.tag)
                if tag == "film":
                    if "code" in parent.attrib and "code" not in row:
                        row["film_code"] = parent.attrib["code"].strip()
                    if "title" in parent.attrib and "film_title" not in row:
                        row["film_title"] = parent.attrib["title"].strip()
                elif tag == "scheduleday":
                    if "date" in parent.attrib and "date" not in row:
                        row["date"] = parent.attrib["date"].strip()
                elif tag == "schedule":
                    if "theatrecode" in parent.attrib and "theatrecode" not in row:
                        row["theatrecode"] = parent.attrib["theatrecode"].strip()
            if row:
                schedules.append(row)
        if schedules:
            return schedules

    # ---------- 策略 2: 兜底 —— 找"同类子元素容器" ----------
    container = None
    for elem in root.iter():
        children = [c for c in elem if c.text is not None or len(c) > 0]
        if len(children) >= 2:
            child_tags = {_tag_name(c.tag) for c in children}
            if len(child_tags) == 1:
                container = elem
                break

    if container is None:
        return []

    schedules = []
    for item in container:
        row = {}
        for child in item:
            key = _tag_name(child.tag)
            val = child.text.strip() if child.text else ""
            row[key] = val
        for k, v in item.attrib.items():
            row[_tag_name(k)] = v.strip() if v else ""
        if row:
            schedules.append(row)
    return schedules


def _parse_json_text(text: str) -> Optional[Any]:
    try:
        return json.loads(text)
    except Exception:
        return None


def _extract_schedules_from_json(obj: Any) -> List[Dict[str, Any]]:
    """
    从任意 JSON 结构里尽力提取"排期数组"。
    常见情况：
      - obj 本身就是 list
      - obj.schedules / obj.data / obj.result 里是 list
      - obj.d 是 list（ASMX 旧风格）
    """
    if isinstance(obj, list):
        return [item for item in obj if isinstance(item, dict)]

    if isinstance(obj, dict):
        for key in ("schedules", "scheduleList", "list", "data", "result", "d", "items"):
            v = obj.get(key)
            if isinstance(v, list):
                return [item for item in v if isinstance(item, dict)]
        # 兜底：找 dict 里第一个 list 值
        for v in obj.values():
            if isinstance(v, list) and len(v) > 0 and isinstance(v[0], dict):
                return v

    return []


@router.post("/check")
async def check_schedule(req: ScheduleCheckRequest):
    # 1. 拼外部 URL（完全遵守用户给的 query 参数名大小写）
    params = {
        "TheatreCode": req.theatre_code,
        "Token": req.token,
        "BeginDate": req.begin_date,
        "EndDate": req.end_date,
    }
    url = f"{EXTERNAL_API_URL}?{urlencode(params)}"

    logger.info(f"[schedule] 请求外部 API: TheatreCode={req.theatre_code}, "
                f"DateRange={req.begin_date}~{req.end_date}")

    # 2. 代理请求
    try:
        async with httpx.AsyncClient(timeout=HTTP_TIMEOUT_SECONDS, follow_redirects=True) as client:
            resp = await client.get(url, headers={"User-Agent": "TeamTools-ScheduleChecker/1.0"})
    except httpx.TimeoutException:
        return {
            "success": False,
            "schedules": [],
            "raw_response": "",
            "error": f"请求外部 API 超时（{HTTP_TIMEOUT_SECONDS}s）",
        }
    except httpx.RequestError as e:
        return {
            "success": False,
            "schedules": [],
            "raw_response": "",
            "error": f"网络请求失败: {e}",
        }

    raw_text = resp.text or ""

    if resp.status_code != 200:
        return {
            "success": False,
            "schedules": [],
            "raw_response": raw_text,
            "error": f"外部 API 返回 HTTP {resp.status_code}",
        }

    # 3. 解析
    schedules: List[Dict[str, Any]] = []
    json_obj = _parse_json_text(raw_text)
    if json_obj is not None:
        schedules = _extract_schedules_from_json(json_obj)

    if not schedules and raw_text.strip().startswith("<"):
        schedules = _parse_soap_xml(raw_text)

    return {
        "success": True,
        "schedules": schedules,
        "raw_response": raw_text,
        "error": None,
    }
