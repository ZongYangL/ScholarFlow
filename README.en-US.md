# ScholarFlow

A comprehensive intelligent assistant system for scientific research based on multi-agent collaboration and code sandbox.

---

## 1. Project Overview

### 1.1 Core Features

ScholarFlow is a front-end and back-end separated intelligent scientific research assistant system that leverages multi-agent collaboration to execute the entire scientific research workflow—from literature review, code generation, experimental execution, to results evaluation.

**Front-end and back-end division of labor:**
- **Back-end (Python + FastAPI + LangGraph)**: Provides AI workflow interfaces, implements multi-agent collaboration logic, and handles core functions such as literature retrieval, code generation, and sandbox execution.
- **Front-end (TypeScript + Vue 3 + Element Plus)**: Implements a visual operation interface, providing functions such as task submission, real-time log display, and result download.

### 1.2 Application Scenarios

- **Scientific researchers**: Quickly research the latest papers and generate experimental code.
- **Algorithm engineers**: Automatically implement paper algorithms and verify their effects.
- **Students**: Understand cutting-edge technologies and obtain runnable code examples.
- **Technical verification**: Quickly verify the feasibility of research ideas.

### 1.3 Technology Stack

#### Back-end Technology Stack
- **Core framework**: Python 3.11+, FastAPI 0.104+, LangGraph 0.0.26+
- **AI models**: LangChain, LangChain-OpenAI, LangChain-Google-GenAI
- **Dependency management**: UV (modern Python package management tool)
- **Data processing**: ChromaDB, Sentence-Transformers, ModelScope
- **Document processing**: ArXiv API, PyPDF2
- **Scientific computing**: PyTorch 2.0+, NumPy, Pandas, Matplotlib, Scikit-learn
- **Web services**: Uvicorn, Python-Multipart, Pydantic

#### Front-end Technology Stack
- **Core framework**: TypeScript 5.3+, Vue 3.4+, Vite 5.0+
- **UI component library**: Element Plus 2.8+, @element-plus/icons-vue 2.3+
- **State management**: Pinia 2.1+
- **Routing management**: Vue Router 4.2+
- **HTTP client**: Axios 1.6+
- **Development tools**: Vue-TSC, ESLint, Prettier

#### Architecture and Communication
- **Architecture pattern**: Front-end and back-end separation
- **Communication methods**:
  - **RESTful API**: Task creation, status query, file download
  - **SSE (Server-Sent Events)**: Real-time log push, progress update
- **Cross-domain processing**: FastAPI CORS middleware
- **Data format**: JSON (API), Event Stream (SSE)

---

## 2. Overall System Structure

### 2.1 Directory Structure

```
ScholarFlow/
├── backend/                      # Backend service (FastAPI + LangGraph)
│   ├── app/                      # Core application code
│   │   ├── agents/               # LangGraph intelligent agent modules
│   │   │   ├── base.py           # Intelligent agent base class
│   │   │   ├── researcher.py    # Literature researcher (ArXiv search + RAG)
│   │   │   ├── coder.py          # Code engineer (PyTorch code generation)
│   │   │   ├── executor.py       # Code executor (sandbox environment)
│   │   │   └── reviewer.py       # Reviewer (code quality check)
│   │   ├── services/             # Service layer
│   │   │   ├── workflow.py       # LangGraph workflow orchestration
│   │   │   ├── llm_factory.py    # LLM factory (multi-model support)
│   │   │   ├── arxiv_service.py  # ArXiv API encapsulation
│   │   │   └── rag_service.py    # RAG vector retrieval service
│   │   ├── models/               # Data model
│   │   │   └── state.py          # LangGraph state definition
│   │   └── main.py               # FastAPI application entry
│   ├── static/                   # Static file output directory
│   ├── temp/                     # Temporary file directory
│   ├── chroma_db/                # ChromaDB vector database
│   ├── start.py                  # Backend startup script
│   ├── pyproject.toml            # Project configuration
│   └── .env.example              # Environment variable template
│
├── frontend/                     # Frontend application (Vue 3 + TypeScript)
│   ├── src/                      # Source code directory
│   │   ├── views/                # Page components
│   │   │   └── Home.vue          # Main page
│   │   ├── router/               # Routing configuration
│   │   ├── types/                # TypeScript type definitions
│   │   └── main.ts               # Frontend entry file
│   ├── package.json              # Frontend dependency configuration
│   ├── vite.config.ts            # Vite build configuration
│   └── index.html                # HTML entry
│
├── start.sh                      # One-click startup script
└── README.md                     # Project documentation
```

### 2.2 Backend Module Description

#### Core File Functionality

| File/Directory | Function Description |
|----------------|---------------------|
| **app/main.py** | FastAPI application entry, defines all API routes, CORS configuration, static file mounting |
| **app/services/workflow.py** | LangGraph workflow orchestration core, defines agent execution order, conditional branches, error retry mechanism |
| **app/services/llm_factory.py** | LLM factory class, supports OpenAI (GPT), Google Gemini, DeepSeek and other multi-model dynamic switching |
| **app/services/arxiv_service.py** | ArXiv API encapsulation, implements paper search, PDF download, metadata extraction |
| **app/services/rag_service.py** | RAG vector retrieval service, based on ChromaDB to implement paper content vectorization and similarity retrieval |
| **app/agents/researcher.py** | Literature researcher, executes ArXiv search → PDF parsing → RAG storage → review generation |
| **app/agents/coder.py** | Code engineer, generates PyTorch code based on review / fixes code based on error logs |
| **app/agents/executor.py** | Code executor, runs code in a secure sandbox environment, captures output/errors, collects generated files |
| **app/agents/reviewer.py** | Reviewer, checks code quality, logical consistency, experimental result validity |

#### Key Classes and Functions

**1. LangGraph Workflow (workflow.py)**
```python
class ScholarFlow:
    def _build_workflow(self) -> StateGraph:
        """Build intelligent agent collaboration workflow"""
        # Nodes: researcher → coder → executor → reviewer
        # Conditional edges: execution failure → coder repair (max 2 times)
        #                       review not passed → coder rewrite
        #                       exceeded retry times → downgrade mode (generate report + code package)
```

**2. LLM Factory (llm_factory.py)**
```python
class LLMFactory:
    @classmethod
    def create_llm(cls, model_name: str, **kwargs) -> BaseLanguageModel:
        """Create LLM instance based on model name"""
        # Support OpenAI (gpt-3.5-turbo, gpt-4, gpt-5.2, etc.)
        # Support Gemini (gemini-pro, gemini-1.5-pro, etc.)
        # Support DeepSeek (deepseek-coder)
```

**3. FastAPI Core Routes (main.py)**
```python
@app.post("/api/task/create")           # Create task
@app.get("/api/task/{task_id}/status")  # Query task status
@app.get("/api/task/{task_id}/stream")  # SSE real-time log push
@app.get("/api/task/{task_id}/artifacts") # Get generated files
@app.get("/api/download/{file_path}")   # Download file
@app.get("/api/models")                 # Get supported model list
```

### 2.3 Frontend Module Description

#### Core File Functionality

| File/Directory | Function Description |
|----------------|---------------------|
| **src/views/Home.vue** | Main page component, contains task input form, execution progress display, real-time log panel, result display panel |
| **src/router/index.ts** | Vue Router configuration, defines routing rules |
| **src/types/index.ts** | TypeScript type definitions (TaskForm, Task, Log, Artifact, etc.) |
| **src/main.ts** | Frontend application entry, initializes Vue instance, mounts Element Plus, registers routing |
| **vite.config.ts** | Vite build configuration, sets alias, development server port, CORS configuration |

#### Page Component Logic (Home.vue)

**1. Task Submission Process**
```typescript
const submitTask = async () => {
  // 1. Send POST /api/task/create request
  // 2. Get task_id
  // 3. Immediately establish SSE connection (/api/task/{task_id}/stream)
  // 4. Listen for real-time logs and status updates
}
```

**2. SSE Connection Management**
```typescript
const connectSSE = (taskId: string) => {
  // Create EventSource connection
  // Listen on onmessage: receive logs, status updates, end signal
  // Listen on onerror: automatic reconnection mechanism
  // Heartbeat detection: 30 seconds timeout send heartbeat packet
}
```

**3. Network Fault Tolerance Mechanism**
- Page visibility detection (visibilitychange): automatically reconnect when switching back to the page
- Network status detection (online/offline): automatically reconnect when network is restored
- SSE automatic reconnection: EventSource built-in reconnection mechanism

---

## 3. Core Implementation Logic

### 3.1 Overall Workflow

1. **Frontend submits task** → Backend creates task_id, frontend immediately establishes SSE connection
2. **LangGraph workflow starts** → Executes 4 agent nodes in sequence
3. **Real-time log push** → Each agent pushes execution progress through SSE
4. **Error retry mechanism** → Code execution failure automatically returns Coder for repair (max 2 times)
5. **Downgrade mode** → After exceeding retry times, generate complete report and code package for user download

### 3.2 Backend Core Highlights

#### 3.2.1 LangGraph Workflow Design

**State Management**
- Use `ScholarState` TypedDict to define workflow state
- Contains task input, paper metadata, code content, execution status, iteration count and other fields
- State is passed between agents to achieve data sharing

**Node Definition**
- **Researcher node**: Search ArXiv papers → Download PDF → Vectorize storage → Generate review
- **Coder node**: Generate PyTorch code based on review / Fix code based on error logs
- **Executor node**: Run code in sandbox environment → Capture output → Collect generated files
- **Reviewer node**: Review code quality → Check experimental results → Provide feedback

**Conditional Edge Logic**
```python
def _should_continue_execution(self, state: Dict[str, Any]) -> str:
    """Determine the flow after execution"""
    if state["execution_status"] == "success":
        return "success"  # Enter Reviewer
    elif state["iteration_count"] >= 2:
        return "failed"   # Exceeded retry times, enter downgrade mode
    else:
        return "error"    # Return Coder to repair code
```

**Downgrade Mode**
When code execution fails and exceeds retry times, automatically generate:
- **Research report** (research_report.md): contains paper information, review, failure reasons
- **Code package** (main.py, requirements.txt, README.md): complete local running code
- **Local running guide** (LOCAL_GUIDE.md): environment configuration, troubleshooting

#### 3.2.2 FastAPI Interface Design

**RESTful API Specification**

| Method | Path | Description | Response Format |
|--------|------|-------------|-----------------|
| POST | `/api/task/create` | Create task | `{task_id, status, message}` |
| GET | `/api/task/{task_id}/status` | Query task status | `{task_id, status, result}` |
| GET | `/api/task/{task_id}/stream` | SSE real-time log push | Event Stream |
| GET | `/api/task/{task_id}/artifacts` | Get generated files | `{artifacts: [...]}` |
| GET | `/api/download/{file_path}` | Download file | File |
| GET | `/api/models` | Get supported models | `{providers, default}` |

**SSE Push Mechanism**
- Use `asyncio.Queue` to implement message buffering
- Support heartbeat packet to keep connection (30 seconds timeout)
- Automatically send connection confirmation, log messages, status updates, end signal

**Asynchronous Processing Strategy**
- Use `BackgroundTasks` to execute workflow asynchronously
- Each task has an independent queue
- Timeout control: code execution 300 seconds, SSE heartbeat 30 seconds

#### 3.2.3 Other Highlights

**1. Multi-model Support**
- Support OpenAI (GPT-3.5/4/5.2), Gemini (Pro/Flash), DeepSeek
- Dynamic switching: configured through API parameters or environment variables
- Unified interface: `LLMFactory.create_llm(model_name)` abstracts differences between different providers

**2. RAG Enhanced Retrieval**
- Use ChromaDB to store paper vectors
- Sentence-Transformers (all-MiniLM-L6-v2) generate embeddings
- Similarity retrieval enhances code generation quality

**3. Sandbox Safe Execution**
- Use `subprocess.run()` to isolate execution environment
- Timeout control prevents infinite loops
- Only allow access to `temp/` and `static/` directories

**4. Error Retry Mechanism**
- Code execution failure automatically returns Coder for repair (max 2 times)
- Save error history for LLM reference
- Exceed retry times enter downgrade mode

### 3.3 Frontend Core Highlights

#### 3.3.1 Vue 3 Component-based Design

**Single File Component (SFC) Architecture**
- **Home.vue**: 1121 line single-page application, contains all core functions
- **Composition API**: Use `<script setup>` syntax
- **Reactive data**: Use `ref` and `reactive` to manage state

**TypeScript Type Safety**
- Complete type definitions (`types/index.ts`)
- Compile-time type checking (`vue-tsc`)
- IDE intelligent tips

#### 3.3.2 Element Plus Layout and Interaction

**Layout Components**
- **el-container**: Overall page layout
- **el-header**: Top title bar
- **el-card**: Task card, progress card, log panel, result panel

**Form Components**
- **el-form**: Task input form
- **el-input** (textarea): Task description input
- **el-select**: Model selection dropdown
- **el-switch**: Test mode switch

**Data Display Components**
- **el-steps**: Execution progress bar (4 steps)
- **el-tag**: Log tags, status tags
- **el-descriptions**: Result details display
- **el-alert**: Downgrade mode prompt

### 3.4 Front-end and Back-end Collaboration Process

#### Data Format Examples

**1. Task Creation Request**
```json
{
  "task_input": "Implement a ResNet-18 image classification model and train it on CIFAR-10 dataset",
  "model": "gpt-5.2",
  "dry_run": false
}
```

**2. SSE Log Message**
```json
{
  "type": "log",
  "timestamp": "2025-12-25T10:30:45.123456",
  "agent": "Researcher",
  "action": "正在搜索 ArXiv 论文..."
}
```

**3. SSE Status Message**
```json
{
  "type": "status",
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "completed",
  "timestamp": "2025-12-25T10:35:20.654321"
}
```

---

## 4. Development Environment Setup and Running Instructions

### 4.1 Pre-requisites

| Dependency | Version Requirements | Description |
|-----------|---------------------|-------------|
| **Python** | >= 3.11 | Backend running environment |
| **Node.js** | >= 16.0 | Frontend running environment |
| **UV** | Latest version | Python package management tool (recommended) |
| **OpenAI API Key** | - | Required (or Google API Key) |

**UV Installation (Recommended):**
```bash
# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 4.2 Backend Environment Setup and Running

#### Quick Start (Recommended)

```bash
# 1. Enter backend directory
cd backend

# 2. Configure environment variables
cp .env.example .env
# Edit .env file, add your API key:
# OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
# DEFAULT_LLM_MODEL=gpt-5.2

# 3. Install dependencies (use UV, automatically create virtual environment)
uv sync

# 4. Start backend service
python start.py
```

**Successful startup output:**
```
🚀 Starting ScholarFlow backend service...
📍 Address: http://0.0.0.0:8000
📚 API documentation: http://localhost:8000/docs
```

#### Verify Backend

- **API documentation**: http://localhost:8000/docs
- **Health check**: `curl http://localhost:8000/api/health`

### 4.3 Frontend Environment Setup and Running

```bash
# 1. Enter frontend directory
cd frontend

# 2. Install dependencies
npm install

# 3. Start development server
npm run dev
```

**Successful startup output:**
```
  VITE v5.0.0  ready in 500 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: http://192.168.1.100:3000/
```

Access frontend: **http://localhost:3000**

### 4.4 One-click Startup (Recommended)

```bash
# Grant execution permission (only first time)
chmod +x start.sh

# Start service
./start.sh
```

**Script Functions:**
1. Check UV and Node.js environment
2. Create UV virtual environment
3. Install front-end and back-end dependencies
4. Configure environment variables
5. Start backend and frontend services

**Stop service:** Press `Ctrl+C`

### 4.5 Precautions

#### Environment Variable Configuration (backend/.env)

```bash
# ============ Required Configuration ============
# OpenAI API key (required)
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Default model (required)
DEFAULT_LLM_MODEL=gpt-5.2

# ============ Optional Configuration ============
# Google API key (required for using Gemini)
GOOGLE_API_KEY=your_google_api_key_here

# Custom API address (required for using proxy)
OPENAI_API_BASE=https://your-proxy.com/v1

# Server configuration
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO

# Database configuration
CHROMA_DB_PATH=./chroma_db
EMBEDDING_SOURCE=modelscope
```

#### Troubleshooting

**Backend startup failure:**
```bash
# Check Python version
python --version  # Should be 3.11+

# Check port occupancy
lsof -i :8000  # macOS/Linux

# View detailed logs
LOG_LEVEL=DEBUG python start.py
```

**Frontend startup failure:**
```bash
# Check Node.js version
node --version  # Should be 16+

# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

---

## 5. Results Description

### 5.1 Backend Running Output

- **API documentation**: http://localhost:8000/docs (Swagger UI)
- **Log file**: Console real-time display of task execution progress, error messages
- **Generated files** (static/ directory):
  - Normal mode: `output_*.png`, `loss_*.png` and other chart files
  - Downgrade mode: `research_report_*.md`, `main_*.py`, `requirements_*.txt`, `README_*.md`

### 5.2 Frontend Running Effect

**Main Areas:**
1. **Top title bar**: Display system name and introduction
2. **Task input card**: Task description input, model selection, test mode switch
3. **Execution progress card**: 4-step progress bar (literature research → code generation → code execution → result evaluation)
4. **Left log panel**: Real-time display of agent execution logs
5. **Right result panel**: Display task results, generated files, download buttons

**Core Function Demonstration:**
- Input task description, select model, click "Start Research"
- Real-time view logs: `[Researcher] Starting to search ArXiv papers...`
- View results: Download generated charts, code packages

### 5.3 Key Metrics

- **Interface response speed**: Task creation < 100ms, status query < 50ms
- **Workflow execution efficiency**: Total time 3-7 minutes (complete process)
- **System resource occupancy**: Backend memory 500MB-2GB, frontend memory 100MB-200MB

---

## 6. Extension and Optimization Suggestions

### 6.1 Function Extension Directions

#### Backend Extension
- **Add more workflows**: Data analysis workflow, paper writing workflow
- **Extend API interfaces**: Task history, task pause/resume, result export
- **Add data storage**: Use PostgreSQL instead of memory storage
- **Add user authentication**: OAuth2 login, permission management

#### Frontend Extension
- **Add page functionality**: Task history page, task details page
- **Optimize interactive experience**: Task progress visualization, code highlighting display, chart preview
- **Support multi-language**: Chinese/English
- **Add data visualization**: Task execution time statistics, success rate analysis

### 6.2 Performance Optimization Suggestions

#### Backend Optimization
- **Interface caching**: Use Redis to cache model list, task status
- **LangGraph workflow optimization**: Parallel execution of independent tasks
- **Asynchronous task decomposition**: Use Celery to process long-time tasks
- **Database connection pool**: Optimize database query performance

#### Frontend Optimization
- **Component lazy loading**: Route lazy loading, component on-demand loading
- **Interface request optimization**: Request debounce, request cache
- **Resource packaging optimization**: Code splitting, Gzip compression, CDN acceleration

### 6.3 Deployment Suggestions

#### Backend Deployment
**Use Docker Deployment:**
```bash
# Build image
docker build -t scholarflow-backend .

# Run container
docker run -d -p 8000:8000 \
  -e OPENAI_API_KEY=your_key \
  scholarflow-backend
```

**Use Gunicorn Deployment:**
```bash
gunicorn app.main:app \
  -w 4 \
  -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

#### Frontend Deployment
**Build static files:**
```bash
npm run build
# Deploy dist/ directory to Nginx/OSS
```

**Nginx Configuration:**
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

#### Overall Deployment
- **Docker Compose**: One-click deployment of front-end and back-end + database
- **Kubernetes**: Container orchestration, automatic scaling
- **CI/CD**: GitHub Actions automatic building and deployment

---

## 7. Common Questions

### Q1: How to switch AI models?
**A:** Select the model from the "Model Selection" dropdown box on the frontend page, or set `DEFAULT_LLM_MODEL` in `backend/.env`.

### Q2: What to do if code execution fails?
**A:** The system will automatically retry 2 times. After exceeding retry times, it will enter downgrade mode and generate a research report and code package for local running.

### Q3: How to add a new AI model?
**A:** Add the new model to the `OPENAI_MODELS` or `GEMINI_MODELS` dictionary in `backend/app/services/llm_factory.py`.

### Q4: How to customize the workflow?
**A:** Modify the `_build_workflow()` method in `backend/app/services/workflow.py` to add new nodes and edges.

### Q5: How to deploy to production environment?
**A:** Refer to Section 6.3 of the deployment suggestions, it is recommended to use Docker + Nginx scheme.

---

**Thank you for using ScholarFlow!** 🎓✨
