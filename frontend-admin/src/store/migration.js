import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useMigrationStore = defineStore('migration', () => {
  // 当前任务 ID
  const currentTaskId = ref(null)
  // 当前任务状态
  const currentStatus = ref('')
  // 迁移进度
  const progress = ref({
    total_rows: 0,
    migrated_rows: 0,
    progress_percent: 0,
    current_batch: 0
  })
  // 进度轮询定时器
  const pollingTimer = ref(null)
  // 是否正在迁移
  const isMigrating = ref(false)

  // 源数据库配置
  const sourceConfig = ref({
    db_type: 'mysql',
    host: '',
    port: 3306,
    database: '',
    username: '',
    password: ''
  })

  // 目标数据库配置
  const targetConfig = ref({
    db_type: 'mysql',
    host: '',
    port: 3306,
    database: '',
    username: '',
    password: ''
  })

  // SQL 语句
  const sqlStatement = ref('')
  // 目标表名
  const targetTable = ref('')
  // 批次大小
  const batchSize = ref(1000)

  // 默认端口映射
  const defaultPorts = {
    mysql: 3306,
    postgresql: 5432,
    sqlserver: 1433
  }

  function setTask(taskId, status) {
    currentTaskId.value = taskId
    currentStatus.value = status
    isMigrating.value = status === 'running' || status === 'pending'
  }

  function updateProgress(data) {
    progress.value = {
      total_rows: data.total_rows || 0,
      migrated_rows: data.migrated_rows || 0,
      progress_percent: data.progress_percent || 0,
      current_batch: data.current_batch || 0
    }
    currentStatus.value = data.status
    isMigrating.value = data.status === 'running' || data.status === 'pending'
  }

  function resetProgress() {
    currentTaskId.value = null
    currentStatus.value = ''
    isMigrating.value = false
    progress.value = {
      total_rows: 0,
      migrated_rows: 0,
      progress_percent: 0,
      current_batch: 0
    }
  }

  function startPolling(callback) {
    stopPolling()
    pollingTimer.value = setInterval(callback, 1500)
  }

  function stopPolling() {
    if (pollingTimer.value) {
      clearInterval(pollingTimer.value)
      pollingTimer.value = null
    }
  }

  return {
    currentTaskId,
    currentStatus,
    progress,
    isMigrating,
    sourceConfig,
    targetConfig,
    sqlStatement,
    targetTable,
    batchSize,
    defaultPorts,
    setTask,
    updateProgress,
    resetProgress,
    startPolling,
    stopPolling
  }
})
