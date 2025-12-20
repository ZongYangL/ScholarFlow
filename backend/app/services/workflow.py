import logging
import os
from datetime import datetime
from typing import Dict, Any

from langgraph.graph import StateGraph, END

from backend.app.agents.coder import CoderAgent
from backend.app.agents.executor import ExecutorAgent
from backend.app.agents.researcher import ResearcherAgent
from backend.app.agents.reviewer import ReviewerAgent
from backend.app.models.state import ScholarState
from backend.app.services.llm_factory import LLMFactory

logger = logging.getLogger(__name__)


class ScholarFlow:
    """ScholarFlow工作流管理器"""

    def __init__(self, model: str = None, **kwargs):
        # 如果没有指定模型，使用环境变量中的默认模型
        if model is None:
            model = os.getenv("DEFAULT_LLM_MODEL", "gpt-3.5-turbo")
        self.llm = LLMFactory.create_llm(model, **kwargs)

        # 初始化智能体
        self.researcher = ResearcherAgent(self.llm)
        self.coder = CoderAgent(self.llm)
        self.executor = ExecutorAgent(self.llm)
        self.reviewer = ReviewerAgent(self.llm)

        # 构建工作流
        self.workflow = self._build_workflow()

    def _build_workflow(self) -> StateGraph:
        """构建LangGraph工作流"""

        # 创建状态图
        workflow = StateGraph(ScholarState)

        # 添加节点
        workflow.add_node("researcher", self._researcher_node)
        workflow.add_node("coder", self._coder_node)
        workflow.add_node("executor", self._executor_node)
        workflow.add_node("reviewer", self._reviewer_node)

        # 设置入口
        workflow.set_entry_point("researcher")

        # 添加边
        workflow.add_edge("researcher", "coder")

        # 执行器的条件边
        workflow.add_conditional_edges(
            "executor",
            self._should_continue_execution,
            {
                "success": "reviewer",
                "error": "coder",
                "timeout": "reviewer"  # 超时也进入评审
            }
        )

        # 评审器的条件边
        workflow.add_conditional_edges(
            "reviewer",
            self._should_continue_review,
            {
                "approved": END,
                "rejected": "coder"
            }
        )

        workflow.add_edge("coder", "executor")

        return workflow.compile()

    async def _researcher_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Researcher节点"""
        logger.info("执行Researcher节点")
        state["updated_at"] = datetime.now()
        return await self.researcher.execute(state)

    async def _coder_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Coder节点"""
        logger.info("执行Coder节点")
        state["updated_at"] = datetime.now()

        # 增加迭代计数
        state["iteration_count"] = state.get("iteration_count", 0) + 1

        return await self.coder.execute(state)

    async def _executor_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Executor节点"""
        logger.info("执行Executor节点")
        state["updated_at"] = datetime.now()
        return await self.executor.execute(state)

    async def _reviewer_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Reviewer节点"""
        logger.info("执行Reviewer节点")
        state["updated_at"] = datetime.now()
        return await self.reviewer.execute(state)

    def _should_continue_execution(self, state: Dict[str, Any]) -> str:
        """决定执行后的流向"""
        execution_status = state.get("execution_status", "pending")

        if execution_status == "success":
            return "success"
        elif execution_status == "error":
            # 检查是否超过最大重试次数
            if state.get("iteration_count", 0) >= 3:
                logger.warning("代码执行重试次数达到上限，进入评审")
                return "timeout"
            return "error"
        else:
            return "success"  # 默认成功

    def _should_continue_review(self, state: Dict[str, Any]) -> str:
        """决定评审后的流向"""
        is_approved = state.get("is_approved", False)
        return "approved" if is_approved else "rejected"

    async def run(self, task_input: str) -> Dict[str, Any]:
        """运行完整的工作流"""
        logger.info(f"开始执行ScholarFlow任务: {task_input}")

        # 初始化状态
        initial_state = ScholarState(
            task_input=task_input,
            query_keywords=[],
            arxiv_paper_meta=None,
            paper_content=None,
            research_summary=None,
            code_content=None,
            code_version=0,
            execution_status="pending",
            execution_logs=None,
            execution_artifacts=[],
            review_feedback=None,
            is_approved=False,
            iteration_count=0,
            error_history=[],
            current_agent="",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )

        try:
            # 执行工作流
            result = await self.workflow.ainvoke(initial_state)

            logger.info("ScholarFlow任务执行完成")
            return result

        except Exception as e:
            logger.error(f"ScholarFlow执行失败: {str(e)}")
            return {
                "error": f"工作流执行失败: {str(e)}",
                "task_input": task_input,
                "execution_status": "failed"
            }


# 全局实例
_scholar_flow_instance = None


def get_scholar_flow(model: str = None, **kwargs) -> ScholarFlow:
    """获取ScholarFlow实例（单例模式）"""
    global _scholar_flow_instance
    if _scholar_flow_instance is None:
        # 如果没有指定模型，使用环境变量中的默认模型
        if model is None:
            model = os.getenv("DEFAULT_LLM_MODEL", "gemini-3-pro-preview")
        _scholar_flow_instance = ScholarFlow(model, **kwargs)
    return _scholar_flow_instance

