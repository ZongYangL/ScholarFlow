#!/usr/bin/env python3
"""
简单测试ModelScope包是否可用
"""

import importlib.util
import os

def test_modelscope_import():
    """测试modelscope包导入"""
    print("🧪 测试modelscope包导入...")

    # 检查包是否存在
    spec = importlib.util.find_spec("modelscope")
    if spec is None:
        print("❌ modelscope包未安装")
        return False

    print("✅ modelscope包已安装")

    # 尝试导入
    try:
        import modelscope
        print(f"✅ 成功导入modelscope，版本: {modelscope.__version__}")

        from modelscope.hub.snapshot_download import snapshot_download
        print("✅ 成功导入snapshot_download")

        return True
    except Exception as e:
        print(f"❌ 导入失败: {str(e)}")
        return False

def test_environment():
    """测试环境变量"""
    print("\n🔍 测试环境变量...")

    embedding_source = os.getenv("EMBEDDING_SOURCE", "modelscope")
    print(f"EMBEDDING_SOURCE: {embedding_source}")

    modelscope_key = os.getenv("MODELSCOPE_API_KEY", "")
    if modelscope_key:
        print(f"MODELSCOPE_API_KEY: {modelscope_key[:8]}... (已设置)")
    else:
        print("MODELSCOPE_API_KEY: 未设置 (可选)")

if __name__ == "__main__":
    test_environment()
    test_modelscope_import()
    print("\n🎯 基础测试完成")

