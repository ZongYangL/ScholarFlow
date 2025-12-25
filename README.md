# ScholarFlow

基于多智能体协作与代码沙箱的科研全流程智能辅助系统

---

## 1. 项目介绍

### 1.1 核心功能

ScholarFlow 是一个**前后端分离的智能科研辅助系统**，通过多智能体协作完成从文献调研、代码生成、实验执行到结果评审的完整科研流程。

**前后端分工：**
- **后端（Python + FastAPI + LangGraph）**：提供 AI 工作流接口，实现多智能体协作逻辑，处理文献检索、代码生成、沙箱执行等核心功能
- **前端（TypeScript + Vue 3 + Element Plus）**：实现可视化操作界面，提供任务提交、实时日志展示、结果下载等交互功能

### 1.2 应用场景

- **科研人员**：快速调研最新论文并生成实验代码
- **算法工程师**：自动化实现论文算法并验证效果
- **学生学习**：理解前沿技术并获得可运行的代码示例
- **技术验证**：快速验证研究想法的可行性

### 1.3 技术栈

#### 后端技术栈
- **核心框架**：Python 3.11+、FastAPI 0.104+、LangGraph 0.0.26+
- **AI 模型**：LangChain、LangChain-OpenAI、LangChain-Google-GenAI
- **依赖管理**：UV（现代化 Python 包管理工具）
- **数据处理**：ChromaDB、Sentence-Transformers、ModelScope
- **文档处理**：ArXiv API、PyPDF2
- **科学计算**：PyTorch 2.0+、NumPy、Pandas、Matplotlib、Scikit-learn
- **Web 服务**：Uvicorn、Python-Multipart、Pydantic

#### 前端技术栈
- **核心框架**：TypeScript 5.3+、Vue 3.4+、Vite 5.0+
- **UI 组件库**：Element Plus 2.8+、@element-plus/icons-vue 2.3+
- **状态管理**：Pinia 2.1+
- **路由管理**：Vue Router 4.2+
- **HTTP 客户端**：Axios 1.6+
- **开发工具**：Vue-TSC、ESLint、Prettier

#### 架构与通信
- **架构模式**：前后端分离架构
- **通信方式**：
  - **RESTful API**：任务创建、状态查询、文件下载
  - **SSE（Server-Sent Events）**：实时日志推送、进度更新
- **跨域处理**：FastAPI CORS 中间件
- **数据格式**：JSON（API）、Event Stream（SSE）

---

## 2. 工程整体结构

### 2.1 目录总览

```
ScholarFlow/
├── backend/                      # 后端服务（FastAPI + LangGraph）
│   ├── app/                      # 核心应用代码
│   │   ├── agents/               # LangGraph 智能体模块
│   │   │   ├── base.py           # 智能体基类
│   │   │   ├── researcher.py    # 文献调研员（ArXiv 搜索 + RAG）
│   │   │   ├── coder.py          # 代码工程师（PyTorch 代码生成）
│   │   │   ├── executor.py       # 代码执行器（沙箱环境）
│   │   │   └── reviewer.py       # 评审员（代码质量检查）
│   │   ├── services/             # 服务层
│   │   │   ├── workflow.py       # LangGraph 工作流编排
│   │   │   ├── llm_factory.py    # LLM 工厂（多模型支持）
│   │   │   ├── arxiv_service.py  # ArXiv API 封装
│   │   │   └── rag_service.py    # RAG 向量检索服务
│   │   ├── models/               # 数据模型
│   │   │   └── state.py          # LangGraph 状态定义
│   │   └── main.py               # FastAPI 应用入口
│   ├── static/                   # 静态文件输出目录
│   ├── temp/                     # 临时文件目录
│   ├── chroma_db/                # ChromaDB 向量数据库
│   ├── start.py                  # 后端启动脚本
│   ├── pyproject.toml            # 项目配置
│   └── .env.example              # 环境变量模板
│
├── frontend/                     # 前端应用（Vue 3 + TypeScript）
│   ├── src/                      # 源代码目录
│   │   ├── views/                # 页面组件
│   │   │   └── Home.vue          # 主页面
│   │   ├── router/               # 路由配置
│   │   ├── types/                # TypeScript 类型定义
│   │   └── main.ts               # 前端入口文件
│   ├── package.json              # 前端依赖配置
│   ├── vite.config.ts            # Vite 构建配置
│   └── index.html                # HTML 入口
│
├── start.sh                      # 一键启动脚本
└── README.md                     # 项目文档
```

### 2.2 后端模块说明

#### 核心文件功能

| 文件/目录 | 功能描述 |
|----------|---------|
| **app/main.py** | FastAPI 应用入口，定义所有 API 路由、CORS 配置、静态文件挂载 |
| **app/services/workflow.py** | LangGraph 工作流编排核心，定义智能体执行顺序、条件分支、错误重试机制 |
| **app/services/llm_factory.py** | LLM 工厂类，支持 OpenAI（GPT）、Google Gemini、DeepSeek 等多模型动态切换 |
| **app/services/arxiv_service.py** | ArXiv API 封装，实现论文搜索、PDF 下载、元数据提取 |
| **app/services/rag_service.py** | RAG 向量检索服务，基于 ChromaDB 实现论文内容向量化、相似度检索 |
| **app/agents/researcher.py** | 文献调研员，执行 ArXiv 搜索 → PDF 解析 → RAG 存储 → 综述生成 |
| **app/agents/coder.py** | 代码工程师，基于研究综述生成 PyTorch 代码、错误修复、代码优化 |
| **app/agents/executor.py** | 代码执行器，在安全沙箱环境中运行代码、捕获输出/错误、收集生成文件 |
| **app/agents/reviewer.py** | 评审员，检查代码质量、逻辑一致性、实验结果有效性 |

#### 关键类与函数

**1. LangGraph 工作流（workflow.py）**
```python
class ScholarFlow:
    def _build_workflow(self) -> StateGraph:
        """构建智能体协作工作流"""
        # 节点：researcher → coder → executor → reviewer
        # 条件边：执行失败 → coder 修复（最多 2 次）
        #        评审未通过 → coder 重写
        #        超过重试次数 → 降级模式（生成报告 + 代码包）
```

**2. LLM 工厂（llm_factory.py）**
```python
class LLMFactory:
    @classmethod
    def create_llm(cls, model_name: str, **kwargs) -> BaseLanguageModel:
        """根据模型名称创建 LLM 实例"""
        # 支持 OpenAI（gpt-3.5-turbo, gpt-4, gpt-5.2 等）
        # 支持 Gemini（gemini-pro, gemini-1.5-pro 等）
        # 支持 DeepSeek（deepseek-coder）
```

**3. FastAPI 核心路由（main.py）**
```python
@app.post("/api/task/create")           # 创建任务
@app.get("/api/task/{task_id}/status")  # 查询任务状态
@app.get("/api/task/{task_id}/stream")  # SSE 实时日志推送
@app.get("/api/task/{task_id}/artifacts") # 获取生成文件
@app.get("/api/download/{file_path}")   # 下载文件
@app.get("/api/models")                 # 获取支持的模型列表
```

### 2.3 前端模块说明

#### 核心文件功能

| 文件/目录 | 功能描述 |
|----------|---------|
| **src/views/Home.vue** | 主页面组件，包含任务输入表单、执行进度展示、实时日志面板、结果展示面板 |
| **src/router/index.ts** | Vue Router 配置，定义路由规则 |
| **src/types/index.ts** | TypeScript 类型定义（TaskForm、Task、Log、Artifact 等） |
| **src/main.ts** | 前端应用入口，初始化 Vue 实例、挂载 Element Plus、注册路由 |
| **vite.config.ts** | Vite 构建配置，设置别名、开发服务器端口、CORS 配置 |

#### 页面组件逻辑（Home.vue）

**1. 任务提交流程**
```typescript
const submitTask = async () => {
  // 1. 发送 POST /api/task/create 请求
  // 2. 获取 task_id
  // 3. 立即建立 SSE 连接（/api/task/{task_id}/stream）
  // 4. 监听实时日志和状态更新
}
```

**2. SSE 连接管理**
```typescript
const connectSSE = (taskId: string) => {
  // 创建 EventSource 连接
  // 监听 onmessage：接收日志、状态更新、结束信号
  // 监听 onerror：自动重连机制
  // 心跳检测：30 秒超时发送心跳包
}
```

**3. 网络容错机制**
- 页面可见性检测（visibilitychange）：切换回页面时自动重连
- 网络状态检测（online/offline）：网络恢复时自动重连
- SSE 自动重连：EventSource 内置重连机制

---

## 3. 核心实现逻辑

### 3.1 整体流程

1. **前端提交任务** → 后端创建 task_id，前端立即建立 SSE 连接
2. **LangGraph 工作流启动** → 按顺序执行 4 个智能体节点
3. **实时日志推送** → 每个智能体通过 SSE 推送执行进度
4. **错误重试机制** → 代码执行失败自动返回 Coder 修复（最多 2 次）
5. **降级模式** → 超过重试次数后生成完整报告和代码包供用户下载

### 3.2 后端核心亮点

#### 3.2.1 LangGraph 工作流设计

**状态管理**
- 使用 `ScholarState` TypedDict 定义工作流状态
- 包含任务输入、论文元数据、代码内容、执行状态、迭代次数等字段
- 状态在智能体之间传递，实现数据共享

**节点定义**
- **Researcher 节点**：搜索 ArXiv 论文 → 下载 PDF → 向量化存储 → 生成综述
- **Coder 节点**：根据综述生成 PyTorch 代码 / 根据错误日志修复代码
- **Executor 节点**：在沙箱中执行代码 → 捕获输出 → 收集生成文件
- **Reviewer 节点**：评审代码质量 → 检查实验结果 → 给出反馈

**条件边逻辑**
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

**降级模式**
当代码执行失败且超过重试次数时，自动生成：
- **研究报告**（research_report.md）：包含论文信息、综述、失败原因
- **代码包**（main.py、requirements.txt、README.md）：完整的本地运行代码
- **本地运行指南**（LOCAL_GUIDE.md）：环境配置、故障排除

#### 3.2.2 FastAPI 接口设计

**RESTful API 规范**

| 方法 | 路径 | 描述 | 响应格式 |
|------|------|------|---------|
| POST | `/api/task/create` | 创建任务 | `{task_id, status, message}` |
| GET | `/api/task/{task_id}/status` | 查询任务状态 | `{task_id, status, result}` |
| GET | `/api/task/{task_id}/stream` | SSE 实时日志 | Event Stream |
| GET | `/api/task/{task_id}/artifacts` | 获取生成文件 | `{artifacts: [...]}` |
| GET | `/api/download/{file_path}` | 下载文件 | File |
| GET | `/api/models` | 获取支持的模型 | `{providers, default}` |

**SSE 推送机制**
- 使用 `asyncio.Queue` 实现消息缓冲
- 支持心跳包保持连接（30 秒超时）
- 自动发送连接确认、日志消息、状态更新、结束信号

**异步处理策略**
- 使用 `BackgroundTasks` 异步执行工作流
- 每个任务一个独立队列
- 超时控制：代码执行 300 秒、SSE 心跳 30 秒

#### 3.2.3 其他亮点

**1. 多模型支持**
- 支持 OpenAI（GPT-3.5/4/5.2）、Gemini（Pro/Flash）、DeepSeek
- 动态切换：通过 API 参数或环境变量配置
- 统一接口：`LLMFactory.create_llm(model_name)` 抽象不同提供商差异

**2. RAG 增强检索**
- 使用 ChromaDB 存储论文向量
- Sentence-Transformers（all-MiniLM-L6-v2）生成嵌入
- 相似度检索增强代码生成质量

**3. 沙箱安全执行**
- 使用 `subprocess.run()` 隔离执行环境
- 超时控制防止无限循环
- 只允许访问 `temp/` 和 `static/` 目录

**4. 错误重试机制**
- 代码执行失败自动返回 Coder 修复（最多 2 次）
- 保存错误历史供 LLM 参考
- 超过重试次数进入降级模式

### 3.3 前端核心亮点

#### 3.3.1 Vue 3 组件化设计

**单文件组件（SFC）架构**
- **Home.vue**：1121 行单页应用，包含所有核心功能
- **组合式 API**：使用 `<script setup>` 语法
- **响应式数据**：`ref`、`reactive` 管理状态

**TypeScript 类型安全**
- 完整的类型定义（`types/index.ts`）
- 编译时类型检查（`vue-tsc`）
- IDE 智能提示

#### 3.3.2 Element Plus 布局与交互

**布局组件**
- **el-container**：页面整体布局
- **el-header**：顶部标题栏
- **el-card**：任务卡片、进度卡片、日志面板、结果面板

**表单组件**
- **el-form**：任务输入表单
- **el-input**（textarea）：任务描述输入
- **el-select**：模型选择下拉框
- **el-switch**：测试模式开关

**数据展示组件**
- **el-steps**：执行进度条（4 步）
- **el-tag**：日志标签、状态标签
- **el-descriptions**：结果详情展示
- **el-alert**：降级模式提示

### 3.4 前后端协作流程

#### 数据格式示例

**1. 任务创建请求**
```json
{
  "task_input": "实现一个 ResNet-18 图像分类模型，在 CIFAR-10 数据集上训练",
  "model": "gpt-5.2",
  "dry_run": false
}
```

**2. SSE 日志消息**
```json
{
  "type": "log",
  "timestamp": "2025-12-25T10:30:45.123456",
  "agent": "Researcher",
  "action": "正在搜索 ArXiv 论文..."
}
```

**3. SSE 状态消息**
```json
{
  "type": "status",
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "completed",
  "timestamp": "2025-12-25T10:35:20.654321"
}
```

---

## 4. 环境搭建与运行步骤

### 4.1 前置要求

| 依赖项 | 版本要求 | 说明 |
|-------|---------|------|
| **Python** | >= 3.11 | 后端运行环境 |
| **Node.js** | >= 16.0 | 前端运行环境 |
| **UV** | 最新版本 | Python 包管理工具（推荐） |
| **OpenAI API Key** | - | 必需（或 Google API Key） |

**UV 安装（推荐）：**
```bash
# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 4.2 后端环境搭建与运行

#### 快速启动（推荐）

```bash
# 1. 进入后端目录
cd backend

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，添加你的 API 密钥：
# OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
# DEFAULT_LLM_MODEL=gpt-5.2

# 3. 安装依赖（使用 UV，自动创建虚拟环境）
uv sync

# 4. 启动后端服务
python start.py
```

**启动成功输出：**
```
🚀 启动 ScholarFlow 后端服务...
📍 地址: http://0.0.0.0:8000
📚 API 文档: http://localhost:8000/docs
```

#### 验证后端

- **API 文档**：http://localhost:8000/docs
- **健康检查**：`curl http://localhost:8000/api/health`

### 4.3 前端环境搭建与运行

```bash
# 1. 进入前端目录
cd frontend

# 2. 安装依赖
npm install

# 3. 启动开发服务器
npm run dev
```

**启动成功输出：**
```
  VITE v5.0.0  ready in 500 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: http://192.168.1.100:3000/
```

访问前端：**http://localhost:3000**

### 4.4 一键启动（推荐）

```bash
# 赋予执行权限（仅首次）
chmod +x start.sh

# 启动服务
./start.sh
```

**脚本功能：**
1. 检查 UV 和 Node.js 环境
2. 创建 UV 虚拟环境
3. 安装前后端依赖
4. 配置环境变量
5. 启动后端和前端服务

**停止服务：**按 `Ctrl+C`

### 4.5 注意事项

#### 环境变量配置（backend/.env）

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

# 服务器配置
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO

# 数据库配置
CHROMA_DB_PATH=./chroma_db
EMBEDDING_SOURCE=modelscope
```

#### 故障排除

**后端启动失败：**
```bash
# 检查 Python 版本
python --version  # 应为 3.11+

# 检查端口占用
lsof -i :8000  # macOS/Linux

# 查看详细日志
LOG_LEVEL=DEBUG python start.py
```

**前端启动失败：**
```bash
# 检查 Node.js 版本
node --version  # 应为 16+

# 清除缓存重新安装
rm -rf node_modules package-lock.json
npm install
```

---

## 5. 结果说明

### 5.1 后端运行输出

- **API 文档**：http://localhost:8000/docs（Swagger UI）
- **日志文件**：控制台实时显示任务执行进度、错误信息
- **生成文件**（static/ 目录）：
  - 正常模式：`output_*.png`、`loss_*.png` 等图表文件
  - 降级模式：`research_report_*.md`、`main_*.py`、`requirements_*.txt`、`README_*.md`

### 5.2 前端运行效果

**主要区域：**
1. **顶部标题栏**：显示系统名称和简介
2. **任务输入卡片**：任务描述输入、模型选择、测试模式开关
3. **执行进度卡片**：4 步进度条（文献调研 → 代码生成 → 代码执行 → 结果评审）
4. **左侧日志面板**：实时显示智能体执行日志
5. **右侧结果面板**：显示任务结果、生成文件、下载按钮

**核心功能演示：**
- 输入任务描述，选择模型，点击"开始研究"
- 实时查看日志：`[Researcher] 开始搜索ArXiv论文...`
- 查看结果：下载生成的图表、代码包

### 5.3 关键指标

- **接口响应速度**：任务创建 < 100ms、状态查询 < 50ms
- **工作流执行效率**：总耗时 3-7 分钟（完整流程）
- **系统资源占用**：后端内存 500MB-2GB、前端内存 100MB-200MB

---

## 6. 扩展与优化建议

### 6.1 功能扩展方向

#### 后端扩展
- **增加更多工作流**：数据分析流程、论文写作流程
- **扩展 API 接口**：任务历史记录、任务暂停/恢复、结果导出
- **增加数据存储**：使用 PostgreSQL 替代内存存储
- **增加用户认证**：OAuth2 登录、权限管理

#### 前端扩展
- **增加页面功能**：任务历史页面、任务详情页面
- **优化交互体验**：任务进度可视化、代码高亮展示、图表预览
- **支持多语言切换**：中文/英文
- **增加数据可视化**：任务执行时间统计、成功率分析

### 6.2 性能优化建议

#### 后端优化
- **接口缓存**：使用 Redis 缓存模型列表、任务状态
- **LangGraph 工作流优化**：并行执行独立任务
- **异步任务拆分**：使用 Celery 处理长时间任务
- **数据库连接池**：优化数据库查询性能

#### 前端优化
- **组件懒加载**：路由懒加载、组件按需加载
- **接口请求优化**：请求防抖、请求缓存
- **资源打包优化**：代码分割、Gzip 压缩、CDN 加速

### 6.3 部署建议

#### 后端部署
**使用 Docker 部署：**
```bash
# 构建镜像
docker build -t scholarflow-backend .

# 运行容器
docker run -d -p 8000:8000 \
  -e OPENAI_API_KEY=your_key \
  scholarflow-backend
```

**使用 Gunicorn 部署：**
```bash
gunicorn app.main:app \
  -w 4 \
  -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

#### 前端部署
**构建静态文件：**
```bash
npm run build
# 将 dist/ 目录部署到 Nginx/OSS
```

**Nginx 配置：**
```nginx
server {
    listen 80;
    server_name scholarflow.example.com;

    location / {
        root /var/www/scholarflow/dist;
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### 整体部署
- **Docker Compose**：一键部署前后端 + 数据库
- **Kubernetes**：容器编排、自动扩缩容
- **CI/CD**：GitHub Actions 自动构建和部署

---

## 7. 常见问题

### Q1: 如何切换 AI 模型？
**A:** 在前端页面的"模型选择"下拉框中选择，或在 `backend/.env` 中设置 `DEFAULT_LLM_MODEL`。

### Q2: 代码执行失败怎么办？
**A:** 系统会自动重试 2 次。超过重试次数后，会进入降级模式，生成研究报告和代码包供本地运行。

### Q3: 如何添加新的 AI 模型？
**A:** 在 `backend/app/services/llm_factory.py` 中的 `OPENAI_MODELS` 或 `GEMINI_MODELS` 字典中添加新模型配置。

### Q4: 如何自定义工作流？
**A:** 修改 `backend/app/services/workflow.py` 中的 `_build_workflow()` 方法，添加新的节点和边。

### Q5: 如何部署到生产环境？
**A:** 参考第 6.3 节的部署建议，推荐使用 Docker + Nginx 方案。

---

**感谢使用 ScholarFlow！** 🎓✨
