#!/usr/bin/env python3
"""
ScholarFlow依赖检查和简单测试脚本
"""

import sys
from pathlib import Path

def check_package_imports():
    """检查包导入"""
    packages = [
        "fastapi",
        "uvicorn",
        "langchain",
        "langchain_openai",
        "langgraph",
        "chromadb",
        "arxiv",
        "pypdf2",
        "sentence_transformers",
        "numpy",
        "requests",
        "python_dotenv"
    ]

    print("🔍 检查Python包导入...")
    failed_packages = []

    for package in packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError as e:
            print(f"❌ {package}: {e}")
            failed_packages.append(package)

    if failed_packages:
        print(f"\n❌ 以下包导入失败: {', '.join(failed_packages)}")
        return False

    print("✅ 所有包导入成功!")
    return True

def check_project_structure():
    """检查项目结构"""
    print("\n🏗️ 检查项目结构...")

    required_dirs = [
        "backend/app/agents",
        "backend/app/services",
        "backend/app/models",
        "frontend/src",
        "frontend/src/views",
        "frontend/src/types"
    ]

    project_root = Path(".")
    missing_dirs = []

    for dir_path in required_dirs:
        if not (project_root / dir_path).exists():
            print(f"❌ 缺少目录: {dir_path}")
            missing_dirs.append(dir_path)
        else:
            print(f"✅ {dir_path}")

    if missing_dirs:
        print(f"\n❌ 以下目录缺失: {', '.join(missing_dirs)}")
        return False

    print("✅ 项目结构检查通过!")
    return True

def check_backend_modules():
    """检查后端模块导入"""
    print("\n🔧 检查后端模块导入...")

    try:
        sys.path.insert(0, 'backend/app')
        from app.models.state import ScholarState
        from app.services.workflow import ScholarFlow
        from app.agents.base import BaseAgent
        print("✅ 后端模块导入成功!")
        return True
    except ImportError as e:
        print(f"❌ 后端模块导入失败: {e}")
        return False

def main():
    """主函数"""
    print("🎯 ScholarFlow 依赖和环境检查")
    print("=" * 50)

    checks = [
        check_project_structure,
        check_package_imports,
        check_backend_modules
    ]

    passed = 0
    total = len(checks)

    for check_func in checks:
        if check_func():
            passed += 1

    print("\n" + "=" * 50)
    print(f"📊 检查结果: {passed}/{total} 通过")

    if passed == total:
        print("🎉 所有检查通过! ScholarFlow已准备就绪!")
        print("\n🚀 启动指南:")
        print("1. 确保backend/.env配置了OPENAI_API_KEY")
        print("2. 运行: ./start.sh")
        print("3. 或手动启动:")
        print("   后端: cd backend && python start.py")
        print("   前端: cd frontend && npm run dev")
        return True
    else:
        print("⚠️ 部分检查失败，请先解决上述问题")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

