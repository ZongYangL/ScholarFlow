# ScholarFlow

基于多智能体协作与代码沙箱的科研全流程智能辅助系统

## 🏗️ 项目结构

```
ScholarFlow/
├── backend/                 # FastAPI后端服务
│   ├── app/
│   │   ├── agents/     # LangGraph智能体 (Researcher, Coder, Executor, Reviewer)
│   │   ├── services/   # 服务层 (ArXiv, RAG, Workflow)
│   │   ├── models/     # 数据模型 (State, Task)
│   │   └── main.py     # FastAPI 应用入口
│   ├── start.py          # 后端启动脚本
│   ├── pyproject.toml   # 后端依赖配置
│   └── uv.lock          # UV 锁定文件
├── frontend/              # Vue 3前端应用
│   ├── src/
│   │   ├── components/  # Vue组件
│   │   ├── views/       # 页面组件 (Home.vue)
│   │   ├── router/      # 路由配置
│   │   ├── types/       # TypeScript类型定义
│   │   └── main.ts      # 前端入口
│   ├── package.json       # 前端依赖配置
│   ├── tsconfig.json      # TypeScript 配置
│   ├── tsconfig.node.json # Vite 节点环境配置
│   └── vite.config.ts    # Vite配置
├── static/               # 静态文件（生成的图片、PDF等）
├── temp/                 # 临时文件
├── logs/                 # 日志文件
├── .env.example          # 环境变量模板
├── start.sh              # 一键启动脚本 (基于 UV)
└── README.md             # 项目说明
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.11+
- Node.js 16+
- OpenAI API Key

### 2. 一键启动（推荐）

```bash
./start.sh
```

### 3. 手动启动

#### 后端服务
```bash
# 配置环境变量
cp .env.example backend/.env
# 编辑 backend/.env 添加 OPENAI_API_KEY

# 安装依赖 (推荐使用 uv)
cd backend
uv sync  # 或者 pip install -e .

# 启动后端
python start.py
```

#### 前端服务
```bash
# 安装依赖
cd frontend
npm install

# 启动开发服务器
npm run dev
```

### 4. 访问系统

- **前端界面**: http://localhost:3000
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/api/health

## 🤖 核心功能

### 智能体协作

1. **Researcher Agent** - 文献调研员
   - 实时搜索 ArXiv 论文
   - PDF 内容解析与向量化
   - 生成研究综述

2. **Coder Agent** - 代码工程师
   - 基于 PyTorch 生成完整代码
   - 智能错误修复
   - 代码版本管理

3. **Executor Agent** - 代码执行器
   - 安全沙箱执行环境
   - 超时控制与错误捕获
   - 文件收集与管理

4. **Reviewer Agent** - 评审员
   - 代码质量检查
   - 逻辑一致性验证
   - 结果评审反馈

### 技术特性

- **实时进度监控** - WebSocket 推送执行日志
- **双环修正机制** - 自动错误修复与逻辑检查
- **动态知识流** - ArXiv API 实时获取最新论文
- **可视化结果** - 自动渲染图表与输出文件

## 🛠️ 开发指南

### 后端开发

```bash
cd backend
uv sync           # 安装开发依赖
python start.py   # 启动开发服务器
```

### 前端开发

```bash
cd frontend
npm install       # 安装依赖
npm run dev       # 开发服务器
npm run build     # 构建生产版本
npm run lint      # 代码检查
npm run format    # 代码格式化
```

### 代码规范

- 后端：Python + FastAPI + LangGraph
- 前端：TypeScript + Vue 3 + Element Plus
- 提交前请运行代码检查

## 🧪 验证

### 运行环境检查

```bash
# 运行环境检查脚本
python check_env.py
```

### 测试覆盖

- ✅ 文件结构检查
- ✅ 依赖包验证
- ✅ 服务组件测试
- ✅ Agent组件测试
- ✅ 工作流程测试

## 📊 API接口

### HTTP接口

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | `/api/task/create` | 创建新任务 |
| GET | `/api/task/{task_id}/status` | 获取任务状态 |
| GET | `/api/task/{task_id}/artifacts` | 获取生成文件 |
| GET | `/api/tasks` | 获取任务列表 |
| DELETE | `/api/task/{task_id}` | 删除任务 |

### WebSocket接口

- `ws://localhost:8000/ws/logs/{task_id}` - 实时日志推送

## 🔧 配置说明

### 环境变量

#### 后端 (backend/.env)
```bash
# LLM配置
OPENAI_API_KEY=your_openai_api_key_here
DEFAULT_LLM_PROVIDER=openai

# ArXiv配置
ARXIV_MAX_RESULTS=5
ARXIV_SORT_BY=relevance

# 代码执行
CODE_TIMEOUT=30
MAX_EXECUTION_RETRIES=3

# 服务器配置
HOST=0.0.0.0
PORT=8000
```

#### 前端 (frontend/.env)
```bash
# API配置
VITE_API_BASE_URL=http://localhost:8000/api
```

## 🔒 安全特性

- **代码沙箱隔离** - 进程级安全执行
- **超时控制** - 防止无限循环
- **错误处理** - 完善的异常捕获
- **文件限制** - 只允许特定文件类型
- **权限控制** - 最小化系统访问权限

## 📈 性能优化

- **异步处理** - FastAPI异步架构
- **WebSocket通信** - 实时数据推送
- **向量缓存** - ChromaDB本地存储
- **智能重试** - 避免无限循环
- **资源监控** - CPU和内存限制

## 🚀 部署

### Docker部署（推荐）

```bash
# 构建镜像
docker build -t scholarflow .

# 运行容器
docker run -d -p 8000:8000 -p 3000:3000 scholarflow
```

### 传统部署

```bash
# 后端部署
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker

# 前端部署
npm run build
# 将dist目录部署到Web服务器
```

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支
3. 提交变更
4. 发起 Pull Request

## 📄 许可证

MIT License

## 🆘 故障排除

### 常见问题

1. **后端启动失败**
   - 检查Python版本（>=3.11）
   - 确认OPENAI_API_KEY配置正确
   - 查看端口8000是否被占用

2. **前端启动失败**
   - 检查Node.js版本（>=16）
   - 确认依赖安装成功
   - 查看端口3000是否被占用

3. **任务执行失败**
   - 检查网络连接
   - 确认API密钥有效
   - 查看后端日志

### 日志查看

- 后端日志：控制台输出
- 前端日志：浏览器开发者工具
- 系统日志：`logs/` 目录

---

🎉 **开始你的科研辅助之旅吧！**
