import os
from pathlib import Path
import pandas as pd
from typing import List, Dict
from docx import Document
from docx.shared import Pt

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"


def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def export_excel(data: List[Dict], filename: str = "output.xlsx") -> str:
    ensure_output_dir()
    path = OUTPUT_DIR / filename

    df = pd.DataFrame(data)

    # 控制列顺序
    columns = ["title", "type", "url", "link_count", "content"]
    existing_columns = [col for col in columns if col in df.columns]
    df = df[existing_columns]

    df.to_excel(path, index=False)
    return path


def export_docx(data: list[dict], source_url: str, filename: str = "report.docx") -> str:
    ensure_output_dir()
    path = OUTPUT_DIR / filename

    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10)

    doc.add_heading("网站信息抓取报告", level=0)
    doc.add_paragraph(f"目标网址：{source_url}")
    doc.add_paragraph(f"抓取页面数：{len(data)}")

    # 分类统计
    type_count = {}
    for item in data:
        page_type = item.get("type", "未分类")
        type_count[page_type] = type_count.get(page_type, 0) + 1

    doc.add_heading("分类统计", level=1)
    for k, v in type_count.items():
        doc.add_paragraph(f"{k}: {v}")

    doc.add_heading("页面明细", level=1)

    for idx, item in enumerate(data, start=1):
        doc.add_heading(f"{idx}. {item.get('title', 'No Title')}", level=2)
        doc.add_paragraph(f"页面类型：{item.get('type', '')}")
        doc.add_paragraph(f"页面地址：{item.get('url', '')}")
        doc.add_paragraph(f"页面链接数：{item.get('link_count', 0)}")

        content = item.get("content", "")
        if len(content) > 800:
            content = content[:800] + "......"
        doc.add_paragraph(f"正文摘要：\n{content}")

    doc.save(path)
    return path