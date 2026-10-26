from typing import Dict, Any, List
from core import BaseSkill, SkillInfo, SkillInput, SkillOutput
from core.skill_registry import register_skill
import logging
import time
from datetime import datetime

logger = logging.getLogger(__name__)

SKILL_NAME = "sql_generator"


@register_skill(SKILL_NAME)
class SQLGeneratorSkill(BaseSkill):
    """SQL脚本生成Skill - 支持多种业务场景"""

    def __init__(self):
        super().__init__()

    def get_info(self) -> SkillInfo:
        return SkillInfo(
            name=SKILL_NAME,
            version="2.0.0",
            description="SQL Server脚本生成Skill，支持License、座位状态、自定义等多种业务SQL生成",
            author="运维团队",
            tags=["SQL", "生成", "数据库", "License", "座位"]
        )

    async def execute(self, skill_input: SkillInput) -> SkillOutput:
        start_time = time.time()

        try:
            action = skill_input.action
            params = skill_input.params

            action_map = {
                "generate": self._generate_sql,
                "generate_license": self._generate_license_sql,
                "update_seat_status": self._generate_seat_status_sql,
                "generate_custom": self._generate_custom_sql,
                "batch_from_excel": self._batch_from_excel,
                "validate": self._validate_sql,
                "parse_license_text": self._parse_license_text,
                "update_session": self._generate_session_update_sql,
                "generate_seatmap": self._generate_seatmap_sql
            }

            if action not in action_map:
                return SkillOutput(
                    success=False,
                    task_id=skill_input.task_id,
                    action=action,
                    error=f"Unknown action: {action}"
                )

            result = await action_map[action](params)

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
        return True, ""

    def get_actions(self) -> list:
        return [
            "generate",
            "generate_license",
            "generate_payment",
            "update_seat_status",
            "generate_custom",
            "batch_from_excel",
            "validate",
            "parse_license_text",
            "update_session",
            "generate_seatmap"
        ]

    async def _generate_sql(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """通用SQL生成"""
        script_type = params.get("script_type", "select")
        table_name = params.get("table_name")
        data = params.get("data", {})
        conditions = params.get("conditions", [])
        options = params.get("options", {})

        logger.info(f"Generating SQL: {script_type} for {table_name}")

        sql_statements = []

        if script_type == "select":
            fields = ", ".join(data.keys()) if data else "*"
            sql = f"SELECT {fields}\nFROM {table_name}"
            if conditions:
                where = " AND ".join([f"{c['column']} {c['operator']} '{c['value']}'" for c in conditions])
                sql += f"\nWHERE {where}"
            sql_statements.append(sql)

        elif script_type == "insert":
            columns = ", ".join(data.keys())
            values = ", ".join([f"'{v}'" for v in data.values()])
            sql = f"INSERT INTO {table_name} ({columns})\nVALUES ({values})"
            sql_statements.append(sql)

        elif script_type == "update":
            set_clause = ", ".join([f"{k} = '{v}'" for k, v in data.items()])
            sql = f"UPDATE {table_name}\nSET {set_clause}"
            if conditions:
                where = " AND ".join([f"{c['column']} {c['operator']} '{c['value']}'" for c in conditions])
                sql += f"\nWHERE {where}"
            sql_statements.append(sql)

        elif script_type == "delete":
            sql = f"DELETE FROM {table_name}"
            if conditions:
                where = " AND ".join([f"{c['column']} {c['operator']} '{c['value']}'" for c in conditions])
                sql += f"\nWHERE {where}"
            sql_statements.append(sql)

        if options.get("add_transaction"):
            sql_statements = [f"BEGIN TRANSACTION;\n{sql}\nCOMMIT;" for sql in sql_statements]

        return {
            "sql": "\n\n".join(sql_statements),
            "script_type": script_type,
            "table_name": table_name,
            "count": len(sql_statements)
        }

    async def _generate_license_sql(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """生成License信息SQL - 仅更新日期和编号"""
        logger.info(f"Generating License SQL for cinema: {params.get('cinema_name')}")

        cinema_name = params.get("cinema_name", "")
        licence_issue_date = params.get("licence_issue_date", "")
        licence_expiry_date = params.get("licence_expiry_date", "")
        licence_number = params.get("licence_number", "")

        date_issue_formatted = ''
        if licence_issue_date:
            date_part = licence_issue_date.replace('/', '')
            time_part = date_part.split(' ')[1] if ' ' in date_part else ''
            date_issue_formatted = date_part.split(' ')[0] + (time_part.replace(':', '') if time_part else '')

        date_expiry_formatted = licence_expiry_date.replace('/', '')

        sql = f"""-- License 信息更新脚本
-- Cinema: {cinema_name}
-- 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Declare @CinemaName nVarchar(50)= '{cinema_name}';
Declare @LicenceIssueDate Varchar(14) = '{date_issue_formatted}';
Declare @LicenceExpiry Varchar(14) = '{date_expiry_formatted}';
Declare @LicenceNumber Varchar(14) = '{licence_number}';

Update tblCinema
set Cinema_strIssueDate = @LicenceIssueDate
        , Cinema_strLicenceExpiryDate = @LicenceExpiry
        , Cinema_strLicenceNo = @LicenceNumber
        , Cinema_dtmModifiedDate = dbo.GetLocalDate()
where Cinema_strName = @CinemaName;"""

        return {
            "sql": sql,
            "script_type": "license",
            "cinema_name": cinema_name,
            "licence_issue_date": licence_issue_date,
            "licence_expiry_date": licence_expiry_date,
            "licence_number": licence_number,
            "date_issue_formatted": date_issue_formatted,
            "date_expiry_formatted": date_expiry_formatted,
            "statement_count": 1
        }

    async def _generate_seatmap_sql(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """生成座位图调整SQL - 仅针对已修改的座位"""
        logger.info(f"Generating Seat Map SQL - Modified Seats Only")

        modified_seats = params.get("modified_seats", [])
        session_id = params.get("session_id")

        if not modified_seats:
            return {
                "sql": "-- 错误: 没有已修改的座位",
                "script_type": "seatmap",
                "error": "无已修改座位",
                "statement_count": 0
            }

        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        status_mapping = {
            0: "不可用",
            1: "可用",
            33: "边界",
            65: "已售",
            513: "锁定",
            545: "已预订",
            577: "已使用"
        }

        row_ids = list(set([s.get("rowId") for s in modified_seats if s.get("rowId")]))

        sql_statements = [
            f"-- 座位图调整脚本 (仅修改的座位)",
            f"-- tblSession_Row_Allocation",
            f"-- 生成时间: {created_at}",
            f"-- Session ID: {session_id}",
            f"-- 修改座位数量: {len(modified_seats)}",
            "",
            "-- ============================================================================",
            "-- 修改说明:",
            "-- 本脚本仅更新已修改的座位，不再更新所有座位",
            "-- ============================================================================",
            ""
        ]

        grouped_by_row = {}
        for seat in modified_seats:
            row_id = seat.get("rowId")
            if row_id not in grouped_by_row:
                grouped_by_row[row_id] = []
            grouped_by_row[row_id].append(seat)

        for row_id, seats in grouped_by_row.items():
            sql_statements.append(f"-- 场次 {session_id}, 行 {row_id} 座位更新")

        grouped_sqls = []
        for row_id, seats in grouped_by_row.items():
            set_clauses = []
            for seat in seats:
                col_id = seat.get("colId")
                col_name = seat.get("colName")
                new_value = seat.get("newValue")
                old_value = seat.get("oldValue")
                status_desc = status_mapping.get(new_value, f"状态{new_value}")

                set_clause = f"    {col_name} = {new_value}"
                set_clauses.append(set_clause)

                sql_statements.append(
                    f"-- 场次 {session_id}, 行 {row_id}, 座位编号 {col_id} ({col_name}): {status_desc} ({old_value} -> {new_value})"
                )

            # 行级 UPDATE:只 SET 改过的列,未在 SET 列表的列保持原值
            update_sql = f"""UPDATE tblSession_Row_Allocation
SET
{', '.join(set_clauses)}
WHERE Session_lngSessionId = {session_id}
AND ScreenD_bytGridRowId = {row_id};
"""
            grouped_sqls.append(update_sql)

        sql_statements.append("")
        sql_statements.append("-- ============================================================================")
        sql_statements.append("-- 批量更新语句(按行合并,每行内仅更新实际改动的列)")
        sql_statements.append("-- ============================================================================")
        sql_statements.append("")
        sql_statements.extend(grouped_sqls)

        verification_sql = f"""
-- ============================================================================
-- 查询验证脚本
-- ============================================================================

-- 查看本次修改的行(每个 row 的全部状态列)
SELECT
    Session_lngSessionId AS SessionId,
    ScreenD_bytGridRowId AS RowId,
    SessionRA_intSeatStatus01, SessionRA_intSeatStatus02, SessionRA_intSeatStatus03,
    SessionRA_intSeatStatus04, SessionRA_intSeatStatus05, SessionRA_intSeatStatus06,
    SessionRA_intSeatStatus07, SessionRA_intSeatStatus08, SessionRA_intSeatStatus09,
    SessionRA_intSeatStatus10
FROM tblSession_Row_Allocation
WHERE Session_lngSessionId = {session_id}
AND ScreenD_bytGridRowId IN ({', '.join([str(r) for r in row_ids])})
ORDER BY Session_lngSessionId, ScreenD_bytGridRowId;"""

        sql_statements.append(verification_sql)

        return {
            "sql": "\n".join(sql_statements),
            "script_type": "seatmap",
            "session_id": session_id,
            "modified_seats_count": len(modified_seats),
            "modified_rows": len(row_ids),
            "statement_count": len(grouped_sqls) + 1
        }

    async def _generate_session_update_sql(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """生成场次状态变更SQL"""
        logger.info(f"Generating Session update SQL for IDs: {params.get('session_ids')}")

        session_ids_raw = params.get("session_ids", "")
        session_ids = [s.strip() for s in session_ids_raw.split(",") if s.strip()]

        if not session_ids:
            return {
                "sql": "-- 错误: 未提供场次ID",
                "script_type": "session_update",
                "error": "请提供至少一个场次ID",
                "statement_count": 0
            }

        status = params.get("status")
        stop_sales = params.get("stop_sales")
        sales_channels = params.get("sales_channels")
        attributes = params.get("attributes")
        price_card = params.get("price_card")

        set_clauses = []
        if status:
            set_clauses.append(f"Session_strStatus = '{status}'")

        if stop_sales:
            set_clauses.append(f"Session_strStopSales = '{stop_sales}'")

        if sales_channels:
            set_clauses.append(f"Session_strSalesChannels = '{sales_channels}'")

        if attributes:
            set_clauses.append(f"Session_strAttributes = '{attributes}'")

        if price_card:
            set_clauses.append(f"PriceCard_strCode = '{price_card}'")

        set_clauses.append("Session_dtmLastUpdate = dbo.GetLocalDate()")

        if not set_clauses:
            return {
                "sql": "-- 错误: 未提供任何要更新的字段",
                "script_type": "session_update",
                "error": "请提供至少一个要更新的字段",
                "session_count": len(session_ids),
                "statement_count": 0
            }

        id_list = ", ".join([f"'{sid}'" for sid in session_ids])

        if len(session_ids) == 1:
            where_clause = f"Session_lngSessionId = '{session_ids[0]}'"
        else:
            where_clause = f"Session_lngSessionId IN ({id_list})"

        sql = f"""-- 场次状态变更脚本
-- CinemaBO 场次管理系统
-- 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
-- 影响场次数: {len(session_ids)}

-- 场次ID列表: {id_list}
-- 更新字段数: {len(set_clauses) - 1}

UPDATE tblSession
SET {chr(10) + '        '.join(set_clauses)}
WHERE {where_clause};

-- 查询验证
SELECT Session_lngSessionId AS SessionId,
       Session_dtmRealShow AS ShowTime,
       Film_strCode AS FilmCode,
       ScreenL_intId AS ScreenId,
       Session_strStatus AS Status,
       Session_strSalesChannels AS SalesChannels,
       Session_strAttributes AS Attributes,
       Format_strCode AS FormatCode,
       Session_strStopSales AS StopSales,
       Session_dtmLastUpdate AS LastUpdate
FROM tblSession
WHERE {where_clause};"""

        return {
            "sql": sql,
            "script_type": "session_update",
            "session_ids": session_ids,
            "session_count": len(session_ids),
            "updated_fields": [clause.split("=")[0].strip() for clause in set_clauses[:-1]],
            "where_clause": where_clause,
            "statement_count": 2
        }

    async def _generate_seat_status_sql(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """生成座位状态更新SQL - 合并同一行的座位"""
        logger.info(f"Generating Seat Status SQL - Merged")

        seats = params.get("seats", [])

        if not seats:
            return {
                "sql": "-- 错误: 没有座位数据",
                "script_type": "seat_status",
                "error": "无座位数据",
                "statement_count": 0
            }

        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        status_mapping = {
            0: "不可用",
            1: "可用",
            33: "边界",
            65: "已售",
            513: "锁定",
            545: "已预订",
            577: "已使用"
        }

        session_ids = list(set([s.get("sessionId") for s in seats if s.get("sessionId")]))

        grouped_by_session_row = {}
        for seat in seats:
            session_id = seat.get("sessionId")
            row_id = seat.get("rowId")
            key = (session_id, row_id)
            if key not in grouped_by_session_row:
                grouped_by_session_row[key] = []
            grouped_by_session_row[key].append(seat)

        sql_statements = [
            f"-- 座位状态调整脚本",
            f"-- tblSession_Row_Allocation",
            f"-- 生成时间: {created_at}",
            f"-- 修改座位数量: {len(seats)}",
            f"-- 涉及场次数: {len(session_ids)}",
            f"-- 涉及行数: {len(grouped_by_session_row)}",
            "",
            "-- ============================================================================",
            "-- 座位状态说明:",
            "--   0 = 不可用, 1 = 可用, 33 = 边界, 65 = 已售",
            "--   513 = 锁定, 545 = 已预订, 577 = 已使用",
            "-- ============================================================================",
            ""
        ]

        grouped_sqls = []
        for (session_id, row_id), row_seats in grouped_by_session_row.items():
            seat_updates = []
            for seat in row_seats:
                col_id = seat.get("colId")
                status_value = seat.get("statusValue")
                status_desc = status_mapping.get(status_value, f"状态{status_value}")

                col_name = f"SessionRA_intSeatStatus{col_id:02d}"
                seat_updates.append((col_name, status_value, status_desc))

                sql_statements.append(
                    f"-- 场次 {session_id}, 行 {row_id}, 列 {col_id}: {status_desc} ({status_value})"
                )

            if seat_updates:
                set_clauses = [f"    {col_name} = {status_val}" for col_name, status_val, _ in seat_updates]

                update_sql = f"""UPDATE tblSession_Row_Allocation
SET
{', '.join(set_clauses)}
WHERE Session_lngSessionId = {session_id}
AND ScreenD_bytGridRowId = {row_id}
AND ScreenD_bytGridColId IN ({', '.join([str(s.get('colId')) for s in row_seats])});
"""
                grouped_sqls.append(update_sql)

        sql_statements.append("")
        sql_statements.append("-- ============================================================================")
        sql_statements.append("-- 批量更新语句")
        sql_statements.append("-- ============================================================================")
        sql_statements.append("")
        sql_statements.extend(grouped_sqls)

        verification_sql = f"""
-- ============================================================================
-- 查询验证脚本
-- ============================================================================

SELECT 
    Session_lngSessionId AS SessionId,
    ScreenD_bytGridRowId AS RowId,
    ScreenD_bytGridColId AS ColId,
    CASE ScreenD_bytGridColId
"""
        for seat in seats:
            session_id = seat.get("sessionId")
            row_id = seat.get("rowId")
            col_id = seat.get("colId")
            status_value = seat.get("statusValue")
            status_desc = status_mapping.get(status_value, f"{status_value}")
            verification_sql += f"        WHEN {col_id} AND ScreenD_bytGridRowId = {row_id} AND Session_lngSessionId = {session_id} THEN {status_value}  -- {status_desc}\n"

        verification_sql += f"""        ELSE NULL
    END AS SeatStatus,
    CASE
"""
        for seat in seats:
            session_id = seat.get("sessionId")
            row_id = seat.get("rowId")
            col_id = seat.get("colId")
            verification_sql += f"        WHEN {col_id} AND ScreenD_bytGridRowId = {row_id} AND Session_lngSessionId = {session_id} THEN '已修改'\n"

        verification_sql += f"""        ELSE '未修改'
    END AS Modified
FROM tblSession_Row_Allocation
WHERE (Session_lngSessionId, ScreenD_bytGridRowId, ScreenD_bytGridColId) IN (
    SELECT sessionId, rowId, colId FROM (
        SELECT {seats[0].get('sessionId')} AS sessionId, {seats[0].get('rowId')} AS rowId, {seats[0].get('colId')} AS colId
    ) AS temp
"""

        for i, seat in enumerate(seats):
            if i > 0:
                verification_sql += f"        UNION ALL SELECT {seat.get('sessionId')}, {seat.get('rowId')}, {seat.get('colId')}\n"

        verification_sql += """    )
)
ORDER BY Session_lngSessionId, ScreenD_bytGridRowId, ScreenD_bytGridColId;"""

        sql_statements.append(verification_sql)

        return {
            "sql": "\n".join(sql_statements),
            "script_type": "seat_status",
            "seats_count": len(seats),
            "sessions_count": len(session_ids),
            "rows_count": len(grouped_by_session_row),
            "statement_count": len(grouped_sqls) + 1
        }

    async def _generate_custom_sql(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """生成自定义SQL脚本"""
        logger.info(f"Generating Custom SQL: {params.get('sql_type')}")

        sql_type = params.get("sql_type", "select").lower()
        table_name = params.get("table_name")
        fields = params.get("fields", [])
        values = params.get("values", {})
        conditions = params.get("conditions", [])
        options = params.get("options") or {}

        sql_statements = []

        if sql_type == "select":
            field_list = ", ".join(fields) if fields else "*"
            sql = f"SELECT {field_list}\nFROM {table_name}"

            if conditions:
                where_clauses = []
                for cond in conditions:
                    col = cond.get("column")
                    op = cond.get("operator", "=")
                    val = cond.get("value")
                    where_clauses.append(f"{col} {op} '{val}'")
                sql += f"\nWHERE {' AND '.join(where_clauses)}"

            sql_statements.append(sql)

        elif sql_type == "insert":
            if not values:
                values = {f: "" for f in fields}

            columns = ", ".join(values.keys())
            value_list = ", ".join([f"'{v}'" for v in values.values()])
            sql = f"INSERT INTO {table_name} ({columns})\nVALUES ({value_list})"
            sql_statements.append(sql)

        elif sql_type == "update":
            set_clause = ", ".join([f"{k} = '{v}'" for k, v in values.items()])
            sql = f"UPDATE {table_name}\nSET {set_clause}"

            if conditions:
                where_clauses = []
                for cond in conditions:
                    col = cond.get("column")
                    op = cond.get("operator", "=")
                    val = cond.get("value")
                    where_clauses.append(f"{col} {op} '{val}'")
                sql += f"\nWHERE {' AND '.join(where_clauses)}"

            sql_statements.append(sql)

        elif sql_type == "delete":
            sql = f"DELETE FROM {table_name}"

            if conditions:
                where_clauses = []
                for cond in conditions:
                    col = cond.get("column")
                    op = cond.get("operator", "=")
                    val = cond.get("value")
                    where_clauses.append(f"{col} {op} '{val}'")
                sql += f"\nWHERE {' AND '.join(where_clauses)}"

            sql_statements.append(sql)

        if options.get("add_transaction"):
            sql_statements = [f"BEGIN TRANSACTION;\n{sql}\nCOMMIT;" for sql in sql_statements]

        if options.get("uppercase_keywords"):
            sql_statements = [sql.upper() for sql in sql_statements]

        return {
            "sql": "\n\n".join(sql_statements),
            "script_type": "custom",
            "sql_type": sql_type,
            "table_name": table_name,
            "count": len(sql_statements)
        }

    async def _batch_from_excel(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """从Excel批量生成SQL"""
        logger.info(f"Batch from Excel: {params.get('filename')}")

        return {
            "scripts": ["-- Excel批量生成功能待实现"],
            "count": 1,
            "message": "Excel批量生成功能正在开发中"
        }

    async def _validate_sql(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """SQL语法校验"""
        sql = params.get("sql", "")

        logger.info(f"Validating SQL: {sql[:100]}...")

        suggestions = []

        if "DROP" in sql.upper():
            suggestions.append("⚠️ 包含DROP语句，请谨慎操作！")

        if "TRUNCATE" in sql.upper():
            suggestions.append("⚠️ 包含TRUNCATE语句，数据将被永久删除！")

        if sql.upper().count("UPDATE") > 0 and "WHERE" not in sql.upper():
            suggestions.append("⚠️ UPDATE语句缺少WHERE条件，可能影响所有数据！")

        if sql.upper().count("DELETE") > 0 and "WHERE" not in sql.upper():
            suggestions.append("⚠️ DELETE语句缺少WHERE条件，将删除所有数据！")

        if not suggestions:
            suggestions.append("✅ SQL语法初步检查通过")

        return {
            "is_valid": len([s for s in suggestions if "⚠️" in s]) == 0,
            "suggestions": suggestions,
            "syntax_check": "基础语法检查完成"
        }

    async def _parse_license_text(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """解析License文本并生成影院SQL"""
        license_text = params.get("license_text", "")

        logger.info(f"Parsing License text: {license_text[:100]}...")

        parsed_data = {}

        lines = license_text.strip().split('\n')
        for line in lines:
            line = line.strip()
            if '=' in line and not line.startswith('['):
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                parsed_data[key] = value

        cinema_name = parsed_data.get('Cinema Complex Name', '')
        cinema_short_name = parsed_data.get('Name Printed On Ticket', '')
        screens = parsed_data.get('Number Of Screens', '0')
        licence_issue_date = parsed_data.get('Licence Issue Date & Time', '')
        licence_expiry = parsed_data.get('Licence Expiry Date', '')
        licence_number = parsed_data.get('Licence Number', '')

        date_issue_formatted = ''
        if licence_issue_date:
            date_part = licence_issue_date.replace('/', '')
            time_part = date_part.split(' ')[1] if ' ' in date_part else ''
            date_issue_formatted = date_part.split(' ')[0] + time_part.replace(':', '')

        date_expiry_formatted = licence_expiry.replace('/', '')

        sql = f"""-- License 信息更新脚本
-- Cinema: {cinema_name}
-- 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Declare @CinemaName nVarchar(50)= '{cinema_name}';
Declare @CinemaShortName nVarchar(12) = '{cinema_short_name}';
Declare @DeclareScreens SMALLINT = {screens};
Declare @LicenceIssueDate Varchar(14) = '{date_issue_formatted}';
Declare @LicenceNumber Varchar(14) = '{licence_number}';
Declare @LicenceExpiry Varchar(14) = '{date_expiry_formatted}';

Update tblCinema
set Cinema_strName = @CinemaName
        , Cinema_strShortName = @CinemaShortName
        , Cinema_intMaxScreens = @DeclareScreens
        , Cinema_strIssueDate = @LicenceIssueDate
        , Cinema_strLicenceNo = @LicenceNumber
        , Cinema_strLicenceExpiryDate = @LicenceExpiry
        , Cinema_dtmModifiedDate = dbo.GetLocalDate()
where Cinema_strName = @CinemaName;"""

        return {
            "sql": sql,
            "script_type": "license_text_parse",
            "parsed_data": parsed_data,
            "cinema_name": cinema_name,
            "cinema_short_name": cinema_short_name,
            "screens": screens,
            "licence_number": licence_number,
            "date_issue_formatted": date_issue_formatted,
            "date_expiry_formatted": date_expiry_formatted,
            "statement_count": 1
        }