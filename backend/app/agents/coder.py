import asyncio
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

代码生成规范（重要）:
1. 直接返回纯Python代码，不要使用markdown代码块标记（不要用```python或```）
2. 代码必须从第一行开始就是有效的Python代码（import语句或注释）
3. 不要在代码前后添加任何说明文字或标记

代码要求:
1. 使用PyTorch框架实现
2. 代码必须包含 `if __name__ == "__main__":` 入口
3. 所有绘图结果必须保存为PNG文件（如output.png、loss.png等），不要显示弹窗
4. 包含必要的注释和说明
5. 使用标准的机器学习库（torch, numpy, pandas, matplotlib等）
6. 确保代码可以独立运行

性能和时间要求（重要）:
7. 使用小规模数据集进行快速验证（如 CIFAR-10 的前 1000 个样本）
8. 训练轮数不超过 2-3 个 epoch
9. 使用较小的 batch size（如 32 或 64）
10. 使用较小的模型规模（如 ResNet-18 而不是 ResNet-50）
11. 代码执行时间应控制在 3-5 分钟内
12. 添加进度提示，让用户知道代码正在运行

请直接返回纯Python代码（不要用markdown格式）：
"""

        # 添加重试机制（最多3次）
        max_retries = 3
        retry_delay = 1.0  # 秒

        for attempt in range(max_retries):
            try:
                logger.info(f"代码生成尝试 {attempt + 1}/{max_retries}")

                response = await self.llm.ainvoke([{"role": "user", "content": prompt}])

                # 检查response是否有content属性
                if not hasattr(response, 'content'):
                    raise AttributeError("LLM响应对象没有content属性")

                code_content = response.content

                if not code_content or not code_content.strip():
                    raise ValueError("生成的代码内容为空")

                logger.info(f"代码生成成功，生成内容长度: {len(code_content)} 字符")
                return {
                    "code_content": code_content,
                    "execution_status": "pending"
                }

            except Exception as e:
                logger.error(f"代码生成失败 (尝试 {attempt + 1}/{max_retries}): {type(e).__name__}: {str(e)}")

                if attempt < max_retries - 1:
                    logger.info(f"等待 {retry_delay} 秒后重试...")
                    await asyncio.sleep(retry_delay)
                    retry_delay *= 1.5  # 指数退避
                else:
                    logger.error(f"代码生成最终失败，已达最大重试次数 {max_retries}")
                    raise Exception(f"代码生成失败，已重试 {max_retries} 次。最后错误: {str(e)}")

    async def _fix_code(self, state: ScholarState) -> Dict[str, Any]:
        """修复代码错误"""
        current_code = state["code_content"]
        error_logs = state["execution_logs"]
        iteration_count = state.get("iteration_count", 0)

        # 检查是否超过最大重试次数（改为2次）
        max_iterations = 2
        if iteration_count >= max_iterations:
            self._log_action("Coder", f"代码修复失败，已达最大重试次数（{max_iterations}次），任务终止")
            return {
                "error": f"代码修复超过最大重试次数（{max_iterations}次），需要人工介入",
                "execution_status": "failed",
                "should_terminate": True  # 标记任务应该终止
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

代码生成规范（重要）:
1. 直接返回纯Python代码，不要使用markdown代码块标记（不要用```python或```）
2. 代码必须从第一行开始就是有效的Python代码（import语句或注释）
3. 不要在代码前后添加任何说明文字或标记

修复要求:
1. 仔细分析错误原因
2. 仅修改必要的部分，不要改变整体逻辑
3. 确保修复后的代码包含 `if __name__ == "__main__":` 入口
4. 绘图结果仍保存为PNG文件
5. 使用标准的机器学习库

性能优化（如果相关）:
6. 如果是超时错误，减少训练轮数或数据量
7. 如果是内存错误，减小 batch size 或模型规模
8. 如果是依赖错误，使用标准库替代或简化实现

请直接返回修复后的纯Python代码（不要用markdown格式）：
"""

        # 添加重试机制（最多2次，因为已经是一次修复尝试）
        max_retries = 2
        retry_delay = 1.0  # 秒

        for attempt in range(max_retries):
            try:
                # 修正日志：显示正确的迭代次数
                logger.info(f"代码修复尝试 {attempt + 1}/{max_retries}（总第 {iteration_count + 1} 次迭代）")
                self._log_action("Coder", f"正在修复代码（第{iteration_count + 1}次重试）")

                response = await self.llm.ainvoke([{"role": "user", "content": prompt}])

                # 检查response是否有content属性
                if not hasattr(response, 'content'):
                    raise AttributeError("LLM响应对象没有content属性")

                fixed_code = response.content

                if not fixed_code or not fixed_code.strip():
                    raise ValueError("修复的代码内容为空")

                logger.info(f"代码修复成功，修复内容长度: {len(fixed_code)} 字符")
                return {
                    "code_content": fixed_code,
                    "execution_status": "pending"
                }

            except Exception as e:
                logger.error(f"代码修复失败 (尝试 {attempt + 1}/{max_retries}): {type(e).__name__}: {str(e)}")

                if attempt < max_retries - 1:
                    logger.info(f"等待 {retry_delay} 秒后重试...")
                    await asyncio.sleep(retry_delay)
                    retry_delay *= 1.5  # 指数退避
                else:
                    logger.error(f"代码修复最终失败，已达最大重试次数 {max_retries}")
                    raise Exception(f"代码修复失败，已重试 {max_retries} 次。最后错误: {str(e)}")

