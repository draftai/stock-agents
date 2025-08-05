#!/bin/bash

# 智能选股Agent系统启动脚本
# 使用方式: ./start.sh 或 bash start.sh

echo "🚀 启动智能选股Agent系统..."
echo "================================"

# 检查是否在正确目录
if [ ! -f "app.py" ]; then
    echo "❌ 错误: 请在streamlit_app目录下运行此脚本"
    exit 1
fi

# 检查Python环境
if ! command -v python &> /dev/null; then
    echo "❌ 错误: 未找到Python环境"
    exit 1
fi

# 检查Streamlit是否安装
if ! python -c "import streamlit" &> /dev/null; then
    echo "⚠️  警告: 未检测到Streamlit，正在安装..."
    pip install streamlit
fi

# 运行系统测试
echo "🧪 运行系统测试..."
if python test_imports.py > /dev/null 2>&1; then
    echo "✅ 系统测试通过"
else
    echo "⚠️  系统测试未完全通过，但将继续启动"
fi

# 检查环境变量
echo "🔧 检查环境配置..."
if [ -z "$GOOGLE_API_KEY" ]; then
    echo "⚠️  警告: 未设置GOOGLE_API_KEY环境变量"
fi

if [ -z "$FINNHUB_API_KEY" ]; then
    echo "⚠️  警告: 未设置FINNHUB_API_KEY环境变量"
fi

echo "================================"
echo "🌟 启动Streamlit应用..."
echo "📱 应用将在浏览器中自动打开"
echo "🔗 如果没有自动打开，请访问: http://localhost:8501"
echo "⏹️  按 Ctrl+C 停止服务"
echo "================================"

# 启动Streamlit应用
streamlit run app.py --server.headless false --server.port 8501 