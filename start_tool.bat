@echo off
chcp 65001 >nul
title 网站信息采集与报告生成工具

echo 正在启动网站信息采集与报告生成工具...
cd /d "%~dp0backend"

echo 正在检查依赖...
call pip install -r requirements.txt

echo 正在启动服务...
start "" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak >nul

echo 正在打开网页...
start "" http://127.0.0.1:8000/web

exit