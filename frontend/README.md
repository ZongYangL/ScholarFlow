# ScholarFlow Frontend

基于 Vue 3 + TypeScript + Element Plus 的现代化科研全流程智能辅助系统前端。

## 🚀 快速开始

### 1. 安装依赖

```bash
cd frontend
npm install
```

### 2. 启动开发服务器

```bash
# 确保后端服务已启动 (默认端口 8000)
npm run dev
```

**启动输出示例**：
```
  VITE v5.0.12  ready in 191 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

### 3. 完整启动流程 (前后端)

```bash
# 终端 1: 启动后端服务
cd backend
python start.py

# 终端 2: 启动前端服务
cd frontend
npm run dev
```

### 4. 访问地址

- **前端应用**: [http://localhost:3000](http://localhost:3000)
- **后端 API 文档**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📁 项目结构

```
frontend/
├── src/
│   ├── types/              # TypeScript 类型定义
│   ├── utils/              # 工具函数
│   ├── views/              # 页面组件
│   │   └── Home.vue        # 主要页面 (任务创建、监控、结果展示)
│   ├── router/             # 路由配置
│   ├── stores/             # Pinia 状态管理
│   ├── assets/             # 静态资源 (图片、样式)
│   ├── App.vue             # 根组件
│   ├── main.ts             # 应用入口
│   └── components/         # 可复用组件
├── public/                 # 公共静态文件 (favicon等)
├── package.json            # 项目配置和依赖
├── tsconfig.json           # TypeScript 配置
├── tsconfig.node.json      # Vite 节点环境配置
├── vite.config.ts          # Vite 构建配置
└── dist/                   # 构建输出目录
```

---

## 🛠 技术栈

- **Vue 3 (Composition API)** - 现代响应式框架
- **TypeScript** - 类型安全的 JavaScript 增强
- **Vite** - 下一代前端构建工具，极速热重载
- **Element Plus** - 企业级 UI 组件库
- **Vue Router** - 单页面应用路由管理
- **Pinia** - 现代状态管理库
- **Axios** - 基于 Promise 的 HTTP 客户端

---

## 📡 核心功能

- **任务创建**：通过可视化表单提交科研任务描述，选择 AI 模型。
- **实时监控**：通过 WebSocket 实时接收后端多智能体协作的执行日志。
- **进度追踪**：可视化展示“文献调研 -> 代码生成 -> 代码执行 -> 结果评审”的全流程进度。
- **结果展示**：展示生成的代码、分析结果，并提供生成产物的下载功能。

---

## 🌐 API 集成与配置

### 后端连接

前端默认连接后端地址为 `http://localhost:8000`。

### 环境变量

您可以创建 `.env` 文件来配置不同环境下的 API 地址：

```bash
# .env.development
VITE_API_BASE_URL=http://localhost:8000

# .env.production
VITE_API_BASE_URL=https://api.scholarflow.com
```

---

## 📊 构建与部署

### 生产构建

```bash
npm run build
```

构建产物将生成在 `dist/` 目录下，可以部署到 Nginx、Vercel 或任何静态托管平台。

---

## 📝 开发最佳实践

1. **类型安全**：所有 API 响应和状态对象应在 `src/types/` 中定义接口。
2. **组件化**：复杂的 UI 逻辑应拆分为 `components/` 下的可复用组件。
3. **状态管理**：全局共享数据（如用户信息、全局配置）应使用 Pinia。
4. **代码规范**：项目配置了 ESLint 和 Prettier，建议在保存时自动格式化。

---

🎉 **现在你可以开始探索 ScholarFlow 的前端世界了！**

