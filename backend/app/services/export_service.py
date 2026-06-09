import io
import os
from typing import Optional, List
from sqlalchemy.orm import Session
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from loguru import logger

from app.services.statistics_service import StatisticsService
from app.schemas.workload import ExportRequest

# 注册中文字体
try:
    # 尝试注册系统中文字体
    font_paths = [
        '/System/Library/Fonts/PingFang.ttc',  # macOS
        '/System/Library/Fonts/STHeiti Light.ttc',  # macOS
        '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',  # Linux
        '/usr/share/fonts/wqy-zenhei/wqy-zenhei.ttc',  # Linux
        'C:/Windows/Fonts/simhei.ttf',  # Windows
        'C:/Windows/Fonts/msyh.ttc',  # Windows
    ]
    font_registered = False
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                font_registered = True
                logger.info(f"Registered Chinese font from: {font_path}")
                break
            except Exception as e:
                logger.warning(f"Failed to register font {font_path}: {e}")
                continue
    
    if not font_registered:
        # 使用 reportlab 内置的 CID 字体作为后备
        pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
        logger.info("Using built-in CID font: STSong-Light")
except Exception as e:
    logger.warning(f"Failed to register Chinese font: {e}")


class ExportService:

    FIELD_MAP = {
        "jira_closed": ("JIRA-关闭数", lambda s: s.jira.closed_count),
        "jira_reopened": ("JIRA-重开数", lambda s: s.jira.reopened_count),
        "jira_suggestion": ("JIRA-新增建议", lambda s: s.jira.new_suggestion_count),
        "jira_issue": ("JIRA-新增问题", lambda s: s.jira.new_issue_count),
        "jira_new_case": ("JIRA-新增用例", lambda s: s.jira.new_case_count),
        "jira_modified_case": ("JIRA-修改用例", lambda s: s.jira.modified_case_count),
        "jira_transferred": ("JIRA-转现场", lambda s: s.jira.transferred_count),
        "acc_case_written": ("验收-编写用例", lambda s: s.acceptance.case_written_count),
        "acc_issue_found": ("验收-发现问题", lambda s: s.acceptance.issue_found_count),
        "acc_regression": ("验收-回归问题", lambda s: s.acceptance.regression_count),
        "report_write": ("报告-编写", lambda s: s.report.write_count),
        "report_revise": ("报告-修订", lambda s: s.report.revise_count),
        "record_count": ("记录数", lambda s: s.record_count),
    }

    DEFAULT_FIELDS = list(FIELD_MAP.keys())

    @staticmethod
    def export_excel(db: Session, req: ExportRequest, user_id: Optional[int] = None) -> io.BytesIO:
        stats = StatisticsService.category_stats(
            db, period=req.period, year=req.year, month=req.month,
            quarter=req.quarter, week_number=req.week_number,
            user_id=req.user_id or user_id, team=req.team,
        )
        fields = req.fields or ExportService.DEFAULT_FIELDS
        fields = [f for f in fields if f in ExportService.FIELD_MAP]
        if not fields:
            fields = ExportService.DEFAULT_FIELDS

        wb = Workbook()
        ws = wb.active
        ws.title = "工作量统计"

        # 样式
        header_font = Font(bold=True, size=11, color="FFFFFF")
        header_fill = PatternFill(start_color="409EFF", end_color="409EFF", fill_type="solid")
        header_align = Alignment(horizontal="center", vertical="center")
        thin_border = Border(
            left=Side(style="thin"), right=Side(style="thin"),
            top=Side(style="thin"), bottom=Side(style="thin"),
        )

        # 表头
        headers = ["周期"] + [ExportService.FIELD_MAP[f][0] for f in fields]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_align
            cell.border = thin_border

        # 数据行
        for row_idx, stat in enumerate(stats, 2):
            ws.cell(row=row_idx, column=1, value=stat.label).border = thin_border
            for col_idx, field in enumerate(fields, 2):
                val = ExportService.FIELD_MAP[field][1](stat)
                cell = ws.cell(row=row_idx, column=col_idx, value=val)
                cell.alignment = Alignment(horizontal="center")
                cell.border = thin_border

        # 列宽自适应
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = max(max_len + 4, 12)

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        logger.info(f"Excel exported: period={req.period}, rows={len(stats)}")
        return output

    @staticmethod
    def export_pdf(db: Session, req: ExportRequest, user_id: Optional[int] = None) -> io.BytesIO:
        stats = StatisticsService.category_stats(
            db, period=req.period, year=req.year, month=req.month,
            quarter=req.quarter, week_number=req.week_number,
            user_id=req.user_id or user_id, team=req.team,
        )
        fields = req.fields or ExportService.DEFAULT_FIELDS
        fields = [f for f in fields if f in ExportService.FIELD_MAP]
        if not fields:
            fields = ExportService.DEFAULT_FIELDS

        output = io.BytesIO()
        page_w, page_h = landscape(A4)
        side_margin = 10 * mm
        doc = SimpleDocTemplate(
            output, pagesize=landscape(A4),
            topMargin=15 * mm, bottomMargin=15 * mm,
            leftMargin=side_margin, rightMargin=side_margin,
        )

        # 确定使用的字体名称
        font_name = 'ChineseFont'
        if 'ChineseFont' not in pdfmetrics.getRegisteredFontNames():
            if 'STSong-Light' in pdfmetrics.getRegisteredFontNames():
                font_name = 'STSong-Light'
            else:
                font_name = 'Helvetica'  # 后备字体

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle", 
            parent=styles["Title"], 
            fontSize=16, 
            alignment=1,
            fontName=font_name
        )

        elements = []
        elements.append(Paragraph("工作量统计报告", title_style))
        elements.append(Spacer(1, 8 * mm))

        # 表格数据
        headers = ["周期"] + [ExportService.FIELD_MAP[f][0] for f in fields]
        table_data = [headers]
        for stat in stats:
            row = [stat.label] + [str(ExportService.FIELD_MAP[f][1](stat)) for f in fields]
            table_data.append(row)

        if len(table_data) == 1:
            table_data.append(["暂无数据"] + ["" for _ in fields])

        # 动态计算列宽，使表格适应页面宽度
        num_cols = len(headers)
        available_width = page_w - 2 * side_margin
        # 第一列（周期）稍宽，其余列均分
        first_col_width = max(50 * mm, available_width * 0.12)
        remaining_width = available_width - first_col_width
        other_col_width = remaining_width / max(num_cols - 1, 1)
        col_widths = [first_col_width] + [other_col_width] * (num_cols - 1)

        # 根据列数动态调整字体大小
        if num_cols > 10:
            header_font_size = 7
            body_font_size = 6.5
            cell_padding = 3
        elif num_cols > 7:
            header_font_size = 8
            body_font_size = 7
            cell_padding = 4
        else:
            header_font_size = 10
            body_font_size = 9
            cell_padding = 6

        table = Table(table_data, colWidths=col_widths, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#409EFF")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, -1), font_name),
            ("FONTSIZE", (0, 0), (-1, 0), header_font_size),
            ("FONTSIZE", (0, 1), (-1, -1), body_font_size),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7FA")]),
            ("TOPPADDING", (0, 0), (-1, -1), cell_padding),
            ("BOTTOMPADDING", (0, 0), (-1, -1), cell_padding),
            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ]))
        elements.append(table)

        doc.build(elements)
        output.seek(0)
        logger.info(f"PDF exported: period={req.period}, rows={len(stats)}")
        return output
