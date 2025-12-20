#!/bin/bash

# ScholarFlow UV版本启动脚本

echo "🎓 ScholarFlow UV版本启动脚本"
echo "=================================="

# 检查UV是否安装
if ! command -v uv &> /dev/null; then
    echo "❌ 错误: 未找到UV，请先安装UV"
    echo "安装命令: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# 检查Node.js环境
if ! command -v node &> /dev/null; then
    echo "❌ 错误: 未找到Node.js，请先安装Node.js"
    exit 1
fi

# 检查是否在项目根目录
if [ ! -f "backend/pyproject.toml" ] || [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "❌ 错误: 请在项目根目录运行此脚本"
    exit 1
fi

# 创建UV虚拟环境
echo "🐍 创建UV虚拟环境..."
if [ ! -d ".venv" ]; then
    uv venv
fi

# 激活虚拟环境
source .venv/bin/activate

# 安装后端依赖
echo "📦 安装后端依赖包..."
cd backend
if ! uv sync; then
    echo "❌ 后端依赖安装失败"
    exit 1
fi
cd ..

# 安装前端依赖
echo "📦 安装前端依赖包..."
cd frontend
if ! npm install; then
    echo "❌ 前端依赖安装失败"
    exit 1
fi
cd ..

# 检查后端环境变量
BACKEND_ENV_FILE="backend/.env"
if [ ! -f "$BACKEND_ENV_FILE" ]; then
    echo "📝 创建后端环境变量文件..."
    cp .env.example "$BACKEND_ENV_FILE"
    echo "⚠️  请编辑 $BACKEND_ENV_FILE 文件，添加你的OPENAI_API_KEY"
fi

# 创建必要目录
echo "📁 创建必要目录..."
mkdir -p static temp logs

# 运行基础测试
echo "🧪 运行基础检查..."
cd backend
python -c "
try:
    from app.models.state import ScholarState
    from app.services.workflow import ScholarFlow
    print('✅ 后端模块导入成功')
except ImportError as e:
    print(f'❌ 后端模块导入失败: {e}')
    exit(1)
"
cd ..

# 构建前端
echo "🔨 构建前端项目..."
cd frontend
if ! uv run build; then
    echo "⚠️  前端构建警告，但继续启动开发服务器..."
fi
cd ..

# 启动服务
echo ""
echo "🚀 启动服务..."
echo "=================================="
echo "后端服务: http://localhost:8000"
echo "前端服务: http://localhost:3000"
echo "API文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止所有服务"
echo ""

# 启动后端服务（后台）
echo "启动后端服务..."
cd backend
source ../.venv/bin/activate
uv run python start.py &
BACKEND_PID=$!
cd ..

# 等待后端启动
sleep 3

# 启动前端服务（后台）
echo "启动前端服务..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

# 等待前端启动
sleep 3

echo ""
echo "✅ 服务启动完成!"
echo "后端PID: $BACKEND_PID"
echo "前端PID: $FRONTEND_PID"
echo ""
echo "🌐 请在浏览器中访问:"
echo "前端界面: http://localhost:3000"
echo "API文档:  http://localhost:8000/docs"
echo ""
echo "💡 提示: 首次运行可能需要等待依赖下载完成"
echo ""

# 捕获中断信号
trap 'echo ""; echo "🛑 停止服务..."; kill $BACKEND_PID $FRONTEND_PID; exit' INT TERM

# 等待用户中断
wait

