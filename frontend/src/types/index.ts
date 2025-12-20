// 任务表单类型
export interface TaskForm {
  task_input: string
  model: string
}

// 任务状态类型
export interface Task {
  task_id: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  task_input: string
  iteration_count?: number
  result?: TaskResult
  error?: string
  created_at?: string
  updated_at?: string
}

// 任务结果类型
export interface TaskResult {
  arxiv_paper_meta?: PaperMetadata
  research_summary?: string
  execution_artifacts?: string[]
  review_feedback?: string
  is_approved?: boolean
  execution_status?: string
  iteration_count?: number
}

// 论文元数据类型
export interface PaperMetadata {
  id: string
  title: string
  authors: string[]
  abstract: string
  published: string
  pdf_url: string
  categories: string[]
}

// 日志类型
export interface Log {
  id: number
  timestamp: string
  agent: string
  action: string
  data?: any
  type?: string
}

// 文件产物类型
export interface Artifact {
  filename: string
  url: string
  path: string
}

// WebSocket消息类型
export interface WebSocketMessage {
  type: 'log' | 'status'
  timestamp: string
  agent?: string
  action?: string
  data?: any
  status?: string
  result?: TaskResult
}

// API响应类型
export interface ApiResponse<T = any> {
  data: T
  success?: boolean
  message?: string
}

