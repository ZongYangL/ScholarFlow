<template>
  <div class="home-container">
    <el-container>
      <!-- 头部 -->
      <el-header class="header" height="auto">
        <div class="header-content">
          <h1 class="title">🎓 ScholarFlow</h1>
          <p class="subtitle">基于多智能体协作的科研全流程智能辅助系统</p>
        </div>
      </el-header>

      <!-- 主要内容 -->
      <el-main class="main-content">
        <!-- 连接状态指示器 -->
        <div class="ws-status-indicator" v-if="currentTask">
          <span class="status-dot" :class="wsConnectionStatus"></span>
          <span class="status-text">
            连接状态: {{
              wsConnectionStatus === 'connected' ? '已连接' :
              wsConnectionStatus === 'connecting' ? '连接中' :
              wsConnectionStatus === 'reconnecting' ? '重连中' :
              '已断开'
            }}
          </span>
        </div>

        <!-- 任务输入区域 -->
        <el-card class="task-card">
          <template #header>
            <div class="card-header">
              <el-icon><Search /></el-icon>
              <span>研究任务</span>
            </div>
          </template>

          <el-form :model="taskForm" label-width="80px">
            <el-form-item label="任务描述">
              <el-input
                v-model="taskForm.task_input"
                type="textarea"
                :rows="3"
                placeholder="请描述您想要研究的任务，例如：实现一个ResNet图像分类模型"
                :disabled="isProcessing"
                maxlength="500"
                show-word-limit
              />
            </el-form-item>

            <el-form-item label="模型选择">
              <el-select
                v-model="taskForm.model"
                placeholder="选择AI模型"
                :disabled="isProcessing"
                style="width: 100%"
              >
                <el-option label="gemini-3-pro-preview" value="gemini-3-pro-preview"></el-option>
                <el-option label="gpt-5" value="gpt-5"></el-option>
                <el-option label="deepseek-coder" value="deepseek-coder"></el-option>
              </el-select>
            </el-form-item>

            <el-form-item label="测试模式">
              <el-switch v-model="taskForm.dry_run" active-text="开启模拟运行" inactive-text="真实 AI 运行" />
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                @click="submitTask"
                :loading="isProcessing"
                :disabled="!taskForm.task_input.trim()"
                size="large"
              >
                <el-icon v-if="!isProcessing"><MagicStick /></el-icon>
                {{ isProcessing ? '处理中...' : '开始研究' }}
              </el-button>

              <el-button
                v-if="currentTask"
                @click="clearTask"
                :disabled="isProcessing"
                size="large"
              >
                <el-icon><Delete /></el-icon>
                清除任务
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <!-- 进度显示 -->
        <el-card v-if="isProcessing" class="progress-card">
          <template #header>
            <div class="card-header">
              <el-icon><Timer /></el-icon>
              <span>执行进度</span>
            </div>
          </template>

          <el-steps :active="currentStep" finish-status="success">
            <el-step title="文献调研" description="搜索ArXiv论文"></el-step>
            <el-step title="代码生成" description="编写PyTorch代码"></el-step>
            <el-step title="代码执行" description="运行并验证代码"></el-step>
            <el-step title="结果评审" description="质量检查"></el-step>
          </el-steps>
        </el-card>

        <!-- 主要内容区域 -->
        <div class="content-panels">
          <!-- 左侧：实时日志 -->
          <el-card class="log-panel">
            <template #header>
              <div class="card-header">
                <el-icon><Document /></el-icon>
                <span>执行日志</span>
                <el-button
                  style="float: right; padding: 3px 0"
                  type="primary"
                  link
                  @click="clearLogs"
                  size="small"
                >
                  清空
                </el-button>
              </div>
            </template>

            <div class="log-container" ref="logContainer">
              <div v-if="logs.length === 0" class="empty-state">
                暂无日志信息
              </div>
              <div
                v-for="log in logs"
                :key="log.id"
                class="log-entry"
              >
                <div class="log-time">{{ formatTime(log.timestamp) }}</div>
                <el-tag class="log-agent" size="small">{{ log.agent }}</el-tag>
                <div class="log-content">{{ log.action }}</div>
              </div>
            </div>
          </el-card>

          <!-- 右侧：结果展示 -->
          <el-card class="result-panel">
            <template #header>
              <div class="card-header">
                <el-icon><DataAnalysis /></el-icon>
                <span>执行结果</span>
              </div>
            </template>

            <div class="result-container">
              <div v-if="!currentTask" class="empty-state">
                请先创建研究任务
              </div>

              <div v-else-if="currentTask.status === 'pending'" class="empty-state">
                任务准备中...
              </div>

              <div v-else-if="currentTask.status === 'running'" class="loading-state">
                <el-icon class="is-loading"><Loading /></el-icon>
                <div style="margin-left: 15px;">正在处理中...</div>
              </div>

              <div v-else-if="currentTask.status === 'completed' || currentTask.status === 'completed_with_fallback'" class="success-state">
                <!-- 降级模式提示 -->
                <el-alert
                  v-if="currentTask.fallback_mode"
                  title="代码执行失败，但已生成完整的研究报告和代码包"
                  type="warning"
                  :closable="false"
                  show-icon
                  style="margin-bottom: 20px"
                >
                  <template #default>
                    <p>虽然代码在自动执行环境中遇到问题，但我们已为您准备了：</p>
                    <ul style="margin: 10px 0; padding-left: 20px">
                      <li>📄 完整的文献研究报告</li>
                      <li>💻 可在本地运行的代码包</li>
                      <li>📖 详细的运行指南</li>
                    </ul>
                  </template>
                </el-alert>

                <el-descriptions title="任务结果" :column="1" border>
                  <el-descriptions-item label="任务输入">
                    {{ currentTask.task_input }}
                  </el-descriptions-item>
                  <el-descriptions-item label="执行状态">
                    <el-tag
                      :type="currentTask.fallback_mode ? 'warning' : 'success'"
                    >
                      {{ currentTask.fallback_mode ? '降级完成' : '完成' }}
                    </el-tag>
                  </el-descriptions-item>
                </el-descriptions>

                <!-- 研究报告（降级模式） -->
                <div v-if="currentTask.fallback_mode && currentTask.research_report" class="report-section" style="margin-top: 20px">
                  <h4>📄 研究报告</h4>
                  <el-button
                    type="primary"
                    @click="downloadFile(currentTask.research_report, '研究报告.md')"
                    style="margin-top: 10px"
                  >
                    <el-icon><Download /></el-icon>
                    下载研究报告
                  </el-button>
                </div>

                <!-- 代码包（降级模式） -->
                <div v-if="currentTask.fallback_mode && currentTask.code_package" class="code-package-section" style="margin-top: 20px">
                  <h4>💻 代码包</h4>
                  <div class="code-files" style="margin-top: 10px">
                    <div class="artifact-item">
                      <el-icon><Document /></el-icon>
                      <span class="artifact-name">main.py</span>
                      <el-button
                        type="primary"
                        link
                        @click="downloadFile(currentTask.code_package.main_code, 'main.py')"
                        size="small"
                      >
                        下载
                      </el-button>
                    </div>
                    <div class="artifact-item">
                      <el-icon><Document /></el-icon>
                      <span class="artifact-name">requirements.txt</span>
                      <el-button
                        type="primary"
                        link
                        @click="downloadFile(currentTask.code_package.requirements, 'requirements.txt')"
                        size="small"
                      >
                        下载
                      </el-button>
                    </div>
                    <div class="artifact-item">
                      <el-icon><Document /></el-icon>
                      <span class="artifact-name">README.md</span>
                      <el-button
                        type="primary"
                        link
                        @click="downloadFile(currentTask.code_package.readme, 'README.md')"
                        size="small"
                      >
                        下载
                      </el-button>
                    </div>
                  </div>
                </div>

                <!-- 生成的文件（正常模式） -->
                <div v-if="!currentTask.fallback_mode && artifacts.length > 0" class="artifacts-section" style="margin-top: 20px">
                  <h4>📁 生成的文件</h4>
                  <div v-for="artifact in artifacts" :key="artifact.filename" class="artifact-item">
                    <el-icon><Document /></el-icon>
                    <span class="artifact-name">{{ artifact.filename }}</span>
                    <div class="artifact-actions">
                      <el-button
                        type="primary"
                        link
                        @click="downloadArtifact(artifact)"
                        size="small"
                      >
                        下载
                      </el-button>
                    </div>
                  </div>
                </div>
              </div>

              <div v-else-if="currentTask.status === 'failed'" class="error-state">
                <el-result
                  icon="error"
                  title="任务执行失败"
                  :sub-title="currentTask.failure_reason || currentTask.error || '代码执行失败'"
                >
                  <template #default>
                    <!-- 失败原因 -->
                    <div v-if="currentTask.failure_summary" class="failure-info">
                      <el-alert
                        :title="currentTask.failure_summary"
                        type="error"
                        :closable="false"
                        show-icon
                        style="margin-bottom: 20px"
                      />
                    </div>

                    <!-- 最后的代码 -->
                    <div v-if="currentTask.final_code" class="final-code-section" style="margin-bottom: 20px">
                      <h4 style="margin-bottom: 10px">📝 最后生成的代码</h4>
                      <el-input
                        v-model="currentTask.final_code"
                        type="textarea"
                        :rows="10"
                        readonly
                        class="code-textarea"
                        style="font-family: 'Courier New', monospace"
                      />
                      <el-button
                        type="primary"
                        size="small"
                        @click="copyCode(currentTask.final_code)"
                        style="margin-top: 10px"
                      >
                        复制代码
                      </el-button>
                    </div>

                    <!-- 错误日志 -->
                    <div v-if="currentTask.final_error" class="error-logs-section">
                      <h4 style="margin-bottom: 10px">🐛 错误日志</h4>
                      <el-input
                        v-model="currentTask.final_error"
                        type="textarea"
                        :rows="8"
                        readonly
                        class="error-textarea"
                        style="font-family: 'Courier New', monospace"
                      />
                    </div>
                  </template>
                  <template #extra>
                    <el-button type="primary" @click="currentTask = null">返回</el-button>
                  </template>
                </el-result>
              </div>
            </div>
          </el-card>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, nextTick, onUnmounted, watchEffect } from 'vue'
import { ElMessage, ElNotification } from 'element-plus'
import { Search, MagicStick, Delete, Timer, Document, DataAnalysis, Loading } from '@element-plus/icons-vue'
import axios from 'axios'
import type { TaskForm, Task, Log, Artifact } from '@/types'

// 响应式数据
const taskForm = reactive<TaskForm & { dry_run: boolean }>({
  task_input: '',
  model: 'deepseek-coder',
  dry_run: false
})

const isProcessing = ref(false)
const currentTask = ref<Task | null>(null)
const logs = ref<Log[]>([])
const artifacts = ref<Artifact[]>([])
const logContainer = ref<HTMLElement>()

// 当前步骤
const currentStep = ref(0)

// API 基础URL
const API_BASE = 'http://localhost:8000/api'

// SSE 连接管理（替换 WebSocket）
let eventSource: EventSource | null = null

// 连接状态
const wsConnectionStatus = ref<'disconnected' | 'connecting' | 'connected' | 'reconnecting'>('disconnected')

// 提交任务
const submitTask = async () => {
  if (!taskForm.task_input.trim()) {
    ElMessage.warning('请输入任务描述')
    return
  }

  try {
    isProcessing.value = true
    logs.value = []
    artifacts.value = []
    currentStep.value = 0

    // 先创建任务获取 task_id，但不立即执行
    const response = await axios.post(`${API_BASE}/task/create`, taskForm)
    const taskId = response.data.task_id

    currentTask.value = {
      task_id: taskId,
      status: response.data.status,
      task_input: taskForm.task_input,
      iteration_count: 0
    }

    // 立即连接 SSE（在任务开始执行前）
    connectSSE(taskId)

    // 等待一小段时间确保 SSE 连接建立
    await new Promise(resolve => setTimeout(resolve, 100))

    ElMessage.success('任务创建成功，正在处理...')

  } catch (error: any) {
    console.error('创建任务失败:', error)
    ElMessage.error('创建任务失败: ' + (error.response?.data?.detail || error.message))
    isProcessing.value = false
  }
}

// 连接 SSE（替换 WebSocket）
const connectSSE = (taskId: string) => {
  // 如果已有连接，先关闭
  if (eventSource) {
    eventSource.close()
    eventSource = null
  }

  const sseUrl = `${API_BASE}/task/${taskId}/stream`
  console.log('🔗 正在连接 SSE:', sseUrl)
  wsConnectionStatus.value = 'connecting'

  eventSource = new EventSource(sseUrl)

  eventSource.onopen = () => {
    console.log('✅ SSE 连接已建立')
    wsConnectionStatus.value = 'connected'
    ElMessage.success('连接已建立')
  }

  eventSource.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      console.log('收到 SSE 消息:', data)

      if (data.type === 'connected') {
        console.log('SSE 连接确认:', data.task_id)
      } else if (data.type === 'log') {
        addLog(data)
        updateStep(data.agent)
      } else if (data.type === 'status') {
        console.log('更新任务状态:', data.status)
        updateTaskStatus(data)
      } else if (data.type === 'end') {
        console.log('任务结束，关闭 SSE 连接')
        // 主动查询最终状态（兜底）
        fetchFinalTaskStatus(data.task_id, data.final_status)
        if (eventSource) {
          eventSource.close()
          eventSource = null
        }
        wsConnectionStatus.value = 'disconnected'
      } else if (data.type === 'heartbeat') {
        // 心跳包，保持连接
        console.log('收到心跳包')
      }
    } catch (e) {
      console.error('解析 SSE 消息失败:', e)
    }
  }

  eventSource.onerror = (error) => {
    console.error('❌ SSE 连接错误:', error)
    wsConnectionStatus.value = 'disconnected'

    // EventSource 会自动重连，无需手动处理
    // 如果连接关闭，清理资源
    if (eventSource && eventSource.readyState === EventSource.CLOSED) {
      console.log('SSE 连接已关闭')
      eventSource = null
    }
  }
}

// 添加日志
const addLog = (logData: any) => {
  const logEntry: Log = {
    id: Date.now() + Math.random(),
    timestamp: logData.timestamp || new Date().toISOString(),
    agent: logData.agent || 'System',
    action: logData.action || '',
    data: logData.data
  }
  logs.value.push(logEntry)

  // 自动滚动到底部
  nextTick(() => {
    if (logContainer.value) {
      logContainer.value.scrollTop = logContainer.value.scrollHeight
    }
  })
}

// 更新步骤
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

// 更新任务状态
const updateTaskStatus = async (statusData: any) => {
  console.log('updateTaskStatus被调用, statusData:', statusData)
  console.log('currentTask.value:', currentTask.value)

  if (currentTask.value) {
    // 使用Object.assign确保Vue能检测到变化，包括失败信息
    const updatedTask = Object.assign({}, currentTask.value, {
      status: statusData.status,
      result: statusData.result,
      failure_reason: statusData.failure_reason,
      failure_summary: statusData.failure_summary,
      final_code: statusData.final_code,
      final_error: statusData.final_error
    })

    console.log('更新后的任务状态:', updatedTask)
    currentTask.value = updatedTask

    if (statusData.status === 'completed') {
      console.log('任务完成，停止处理中状态')
      isProcessing.value = false
      await loadArtifacts()
      ElNotification({
        title: '任务完成',
        message: '研究任务已成功完成！',
        type: 'success'
      })
    } else if (statusData.status === 'failed') {
      console.log('任务失败，停止处理中状态')
      isProcessing.value = false
      ElNotification({
        title: '任务失败',
        message: statusData.failure_reason || '研究任务执行失败',
        type: 'error'
      })
    }
  } else {
    console.log('currentTask.value为空，无法更新状态')
  }
}

// 获取最终任务状态（兜底机制）
const fetchFinalTaskStatus = async (taskId: string, finalStatus?: string) => {
  console.log('查询最终任务状态:', taskId, finalStatus)

  try {
    const response = await axios.get(`${API_BASE}/task/${taskId}/status`)
    const taskData = response.data

    console.log('查询到的最终状态:', taskData)

    if (currentTask.value && currentTask.value.task_id === taskId) {
      // 更新任务状态
      currentTask.value = {
        ...currentTask.value,
        status: taskData.status,
        ...taskData
      }

      // 停止处理状态
      isProcessing.value = false

      // 如果成功，加载生成的文件
      if (taskData.status === 'completed') {
        await loadArtifacts()
      }
    }
  } catch (error) {
    console.error('查询最终状态失败:', error)
    // 如果查询失败，至少停止处理状态
    isProcessing.value = false
  }
}

// 加载生成的文件
const loadArtifacts = async () => {
  if (!currentTask.value) return

  try {
    const response = await axios.get(`${API_BASE}/task/${currentTask.value.task_id}/artifacts`)
    artifacts.value = response.data.artifacts
  } catch (error) {
    console.error('加载文件失败:', error)
  }
}

// 清除任务
const clearTask = () => {
  currentTask.value = null
  logs.value = []
  artifacts.value = []
  currentStep.value = 0
  taskForm.task_input = ''
  if (eventSource) {
    eventSource.close()
    eventSource = null
  }
}

// 清空日志
const clearLogs = () => {
  logs.value = []
}

// 下载文件
const downloadArtifact = (artifact: Artifact) => {
  if (artifact.url) {
    window.open(artifact.url, '_blank')
  }
}

// 下载文件（通用）
const downloadFile = async (filePath: string, filename: string) => {
  try {
    // 使用专门的下载 API
    const url = `http://localhost:8000/api/download/${filePath}`
    console.log('下载文件:', url)

    // 使用 fetch 获取文件内容
    const response = await fetch(url)
    if (!response.ok) {
      throw new Error('文件下载失败')
    }

    const blob = await response.blob()
    const blobUrl = window.URL.createObjectURL(blob)

    // 创建下载链接
    const link = document.createElement('a')
    link.href = blobUrl
    link.download = filename
    document.body.appendChild(link)
    link.click()

    // 清理
    document.body.removeChild(link)
    window.URL.revokeObjectURL(blobUrl)

    ElMessage.success(`${filename} 下载成功`)
  } catch (error) {
    console.error('下载失败:', error)
    ElMessage.error('文件下载失败')
  }
}

// 复制代码
const copyCode = (code: string) => {
  navigator.clipboard.writeText(code).then(() => {
    ElMessage.success('代码已复制到剪贴板')
  }).catch(() => {
    ElMessage.error('复制失败')
  })
}

// 格式化时间
const formatTime = (timestamp: string): string => {
  try {
    return new Date(timestamp).toLocaleString()
  } catch (e) {
    return timestamp
  }
}

// SSE 调试辅助函数
const debugSSE = () => {
  console.log('🔍 SSE 调试信息:')
  console.log('   连接状态:', wsConnectionStatus.value)
  console.log('   EventSource readyState:', eventSource ? eventSource.readyState : 'null')
  console.log('   EventSource URL:', eventSource ? eventSource.url : 'null')
  console.log('   currentTask:', currentTask.value?.task_id || 'null')

  // EventSource readyState说明
  const readyStateMap: Record<number, string> = {
    0: 'CONNECTING',
    1: 'OPEN',
    2: 'CLOSED'
  }

  if (eventSource) {
    console.log('   readyState说明:', readyStateMap[eventSource.readyState] || 'UNKNOWN')
  }
}

// 将调试函数暴露到全局（仅开发环境）
if (typeof window !== 'undefined') {
  ;(window as any).debugSSE = debugSSE
  console.log('🔧 debugSSE() 函数已暴露到全局，可以在console中调用')
}

// 监控任务状态变化用于调试
watchEffect(() => {
  if (currentTask.value) {
    console.log('currentTask状态变化:', {
      task_id: currentTask.value.task_id,
      status: currentTask.value.status,
      has_result: !!currentTask.value.result
    })
  }
})

// 页面可见性检测 - 当用户切换回页面时检查连接
const handleVisibilityChange = () => {
  if (document.visibilityState === 'visible' && currentTask.value && currentTask.value.status === 'running') {
    console.log('页面变为可见，检查 SSE 连接')

      // 如果 SSE 未连接或已关闭，重新连接
      if (!eventSource || eventSource.readyState === EventSource.CLOSED) {
        console.log('SSE 连接已断开，重新连接')
        if (currentTask.value && currentTask.value.task_id) {
          connectSSE(currentTask.value.task_id)
        }
      }
  }
}

// 监听页面可见性变化
document.addEventListener('visibilitychange', handleVisibilityChange)

// 错误处理 - 监听全局错误
const handleGlobalError = (event: ErrorEvent) => {
  console.error('全局错误:', event.error)
  // SSE 会自动重连，无需手动处理
}

window.addEventListener('error', handleGlobalError)

// 网络状态检测
const handleOnline = () => {
  console.log('网络已连接')
      if (currentTask.value && currentTask.value.status === 'running') {
        if (!eventSource || eventSource.readyState === EventSource.CLOSED) {
          console.log('网络恢复，重新连接 SSE')
          if (currentTask.value.task_id) {
            connectSSE(currentTask.value.task_id)
          }
        }
      }
}

const handleOffline = () => {
  console.log('网络已断开')
  // SSE 会自动处理重连
}

window.addEventListener('online', handleOnline)
window.addEventListener('offline', handleOffline)

// 轮询相关（保留作为降级方案）
let pollingInterval: number | null = null

// API轮询降级机制（保留但不再使用，SSE 会自动重连）
// eslint-disable-next-line @typescript-eslint/no-unused-vars
const fallbackToPolling = () => {
  console.log('降级到API轮询模式')

  if (pollingInterval) {
    clearInterval(pollingInterval)
  }

  pollingInterval = setInterval(async () => {
    if (!currentTask.value) {
      clearInterval(pollingInterval!)
      return
    }

    try {
      // 获取任务状态
      const statusResponse = await axios.get(`${API_BASE}/task/${currentTask.value.task_id}/status`)
      if (statusResponse.data.status !== currentTask.value.status) {
        currentTask.value = { ...currentTask.value, status: statusResponse.data.status }

        if (statusResponse.data.status === 'completed') {
          isProcessing.value = false
          await loadArtifacts()
          ElNotification({
            title: '任务完成',
            message: '研究任务已成功完成！',
            type: 'success'
          })
        } else if (statusResponse.data.status === 'failed') {
          isProcessing.value = false
          ElNotification({
            title: '任务失败',
            message: '研究任务执行失败，请查看日志',
            type: 'error'
          })
        }
      }

      // 获取最新消息
      const messagesResponse = await axios.get(`${API_BASE}/task/${currentTask.value.task_id}/messages`)
      if (messagesResponse.data.messages) {
        const newMessages = messagesResponse.data.messages

        // 只添加新消息（避免重复）
        newMessages.forEach((message: any) => {
          const exists = logs.value.some(log =>
            log.agent === message.agent &&
            log.action === message.action &&
            log.timestamp === message.timestamp
          )

          if (!exists) {
            addLog(message)
            updateStep(message.agent)
          }
        })
      }

    } catch (error) {
      console.error('API轮询失败:', error)
    }
  }, 5000) // 5秒轮询一次
}

const stopPolling = () => {
  if (pollingInterval) {
    clearInterval(pollingInterval)
    pollingInterval = null
  }
}

// 将 SSE 状态变量暴露到全局window对象，便于调试
// 注意：这仅用于开发调试，生产环境中应该移除
if (typeof window !== 'undefined') {
  ;(window as any).wsConnectionStatus = wsConnectionStatus
  ;(window as any).eventSource = eventSource
  console.log('🔧 SSE 调试变量已暴露到全局window对象')
  console.log('   可以在console中访问: wsConnectionStatus, eventSource')
}

// 状态显示辅助函数
const getStatusType = (status: string) => {
  switch (status) {
    case 'completed':
      return 'success'
    case 'failed':
      return 'danger'
    case 'pending':
    case 'running':
      return 'warning'
    default:
      return 'info'
  }
}

const getStatusText = (status: string) => {
  switch (status) {
    case 'completed':
      return '完成'
    case 'failed':
      return '失败'
    case 'pending':
      return '等待中'
    case 'running':
      return '运行中'
    default:
      return status
  }
}

// 生命周期
onUnmounted(() => {
  // 清理 SSE 连接
  if (eventSource) {
    eventSource.close()
    eventSource = null
  }

  // 清理定时器
  stopPolling()

  // 移除事件监听器
  document.removeEventListener('visibilitychange', handleVisibilityChange)
  window.removeEventListener('error', handleGlobalError)
  window.removeEventListener('online', handleOnline)
  window.removeEventListener('offline', handleOffline)

  console.log('组件卸载，清理完成')
})
</script>

<style scoped>
.home-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.header {
  text-align: center;
  margin-bottom: 30px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 40px 20px;
  border-radius: 12px;
}

.title {
  font-size: 2.5em;
  margin: 0;
  font-weight: 700;
}

.subtitle {
  font-size: 1.2em;
  margin: 10px 0 0 0;
  opacity: 0.9;
}

.main-content {
  margin-top: 20px;
}

.task-card, .progress-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  align-items: center;
  font-weight: 600;
}

.card-header .el-icon {
  margin-right: 8px;
}

.content-panels {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

.log-panel, .result-panel {
  height: 500px;
  display: flex;
  flex-direction: column;
}

.log-container {
  flex: 1;
  overflow-y: auto;
  font-family: 'SF Mono', 'Monaco', 'Inconsolata', monospace;
  font-size: 12px;
}

.log-entry {
  margin: 8px 0;
  padding: 12px;
  background: #f8f9fa;
  border-left: 4px solid #409eff;
  border-radius: 6px;
}

.log-time {
  color: #909399;
  font-size: 10px;
  margin-bottom: 4px;
}

.log-agent {
  margin-right: 8px;
}

.log-content {
  color: #303133;
  margin: 4px 0;
}

.result-container {
  flex: 1;
  overflow-y: auto;
}

.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 200px;
  color: #909399;
  font-size: 14px;
}

.loading-state {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 200px;
  color: #409eff;
}

.success-state {
  padding: 20px;
}

.error-state {
  padding: 20px;
}

.artifacts-section {
  margin-top: 20px;
}

.artifacts-section h4 {
  margin: 15px 0 10px 0;
  color: #303133;
}

.artifact-item {
  display: flex;
  align-items: center;
  margin: 10px 0;
  padding: 12px;
  background: #f9f9f9;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  transition: all 0.3s;
}

.artifact-item:hover {
  border-color: #409eff;
  box-shadow: 0 2px 12px 0 rgba(64, 158, 255, 0.1);
}

.artifact-name {
  flex: 1;
  margin-left: 10px;
  font-weight: 500;
}

.artifact-actions {
  display: flex;
  gap: 8px;
}

@media (max-width: 768px) {
  .content-panels {
    grid-template-columns: 1fr;
  }

  .log-panel, .result-panel {
    height: 400px;
  }

  .title {
    font-size: 2em;
  }

  .header {
    padding: 30px 20px;
  }
}
    <style>
      /* WebSocket状态指示器样式 */
      .ws-status-indicator {
        display: flex;
        align-items: center;
        padding: 10px 15px;
        margin-bottom: 15px;
        background: #f5f7fa;
        border-radius: 6px;
        border: 1px solid #e4e7ed;
        font-size: 14px;
      }

      .status-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 8px;
        display: inline-block;
      }

      .status-dot.connected {
        background: #67c23a;
        box-shadow: 0 0 5px #67c23a;
      }

      .status-dot.connecting {
        background: #e6a23c;
        animation: pulse 1.5s infinite;
      }

      .status-dot.reconnecting {
        background: #f56c6c;
        animation: pulse 1s infinite;
      }

      .status-dot.disconnected {
        background: #909399;
      }

      .status-text {
        font-weight: 500;
        color: #303133;
      }

      .reconnect-count {
        margin-left: 10px;
        color: #909399;
        font-size: 12px;
      }

      @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
      }
    </style>

