import asyncio
import logging
import os
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.app.services.llm_factory import LLMFactory
from backend.app.services.workflow import get_scholar_flow

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="ScholarFlow API",
    description="基于多智能体协作的科研全流程智能辅助系统",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

# 存储任务状态（生产环境应该使用数据库）
tasks: Dict[str, Dict[str, Any]] = {}
websocket_connections: Dict[str, WebSocket] = {}

# 请求模型
class TaskRequest(BaseModel):
    task_input: str
    model: Optional[str] = None  # 如果为None，使用环境变量中的默认模型
    dry_run: bool = False        # 是否为模拟运行模式


class TaskResponse(BaseModel):
    task_id: str
    status: str
    message: str


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    progress: Dict[str, Any]
    result: Optional[Dict[str, Any]] = None


# WebSocket连接管理
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, task_id: str):
        await websocket.accept()
        self.active_connections[task_id] = websocket
        logger.info(f"WebSocket连接建立: {task_id}")

    def disconnect(self, task_id: str):
        if task_id in self.active_connections:
            del self.active_connections[task_id]
            logger.info(f"WebSocket连接断开: {task_id}")

    async def send_message(self, task_id: str, message: Dict[str, Any]):
        if task_id in self.active_connections:
            try:
                logger.info(f"通过WebSocket发送消息到 {task_id}: {message}")
                await self.active_connections[task_id].send_json(message)
                logger.info(f"消息发送成功")
            except Exception as e:
                logger.error(f"发送WebSocket消息失败: {str(e)}")
                self.disconnect(task_id)
        else:
            logger.warning(f"任务 {task_id} 没有活跃的WebSocket连接")

manager = ConnectionManager()


async def log_to_websocket(task_id: str, agent: str, action: str, data: Any = None):
    """发送日志到WebSocket"""
    message = {
        "timestamp": datetime.now().isoformat(),
        "agent": agent,
        "action": action,
        "data": data,
        "type": "log"
    }
    await manager.send_message(task_id, message)


async def run_mock_task(task_id: str, task_request: TaskRequest):
    """模拟执行ScholarFlow任务，用于验证前后端交互"""
    try:
        tasks[task_id]["status"] = "running"

        # 等待一秒，确保前端 WebSocket 已连接
        await asyncio.sleep(1)

        await log_to_websocket(task_id, "system", "🚀 [测试模式] 任务开始执行")
        await asyncio.sleep(1)

        # 1. 模拟 Researcher
        await log_to_websocket(task_id, "Researcher", "🔍 正在搜索 ArXiv 论文...")
        await asyncio.sleep(2)
        await log_to_websocket(task_id, "Researcher", "📚 找到 3 篇相关论文，正在解析 PDF...")
        await asyncio.sleep(2)
        await log_to_websocket(task_id, "Researcher", "✅ 文献调研完成，已生成研究综述。")

        # 2. 模拟 Coder
        await log_to_websocket(task_id, "Coder", "💻 正在根据综述编写 PyTorch 代码...")
        await asyncio.sleep(3)
        await log_to_websocket(task_id, "Coder", "✅ 代码生成完成：resnet_attention.py")

        # 3. 模拟 Executor
        await log_to_websocket(task_id, "Executor", "⚙️ 正在启动安全沙箱环境...")
        await asyncio.sleep(1)
        await log_to_websocket(task_id, "Executor", "🏃 正在运行实验代码...")
        await asyncio.sleep(3)
        await log_to_websocket(task_id, "Executor", "📊 实验运行成功，已捕获 2 张图表。")

        # 4. 模拟 Reviewer
        await log_to_websocket(task_id, "Reviewer", "🧐 正在评审实验结果和代码质量...")
        await asyncio.sleep(2)
        await log_to_websocket(task_id, "Reviewer", "🌟 评审通过！代码逻辑严密，结果符合预期。")

        # 更新任务状态为完成
        tasks[task_id]["status"] = "completed"
        tasks[task_id]["result"] = {
            "research_summary": "这是一个模拟的研究综述内容。",
            "execution_artifacts": ["mock_plot_1.png", "mock_plot_2.png"]
        }
        tasks[task_id]["completed_at"] = datetime.now()

        await log_to_websocket(task_id, "system", "🏁 任务执行完成")

        # 显式发送状态更新消息，通知前端切换右侧面板
        status_message = {
            "type": "status",
            "task_id": task_id,
            "status": "completed",
            "result": tasks[task_id]["result"]
        }
        logger.info(f"发送状态更新消息: {status_message}")
        await manager.send_message(task_id, status_message)

    except Exception as e:
        logger.error(f"模拟任务执行失败 [{task_id}]: {str(e)}")
        tasks[task_id]["status"] = "failed"
        await log_to_websocket(task_id, "system", f"❌ 模拟任务失败: {str(e)}")


async def run_scholar_flow_task(task_id: str, task_request: TaskRequest):
    """后台执行ScholarFlow任务"""
    try:
        # 确定使用的模型
        model = task_request.model or os.getenv("DEFAULT_LLM_MODEL", "gpt-3.5-turbo")

        # 检查模型是否可用
        if not LLMFactory.is_model_available(model):
            raise ValueError(f"模型 {model} 不可用，请检查相应的API密钥")

        # 初始化工作流
        scholar_flow = get_scholar_flow(model)

        # 更新任务状态
        tasks[task_id]["status"] = "running"
        await log_to_websocket(task_id, "system", "任务开始执行")

        # 执行工作流
        result = await scholar_flow.run(task_request.task_input)

        # 更新任务状态
        tasks[task_id]["status"] = "completed"
        tasks[task_id]["result"] = result
        tasks[task_id]["completed_at"] = datetime.now()

        await log_to_websocket(task_id, "system", "任务执行完成")

        # 显式发送状态更新消息
        await manager.send_message(task_id, {
            "type": "status",
            "task_id": task_id,
            "status": "completed",
            "result": result
        })

    except Exception as e:
        logger.error(f"任务执行失败 [{task_id}]: {str(e)}")

        # 更新任务状态
        tasks[task_id]["status"] = "failed"
        tasks[task_id]["error"] = str(e)
        tasks[task_id]["completed_at"] = datetime.now()

        await log_to_websocket(task_id, "system", "任务执行失败")

        # 显式发送状态更新消息
        await manager.send_message(task_id, {
            "type": "status",
            "task_id": task_id,
            "status": "failed",
            "error": str(e)
        })


# API端点
@app.post("/api/task/create", response_model=TaskResponse)
async def create_task(task_request: TaskRequest, background_tasks: BackgroundTasks):
    """创建新任务"""
    task_id = str(uuid.uuid4())

    # 创建任务记录
    tasks[task_id] = {
        "task_id": task_id,
        "task_input": task_request.task_input,
        "status": "pending",
        "progress": {},
        "created_at": datetime.now(),
        "model": task_request.model
    }

    # 在后台执行任务
    if task_request.dry_run:
        background_tasks.add_task(run_mock_task, task_id, task_request)
    else:
        background_tasks.add_task(run_scholar_flow_task, task_id, task_request)

    return TaskResponse(
        task_id=task_id,
        status="pending",
        message="任务已创建，正在处理中"
    )


@app.get("/api/task/{task_id}/status", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """获取任务状态"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="任务不存在")

    task = tasks[task_id]
    return TaskStatusResponse(
        task_id=task_id,
        status=task["status"],
        progress=task.get("progress", {}),
        result=task.get("result")
    )


@app.get("/api/models")
async def get_supported_models():
    """获取所有支持的模型列表"""
    try:
        models = LLMFactory.get_supported_models()

        # 添加可用性信息
        result = {}
        for provider, model_list in models.items():
            result[provider] = {
                "models": model_list,
                "available": all(LLMFactory.is_model_available(model) for model in model_list)
            }

        return {
            "providers": result,
            "default": os.getenv("DEFAULT_LLM_MODEL", "gpt-3.5-turbo")
        }
    except Exception as e:
        logger.error(f"获取模型列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取模型列表失败")


@app.get("/api/tasks", response_model=List[TaskStatusResponse])
async def list_tasks():
    """获取所有任务列表"""
    task_list = []
    for task_id, task in tasks.items():
        task_list.append(TaskStatusResponse(
            task_id=task_id,
            status=task["status"],
            progress=task.get("progress", {}),
            result=task.get("result")
        ))
    return task_list


@app.delete("/api/task/{task_id}")
async def delete_task(task_id: str):
    """删除任务"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="任务不存在")

    # 断开WebSocket连接
    manager.disconnect(task_id)

    # 删除任务
    del tasks[task_id]

    return {"message": "任务已删除"}


@app.get("/api/task/{task_id}/artifacts")
async def get_task_artifacts(task_id: str):
    """获取任务生成的文件"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="任务不存在")

    task = tasks[task_id]
    result = task.get("result")

    if not result:
        raise HTTPException(status_code=404, detail="任务尚未完成")

    artifacts = result.get("execution_artifacts", [])
    return {
        "task_id": task_id,
        "artifacts": [
            {
                "filename": os.path.basename(artifact),
                "url": f"/static/{os.path.basename(artifact)}",
                "path": artifact
            }
            for artifact in artifacts
        ]
    }


# WebSocket端点
@app.websocket("/ws/logs/{task_id}")
async def websocket_endpoint(websocket: WebSocket, task_id: str):
    """WebSocket实时日志推送"""
    await manager.connect(websocket, task_id)

    try:
        # 发送初始状态
        if task_id in tasks:
            await websocket.send_json({
                "type": "status",
                "task_id": task_id,
                "status": tasks[task_id]["status"],
                "progress": tasks[task_id].get("progress", {})
            })

        # 保持连接
        while True:
            try:
                # 等待客户端消息（心跳包）
                data = await websocket.receive_text()
                # 可以处理心跳包或其他客户端消息
            except WebSocketDisconnect:
                break

    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(task_id)


# 健康检查
@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }


# 根路径
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "ScholarFlow API",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

