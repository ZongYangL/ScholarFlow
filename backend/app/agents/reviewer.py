import logging
from typing import Dict, Any

from backend.app.models.state import ScholarState

from .base import BaseAgent

logger = logging.getLogger(__name__)


class ReviewerAgent(BaseAgent):
    """评审员智能体"""

    def __init__(self, llm=None):
        super().__init__(llm)

    async def execute(self, state: ScholarState) -> Dict[str, Any]:
        """执行评审任务"""
        self._log_action("Reviewer", "开始评审代码和结果")

        try:
            task_input = state["task_input"]
            research_summary = state.get("research_summary", "")
            code_content = state.get("code_content", "")
            execution_logs = state.get("execution_logs", "")
            artifacts = state.get("execution_artifacts", [])

            # 执行评审
            review_result = await self._review_work(
                task_input, research_summary, code_content, execution_logs, artifacts
            )

            result = {
                "review_feedback": review_result["feedback"],
                "is_approved": review_result["approved"],
                "current_agent": "Reviewer"
            }

            # 如果评审不通过，需要重新生成代码
            if not review_result["approved"]:
                result["execution_status"] = "review_failed"
            else:
                result["execution_status"] = "completed"

            self._log_action("Reviewer", f"评审{'通过' if review_result['approved'] else '未通过'}")
            return result

        except Exception as e:
            logger.error(f"Reviewer执行失败: {str(e)}")
            return {
                "error": f"评审失败: {str(e)}",
                "review_feedback": f"评审过程出错: {str(e)}",
                "is_approved": False,
                "current_agent": "Reviewer"
            }

    async def _review_work(self, task_input: str, research_summary: str,
                          code_content: str, execution_logs: str, artifacts: list) -> Dict[str, Any]:
        """评审工作质量和一致性"""

        prompt = f"""
你是一个资深的研究评审专家。请评审以下研究工作是否符合任务需求：

任务需求: {task_input}

研究背景:
{research_summary}

代码实现:
```python
{code_content}
```

执行结果:
{execution_logs}

生成的文件: {', '.join(artifacts)}

评审标准:
1. 逻辑一致性：代码实现是否忠实复现了论文中的核心算法
2. 完整性：代码是否完整实现了必要的功能模块
3. 正确性：代码是否能正常运行并产生合理结果
4. 相关性：实现是否与任务需求高度匹配

请给出详细的评审意见，并明确说明是否通过评审。
返回格式：
反馈意见：[详细的评审意见]
是否通过：[是/否]
"""

        try:
            response = await self.llm.ainvoke([{"role": "user", "content": prompt}])

            # 解析响应
            content = response.content
            feedback = content
            approved = False

            # 简单判断是否通过
            if "是" in content or "通过" in content or "PASS" in content.upper():
                approved = True

            return {
                "feedback": feedback,
                "approved": approved
            }

        except Exception as e:
            logger.error(f"评审分析失败: {str(e)}")
            return {
                "feedback": f"评审分析失败: {str(e)}",
                "approved": False
            }

