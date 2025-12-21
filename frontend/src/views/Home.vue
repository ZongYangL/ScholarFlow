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

              <div v-else-if="currentTask.status === 'completed'" class="success-state">
                <el-descriptions title="任务结果" :column="1" border>
                  <el-descriptions-item label="任务输入">
                    {{ currentTask.task_input }}
                  </el-descriptions-item>
                  <el-descriptions-item label="执行状态">
                    <el-tag type="success">完成</el-tag>
                  </el-descriptions-item>
                </el-descriptions>

                <!-- 生成的文件 -->
                <div v-if="artifacts.length > 0" class="artifacts-section">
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
                  :sub-title="currentTask.error || '未知错误'"
                >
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
  model: 'gemini-3-pro-preview',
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

// WebSocket连接
let websocket: WebSocket | null = null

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

    const response = await axios.post(`${API_BASE}/task/create`, taskForm)
    currentTask.value = {
      task_id: response.data.task_id,
      status: response.data.status,
      task_input: taskForm.task_input,
      iteration_count: 0
    }

    // 连接WebSocket
    connectWebSocket(response.data.task_id)

    ElMessage.success('任务创建成功，正在处理...')

  } catch (error: any) {
    console.error('创建任务失败:', error)
    ElMessage.error('创建任务失败: ' + (error.response?.data?.detail || error.message))
    isProcessing.value = false
  }
}

// 连接WebSocket
const connectWebSocket = (taskId: string) => {
  const wsUrl = `ws://localhost:8000/ws/logs/${taskId}`
  websocket = new WebSocket(wsUrl)

  websocket.onopen = () => {
    console.log('WebSocket连接已建立')
  }

  websocket.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      console.log('收到WebSocket消息:', data)

      if (data.type === 'log') {
        addLog(data)
        updateStep(data.agent)
      } else if (data.type === 'status') {
        console.log('更新任务状态:', data.status)
        updateTaskStatus(data)
      }
    } catch (e) {
      console.error('解析WebSocket消息失败:', e)
    }
  }

  websocket.onclose = () => {
    console.log('WebSocket连接已关闭')
  }

  websocket.onerror = (error) => {
    console.error('WebSocket错误:', error)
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
    // 使用Object.assign确保Vue能检测到变化
    const updatedTask = Object.assign({}, currentTask.value, {
      status: statusData.status,
      result: statusData.result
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
        message: '研究任务执行失败，请查看日志',
        type: 'error'
      })
    }
  } else {
    console.log('currentTask.value为空，无法更新状态')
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
  if (websocket) {
    websocket.close()
    websocket = null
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

// 格式化时间
const formatTime = (timestamp: string): string => {
  try {
    return new Date(timestamp).toLocaleString()
  } catch (e) {
    return timestamp
  }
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

// 生命周期
onUnmounted(() => {
  if (websocket) {
    websocket.close()
  }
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
</style>

