# ScholarFlow Backend

基于多智能体协作与代码沙箱的科研全流程智能辅助系统 - 后端服务

---

## 📖 目录

- [项目介绍](#项目介绍)
- [技术栈](#技术栈)
- [项目结构](#项目结构)
- [快速开始](#快速开始)
- [核心功能](#核心功能)
- [API 文档](#api-文档)
- [配置说明](#配置说明)
- [开发指南](#开发指南)
- [部署指南](#部署指南)
- [故障排除](#故障排除)

---

## 项目介绍

ScholarFlow Backend 是一个基于 **FastAPI + LangGraph** 的智能科研辅助系统后端服务，通过多智能体协作完成从文献调研、代码生成、实验执行到结果评审的完整科研流程。

### 核心特性

- ✅ **多智能体协作**：Researcher（文献调研）、Coder（代码生成）、Executor（代码执行）、Reviewer（结果评审）
- ✅ **多模型支持**：OpenAI（GPT-3.5/4/5.2）、Google Gemini（Pro/Flash）、DeepSeek
- ✅ **LangGraph 工作流**：可视化智能体协作流程，支持条件分支、错误重试、降级模式
- ✅ **RAG 增强检索**：基于 ChromaDB 的向量检索，提升代码生成质量
- ✅ **沙箱安全执行**：隔离环境运行生成的代码，支持超时控制
- ✅ **实时日志推送**：通过 SSE（Server-Sent Events）实时推送执行进度
- ✅ **降级模式**：代码执行失败时自动生成研究报告和完整代码包

---

## 技术栈

### 核心框架
- **Python** 3.11+
- **FastAPI** 0.104+ - 高性能 Web 框架
- **LangGraph** 0.0.26+ - AI 工作流编排
- **Uvicorn** - ASGI 服务器

### AI 与机器学习
- **LangChain** - AI 编排框架
- **LangChain-OpenAI** - OpenAI 模型接入
- **LangChain-Google-GenAI** - Gemini 模型接入
- **ChromaDB** 0.4+ - 向量数据库
- **Sentence-Transformers** 2.2+ - 文本向量化
- **PyTorch** 2.0+ - 深度学习框架

### 数据处理
- **ArXiv API** 1.4+ - 论文检索
- **PyPDF2** 3.0+ - PDF 解析
- **NumPy** 1.24+ - 数值计算
- **Pandas** 2.0+ - 数据处理
- **Matplotlib** 3.7+ - 数据可视化
- **Scikit-learn** 1.3+ - 机器学习工具

### 依赖管理
- **UV** - 现代化 Python 包管理工具（推荐）
- **Pydantic** 2.5+ - 数据验证

---

## 项目结构

```
backend/
├── app/                          # 核心应用代码
│   ├── agents/                   # LangGraph 智能体模块
│   │   ├── base.py               # 智能体基类（日志、WebSocket/SSE 通信）
│   │   ├── researcher.py         # 文献调研员（ArXiv 搜索 + RAG）
│   │   ├── coder.py              # 代码工程师（PyTorch 代码生成/修复）
│   │   ├── executor.py           # 代码执行器（沙箱环境）
│   │   └── reviewer.py           # 评审员（代码质量检查）
│   │
│   ├── services/                 # 服务层
│   │   ├── workflow.py           # LangGraph 工作流编排核心
│   │   ├── llm_factory.py        # LLM 工厂（多模型支持）
│   │   ├── arxiv_service.py      # ArXiv API 封装
│   │   └── rag_service.py        # RAG 向量检索服务
│   │
│   ├── models/                   # 数据模型
│   │   └── state.py              # LangGraph 状态定义（ScholarState）
│   │
│   ├── utils/                    # 工具函数
│   │   └── __init__.py
│   │
│   └── main.py                   # FastAPI 应用入口（API 路由）
│
├── static/                       # 静态文件输出目录
│   ├── output_*.png              # 生成的图表
│   ├── main_*.py                 # 生成的代码（降级模式）
│   ├── research_report_*.md      # 研究报告（降级模式）
│   └── requirements_*.txt        # 依赖列表（降级模式）
│
├── temp/                         # 临时文件目录
│   └── data/                     # 数据缓存
│
├── chroma_db/                    # ChromaDB 向量数据库
│   └── chroma.sqlite3            # SQLite 数据库文件
│
├── modelscope_cache/             # ModelScope 模型缓存
│   └── AI-ModelScope/            # 预训练模型缓存
│
├── start.py                      # 后端启动脚本
├── pyproject.toml                # 项目配置（UV 依赖管理）
├── uv.lock                       # UV 依赖锁定文件
├── .env.example                  # 环境变量模板
└── README.md                     # 本文档
```

### 核心文件说明

| 文件 | 功能描述 |
|------|---------|
| **app/main.py** | FastAPI 应用入口，定义所有 API 路由、CORS 配置、静态文件挂载、SSE 推送逻辑 |
| **app/services/workflow.py** | LangGraph 工作流编排核心，定义智能体执行顺序、条件分支、错误重试机制、降级模式 |
| **app/services/llm_factory.py** | LLM 工厂类，支持 OpenAI、Gemini、DeepSeek 等多模型动态切换 |
| **app/services/arxiv_service.py** | ArXiv API 封装，实现论文搜索、PDF 下载、元数据提取、关键词提取 |
| **app/services/rag_service.py** | RAG 向量检索服务，基于 ChromaDB 实现论文内容向量化、相似度检索、上下文增强 |
| **app/agents/researcher.py** | 文献调研员，执行 ArXiv 搜索 → PDF 解析 → RAG 存储 → 综述生成 |
| **app/agents/coder.py** | 代码工程师，基于研究综述生成 PyTorch 代码、错误修复、代码优化 |
| **app/agents/executor.py** | 代码执行器，在安全沙箱环境中运行代码、捕获输出/错误、收集生成文件 |
| **app/agents/reviewer.py** | 评审员，检查代码质量、逻辑一致性、实验结果有效性 |
| **app/models/state.py** | LangGraph 状态定义（ScholarState），包含任务输入、论文元数据、代码内容、执行状态等字段 |
| **start.py** | 后端启动脚本，智能检测运行路径、加载环境变量、启动 Uvicorn 服务器 |

---

## 快速开始

### 1. 环境要求

- **Python**: >= 3.11
- **UV**: 最新版本（推荐）或 pip
- **OpenAI API Key**: 必需（或 Google API Key）

### 2. 安装 UV（推荐）

```bash
# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 3. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，添加你的 API 密钥
nano .env  # 或使用其他编辑器
```

**必需配置：**
```bash
# OpenAI API 密钥（必填）
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# 默认模型（必填）
DEFAULT_LLM_MODEL=gpt-5.2
```

### 4. 安装依赖

```bash
# 使用 UV（推荐，自动创建虚拟环境）
uv sync

# 或使用 pip
pip install -e .
```

### 5. 启动服务

```bash
python start.py
```

**启动成功输出：**
```
🚀 启动 ScholarFlow 后端服务...
📍 地址: http://0.0.0.0:8000
📚 API 文档: http://localhost:8000/docs
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### 6. 验证服务

- **API 文档（Swagger UI）**: http://localhost:8000/docs
- **API 文档（ReDoc）**: http://localhost:8000/redoc
- **健康检查**: `curl http://localhost:8000/api/health`

---

## 核心功能

### 1. LangGraph 多智能体工作流

**工作流架构：**
```
Researcher → Coder → Executor → Reviewer
             ↑         ↓
             └─── 错误修复（最多 2 次）
                    ↓
              降级模式（生成报告 + 代码包）
```

**智能体职责：**
- **Researcher**：搜索 ArXiv 论文 → 下载 PDF → 向量化存储 → 生成综述
- **Coder**：根据综述生成 PyTorch 代码 / 根据错误日志修复代码
- **Executor**：在沙箱中执行代码 → 捕获输出 → 收集生成文件
- **Reviewer**：评审代码质量 → 检查实验结果 → 给出反馈

**条件分支逻辑：**
```python
def _should_continue_execution(self, state: Dict[str, Any]) -> str:
    """决定执行后的流向"""
    if state["execution_status"] == "success":
        return "success"  # 进入 Reviewer
    elif state["iteration_count"] >= 2:
        return "failed"   # 超过重试次数，进入降级模式
    else:
        return "error"    # 返回 Coder 修复代码
```

### 2. 多模型支持

**支持的模型：**

#### OpenAI 模型
- `gpt-3.5-turbo` - 快速，适合简单任务
- `gpt-4` - 强大，适合复杂任务
- `gpt-4-turbo` - 平衡性能和成本
- `gpt-4o` - 最新的多模态模型
- `gpt-5.2` - 最新版本，强大能力
- `gpt-5.2-chat` - 优化的对话版本
- `gpt-5.2-reasoning` - 强化推理能力
- `deepseek-coder` - DeepSeek 代码模型

#### Google Gemini 模型
- `gemini-pro` - 通用文本生成
- `gemini-pro-vision` - 多模态理解
- `gemini-1.5-pro` - 高性能长文本处理
- `gemini-1.5-flash` - 快速响应版本
- `gemini-3-pro-preview` - 最新预览版本

**模型切换方式：**
```python
# 方式 1：环境变量配置（全局默认）
DEFAULT_LLM_MODEL=gpt-5.2

# 方式 2：API 请求参数（临时覆盖）
POST /api/task/create
{
  "task_input": "实现 ResNet-18",
  "model": "gemini-1.5-pro"
}

# 方式 3：编程接口（代码中指定）
flow = ScholarFlow(model="gpt-5.2")
```

### 3. RAG 增强检索

**技术栈：**
- **向量数据库**: ChromaDB
- **嵌入模型**: Sentence-Transformers（all-MiniLM-L6-v2）
- **检索策略**: 相似度检索（Top-K）

**工作流程：**
1. 论文内容分块（Chunking）
2. 生成文本嵌入向量
3. 存储到 ChromaDB
4. 查询时检索相关片段
5. 增强 Prompt 上下文

### 4. 沙箱安全执行

**安全机制：**
- 使用 `subprocess.run()` 隔离执行环境
- 超时控制（默认 300 秒）
- 只允许访问 `temp/` 和 `static/` 目录
- 捕获 stdout/stderr
- 收集生成的图表和文件

**执行流程：**
```python
async def _run_code(self, code_content: str) -> ExecutionResult:
    """在子进程中安全执行代码"""
    # 1. 创建临时 Python 文件
    # 2. 使用虚拟环境的 Python 执行
    # 3. 设置超时限制
    # 4. 捕获输出和错误
    # 5. 收集生成的文件
```

### 5. 降级模式

当代码执行失败且超过重试次数时，自动生成：

- **研究报告**（`research_report_*.md`）：包含论文信息、综述、失败原因
- **代码包**（`main_*.py`）：完整的 PyTorch 代码
- **依赖列表**（`requirements_*.txt`）：Python 依赖
- **运行指南**（`README_*.md`）：环境配置、运行步骤、故障排除
- **本地指南**（`LOCAL_GUIDE_*.md`）：本地运行详细说明

---

## API 文档

### 核心 API 端点

| 方法 | 路径 | 描述 | 请求参数 | 响应格式 |
|------|------|------|---------|---------|
| POST | `/api/task/create` | 创建任务 | `{task_input: str, model?: str, dry_run?: bool}` | `{task_id, status, message}` |
| GET | `/api/task/{task_id}/status` | 查询任务状态 | - | `{task_id, status, result, fallback_mode}` |
| GET | `/api/task/{task_id}/stream` | SSE 实时日志 | - | Event Stream |
| GET | `/api/task/{task_id}/artifacts` | 获取生成文件 | - | `{artifacts: [...]}` |
| GET | `/api/download/{file_path}` | 下载文件 | - | File（强制下载） |
| GET | `/api/models` | 获取支持的模型 | - | `{providers, default}` |
| GET | `/api/tasks` | 获取任务列表 | - | `[{task_id, status, ...}]` |
| DELETE | `/api/task/{task_id}` | 删除任务 | - | `{message}` |
| GET | `/api/health` | 健康检查 | - | `{status, timestamp, version}` |

### API 使用示例

#### 1. 创建任务

```bash
curl -X POST http://localhost:8000/api/task/create \
  -H "Content-Type: application/json" \
  -d '{
    "task_input": "实现一个 ResNet-18 图像分类模型，在 CIFAR-10 数据集上训练",
    "model": "gpt-5.2",
    "dry_run": false
  }'
```

**响应：**
```json
{
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "pending",
  "message": "任务已创建，正在处理中"
}
```

#### 2. 查询任务状态

```bash
curl http://localhost:8000/api/task/a1b2c3d4-e5f6-7890-abcd-ef1234567890/status
```

**响应：**
```json
{
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "completed",
  "progress": {},
  "result": {
    "arxiv_paper_meta": {...},
    "research_summary": "...",
    "execution_artifacts": ["static/output_20251225_103520.png"]
  },
  "fallback_mode": false
}
```

#### 3. SSE 实时日志

```javascript
const eventSource = new EventSource('http://localhost:8000/api/task/a1b2c3d4/stream');

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data);
  // {type: "log", agent: "Researcher", action: "正在搜索 ArXiv 论文..."}
};
```

#### 4. 获取支持的模型

```bash
curl http://localhost:8000/api/models
```

**响应：**
```json
{
  "providers": {
    "OpenAI": {
      "models": ["gpt-3.5-turbo", "gpt-4", "gpt-5.2", ...],
      "available": true
    },
    "Gemini": {
      "models": ["gemini-pro", "gemini-1.5-pro", ...],
      "available": true
    }
  },
  "default": "gpt-5.2"
}
```

### 编程接口使用

```python
from backend.app.services.workflow import get_scholar_flow

# 使用系统默认模型
flow = get_scholar_flow()
result = await flow.run("分析最新的机器学习论文")

# 临时指定模型
flow = get_scholar_flow(model="gpt-5.2")
result = await flow.run("实现 ResNet-18 图像分类")

# 自定义模型参数
flow = get_scholar_flow(
    model="gemini-1.5-pro",
    temperature=0.2,
    max_tokens=8000
)
```

---

## 配置说明

### 环境变量（.env）

```bash
# ============ 必需配置 ============
# OpenAI API 密钥（必填）
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# 默认模型（必填）
DEFAULT_LLM_MODEL=gpt-5.2

# ============ 可选配置 ============
# Google API 密钥（使用 Gemini 时需要）
GOOGLE_API_KEY=your_google_api_key_here

# 自定义 API 地址（使用代理时需要）
OPENAI_API_BASE=https://your-proxy.com/v1
GOOGLE_API_BASE=https://your-proxy.com/v1

# 服务器配置
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO

# 数据库配置
CHROMA_DB_PATH=./chroma_db
EMBEDDING_SOURCE=modelscope  # 或 huggingface

# ModelScope 加速（可选）
MODELSCOPE_API_KEY=your_modelscope_api_key_here

# LLM 参数
DEFAULT_TEMPERATURE=0.1
MAX_TOKENS=4096
```

### 配置优先级

1. **API 请求参数** - 最高优先级（临时覆盖）
2. **环境变量** - 中等优先级（系统默认）
3. **代码默认值** - 最低优先级（仅作兜底）

---

## 开发指南

### 开发环境设置

```bash
# 1. 克隆项目
git clone <repository-url>
cd ScholarFlow/backend

# 2. 创建虚拟环境
uv venv
source .venv/bin/activate  # Linux/macOS
# 或 .venv\Scripts\activate  # Windows

# 3. 安装开发依赖
uv sync

# 4. 配置环境变量
cp .env.example .env
# 编辑 .env 文件

# 5. 启动开发服务器（支持热重载）
LOG_LEVEL=DEBUG python start.py
```

### 代码规范

- **Python 版本**: >= 3.11
- **代码风格**: PEP 8
- **类型注解**: 使用 Type Hints
- **文档字符串**: Google Style

### 添加新的智能体

```python
# 1. 在 app/agents/ 目录下创建新文件
# app/agents/my_agent.py

from .base import BaseAgent
from typing import Dict, Any

class MyAgent(BaseAgent):
    """自定义智能体"""

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行任务"""
        self._log_action("MyAgent", "开始执行任务")

        # 你的逻辑
        result = await self._do_something(state)

        return {
            "my_result": result,
            "current_agent": "MyAgent"
        }

# 2. 在 workflow.py 中注册智能体
workflow.add_node("my_agent", self._my_agent_node)
workflow.add_edge("previous_agent", "my_agent")
```

### 添加新的 API 端点

```python
# 在 app/main.py 中添加

@app.get("/api/my-endpoint")
async def my_endpoint(param: str):
    """自定义 API 端点"""
    return {"message": f"Hello {param}"}
```

---

## 部署指南

### 使用 Gunicorn 部署（推荐）

```bash
# 安装 gunicorn
pip install gunicorn

# 启动服务（4 个 worker）
gunicorn app.main:app \
  -w 4 \
  -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

### 使用 Docker 部署

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装 UV
RUN pip install uv

# 复制依赖文件
COPY pyproject.toml uv.lock ./

# 安装依赖
RUN uv sync --no-dev

# 复制应用代码
COPY . .

# 暴露端口
EXPOSE 8000

# 启动服务
CMD ["python", "start.py"]
```

**构建和运行:**
```bash
# 构建镜像
docker build -t scholarflow-backend .

# 运行容器
docker run -d \
  -p 8000:8000 \
  -e OPENAI_API_KEY=your_key \
  -e DEFAULT_LLM_MODEL=gpt-5.2 \
  --name scholarflow-backend \
  scholarflow-backend
```

### 使用 Systemd 部署

**创建服务文件（/etc/systemd/system/scholarflow.service）:**
```ini
[Unit]
Description=ScholarFlow Backend Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/scholarflow/backend
Environment="PATH=/var/www/scholarflow/backend/.venv/bin"
ExecStart=/var/www/scholarflow/backend/.venv/bin/python start.py
Restart=always

[Install]
WantedBy=multi-user.target
```

**启动服务:**
```bash
sudo systemctl daemon-reload
sudo systemctl start scholarflow
sudo systemctl enable scholarflow
sudo systemctl status scholarflow
```

---

## 故障排除

### 常见问题

#### 1. 端口占用

**错误**: `Address already in use`

**解决**：
```bash
# 查看端口占用
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# 使用其他端口
PORT=8001 python start.py

# 强制停止占用进程
pkill -f "python.*start.py"
```

#### 2. 模块找不到

**错误**: `ModuleNotFoundError: No module named 'backend'`

**解决**：
```bash
# 确保在正确目录
cd backend

# 手动设置 PYTHONPATH
export PYTHONPATH=/path/to/ScholarFlow:$PYTHONPATH
python start.py
```

#### 3. API 密钥无效

**错误**: 请求返回 401 或认证失败

**解决**：
- 检查 `.env` 文件中的密钥是否正确
- 确认密钥有足够额度和权限
- 检查网络连接
- 验证密钥格式：`sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

#### 4. 依赖安装失败

**错误**: `ImportError` 或 `ModuleNotFoundError`

**解决**：
```bash
# 重新安装依赖
uv sync

# 强制重新安装
uv sync --reinstall

# 使用 pip 作为备选
pip install -e .

# PyTorch 安装慢？使用镜像
pip install torch torchvision --index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 5. ChromaDB 初始化失败

**错误**: `chromadb.errors.ChromaError`

**解决**：
```bash
# 删除旧的数据库
rm -rf chroma_db/

# 重新启动服务
python start.py
```

#### 6. ModelScope 下载慢

**解决**：
```bash
# 设置环境变量
export MODELSCOPE_CACHE=./modelscope_cache
export MODELSCOPE_API_KEY=your_api_key  # 可选

# 或使用 Hugging Face
EMBEDDING_SOURCE=huggingface
```

### 日志调试

```bash
# 启用 DEBUG 日志
LOG_LEVEL=DEBUG python start.py

# 查看详细错误堆栈
import traceback
traceback.print_exc()

# 查看 Uvicorn 日志
uvicorn app.main:app --log-level debug
```

### 性能监控

```bash
# 查看资源使用
htop

# 查看网络连接
netstat -tulpn | grep :8000

# 查看进程信息
ps aux | grep python
```

---

## 开发最佳实践

1. **环境管理**：使用 `.env` 文件管理配置，避免硬编码
2. **模型切换**：通过环境变量控制默认模型，API 请求可临时覆盖
3. **日志级别**：开发用 DEBUG，生产用 INFO
4. **端口选择**：开发避免冲突，生产使用标准端口
5. **依赖管理**：使用 `uv sync` 保持依赖同步
6. **代码热重载**：开发启用 reload，生产关闭 reload
7. **错误处理**：使用 try-except 捕获异常，记录详细日志
8. **类型注解**：使用 Type Hints 提高代码可读性
9. **单元测试**：为关键功能编写测试用例
10. **API 文档**：使用 FastAPI 自动生成 API 文档

---


**使用 `python start.py` 即可启动支持多模型的后端服务。** 🚀

