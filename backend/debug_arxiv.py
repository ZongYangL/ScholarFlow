#!/usr/bin/env python3
"""
调试ArXiv PDF下载问题
"""

import asyncio
import logging
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
from app.services.arxiv_service import ArXivService

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def debug_arxiv_download():
    """调试ArXiv下载"""

    load_dotenv()

    print("🔍 调试ArXiv PDF下载...")

    # 创建ArXiv服务
    arxiv_service = ArXivService(max_results=2)  # 只测试2篇

    # 搜索论文
    query = "图像分类模型 实现一个具有注意力机制的 resnet"
    print(f"📝 搜索查询: {query}")

    papers = await arxiv_service.search_papers(query, sort_by="relevance")
    print(f"✅ 搜索到 {len(papers)} 篇论文")

    if not papers:
        print("❌ 没有找到论文")
        return

    # 测试第一篇论文的PDF下载
    paper = papers[0]
    print(f"\n📄 测试论文: {paper.title}")
    print(f"🔗 PDF URL: {paper.pdf_url}")
    print(f"📅 发布时间: {paper.published}")

    # 获取元数据
    metadata = arxiv_service.get_paper_metadata(paper)
    print(f"📋 论文ID: {metadata['id']}")

    # 测试PDF下载
    print("\n⏳ 开始下载PDF...")
    try:
        import time
        start_time = time.time()

        paper_content = await arxiv_service.download_paper_pdf(paper)

        end_time = time.time()
        duration = end_time - start_time

        if paper_content:
            print(f"✅ PDF下载成功！耗时: {duration:.2f}秒")
            print(f"📄 内容长度: {len(paper_content)} 字符")
            print(f"📋 预览: {paper_content[:200]}...")
        else:
            print(f"❌ PDF下载失败！耗时: {duration:.2f}秒")

    except Exception as e:
        print(f"❌ PDF下载异常: {str(e)}")
        import traceback
        traceback.print_exc()

    # 测试摘要作为备选方案
    print(f"\n📝 使用摘要作为备选方案:")
    fallback_content = f"标题: {paper.title}\n摘要: {paper.summary}\n分类: {', '.join(paper.categories)}"
    print(f"📋 备选内容长度: {len(fallback_content)} 字符")
    print(f"📋 预览: {fallback_content[:200]}...")

async def test_pdf_download_timeout():
    """测试PDF下载超时"""

    print("\n⏱️  测试PDF下载超时...")

    # 模拟一个可能超时的PDF下载
    import requests
    from requests.exceptions import Timeout, RequestException

    # 使用一个真实的ArXiv PDF URL进行测试
    test_url = "https://arxiv.org/pdf/2301.00826.pdf"  # 示例论文

    try:
        print(f"🔗 测试URL: {test_url}")

        # 测试不同超时时间
        timeouts = [5, 10, 30]

        for timeout in timeouts:
            print(f"\n⏳ 测试超时时间: {timeout}秒")
            try:
                start_time = time.time()
                response = requests.get(test_url, timeout=timeout)
                end_time = time.time()

                if response.status_code == 200:
                    print(f"✅ 下载成功！耗时: {end_time - start_time:.2f}秒")
                    print(f"📄 文件大小: {len(response.content)} 字节")
                    break
                else:
                    print(f"❌ HTTP错误: {response.status_code}")

            except Timeout:
                print(f"❌ 超时 ({timeout}秒)")
            except RequestException as e:
                print(f"❌ 请求错误: {str(e)}")

    except Exception as e:
        print(f"❌ 测试异常: {str(e)}")

if __name__ == "__main__":
    import time

    # 运行调试
    asyncio.run(debug_arxiv_download())
    asyncio.run(test_pdf_download_timeout())

    print("\n🎯 调试完成")

