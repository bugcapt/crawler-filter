#!/bin/bash
# Crawler Filter 启动脚本

set -e

echo "🔍 Crawler Filter 启动中..."
echo ""

# 启动后端
echo "📦 安装后端依赖..."
cd "$(dirname "$0")/backend"
pip install -r requirements.txt -q

echo "🚀 启动后端 (port 8000)..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# 启动前端
echo "📦 安装前端依赖..."
cd "$(dirname "$0")/frontend"
npm install -s

echo "🎨 启动前端 (port 3000)..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "✅ 启动完成！"
echo "   前端: http://localhost:3000"
echo "   后端: http://localhost:8000"
echo "   API 文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止所有服务"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait
