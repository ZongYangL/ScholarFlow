#!/usr/bin/env python3
"""
简化的依赖安装和测试脚本
"""

import subprocess
import sys
from pathlib import Path

def run_command(cmd, description):
    """运行命令并打印结果"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} - 成功")
            return True
        else:
            print(f"❌ {description} - 失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ {description} - 异常: {e}")
        return False

def main():
    """主函数"""
    print("🎯 ScholarFlow 快速环境设置")
    print("=" * 50)

    # 检查Python环境
    python_version = sys.version_info
    print(f"🐍 Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")

    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        print("⚠️  建议使用Python 3.8+")

    # 尝试安装基础依赖
    basic_packages = [
        ("fastapi", "Web框架"),
        ("uvicorn", "ASGI服务器"),
        ("python-dotenv", "环境变量管理")
    ]

    for package, desc in basic_packages:
        run_command([sys.executable, "-m", "pip", "install", package], f"安装{desc}")

    print("\n🔍 测试基础导入...")
    try:
        import fastapi
        import uvicorn
        from dotenv import load_dotenv
        print("✅ 基础模块导入成功!")
    except ImportError as e:
        print(f"❌ 基础模块导入失败: {e}")
        return False

    # 检查项目结构
    print("\n🏗️ 检查项目结构...")
    required_files = [
        "backend/app/main.py",
        "backend/app/models/state.py",
        "backend/app/agents/base.py",
        "backend/app/services/workflow.py",
        "frontend/src/main.ts",
        "frontend/src/views/Home.vue"
    ]

    missing_files = []
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ 缺少: {file_path}")
            missing_files.append(file_path)

    if missing_files:
        print(f"\n❌ 以下文件缺失: {', '.join(missing_files)}")
        return False

    print("✅ 项目结构检查通过!")

    # 创建环境变量文件
    env_file = "backend/.env"
    if not Path(env_file).exists():
        print(f"\n📝 创建环境变量文件: {env_file}")
        with open(env_file, 'w') as f:
            f.write("# ScholarFlow Backend Environment\n")
            f.write("OPENAI_API_KEY=your_openai_api_key_here\n")
            f.write("DEFAULT_LLM_PROVIDER=openai\n")
            f.write("HOST=0.0.0.0\n")
            f.write("PORT=8000\n")
        print("⚠️  请编辑该文件并添加真实的OPENAI_API_KEY")

    print("\n" + "=" * 50)
    print("🎉 基础环境设置完成!")
    print("\n📋 下一步操作:")
    print("1. 编辑 backend/.env 添加 OPENAI_API_KEY")
    print("2. 安装完整依赖:")
    print("   cd backend && pip install -r requirements.txt")
    print("3. 启动后端:")
    print("   cd backend && python app/main.py")
    print("\n💡 建议: 使用 pipx 安装 uv 以获得更好的依赖管理")

    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

