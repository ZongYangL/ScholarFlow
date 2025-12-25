import io
import logging
from typing import List, Dict, Optional

import arxiv
import requests
from PyPDF2 import PdfReader

logger = logging.getLogger(__name__)


class ArXivService:
    """ArXiv论文服务"""

    def __init__(self, max_results: int = 5):
        self.max_results = max_results

        # 国内ArXiv镜像配置
        self.mirrors = [
            {"name": "Jina镜像", "url": "https://r.jina.ai/http://export.arxiv.org/api"},
            {"name": "ArXiv镜像", "url": "https://arxiv-mirror.com/api"},
            {"name": "北大镜像", "url": "https://arxiv.pku.edu.cn/api"},
            {"name": "CNKI镜像", "url": "https://kns.cnki.net/kns/brief/result.aspx"}  # 备用
        ]

    async def search_papers(self, query: str, sort_by: str = "relevance", mirror: str = "auto") -> List[arxiv.Result]:
        """搜索ArXiv论文"""
        try:
            # 选择排序方式
            if sort_by == "relevance":
                sort_criterion = arxiv.SortCriterion.Relevance
            elif sort_by == "lastUpdatedDate":
                sort_criterion = arxiv.SortCriterion.LastUpdatedDate
            elif sort_by == "submittedDate":
                sort_criterion = arxiv.SortCriterion.SubmittedDate
            else:
                sort_criterion = arxiv.SortCriterion.Relevance

            # 选择镜像
            if mirror == "jina":
                base_url = "https://r.jina.ai/http://export.arxiv.org/api"
                mirror_name = "Jina镜像"
            elif mirror == "arxiv":
                base_url = "https://arxiv-mirror.com/api"
                mirror_name = "ArXiv镜像"
            elif mirror == "pku":
                base_url = "https://arxiv.pku.edu.cn/api"
                mirror_name = "北大镜像"
            elif mirror == "cnki":
                base_url = "https://kns.cnki.net/kns/brief/result.aspx"
                mirror_name = "CNKI镜像"
            elif mirror == "auto":
                # 自动选择可用的镜像
                base_url, mirror_name = self._get_best_mirror()
            else:
                base_url = "https://r.jina.ai/http://export.arxiv.org/api"  # 默认Jina
                mirror_name = "Jina镜像"

            # 执行搜索
            search = arxiv.Search(
                query=query,
                max_results=self.max_results,
                sort_by=sort_criterion
            )

            papers = []
            for result in search.results():
                papers.append(result)

            logger.info(f"搜索到 {len(papers)} 篇论文（使用{mirror_name}）")
            return papers

        except Exception as e:
            logger.error(f"ArXiv搜索失败: {str(e)}")
            return []

    def _get_best_mirror(self) -> tuple[str, str]:
        """自动选择最佳可用镜像"""
        for mirror in self.mirrors:
            try:
                response = requests.get(f"{mirror['url']}?search_query=test", timeout=5)
                if response.status_code == 200:
                    return mirror["url"], mirror["name"]
            except:
                continue
        return self.mirrors[0]["url"], self.mirrors[0]["name"]  # 默认第一个

    def get_available_mirrors(self) -> List[Dict[str, str]]:
        """获取所有可用镜像"""
        available = []
        for mirror in self.mirrors:
            try:
                response = requests.get(f"{mirror['url']}?search_query=test", timeout=3)
                if response.status_code == 200:
                    available.append(mirror)
            except:
                continue
        return available

    async def download_paper_pdf(self, paper: arxiv.Result) -> Optional[str]:
        """下载论文PDF并返回文本内容"""
        try:
            # 下载PDF
            pdf_url = paper.pdf_url
            response = requests.get(pdf_url, timeout=30)
            response.raise_for_status()

            # 读取PDF内容
            pdf_reader = PdfReader(io.BytesIO(response.content))
            text_content = ""

            # 提取前10页的文本（避免内容过长）
            max_pages = min(10, len(pdf_reader.pages))
            for i in range(max_pages):
                page = pdf_reader.pages[i]
                text_content += page.extract_text() + "\n"

            logger.info(f"成功下载并解析论文: {paper.title}")
            return text_content

        except Exception as e:
            logger.error(f"下载PDF失败: {str(e)}")
            return None

    def get_paper_metadata(self, paper: arxiv.Result) -> Dict:
        """获取论文元数据"""
        return {
            "id": paper.get_short_id(),
            "title": paper.title,
            "authors": [author.name for author in paper.authors],
            "abstract": paper.summary,
            "published": paper.published.strftime("%Y-%m-%d"),
            "updated": paper.updated.strftime("%Y-%m-%d"),
            "pdf_url": paper.pdf_url,
            "categories": paper.categories,
            "comment": getattr(paper, 'comment', ''),
            "journal_ref": getattr(paper, 'journal_ref', '')
        }

    def extract_keywords_from_query(self, query: str) -> List[str]:
        """从查询中提取关键词"""
        import re

        # 移除标点符号并转换为小写
        cleaned_query = re.sub(r'[^\w\s]', ' ', query.lower())
        words = cleaned_query.split()

        # 过滤停用词
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
            'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did',
            'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they',
            'what', 'where', 'when', 'why', 'how', 'who', 'which', 'whose'
        }

        # 保留长度大于3的词汇
        keywords = [word for word in words if len(word) > 3 and word not in stop_words]

        # 去重并限制数量
        keywords = list(set(keywords))[:5]

        return keywords

