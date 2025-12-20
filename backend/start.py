#!/usr/bin/env python3
"""
ScholarFlow Backend Simple Start
不使用reload，避免端口冲突
"""

import os
import sys
from pathlib import Path

def main():
    # 添加项目根目录到Python路径
    project_root = Path(__file__).parent
    if project_root.name == "backend":
        project_root = project_root.parent
    sys.path.insert(0, str(project_root))

    if __name__ == "__main__":
        import uvicorn
        from dotenv import load_dotenv

        # 加载环境变量
        load_dotenv()

        # 检查环境变量
        if not os.getenv("OPENAI_API_KEY"):
            print("警告: 未设置OPENAI_API_KEY环境变量")
            print("请设置.env文件或环境变量后再启动")
            sys.exit(1)

        print("🚀 启动 ScholarFlow 后端服务...")
        print(f"📍 地址: http://{os.getenv('HOST', '0.0.0.0')}:{os.getenv('PORT', '8000')}")
        print("📚 API 文档: http://localhost:8000/docs")

        # 启动服务器（不使用reload）
        uvicorn.run(
            "app.main:app",
            host=os.getenv("HOST", "0.0.0.0"),
            port=int(os.getenv("PORT", "8000")),
            reload=False,  # 关闭reload避免端口冲突
            log_level=os.getenv("LOG_LEVEL", "info").lower()
        )

if __name__ == "__main__":
    main()

