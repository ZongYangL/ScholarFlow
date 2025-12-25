import logging
from typing import Dict, Any, List

from backend.app.models.state import ScholarState
from backend.app.services.arxiv_service import ArXivService
from backend.app.services.rag_service import RAGService
from .base import BaseAgent

logger = logging.getLogger(__name__)


class ResearcherAgent(BaseAgent):
    """文献调研员智能体"""

    def __init__(self, llm=None):
        super().__init__(llm)
        self.arxiv_service = ArXivService(max_results=5)
        self.rag_service = RAGService()

    async def execute(self, state: ScholarState) -> Dict[str, Any]:
        """执行文献调研任务"""
        self._log_action("Researcher", "开始搜索ArXiv论文")

        try:
            # 1. 从用户输入中提取关键词
            keywords = self.arxiv_service.extract_keywords_from_query(state["task_input"])
            await self._send_websocket_log("Researcher", f"提取关键词: {', '.join(keywords)}")

            # 2. 搜索ArXiv论文
            await self._send_websocket_log("Researcher", "正在搜索ArXiv论文...")
            papers = await self.arxiv_service.search_papers(
                " ".join(keywords),
                sort_by="relevance"
            )

            if not papers:
                await self._send_websocket_log("Researcher", "未找到相关论文")
                return {
                    "error": "未找到相关论文",
                    "arxiv_paper_meta": None,
                    "research_summary": None,
                    "paper_content": None
                }

            # 3. 选择最相关的论文（取第一个）
            best_paper = papers[0]
            paper_metadata = self.arxiv_service.get_paper_metadata(best_paper)
            await self._send_websocket_log("Researcher", f"找到论文: {best_paper.title[:50]}...")

            # 4. 下载并解析论文内容
            await self._send_websocket_log("Researcher", "正在下载并解析PDF...")
            paper_content = await self.arxiv_service.download_paper_pdf(best_paper)

            if not paper_content:
                # 如果PDF下载失败，使用摘要作为内容
                paper_content = f"标题: {best_paper.title}\n摘要: {best_paper.summary}\n分类: {', '.join(best_paper.categories)}"
                await self._send_websocket_log("Researcher", "PDF下载失败，使用摘要作为内容")
            else:
                await self._send_websocket_log("Researcher", "PDF解析完成")

            # 5. 添加到RAG数据库
            await self._send_websocket_log("Researcher", "正在添加到知识库...")
            paper_id = paper_metadata["id"]
            await self.rag_service.add_paper(
                paper_id=paper_id,
                title=paper_metadata["title"],
                content=paper_content,
                metadata=paper_metadata
            )

            # 6. 生成研究综述
            await self._send_websocket_log("Researcher", "正在生成研究综述...")
            summary = await self._generate_research_summary(
                state["task_input"],
                best_paper,
                paper_content
            )

            self._log_action("Researcher", f"成功获取论文: {best_paper.title}")
            await self._send_websocket_log("Researcher", "研究综述生成完成")

            return {
                "query_keywords": keywords,
                "arxiv_paper_meta": paper_metadata,
                "paper_content": paper_content,
                "research_summary": summary,
                "current_agent": "Researcher"
            }

        except Exception as e:
            logger.error(f"Researcher执行失败: {str(e)}")
            await self._send_websocket_log("Researcher", f"执行失败: {str(e)}")
            return {
                "error": f"文献调研失败: {str(e)}",
                "arxiv_paper_meta": None,
                "research_summary": None
            }

    async def _get_relevant_context(self, task_input: str, paper_id: str) -> List[str]:
        """获取相关的论文片段"""
        try:
            search_results = await self.rag_service.search_similar(
                query=task_input,
                top_k=3,
                paper_id=paper_id
            )
            return [result["content"] for result in search_results]
        except Exception as e:
            logger.error(f"获取相关片段失败: {str(e)}")
            return []

    async def _generate_research_summary(self, task_input: str, paper, content: str) -> str:
        """生成研究综述"""
        # 获取相关片段增强综述质量
        relevant_context = []
        if hasattr(paper, 'get_short_id'):
            paper_id = paper.get_short_id()
            relevant_context = await self._get_relevant_context(task_input, paper_id)

        context_text = "\n\n".join(relevant_context[:3]) if relevant_context else ""

        prompt = f"""
        作为计算机科学研究助手，请基于以下论文内容，生成一个简洁的研究综述，重点关注：
        ## 任务需求
        {task_input}

        ## 论文信息
        标题: {paper.title}
        作者: {', '.join([author.name for author in paper.authors])}
        摘要: {paper.summary}
        分类: {', '.join(paper.categories)}

        ## 相关片段
        {context_text}

        ## 要求
        请生成一份300-500字的研究综述，包括：
        1. 论文的核心贡献
        2. 主要方法和算法
        3. 实验结果和性能
        4. 与任务需求的关联性

        ## 综述
        """

        try:
            response = await self.llm.ainvoke([{"role": "user", "content": prompt}])
            return response.content
        except Exception as e:
            logger.error(f"生成综述失败: {str(e)}")
            return f"综述生成失败，请查看原文：{paper.summary}"

