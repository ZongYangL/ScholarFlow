import asyncio
import json
import logging
import os
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional, AsyncGenerator

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.app.services.llm_factory import LLMFactory
from backend.app.services.workflow import get_scholar_flow

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,  # 改为 DEBUG 级别以查看更多信息
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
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

# SSE 消息队列：每个任务一个队列
task_queues: Dict[str, asyncio.Queue] = {}
# 队列访问锁，防止竞态条件
task_queues_lock = asyncio.Lock()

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
    fallback_mode: bool = False
    research_report: Optional[str] = None
    code_package: Optional[Dict[str, str]] = None
    failure_reason: Optional[str] = None
    failure_summary: Optional[str] = None
    final_code: Optional[str] = None
    final_error: Optional[str] = None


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
        # 添加调试日志
        logger.debug(f"尝试发送消息，当前活跃连接: {list(self.active_connections.keys())}")

        if task_id in self.active_connections:
            try:
                logger.info(f"通过WebSocket发送消息到 {task_id}: {message}")
                await self.active_connections[task_id].send_json(message)
                logger.info(f"消息发送成功")
            except Exception as e:
                logger.error(f"发送WebSocket消息失败: {str(e)}")
                self.disconnect(task_id)
                # 保存消息到任务状态，供前端重新连接时获取
                self._save_message_to_task(task_id, message)
        else:
            logger.warning(f"任务 {task_id} 没有活跃的WebSocket连接，保存消息到任务状态")
            logger.warning(f"当前活跃的连接列表: {list(self.active_connections.keys())}")
            self._save_message_to_task(task_id, message)

    def _save_message_to_task(self, task_id: str, message: Dict[str, Any]):
        """保存消息到任务状态，供前端重新连接时获取"""
        if task_id in tasks:
            if "websocket_messages" not in tasks[task_id]:
                tasks[task_id]["websocket_messages"] = []
            tasks[task_id]["websocket_messages"].append(message)

manager = ConnectionManager()


async def log_to_websocket(task_id: str, agent: str, action: str, data: Any = None):
    """发送日志到WebSocket（保留兼容性）"""
    message = {
        "timestamp": datetime.now().isoformat(),
        "agent": agent,
        "action": action,
        "data": data,
        "type": "log"
    }
    await manager.send_message(task_id, message)


async def send_log_sse(task_id: str, agent: str, action: str, data: Any = None):
    """通过 SSE 发送日志（新方法）"""
    # 调试：打印当前所有队列
    logger.debug(f"send_log_sse 被调用: task_id={task_id}, 当前队列列表: {list(task_queues.keys())}")

    # 检查队列是否存在
    if task_id not in task_queues:
        logger.error(f"send_log_sse: 任务 {task_id} 的队列不存在，消息将丢失")
        logger.error(f"当前存在的队列: {list(task_queues.keys())}")
        return

    message = {
        "timestamp": datetime.now().isoformat(),
        "agent": agent,
        "action": action,
        "data": data,
        "type": "log"
    }
    try:
        await task_queues[task_id].put(message)
        logger.debug(f"SSE 日志已加入队列: [{agent}] {action}")
    except Exception as e:
        logger.error(f"SSE 日志发送失败: {str(e)}")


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
    """后台执行ScholarFlow任务（使用 SSE）"""
    try:
        # 创建 SSE 消息队列（如果不存在）
        if task_id not in task_queues:
            task_queues[task_id] = asyncio.Queue()
            logger.info(f"为任务 {task_id} 创建 SSE 队列")

        # 等待 SSE 连接建立（最多等待 2 秒）
        max_wait = 20  # 最多等待 2 秒（20 * 0.1）
        wait_count = 0
        logger.info(f"等待任务 {task_id} 的 SSE 连接建立...")

        # 检查是否有 SSE 连接正在监听这个队列
        # 通过检查队列是否被访问来判断
        while wait_count < max_wait:
            # 如果队列已经有消费者（SSE 连接），就继续
            # 这里我们简单地等待一小段时间
            await asyncio.sleep(0.1)
            wait_count += 1
            # 简单策略：等待 0.5 秒后继续
            if wait_count >= 5:
                break

        logger.info(f"任务 {task_id} 开始执行（等待了 {wait_count * 0.1} 秒）")

        # 确定使用的模型
        model = task_request.model or os.getenv("DEFAULT_LLM_MODEL", "gpt-3.5-turbo")

        # 检查模型是否可用
        if not LLMFactory.is_model_available(model):
            raise ValueError(f"模型 {model} 不可用，请检查相应的API密钥")

        # 初始化工作流
        scholar_flow = get_scholar_flow(model)

        # 设置task_id到工作流实例，用于日志发送
        scholar_flow._current_task_id = task_id

        # 更新任务状态
        tasks[task_id]["status"] = "running"
        await send_log_sse(task_id, "system", "任务开始执行")

        # 执行工作流
        result = await scholar_flow.run(task_request.task_input)

        # 检查任务是成功还是失败
        task_status = result.get("task_status", "completed")

        # 更新任务状态
        tasks[task_id]["status"] = task_status
        tasks[task_id]["result"] = result
        tasks[task_id]["completed_at"] = datetime.now()

        # 如果失败，保存失败信息
        if task_status == "failed":
            tasks[task_id]["failure_reason"] = result.get("failure_reason")
            tasks[task_id]["failure_summary"] = result.get("failure_summary")
            tasks[task_id]["final_code"] = result.get("final_code")
            tasks[task_id]["final_error"] = result.get("final_error")
            logger.warning(f"任务失败: {task_id}, 原因: {result.get('failure_reason')}")
        else:
            logger.info(f"任务完成: {task_id}")

        # 注意：不在这里发送日志，因为 workflow.run() 已经发送了

        # 发送最终状态消息（携带完整信息）
        if task_id in task_queues:
            status_message = {
                "type": "status",
                "task_id": task_id,
                "status": task_status,
                "timestamp": datetime.now().isoformat()
            }

            # 如果失败，添加失败信息
            if task_status == "failed":
                status_message.update({
                    "failure_reason": result.get("failure_reason"),
                    "failure_summary": result.get("failure_summary"),
                    "final_code": result.get("final_code"),
                    "final_error": result.get("final_error")
                })

            await task_queues[task_id].put(status_message)

        # 发送结束标记（携带最终状态）
        if task_id in task_queues:
            await task_queues[task_id].put({
                "type": "end",
                "task_id": task_id,
                "final_status": task_status,
                "timestamp": datetime.now().isoformat()
            })
            # 等待一小段时间确保消息被发送
            await asyncio.sleep(0.5)
            # 清理队列
            del task_queues[task_id]
            logger.info(f"任务结束，清理队列: {task_id}, 最终状态: {task_status}")

    except Exception as e:
        logger.error(f"任务执行失败 [{task_id}]: {str(e)}")

        # 更新任务状态
        tasks[task_id]["status"] = "failed"
        tasks[task_id]["error"] = str(e)
        tasks[task_id]["completed_at"] = datetime.now()

        await send_log_sse(task_id, "system", f"任务执行失败: {str(e)}")

        # 发送状态更新消息
        if task_id in task_queues:
            await task_queues[task_id].put({
                "type": "status",
                "task_id": task_id,
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })

        # 发送结束标记
        if task_id in task_queues:
            await task_queues[task_id].put({"type": "end"})
            # 等待一小段时间确保消息被发送
            await asyncio.sleep(0.5)
            # 清理队列
            del task_queues[task_id]
            logger.info(f"任务失败，清理队列: {task_id}")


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
    result = task.get("result", {})

    # 构建响应，包含降级模式的字段
    response_data = {
        "task_id": task_id,
        "status": task["status"],
        "progress": task.get("progress", {}),
        "result": result,
        "fallback_mode": result.get("fallback_mode", False) if result else False,
        "research_report": result.get("research_report") if result else None,
        "code_package": result.get("code_package") if result else None,
        "failure_reason": task.get("failure_reason"),
        "failure_summary": task.get("failure_summary"),
        "final_code": task.get("final_code"),
        "final_error": task.get("final_error")
    }

    return TaskStatusResponse(**response_data)


@app.get("/api/task/{task_id}/messages")
async def get_task_messages(task_id: str):
    """获取任务的WebSocket消息历史"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="任务不存在")

    task = tasks[task_id]
    messages = task.get("websocket_messages", [])

    return {
        "task_id": task_id,
        "messages": messages,
        "count": len(messages)
    }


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


# SSE 端点（新）
@app.get("/api/task/{task_id}/stream")
async def stream_task_logs(task_id: str):
    """SSE 端点：实时推送任务日志"""

    async def event_generator() -> AsyncGenerator[str, None]:
        """生成 SSE 事件流"""
        # 为这个任务创建队列（如果不存在）
        if task_id not in task_queues:
            task_queues[task_id] = asyncio.Queue()
            logger.info(f"SSE 端点为任务 {task_id} 创建队列")

        queue = task_queues[task_id]
        logger.info(f"SSE 连接建立: {task_id}，队列已就绪")

        try:
            # 发送初始连接消息
            initial_message = {
                "type": "connected",
                "task_id": task_id,
                "timestamp": datetime.now().isoformat()
            }
            yield f"data: {json.dumps(initial_message)}\n\n"

            # 如果任务已存在，发送初始状态
            if task_id in tasks:
                status_message = {
                    "type": "status",
                    "task_id": task_id,
                    "status": tasks[task_id]["status"],
                    "timestamp": datetime.now().isoformat()
                }
                yield f"data: {json.dumps(status_message)}\n\n"

            # 持续推送消息
            message_count = 0
            while True:
                try:
                    # 从队列获取消息，设置超时避免无限等待
                    logger.debug(f"SSE 等待队列消息: {task_id}, 当前队列大小: {queue.qsize()}")
                    message = await asyncio.wait_for(queue.get(), timeout=30.0)
                    message_count += 1
                    logger.info(f"SSE 收到消息 #{message_count}: {task_id}, type={message.get('type')}, agent={message.get('agent')}")

                    # 如果是结束消息，发送后退出
                    if message.get('type') == 'end':
                        yield f"data: {json.dumps(message)}\n\n"
                        logger.info(f"SSE 任务结束: {task_id}, 共发送 {message_count} 条消息")
                        break

                    # 发送消息
                    yield f"data: {json.dumps(message)}\n\n"
                    logger.debug(f"SSE 消息已发送: {task_id}, #{message_count}")

                except asyncio.TimeoutError:
                    # 发送心跳包，保持连接
                    logger.debug(f"SSE 超时，发送心跳: {task_id}")
                    heartbeat = {
                        "type": "heartbeat",
                        "timestamp": datetime.now().isoformat()
                    }
                    yield f"data: {json.dumps(heartbeat)}\n\n"

        except asyncio.CancelledError:
            logger.info(f"SSE 客户端断开连接: {task_id}")
        except Exception as e:
            logger.error(f"SSE 连接异常: {task_id}, 错误: {str(e)}")
            import traceback
            logger.error(f"SSE 异常堆栈: {traceback.format_exc()}")
        finally:
            # 不要立即删除队列，因为任务可能还在执行
            # 队列会在任务完成时被清理
            logger.info(f"SSE 连接关闭: {task_id}，保留队列供任务继续使用")

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # 禁用 nginx 缓冲
            "Access-Control-Allow-Origin": "*",  # CORS
        }
    )


# WebSocket端点（保留兼容性，后续可删除）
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

            # 发送缓存的消息（如果前端重新连接）
            if "websocket_messages" in tasks[task_id]:
                cached_messages = tasks[task_id]["websocket_messages"]
                logger.info(f"发送 {len(cached_messages)} 条缓存消息给重新连接的前端")
                for message in cached_messages:
                    try:
                        await websocket.send_json(message)
                    except Exception as e:
                        logger.error(f"发送缓存消息失败: {str(e)}")
                        break
                # 清空缓存的消息
                tasks[task_id]["websocket_messages"] = []

        # 保持连接 - 使用非阻塞方式，避免阻塞消息发送
        try:
            while True:
                # 使用超时避免无限阻塞
                try:
                    data = await asyncio.wait_for(websocket.receive_text(), timeout=1.0)
                    # 处理心跳包
                    if data == "ping":
                        await websocket.send_text("pong")
                except asyncio.TimeoutError:
                    # 超时是正常的，继续循环
                    continue
                except WebSocketDisconnect:
                    logger.info(f"WebSocket客户端主动断开连接: {task_id}")
                    break
        except Exception as e:
            logger.error(f"WebSocket连接异常: {task_id}, 错误: {str(e)}")

    except WebSocketDisconnect:
        logger.info(f"WebSocket连接断开: {task_id}")
    except Exception as e:
        logger.error(f"WebSocket端点异常: {task_id}, 错误: {str(e)}")
    finally:
        manager.disconnect(task_id)
        logger.debug(f"WebSocket连接清理完成: {task_id}")


# 健康检查
@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }


@app.get("/api/download/{file_path:path}")
async def download_file(file_path: str):
    """下载文件（强制下载而不是在浏览器中打开）"""
    from pathlib import Path

    # 安全检查：确保文件在 static 目录下
    if not file_path.startswith("static/"):
        raise HTTPException(status_code=400, detail="无效的文件路径")

    full_path = Path(file_path)
    if not full_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")

    # 获取文件名
    filename = full_path.name

    # 返回文件，设置 Content-Disposition 为 attachment 强制下载
    return FileResponse(
        path=str(full_path),
        filename=filename,
        media_type='application/octet-stream',
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )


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

