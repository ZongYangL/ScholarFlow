# ScholarFlow Backend

基于多智能体协作与代码沙箱的科研全流程智能辅助系统后端服务。

## 🚀 快速开始

### 1. 环境配置

创建 `.env` 文件：

```bash
cp .env.example .env
# 编辑 .env 文件，添加你的 API 密钥
```

### 2. 安装依赖

```bash
uv sync
```

### 3. 启动服务

```bash
python start.py
```

**启动输出示例**：
```
🚀 启动 ScholarFlow 后端服务...
📍 地址: http://0.0.0.0:8000
📚 API 文档: http://localhost:8000/docs
```

## 📋 项目结构

```
backend/
├── app/                          # 核心应用代码
│   ├── agents/                 # AI 智能体
│   ├── models/                 # 数据模型
│   ├── services/               # 核心服务
│   └── main.py                 # FastAPI 应用
├── start.py             # 简洁启动脚本 ✨
├── .env.example                 # 环境变量配置示例
├── pyproject.toml              # 项目配置
├── uv.lock                    # 依赖锁定文件
└── static/                     # 静态文件目录
```

## 🔧 主要特性

- ✅ 多模型支持（OpenAI GPT、Google Gemini）
- ✅ 灵活的配置管理（环境变量驱动）
- ✅ 运行时模型切换
- ✅ 统一的LLM工厂模式

## 🎯 多模型配置

### 环境变量配置

创建 `.env` 文件（参考 `.env.example`）：

```bash
# OpenAI API
OPENAI_API_KEY=your_openai_key_here

# Google API
GOOGLE_API_KEY=your_google_key_here

# 设置系统默认模型（重要！）
DEFAULT_LLM_MODEL=gpt-5.2

# 服务器配置
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO

# 可选配置
DEFAULT_TEMPERATURE=0.1
MAX_TOKENS=4096
CHROMA_DB_PATH=./chroma_db
```

### 支持的模型

#### OpenAI 模型
- `gpt-3.5-turbo` - 快速，适合简单任务
- `gpt-4` - 强大，适合复杂任务
- `gpt-4-turbo` - 平衡性能和成本
- `gpt-4o` - 最新的多模态模型
- `gpt-5.2` - 最新版本，强大能力
- `gpt-5.2-chat` - 优化的对话版本
- `gpt-5.2-reasoning` - 强化推理能力

#### Google Gemini 模型
- `gemini-pro` - 通用文本生成
- `gemini-pro-vision` - 多模态理解
- `gemini-1.5-pro` - 高性能长文本处理
- `gemini-1.5-flash` - 快速响应版本

### 配置优先级

1. **API 请求参数** - 最高优先级（临时覆盖）
2. **环境变量 `DEFAULT_LLM_MODEL`** - 中等优先级（系统默认）
3. **代码默认值** - 最低优先级（仅作兜底）

## 📡 API 使用

### 核心 API 端点

- **GET** `/api/models` - 获取支持的模型列表
- **POST** `/api/task/create` - 创建新任务
- **GET** `/api/tasks` - 获取任务列表
- **GET** `/api/task/{task_id}` - 获取任务状态
- **WebSocket** `/ws/{task_id}` - 实时任务进度

### API 文档

启动成功后访问：
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 测试 API

```bash
# 获取支持的模型列表
curl http://localhost:8000/api/models

# 创建任务（使用默认模型）
curl -X POST http://localhost:8000/api/task/create \
  -H "Content-Type: application/json" \
  -d '{"task_input": "分析最新的机器学习论文"}'

# 创建任务（指定模型）
curl -X POST http://localhost:8000/api/task/create \
  -H "Content-Type: application/json" \
  -d '{
    "task_input": "分析最新的机器学习论文",
    "model": "gemini-1.5-pro"
  }'
```

## 🛠️ 编程接口使用

### Python 代码示例

```python
from backend.app.services.llm_factory import LLMFactory
from backend.app.services.workflow import ScholarFlow

# 使用系统默认模型
flow = ScholarFlow()
result = await flow.run("分析机器学习论文")

# 临时指定模型
flow = ScholarFlow(model="gpt-5.2")
result = await flow.run("分析机器学习论文")

# 检查模型可用性
if LLMFactory.is_model_available("gpt-5.2"):
    print("GPT-5.2 可用")

if LLMFactory.is_model_available("gemini-pro"):
    print("Gemini Pro 可用")
```

### 自定义模型参数

```python
# 自定义温度和最大令牌数
flow = ScholarFlow(
    model="gpt-4",
    temperature=0.2,
    max_tokens=8000
)

# Gemini 专用参数
flow = ScholarFlow(
    model="gemini-1.5-pro",
    temperature=0.1,
    max_tokens=1048576
)
```

## 🔧 启动脚本说明

### start.py 工作原理

```python
#!/usr/bin/env python3
"""
ScholarFlow Backend Simple Start
自动检测运行路径，避免模块导入问题
"""

import os
import sys
from pathlib import Path

def main():
    # 智能设置 PYTHONPATH
    project_root = Path(__file__).parent
    if project_root.name == "backend":
        # 如果在backend目录内，添加父目录到路径
        project_root = project_root.parent
    sys.path.insert(0, str(project_root))

    if __name__ == "__main__":
        import uvicorn
        from dotenv import load_dotenv

        # 加载环境变量
        load_dotenv()

        # 检查API密钥
        if not os.getenv("OPENAI_API_KEY"):
            print("警告: 未设置OPENAI_API_KEY环境变量")
            print("请设置.env文件或环境变量后再启动")
            sys.exit(1)

        print("🚀 启动 ScholarFlow 后端服务...")
        print(f"📍 地址: http://{os.getenv('HOST', '0.0.0.0')}:{os.getenv('PORT', '8000')}")
        print("📚 API 文档: http://localhost:8000/docs")

        # 启动服务器（不使用reload，避免端口冲突）
        uvicorn.run(
            "app.main:app",
            host=os.getenv("HOST", "0.0.0.0"),
            port=int(os.getenv("PORT", "8000")),
            reload=False,  # 关闭reload避免端口冲突
            log_level=os.getenv("LOG_LEVEL", "info").lower()
        )

if __name__ == "__main__":
    main()
```

## 🔍 故障排除

### 常见启动问题

#### 1. 端口占用
**错误**: `Address already in use`

**解决**：
```bash
# 查看端口占用
lsof -i :8000

# 使用其他端口
PORT=8001 python start.py

# 强制停止占用进程
pkill -f "python.*start.py"
```

#### 2. 模块找不到
**错误**: `ModuleNotFoundError: No module named 'backend'`

**解决**：
- 确保在正确目录：`cd backend`
- 或者手动设置 PYTHONPATH：
  ```bash
  export PYTHONPATH=/path/to/ScholarFlow:$PYTHONPATH
  python start.py
  ```

#### 3. API 密钥无效
**错误**: 请求返回 401 或认证失败

**解决**：
- 检查 `.env` 文件中的密钥是否正确
- 确认密钥有足够额度和权限
- 检查网络连接

#### 4. 依赖缺失
**错误**: `ImportError` 或 `ModuleNotFoundError`

**解决**：
```bash
# 重新安装依赖
uv sync

# 强制重新安装
uv sync --reinstall
```

## 🚀 生产部署

### 进程管理器启动
```bash
# 使用 gunicorn（生产推荐）
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# 使用 systemd
sudo systemctl start scholarflow
```

### Docker 部署
```dockerfile
FROM python:3.11
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8000
CMD ["python", "start.py"]
```

## 📊 监控建议

### 日志监控
```bash
# 查看实时日志
tail -f /var/log/scholarflow.log

# 设置日志级别
LOG_LEVEL=DEBUG
```

### 性能监控
```bash
# 查看资源使用
htop

# 查看网络连接
netstat -tulpn | grep :8000
```

## 📝 开发最佳实践

1. **环境管理**：使用 `.env` 文件管理配置，避免硬编码
2. **模型切换**：通过环境变量控制默认模型，API 请求可临时覆盖
3. **日志级别**：开发用 DEBUG，生产用 INFO
4. **端口选择**：开发避免冲突，生产使用标准端口
5. **依赖管理**：使用 `uv sync` 保持依赖同步
6. **代码热重载**：开发启用 reload，生产关闭 reload

---

🎉 **现在你拥有了完整的 ScholarFlow 启动和管理指南！**

使用 `python start.py` 即可启动支持多模型的后端服务。

