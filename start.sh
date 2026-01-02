#!/usr/bin/env bash

set -e

echo "[1/3] 后端依赖安装（如需）"
if [ -f "requirements.txt" ]; then
  pip install -r requirements.txt || true
fi

echo "[2/3] 启动后端 uvicorn （后台运行）"
if command -v uvicorn >/dev/null 2>&1; then
  uvicorn llm_func_trainer.api.main:app --host 127.0.0.1 --port 8000 --reload &
  BACK_PID=$!
  echo "后端已启动 PID=${BACK_PID}"
else
  echo "未找到 uvicorn，请先安装：pip install uvicorn"
fi

echo "[3/3] 启动前端（开发模式）"
if [ -d "frontend" ]; then
  cd frontend
  npm install || true
  npm run dev
else
  echo "未找到 frontend 目录，跳过前端启动"
fi

