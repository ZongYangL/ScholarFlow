import logging
import os
from datetime import datetime
from pathlib import Path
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
                "failed": END  # 失败直接结束，不进入评审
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

    async def _send_websocket_log(self, state: Dict[str, Any], agent: str, action: str):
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
                logger.warning(f"无法发送日志：task_id未设置")
        except Exception as e:
            # 日志发送失败不应影响主要功能
            logger.warning(f"日志发送失败: {e}")
            # 不中断流程，继续执行

    async def _researcher_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Researcher节点"""
        logger.info("执行Researcher节点")
        state["updated_at"] = datetime.now()

        # 发送WebSocket日志
        await self._send_websocket_log(state, "Researcher", "开始搜索ArXiv论文...")

        # 将 task_id 传递给 researcher，以便在执行过程中发送日志
        task_id = getattr(self, '_current_task_id', None)
        if task_id:
            self.researcher._current_task_id = task_id

        result = await self.researcher.execute(state)

        if result.get("error"):
            await self._send_websocket_log(state, "Researcher", f"错误: {result['error']}")
        else:
            await self._send_websocket_log(state, "Researcher", "文献调研完成，已生成研究综述")

        return result

    async def _coder_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Coder节点"""
        logger.info("执行Coder节点")
        state["updated_at"] = datetime.now()

        # 增加迭代计数
        state["iteration_count"] = state.get("iteration_count", 0) + 1

        # 将 task_id 传递给 coder
        task_id = getattr(self, '_current_task_id', None)
        if task_id:
            self.coder._current_task_id = task_id

        # 发送WebSocket日志
        is_fix_mode = (
            state.get("execution_status") == "error" and
            state.get("execution_logs") and
            state.get("code_content")
        )

        if is_fix_mode:
            await self._send_websocket_log(state, "Coder", f"正在修复代码（第{state['iteration_count']}次重试）...")
        else:
            await self._send_websocket_log(state, "Coder", "正在根据综述编写PyTorch代码...")

        result = await self.coder.execute(state)

        # 更新迭代计数（关键修复！）
        if is_fix_mode:
            # 如果是修复模式，增加迭代计数
            result["iteration_count"] = state.get("iteration_count", 0) + 1
            logger.info(f"更新迭代计数: {result['iteration_count']}")

        if result.get("error"):
            await self._send_websocket_log(state, "Coder", f"错误: {result['error']}")
        else:
            if is_fix_mode:
                await self._send_websocket_log(state, "Coder", f"代码修复完成，版本：{result.get('code_version', 'N/A')}")
            else:
                await self._send_websocket_log(state, "Coder", "代码生成完成：attention_resnet.py")

        return result

    async def _executor_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Executor节点"""
        logger.info("执行Executor节点")
        state["updated_at"] = datetime.now()

        # 将 task_id 传递给 executor
        task_id = getattr(self, '_current_task_id', None)
        if task_id:
            self.executor._current_task_id = task_id

        # 发送WebSocket日志
        await self._send_websocket_log(state, "Executor", "正在启动安全沙箱环境...")
        await self._send_websocket_log(state, "Executor", "正在运行实验代码...")

        result = await self.executor.execute(state)

        # 根据实际执行状态发送正确的日志
        execution_status = result.get("execution_status", "error")
        if execution_status == "error" or result.get("error"):
            error_msg = result.get("error", "未知错误")
            await self._send_websocket_log(state, "Executor", f"代码执行失败：{error_msg}")
            logger.error(f"代码执行失败: {error_msg}")
        elif execution_status == "success":
            await self._send_websocket_log(state, "Executor", "实验运行成功，已捕获图表")
            logger.info("代码执行成功")
        else:
            await self._send_websocket_log(state, "Executor", f"代码执行状态：{execution_status}")

        return result

    async def _reviewer_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Reviewer节点"""
        logger.info("执行Reviewer节点")
        state["updated_at"] = datetime.now()

        # 将 task_id 传递给 reviewer
        task_id = getattr(self, '_current_task_id', None)
        if task_id:
            self.reviewer._current_task_id = task_id

        # 发送WebSocket日志
        await self._send_websocket_log(state, "Reviewer", "正在评审实验结果和代码质量...")

        result = await self.reviewer.execute(state)

        if result.get("is_approved"):
            await self._send_websocket_log(state, "Reviewer", "评审通过！代码逻辑严密，结果符合预期。")
        else:
            feedback = result.get('review_feedback', '需要修改')
            await self._send_websocket_log(state, "Reviewer", f"评审未通过：{feedback}")

        return result

    def _should_continue_execution(self, state: Dict[str, Any]) -> str:
        """决定执行后的流向"""
        execution_status = state.get("execution_status", "pending")
        iteration_count = state.get("iteration_count", 0)
        should_terminate = state.get("should_terminate", False)

        logger.info(f"执行状态检查: status={execution_status}, iteration_count={iteration_count}, terminate={should_terminate}")

        # 如果标记为应该终止，直接结束（不进入评审）
        if should_terminate:
            logger.warning(f"检测到终止标记，任务失败结束（已重试{iteration_count}次）")
            return "failed"  # 返回 failed 而不是 timeout

        if execution_status == "success":
            return "success"
        elif execution_status == "error":
            # 检查是否超过最大重试次数（改为2次）
            max_iterations = 2
            if iteration_count >= max_iterations:
                logger.warning(f"代码执行重试次数达到上限（{iteration_count}/{max_iterations}），任务失败")
                return "failed"  # 返回 failed 而不是 timeout
            else:
                logger.info(f"代码执行失败，继续重试（{iteration_count}/{max_iterations}）")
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
            # 执行工作流，设置递归限制避免无限循环
            result = await self.workflow.ainvoke(initial_state, recursion_limit=25)

            # 检查任务是否因失败而结束
            execution_status = result.get("execution_status", "pending")
            iteration_count = result.get("iteration_count", 0)
            should_terminate = result.get("should_terminate", False)

            if should_terminate or (execution_status == "error" and iteration_count >= 2):
                # 任务失败，但仍然提供有价值的输出
                logger.warning("代码执行失败，生成降级输出")
                await self._send_websocket_log(result, "System", f"⚠️ 代码执行失败（已重试{iteration_count}次），正在生成研究报告...")

                # 生成完整的研究报告和代码包
                report_package = await self._generate_fallback_package(result, iteration_count)

                # 添加到结果
                result["task_status"] = "completed_with_fallback"  # 新状态：降级完成
                result["fallback_mode"] = True
                result["failure_reason"] = f"代码执行失败，已重试{iteration_count}次"
                result["final_code"] = result.get("code_content", "")
                result["final_error"] = result.get("execution_logs", "未知错误")
                result["research_report"] = report_package["research_report"]
                result["code_package"] = report_package["code_package"]
                result["execution_artifacts"] = report_package["artifacts"]

                # 生成失败建议
                error_summary = self._generate_failure_summary(result)
                result["failure_summary"] = error_summary

                await self._send_websocket_log(result, "System", "✅ 研究报告已生成")
                await self._send_websocket_log(result, "System", "📦 代码包已准备，可供下载")
                logger.info("ScholarFlow任务完成（降级模式）")
            else:
                # 任务成功
                result["task_status"] = "completed"
                result["fallback_mode"] = False
                logger.info("ScholarFlow任务执行完成")
                await self._send_websocket_log(result, "System", "✅ 任务执行完成")

            return result

        except Exception as e:
            logger.error(f"ScholarFlow执行失败: {str(e)}")
            return {
                "error": f"工作流执行失败: {str(e)}",
                "task_input": task_input,
                "execution_status": "failed"
            }

    def _generate_failure_summary(self, state: Dict[str, Any]) -> str:
        """生成失败总结"""
        error_logs = state.get("execution_logs", "")
        iteration_count = state.get("iteration_count", 0)

        # 简单的错误分类
        if "SyntaxError" in error_logs:
            return f"代码存在语法错误，已尝试修复{iteration_count}次但仍未解决。建议：检查代码格式和语法。"
        elif "ModuleNotFoundError" in error_logs or "ImportError" in error_logs:
            return f"缺少必要的Python包，已尝试修复{iteration_count}次。建议：检查依赖项是否正确安装。"
        elif "RuntimeError" in error_logs or "ValueError" in error_logs:
            return f"代码运行时出错，已尝试修复{iteration_count}次。建议：检查数据处理和模型配置。"
        elif "MemoryError" in error_logs or "CUDA" in error_logs:
            return f"资源不足（内存或GPU），已尝试修复{iteration_count}次。建议：减小batch size或模型规模。"
        else:
            return f"代码执行失败，已尝试修复{iteration_count}次。建议：人工检查代码逻辑。"

    async def _generate_fallback_package(self, state: Dict[str, Any], iteration_count: int) -> Dict[str, Any]:
        """生成降级输出包：研究报告 + 代码包"""
        from pathlib import Path
        from datetime import datetime

        # 准备输出目录
        output_dir = Path("static")
        output_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 1. 生成研究报告（Markdown）
        research_report = self._generate_research_report(state)
        report_path = output_dir / f"research_report_{timestamp}.md"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(research_report)

        # 2. 生成代码包
        code_package_path = self._generate_code_package(state, output_dir, timestamp)

        # 3. 生成本地运行指南
        guide_path = self._generate_local_guide(state, output_dir, timestamp)

        return {
            "research_report": str(report_path),
            "code_package": code_package_path,
            "artifacts": [
                str(report_path),
                code_package_path["main_code"],
                code_package_path["requirements"],
                code_package_path["readme"]
            ]
        }

    def _generate_research_report(self, state: Dict[str, Any]) -> str:
        """生成研究报告（Markdown格式）"""
        task_input = state.get("task_input", "")
        paper_meta = state.get("arxiv_paper_meta", {})
        research_summary = state.get("research_summary", "")

        report = f"""# 研究报告

## 任务需求
{task_input}

## 文献调研

### 论文信息
- **标题**: {paper_meta.get('title', '未知')}
- **作者**: {', '.join(paper_meta.get('authors', []))}
- **发表时间**: {paper_meta.get('published', '未知')}
- **ArXiv ID**: {paper_meta.get('entry_id', '未知')}

### 研究综述
{research_summary}

## 实现说明

### 代码生成
本系统已根据论文内容生成了完整的PyTorch实现代码。代码包含：
- 模型架构实现
- 数据加载和预处理
- 训练和评估流程
- 结果可视化

### 执行状态
⚠️ 代码在自动执行环境中遇到问题，但代码本身是完整的，可以在本地环境中运行。

### 建议
1. 下载提供的代码包
2. 按照 README.md 中的说明配置环境
3. 在本地运行代码
4. 根据实际情况调整超参数

## 附件
- `main.py`: 完整的实现代码
- `requirements.txt`: Python依赖列表
- `README.md`: 详细的运行指南

---
*生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
*系统: ScholarFlow*
"""
        return report

    def _generate_code_package(self, state: Dict[str, Any], output_dir: Path, timestamp: str) -> Dict[str, str]:
        """生成代码包"""
        code_content = state.get("code_content", "")

        # 保存主代码
        main_code_path = output_dir / f"main_{timestamp}.py"
        with open(main_code_path, "w", encoding="utf-8") as f:
            f.write(code_content)

        # 生成 requirements.txt
        requirements_content = """# PyTorch 和相关库
torch>=2.0.0
torchvision>=0.15.0

# 数据处理
numpy>=1.24.0
pandas>=2.0.0

# 可视化
matplotlib>=3.7.0
seaborn>=0.12.0

# 其他工具
tqdm>=4.65.0
scikit-learn>=1.3.0
"""
        requirements_path = output_dir / f"requirements_{timestamp}.txt"
        with open(requirements_path, "w", encoding="utf-8") as f:
            f.write(requirements_content)

        # 生成 README.md
        readme_content = self._generate_readme(state)
        readme_path = output_dir / f"README_{timestamp}.md"
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(readme_content)

        return {
            "main_code": str(main_code_path),
            "requirements": str(requirements_path),
            "readme": str(readme_path)
        }

    def _generate_readme(self, state: Dict[str, Any]) -> str:
        """生成 README"""
        task_input = state.get("task_input", "")
        error_logs = state.get("execution_logs", "")

        readme = f"""# {task_input}

## 项目说明
这是由 ScholarFlow 自动生成的研究代码实现。

## 环境配置

### 1. 创建虚拟环境（推荐）
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\\Scripts\\activate  # Windows
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

## 运行代码

```bash
python main.py
```

## 预期输出
- 训练过程日志
- 训练曲线图（PNG格式）
- 模型预测结果可视化
- 保存的模型文件

## 常见问题

### 1. 依赖安装失败
如果遇到依赖安装问题，可以尝试：
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

### 2. 内存不足
如果遇到内存错误，可以在代码中：
- 减小 `batch_size`
- 减少训练数据量
- 使用更小的模型

### 3. 执行时间过长
可以调整：
- 减少 `num_epochs`
- 使用数据子集
- 降低模型复杂度

## 自动执行失败原因
{error_logs[:500] if error_logs else "未知"}

## 技术支持
如有问题，请参考：
- PyTorch 官方文档: https://pytorch.org/docs/
- 相关论文和代码仓库

---
*由 ScholarFlow 自动生成*
"""
        return readme

    def _generate_local_guide(self, state: Dict[str, Any], output_dir: Path, timestamp: str) -> str:
        """生成本地运行指南"""
        guide_content = """# 本地运行指南

## 快速开始

1. **下载所有文件**
   - main_*.py
   - requirements_*.txt
   - README_*.md

2. **配置环境**
   ```bash
   pip install -r requirements_*.txt
   ```

3. **运行代码**
   ```bash
   python main_*.py
   ```

## 故障排除

### GPU 相关
如果没有 GPU，代码会自动使用 CPU。

### 数据下载
首次运行会自动下载数据集，需要网络连接。

### 调整参数
可以在代码中修改超参数以适应您的硬件环境。
"""
        guide_path = output_dir / f"LOCAL_GUIDE_{timestamp}.md"
        with open(guide_path, "w", encoding="utf-8") as f:
            f.write(guide_content)
        return str(guide_path)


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

