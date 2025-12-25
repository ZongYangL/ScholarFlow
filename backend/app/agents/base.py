import logging
import os
from abc import ABC, abstractmethod
from typing import Dict, Any

from backend.app.models.state import ScholarState
from backend.app.services.llm_factory import LLMFactory

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """智能体基类"""

    def __init__(self, llm=None):
        # 如果没有提供LLM实例，使用环境变量中的默认模型创建
        if llm is None:
            default_model = os.getenv("DEFAULT_LLM_MODEL", "gpt-3.5-turbo")
            self.llm = LLMFactory.create_llm(default_model)
        else:
            self.llm = llm

    @abstractmethod
    async def execute(self, state: ScholarState) -> Dict[str, Any]:
        """执行智能体任务"""
        pass

    def _log_action(self, agent_name: str, action: str):
        """记录智能体行为"""
        logger.info(f"[{agent_name}] {action}")

    async def _send_websocket_log(self, agent: str, action: str):
        """发送日志消息（使用 SSE）"""
        try:
            # 使用新的 send_log_sse 函数
            from app.main import send_log_sse

            # 获取task_id
            task_id = getattr(self, '_current_task_id', None)
            if task_id:
                await send_log_sse(task_id, agent, action)
                logger.info(f"SSE 日志已发送: [{agent}] {action}")
            else:
                logger.debug(f"无法发送日志：task_id未设置 [{agent}] {action}")
        except Exception as e:
            # 日志发送失败不应影响主要功能
            logger.warning(f"日志发送失败: {e}")
            # 不中断流程，继续执行

    def _format_state_for_prompt(self, state: ScholarState) -> str:
        """格式化状态用于prompt"""
        return f"""
当前任务: {state.get('task_input', '')}
论文标题: {state.get('arxiv_paper_meta', {}).get('title', '无')}
研究综述: {state.get('research_summary', '无')}
代码版本: {state.get('code_version', 0)}
执行状态: {state.get('execution_status', 'pending')}
迭代次数: {state.get('iteration_count', 0)}
"""

