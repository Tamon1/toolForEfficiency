import os
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse

from app.grab_Files import crawl_site
from app.export_Files import export_excel, export_docx


app = FastAPI(title="网站抓取报告工具", version="0.2.0")

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_HTML = BASE_DIR.parent / "frontend" / "web.html"
OUTPUT_DIR = BASE_DIR / "output"


@app.get("/")
def home():
    return {
        "message": "服务已启动",
        "usage": "/web 或 /crawl?url=https://example.com"
    }


@app.get("/web", response_class=HTMLResponse)
def web_page():
    if not FRONTEND_HTML.exists():
        return HTMLResponse(content="<h1>web.html 不存在</h1>", status_code=404)

    with open(FRONTEND_HTML, "r", encoding="utf-8") as f:
        return f.read()


@app.get("/crawl")
def crawl(url: str = Query(..., description="要抓取的网站URL"), max_pages: int = 10):
    data = crawl_site(url, max_pages=max_pages)

    if not data:
        return JSONResponse(
            status_code=400,
            content={"message": "抓取失败，未获取到任何页面内容"}
        )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    excel_filename = f"site_data_{timestamp}.xlsx"
    docx_filename = f"site_report_{timestamp}.docx"

    excel_path = export_excel(data, excel_filename)
    docx_path = export_docx(data, url, docx_filename)

    return {
        "message": "抓取完成",
        "page_count": len(data),
        "excel_file": os.path.basename(excel_path),
        "docx_file": os.path.basename(docx_path),
        "preview": [
            {
                "title": item["title"],
                "type": item["type"],
                "url": item["url"]
            }
            for item in data[:5]
        ]
    }


@app.get("/download/excel/{filename}")
def download_excel(filename: str):
    path = OUTPUT_DIR / filename
    if not path.exists():
        return JSONResponse(status_code=404, content={"message": "Excel 文件不存在"})
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=filename
    )


@app.get("/download/docx/{filename}")
def download_docx(filename: str):
    path = OUTPUT_DIR / filename
    if not path.exists():
        return JSONResponse(status_code=404, content={"message": "Word 文件不存在"})
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=filename
    )