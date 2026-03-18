# 网站信息采集与报告生成工具

## 📌 项目简介
本工具用于快速采集指定网站内容，并自动生成：

- 📊 分类表格（Excel）
- 📝 分析报告（Word）

适用于信息收集、竞品分析、资料整理等场景。

当前项目优先采用 Render 的 Python Web Service 部署方式，Dockerfile 暂未作为主要部署方式使用。
---

## 🚀 使用方法

### 1. 启动服务

进入 backend 目录：

```bash
uvicorn app.main:app --reload