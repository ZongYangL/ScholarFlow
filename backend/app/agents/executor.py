import logging
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, Any

from backend.app.models.state import ScholarState, ExecutionResult
from .base import BaseAgent

logger = logging.getLogger(__name__)


class ExecutorAgent(BaseAgent):
    """代码执行器智能体"""

    def __init__(self, llm=None, timeout=300):  # 增加到 5 分钟
        super().__init__(llm)
        self.timeout = timeout
        self.temp_dir = Path("temp")
        self.static_dir = Path("static")

        # 获取当前虚拟环境的 Python 解释器路径
        self.python_executable = sys.executable
        logger.info(f"使用 Python 解释器: {self.python_executable}")

        # 确保目录存在
        self.temp_dir.mkdir(exist_ok=True)
        self.static_dir.mkdir(exist_ok=True)

    async def execute(self, state: ScholarState) -> Dict[str, Any]:
        """执行代码任务"""
        self._log_action("Executor", "开始执行代码")

        try:
            code_content = state["code_content"]
            if not code_content:
                return {
                    "error": "没有可执行的代码",
                    "execution_status": "error"
                }

            # 执行代码
            execution_result = await self._run_code(code_content)

            # 更新状态
            result = {
                "execution_status": "success" if execution_result["success"] else "error",
                "execution_logs": self._format_logs(execution_result),
                "execution_artifacts": execution_result["artifacts"],
                "current_agent": "Executor"
            }

            # 记录错误历史
            if not execution_result["success"]:
                error_history = state.get("error_history", [])
                error_history.append(execution_result["stderr"])
                result["error_history"] = error_history

            self._log_action("Executor", f"代码执行{'成功' if execution_result['success'] else '失败'}")
            return result

        except Exception as e:
            logger.error(f"Executor执行失败: {str(e)}")
            return {
                "error": f"代码执行失败: {str(e)}",
                "execution_status": "error",
                "current_agent": "Executor"
            }

    async def _run_code(self, code_content: str) -> ExecutionResult:
        """在子进程中执行代码"""
        # 创建临时Python文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, dir=self.temp_dir) as f:
            f.write(code_content)
            temp_file_path = f.name

        try:
            # 使用虚拟环境的 Python 执行代码
            logger.info(f"执行代码: {self.python_executable} {temp_file_path}")
            logger.info(f"工作目录: {self.temp_dir}")
            logger.info(f"超时限制: {self.timeout} 秒")

            result = subprocess.run(
                [self.python_executable, temp_file_path],  # 使用虚拟环境的 Python
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=self.temp_dir  # 设置工作目录
            )

            logger.info(f"代码执行完成，返回码: {result.returncode}")

            # 收集生成的文件
            artifacts = self._collect_artifacts()

            return {
                "return_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "artifacts": artifacts,
                "execution_time": 0.0,  # 可以添加时间测量
                "success": result.returncode == 0
            }

        except subprocess.TimeoutExpired:
            return {
                "return_code": -1,
                "stdout": "",
                "stderr": f"代码执行超时（超过{self.timeout}秒）",
                "artifacts": [],
                "execution_time": self.timeout,
                "success": False
            }

        except Exception as e:
            return {
                "return_code": -1,
                "stdout": "",
                "stderr": f"执行异常: {str(e)}",
                "artifacts": [],
                "execution_time": 0.0,
                "success": False
            }

        finally:
            # 清理临时文件
            try:
                os.unlink(temp_file_path)
            except:
                pass

    def _collect_artifacts(self) -> list:
        """收集生成的文件（图片等）"""
        artifacts = []

        # 查找生成的图片文件
        for file_path in self.temp_dir.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in ['.png', '.jpg', '.jpeg', '.gif']:
                # 移动到static目录
                dest_path = self.static_dir / file_path.name
                shutil.move(str(file_path), str(dest_path))
                artifacts.append(str(dest_path))

        return artifacts

    def _format_logs(self, execution_result: ExecutionResult) -> str:
        """格式化执行日志"""
        logs = []

        if execution_result["stdout"]:
            logs.append("标准输出:")
            logs.append(execution_result["stdout"])

        if execution_result["stderr"]:
            logs.append("标准错误:")
            logs.append(execution_result["stderr"])

        if execution_result["return_code"] != 0:
            logs.append(f"返回码: {execution_result['return_code']}")

        return "\n".join(logs)

