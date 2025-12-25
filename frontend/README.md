# ScholarFlow Frontend

基于 Vue 3 + TypeScript + Element Plus 的现代化科研全流程智能辅助系统前端

---

## 📖 目录

- [项目介绍](#项目介绍)
- [技术栈](#技术栈)
- [项目结构](#项目结构)
- [快速开始](#快速开始)
- [核心功能](#核心功能)
- [开发指南](#开发指南)
- [构建与部署](#构建与部署)
- [配置说明](#配置说明)
- [故障排除](#故障排除)

---

## 项目介绍

ScholarFlow Frontend 是一个基于 **Vue 3 + TypeScript** 的现代化单页应用（SPA），提供可视化的科研任务提交、实时进度监控、结果展示和文件下载功能。

### 核心特性

- ✅ **Vue 3 组合式 API**：使用 `<script setup>` 语法，代码更简洁、性能更优
- ✅ **TypeScript 类型安全**：完整的类型定义，编译时错误检查，IDE 智能提示
- ✅ **Element Plus UI**：企业级组件库，开箱即用，响应式设计
- ✅ **SSE 实时通信**：通过 Server-Sent Events 实时接收后端日志推送
- ✅ **Pinia 状态管理**：现代化的 Vue 状态管理库
- ✅ **Vue Router 路由**：单页面应用路由管理
- ✅ **Vite 构建工具**：极速热重载，快速构建
- ✅ **网络容错机制**：自动重连、心跳检测、页面可见性检测

---

## 技术栈

### 核心框架
- **Vue 3** 3.4+ - 渐进式 JavaScript 框架（Composition API）
- **TypeScript** 5.3+ - 类型安全的 JavaScript 超集
- **Vite** 5.0+ - 下一代前端构建工具

### UI 组件库
- **Element Plus** 2.8+ - 企业级 Vue 3 组件库
- **@element-plus/icons-vue** 2.3+ - Element Plus 图标库

### 状态管理与路由
- **Pinia** 2.1+ - Vue 3 官方推荐的状态管理库
- **Vue Router** 4.2+ - Vue 官方路由管理器

### HTTP 与通信
- **Axios** 1.6+ - 基于 Promise 的 HTTP 客户端
- **EventSource** - 原生 SSE（Server-Sent Events）支持

### 开发工具
- **Vue-TSC** 1.8+ - TypeScript 类型检查
- **ESLint** 8.57+ - 代码质量检查
- **Prettier** 3.2+ - 代码格式化
- **@vue/eslint-config-typescript** - TypeScript ESLint 配置
- **@vue/eslint-config-prettier** - Prettier ESLint 配置

---

## 项目结构

```
frontend/
├── src/                          # 源代码目录
│   ├── views/                    # 页面组件
│   │   └── Home.vue              # 主页面（1121 行）
│   │                             #   - 任务输入表单
│   │                             #   - 执行进度展示
│   │                             #   - 实时日志面板
│   │                             #   - 结果展示面板
│   │
│   ├── components/               # 公共组件
│   │   └── (可扩展)              # 如 TaskCard、LogPanel 等
│   │
│   ├── router/                   # 路由配置
│   │   └── index.ts              # Vue Router 配置
│   │
│   ├── stores/                   # Pinia 状态管理
│   │   └── (可扩展)              # 如 taskStore、userStore 等
│   │
│   ├── types/                    # TypeScript 类型定义
│   │   └── index.ts              # 全局类型定义
│   │                             #   - TaskForm, Task, Log, Artifact
│   │                             #   - WebSocketMessage, ApiResponse
│   │
│   ├── utils/                    # 工具函数
│   │   └── (可扩展)              # 如 request.ts、format.ts 等
│   │
│   ├── assets/                   # 静态资源
│   │   ├── images/               # 图片资源
│   │   └── styles/               # 全局样式
│   │
│   ├── App.vue                   # 根组件
│   └── main.ts                   # 应用入口
│
├── public/                       # 公共静态文件
│   └── favicon.ico               # 网站图标
│
├── dist/                         # 构建输出目录
│   ├── assets/                   # 打包后的资源
│   └── index.html                # 入口 HTML
│
├── package.json                  # 项目配置和依赖
├── package-lock.json             # NPM 依赖锁定文件
├── tsconfig.json                 # TypeScript 配置
├── tsconfig.node.json            # Vite 节点环境 TS 配置
├── vite.config.ts                # Vite 构建配置
├── index.html                    # HTML 入口模板
└── README.md                     # 本文档
```

### 核心文件说明

| 文件 | 功能描述 |
|------|---------|
| **src/views/Home.vue** | 主页面组件（1121 行），包含任务输入表单、执行进度展示、实时日志面板、结果展示面板 |
| **src/router/index.ts** | Vue Router 配置，定义路由规则（/ 和 /dashboard 均指向 Home.vue） |
| **src/types/index.ts** | TypeScript 类型定义（TaskForm、Task、Log、Artifact、WebSocketMessage 等） |
| **src/main.ts** | 前端应用入口，初始化 Vue 实例、挂载 Element Plus、注册路由和状态管理 |
| **vite.config.ts** | Vite 构建配置，设置别名（@）、开发服务器端口（3000）、CORS 配置 |
| **package.json** | 前端依赖管理，定义脚本命令（dev、build、lint、format） |

---

## 快速开始

### 1. 环境要求

- **Node.js**: >= 16.0
- **NPM/Yarn/PNPM**: 任意包管理工具
- **后端服务**: 确保后端服务已启动（默认端口 8000）

### 2. 安装依赖

```bash
# 进入前端目录
cd frontend

# 使用 NPM
npm install

# 或使用 Yarn
yarn install

# 或使用 PNPM
pnpm install
```

### 3. 启动开发服务器

```bash
npm run dev
```

**启动成功输出：**
```
  VITE v5.0.0  ready in 500 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: http://192.168.1.100:3000/
  ➜  press h to show help
```

### 4. 访问应用

- **前端界面**: http://localhost:3000
- **后端 API 文档**: http://localhost:8000/docs

### 5. 完整启动流程（前后端）

```bash
# 终端 1: 启动后端服务
cd backend
python start.py

# 终端 2: 启动前端服务
cd frontend
npm run dev
```

---

## 核心功能

### 1. 任务提交

**功能描述：**
- 输入任务描述（如"实现 ResNet-18 图像分类模型"）
- 选择 AI 模型（gpt-5.2、gemini-3-pro-preview、deepseek-coder）
- 开启测试模式（模拟运行，不调用真实 AI）

**技术实现：**
```typescript
const submitTask = async () => {
  // 1. 发送 POST /api/task/create 请求
  const response = await axios.post(`${API_BASE}/task/create`, taskForm)
  const taskId = response.data.task_id

  // 2. 立即建立 SSE 连接
  connectSSE(taskId)

  // 3. 显示成功提示
  ElMessage.success('任务创建成功，正在处理...')
}
```

### 2. 实时日志展示

**功能描述：**
- 通过 SSE（Server-Sent Events）实时接收后端日志
- 按时间顺序展示日志条目
- 显示智能体名称（Researcher、Coder、Executor、Reviewer）
- 自动滚动到最新日志

**技术实现：**
```typescript
const connectSSE = (taskId: string) => {
  const sseUrl = `${API_BASE}/task/${taskId}/stream`
  eventSource = new EventSource(sseUrl)

  eventSource.onmessage = (event) => {
    const data = JSON.parse(event.data)

    if (data.type === 'log') {
      addLog(data)  // 添加到日志列表
      updateStep(data.agent)  // 更新进度步骤
    } else if (data.type === 'status') {
      updateTaskStatus(data)  // 更新任务状态
    } else if (data.type === 'end') {
      eventSource.close()  // 关闭连接
    }
  }
}
```

### 3. 执行进度跟踪

**功能描述：**
- 可视化展示 4 步执行进度
- 步骤：文献调研 → 代码生成 → 代码执行 → 结果评审
- 根据当前智能体自动更新进度

**技术实现：**
```typescript
const updateStep = (agent: string) => {
  const stepMap: Record<string, number> = {
    'Researcher': 0,
    'Coder': 1,
    'Executor': 2,
    'Reviewer': 3
  }
  if (stepMap[agent] !== undefined) {
    currentStep.value = Math.max(currentStep.value, stepMap[agent] + 1)
  }
}
```

### 4. 结果展示

**正常模式：**
- 显示任务状态（✅ 完成）
- 展示生成的文件列表（图表、代码等）
- 提供文件下载功能

**降级模式：**
- 显示警告提示（⚠️ 降级完成）
- 提供研究报告下载
- 提供代码包下载（main.py、requirements.txt、README.md）

**技术实现：**
```typescript
const downloadFile = async (filePath: string, filename: string) => {
  const url = `http://localhost:8000/api/download/${filePath}`
  const response = await fetch(url)
  const blob = await response.blob()
  const blobUrl = window.URL.createObjectURL(blob)

  const link = document.createElement('a')
  link.href = blobUrl
  link.download = filename
  link.click()

  window.URL.revokeObjectURL(blobUrl)
}
```

### 5. 网络容错机制

**功能描述：**
- 页面可见性检测：切换回页面时自动重连 SSE
- 网络状态检测：网络恢复时自动重连
- SSE 自动重连：EventSource 内置重连机制
- 心跳检测：30 秒超时发送心跳包

**技术实现：**
```typescript
// 页面可见性检测
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible' && currentTask.value) {
    if (!eventSource || eventSource.readyState === EventSource.CLOSED) {
      connectSSE(currentTask.value.task_id)
    }
  }
})

// 网络状态检测
window.addEventListener('online', () => {
  if (currentTask.value && currentTask.value.status === 'running') {
    if (!eventSource || eventSource.readyState === EventSource.CLOSED) {
      connectSSE(currentTask.value.task_id)
    }
  }
})
```

---

## 开发指南

### 开发环境设置

```bash
# 1. 克隆项目
git clone <repository-url>
cd ScholarFlow/frontend

# 2. 安装依赖
npm install

# 3. 启动开发服务器
npm run dev

# 4. 在浏览器中访问
# http://localhost:3000
```

### 代码规范

- **Vue 版本**: Vue 3（Composition API）
- **TypeScript 版本**: >= 5.3
- **代码风格**: ESLint + Prettier
- **组件命名**: PascalCase（如 `TaskCard.vue`）
- **文件命名**: kebab-case（如 `task-card.vue`）

### 添加新页面

```typescript
// 1. 在 src/views/ 目录下创建新页面组件
// src/views/TaskHistory.vue

<template>
  <div class="task-history">
    <h1>任务历史</h1>
    <!-- 页面内容 -->
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const tasks = ref([])
</script>

// 2. 在 router/index.ts 中注册路由
const routes = [
  {
    path: '/history',
    name: 'History',
    component: () => import('@/views/TaskHistory.vue')
  }
]
```

### 添加新组件

```typescript
// 1. 在 src/components/ 目录下创建新组件
// src/components/TaskCard.vue

<template>
  <el-card class="task-card">
    <template #header>
      <span>{{ task.task_input }}</span>
    </template>
    <div>{{ task.status }}</div>
  </el-card>
</template>

<script setup lang="ts">
import { defineProps } from 'vue'
import type { Task } from '@/types'

const props = defineProps<{
  task: Task
}>()
</script>

// 2. 在页面中使用
import TaskCard from '@/components/TaskCard.vue'
```

### 添加新的类型定义

```typescript
// 在 src/types/index.ts 中添加

export interface NewType {
  id: string
  name: string
  // ...
}
```

### 使用 Pinia 状态管理

```typescript
// 1. 创建 store
// src/stores/taskStore.ts

import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Task } from '@/types'

export const useTaskStore = defineStore('task', () => {
  const currentTask = ref<Task | null>(null)
  const logs = ref<Log[]>([])

  const submitTask = async (taskInput: string) => {
    // 提交任务逻辑
  }

  return { currentTask, logs, submitTask }
})

// 2. 在组件中使用
import { useTaskStore } from '@/stores/taskStore'

const taskStore = useTaskStore()
taskStore.submitTask('实现 ResNet-18')
```

---

## 构建与部署

### 生产构建

```bash
# 构建生产版本
npm run build

# 预览构建结果
npm run preview
```

**构建产物：**
- 输出目录：`dist/`
- 资源文件：`dist/assets/`
- 入口文件：`dist/index.html`

### 部署到 Nginx

```bash
# 1. 构建生产版本
npm run build

# 2. 复制 dist/ 目录到服务器
scp -r dist/ user@server:/var/www/scholarflow/

# 3. 配置 Nginx
```

**Nginx 配置示例：**
```nginx
server {
    listen 80;
    server_name scholarflow.example.com;

    root /var/www/scholarflow/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /api/task {
        proxy_pass http://localhost:8000;
        proxy_set_header Connection '';
        proxy_http_version 1.1;
        chunked_transfer_encoding off;
        proxy_buffering off;
        proxy_cache off;
    }
}
```

### 部署到 Vercel

```bash
# 1. 安装 Vercel CLI
npm install -g vercel

# 2. 登录 Vercel
vercel login

# 3. 部署
vercel
```

### 部署到 OSS（静态托管）

```bash
# 1. 构建生产版本
npm run build

# 2. 上传到 OSS
# 使用 OSS 客户端或命令行工具上传 dist/ 目录

# 3. 配置 CDN 加速
```

---

## 配置说明

### 环境变量

**开发环境（.env.development）：**
```bash
VITE_API_BASE_URL=http://localhost:8000
```

**生产环境（.env.production）：**
```bash
VITE_API_BASE_URL=https://api.scholarflow.com
```

### Vite 配置（vite.config.ts）

```typescript
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')  // 路径别名
    }
  },
  server: {
    host: '0.0.0.0',  // 监听所有地址
    port: 3000,       // 端口号
    open: true,       // 自动打开浏览器
    cors: true,       // 启用 CORS
    proxy: false      // 不使用代理（直接请求后端）
  },
  build: {
    outDir: 'dist',   // 输出目录
    sourcemap: false, // 不生成 sourcemap
    minify: 'esbuild' // 使用 esbuild 压缩
  }
})
```

### TypeScript 配置（tsconfig.json）

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "jsx": "preserve",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "esModuleInterop": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "skipLibCheck": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"]
    }
  },
  "include": ["src/**/*.ts", "src/**/*.vue"],
  "exclude": ["node_modules", "dist"]
}
```

---

## 故障排除

### 常见问题

#### 1. 依赖安装失败

**错误**: `npm ERR! code ERESOLVE`

**解决**：
```bash
# 清除缓存
npm cache clean --force

# 删除 node_modules 和 package-lock.json
rm -rf node_modules package-lock.json

# 重新安装
npm install

# 或使用 --legacy-peer-deps
npm install --legacy-peer-deps
```

#### 2. 端口占用

**错误**: `Port 3000 is already in use`

**解决**：
```bash
# 查看端口占用
lsof -i :3000  # macOS/Linux
netstat -ano | findstr :3000  # Windows

# 使用其他端口
npm run dev -- --port 3001

# 或在 vite.config.ts 中修改端口
server: {
  port: 3001
}
```

#### 3. 无法连接后端

**错误**: `Network Error` 或 `CORS Error`

**解决**：
- 确认后端服务已启动（http://localhost:8000）
- 检查后端 CORS 配置
- 检查防火墙设置
- 使用浏览器开发者工具查看网络请求

#### 4. TypeScript 类型错误

**错误**: `Type 'xxx' is not assignable to type 'yyy'`

**解决**：
```bash
# 运行类型检查
npm run build

# 查看详细错误
vue-tsc --noEmit

# 忽略类型错误（不推荐）
// @ts-ignore
```

#### 5. Element Plus 样式问题

**错误**: 组件样式不生效

**解决**：
```typescript
// 确保在 main.ts 中导入了 Element Plus 样式
import 'element-plus/dist/index.css'

// 或按需导入
import 'element-plus/theme-chalk/index.css'
```

#### 6. SSE 连接失败

**错误**: `EventSource failed`

**解决**：
- 确认后端 SSE 端点正常（/api/task/{task_id}/stream）
- 检查浏览器控制台错误信息
- 查看后端日志
- 使用调试函数：`debugSSE()`（已在 Home.vue 中暴露）

### 调试技巧

```typescript
// 1. 使用 Vue Devtools
// 安装 Vue Devtools 浏览器插件

// 2. 查看 SSE 连接状态
// 在浏览器控制台中调用
debugSSE()

// 3. 查看任务状态
console.log(currentTask.value)

// 4. 查看日志列表
console.log(logs.value)

// 5. 查看 SSE 连接状态
console.log(wsConnectionStatus.value)
console.log(eventSource?.readyState)
```

---

## 开发最佳实践

1. **类型安全**：所有 API 响应和状态对象应在 `src/types/` 中定义接口
2. **组件化**：复杂的 UI 逻辑应拆分为 `components/` 下的可复用组件
3. **状态管理**：全局共享数据（如用户信息、全局配置）应使用 Pinia
4. **代码规范**：项目配置了 ESLint 和 Prettier，建议在保存时自动格式化
5. **错误处理**：使用 try-catch 捕获异常，显示友好的错误提示
6. **网络容错**：实现自动重连、心跳检测、超时处理
7. **性能优化**：使用懒加载、代码分割、防抖节流
8. **可访问性**：使用语义化 HTML、ARIA 属性、键盘导航
9. **国际化**：使用 vue-i18n 支持多语言
10. **单元测试**：为关键功能编写测试用例

---

## 脚本命令

```bash
# 开发
npm run dev          # 启动开发服务器
npm run build        # 构建生产版本
npm run preview      # 预览构建结果

# 代码质量
npm run lint         # 运行 ESLint 检查
npm run format       # 运行 Prettier 格式化

# 类型检查
vue-tsc --noEmit     # TypeScript 类型检查
```

---

**访问 http://localhost:3000 开始使用 ScholarFlow！** 🎓✨

