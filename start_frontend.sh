#!/bin/bash

# AI投资魔镜前端启动脚本
echo "🚀 AI投资魔镜 v1.1 前端启动脚本"
echo "=================================="

# 检查是否存在frontend目录
if [ ! -d "frontend" ]; then
    echo "❌ 错误: frontend目录不存在"
    exit 1
fi

# 进入frontend目录
cd frontend

# 检查Node.js版本
echo "📋 检查环境..."
if ! command -v node &> /dev/null; then
    echo "❌ 错误: 请先安装Node.js (推荐版本 >= 16)"
    exit 1
fi

NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 16 ]; then
    echo "⚠️  警告: Node.js版本过低，推荐使用16+版本"
fi

echo "✅ Node.js版本: $(node -v)"
echo "✅ npm版本: $(npm -v)"

# 检查是否已安装依赖
if [ ! -d "node_modules" ]; then
    echo ""
    echo "📦 安装项目依赖..."
    npm install
    
    if [ $? -ne 0 ]; then
        echo "❌ 依赖安装失败，请检查网络连接"
        exit 1
    fi
    echo "✅ 依赖安装完成"
else
    echo "✅ 依赖已安装"
fi

echo ""
echo "🔧 启动开发服务器..."
echo "前端地址: http://localhost:3000"
echo "后端地址: http://localhost:5000 (需要单独启动)"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

# 启动开发服务器
npm run dev 