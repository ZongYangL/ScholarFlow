import logging
from typing import Dict, Any

from backend.app.models.state import ScholarState

from .base import BaseAgent

logger = logging.getLogger(__name__)


class CoderAgent(BaseAgent):
    """代码工程师智能体"""

    def __init__(self, llm=None):
        super().__init__(llm)

    async def execute(self, state: ScholarState) -> Dict[str, Any]:
        """执行代码编写或修复任务"""
        self._log_action("Coder", "开始生成/修复代码")

        try:
            # 判断是首次生成还是修复模式
            is_fix_mode = (
                state.get("execution_status") == "error" and
                state.get("execution_logs") and
                state.get("code_content")
            )

            if is_fix_mode:
                result = await self._fix_code(state)
            else:
                result = await self._generate_code(state)

            # 更新代码版本
            result["code_version"] = state.get("code_version", 0) + 1
            result["current_agent"] = "Coder"

            self._log_action("Coder", f"代码生成/修复完成，版本: {result['code_version']}")
            return result

        except Exception as e:
            logger.error(f"Coder执行失败: {str(e)}")
            return {
                "error": f"代码生成失败: {str(e)}",
                "current_agent": "Coder"
            }

    async def _generate_code(self, state: ScholarState) -> Dict[str, Any]:
        """首次生成代码"""
        task_input = state["task_input"]
        research_summary = state.get("research_summary", "")
        paper_meta = state.get("arxiv_paper_meta", {})

        prompt = f"""
你是一个专业的Python机器学习工程师。请根据以下研究需求生成完整的、可执行的PyTorch代码：

任务需求: {task_input}

论文信息:
标题: {paper_meta.get('title', '未知')}
作者: {', '.join(paper_meta.get('authors', []))}
研究综述: {research_summary}

代码要求:
1. 使用PyTorch框架实现
2. 代码必须包含 `if __name__ == "__main__":` 入口
3. 所有绘图结果必须保存为PNG文件（如output.png、loss.png等），不要显示弹窗
4. 包含必要的注释和说明
5. 使用标准的机器学习库（torch, numpy, pandas, matplotlib等）
6. 确保代码可以独立运行

请生成完整、可执行的Python代码：
"""

        try:
            response = await self.llm.ainvoke([{"role": "user", "content": prompt}])
            code_content = response.content

            return {
                "code_content": code_content,
                "execution_status": "pending"
            }

        except Exception as e:
            logger.error(f"代码生成失败: {str(e)}")
            raise

    async def _fix_code(self, state: ScholarState) -> Dict[str, Any]:
        """修复代码错误"""
        current_code = state["code_content"]
        error_logs = state["execution_logs"]
        iteration_count = state.get("iteration_count", 0)

        # 检查是否超过最大重试次数
        if iteration_count >= 3:
            return {
                "error": "代码修复超过最大重试次数，需要人工介入",
                "execution_status": "failed"
            }

        prompt = f"""
你是一个专业的Python调试专家。当前代码执行出错，请分析错误信息并修复代码：

当前代码:
```python
{current_code}
```

错误信息:
```
{error_logs}
```

修复要求:
1. 仔细分析错误原因
2. 仅修改必要的部分，不要改变整体逻辑
3. 确保修复后的代码包含 `if __name__ == "__main__":` 入口
4. 绘图结果仍保存为PNG文件
5. 使用标准的机器学习库

请返回修复后的完整代码：
"""

        try:
            response = await self.llm.ainvoke([{"role": "user", "content": prompt}])
            fixed_code = response.content

            return {
                "code_content": fixed_code,
                "execution_status": "pending"
            }

        except Exception as e:
            logger.error(f"代码修复失败: {str(e)}")
            raise

