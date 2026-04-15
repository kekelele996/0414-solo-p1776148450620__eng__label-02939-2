<template>
  <div class="migration-page">
    <!-- 数据库连接配置区 -->
    <el-row :gutter="20" class="config-row">
      <el-col :xs="24" :sm="24" :md="12">
        <DbConnectionConfig ref="sourceRef" v-model="store.sourceConfig" title="源数据库" />
      </el-col>
      <el-col :xs="24" :sm="24" :md="12">
        <DbConnectionConfig ref="targetRef" v-model="store.targetConfig" title="目标数据库" />
      </el-col>
    </el-row>

    <!-- SQL 编辑器 -->
    <div class="sql-section mt-24">
      <SqlEditor
        v-model="store.sqlStatement"
        :db-type="store.sourceConfig.db_type"
        height="200px"
      />
    </div>

    <!-- 迁移配置与操作 -->
    <el-card class="action-card mt-24">
      <div class="action-bar">
        <div class="config-fields">
          <el-form :inline="true" size="default">
            <el-form-item label="目标表名">
              <el-input
                v-model="store.targetTable"
                placeholder="输入目标表名"
                style="width: 200px"
                clearable
              >
                <template #prefix>
                  <el-icon><Grid /></el-icon>
                </template>
              </el-input>
            </el-form-item>
            <el-form-item label="批次大小">
              <el-input-number
                v-model="store.batchSize"
                :min="100"
                :max="10000"
                :step="500"
                controls-position="right"
                style="width: 150px"
              />
            </el-form-item>
          </el-form>
        </div>
        <div class="action-buttons">
          <el-button
            type="primary"
            size="large"
            :loading="executing"
            :disabled="store.isMigrating"
            :icon="executing ? '' : 'CaretRight'"
            @click="handleExecute"
          >
            {{ executing ? '提交中...' : '开始迁移' }}
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 进度与结果 -->
    <el-row :gutter="20" class="result-row mt-24">
      <el-col :xs="24" :sm="24" :md="12">
        <ProgressPanel
          :progress="store.progress"
          :status="store.currentStatus"
          :error-message="errorMessage"
        />
      </el-col>
      <el-col :xs="24" :sm="24" :md="12">
        <ResultPanel
          :task-id="store.currentTaskId"
          :status="store.currentStatus"
          :progress="store.progress"
          :verifying="verifying"
          :resuming="resuming"
          :verify-result="verifyResult"
          @verify="handleVerify"
          @resume="handleResume"
        />
      </el-col>
    </el-row>

    <!-- 实时日志 -->
    <div class="log-section mt-24">
      <LogPanel :logs="logs" height="260px" @refresh="fetchLogs" />
    </div>
  </div>
</template>

<script setup>
import { ref, onBeforeUnmount } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useMigrationStore } from '@/store/migration'
import {
  executeMigration,
  getProgress,
  verifyMigration,
  resumeMigration,
  getTaskLogs
} from '@/api/migration'
import DbConnectionConfig from '@/components/DbConnectionConfig.vue'
import SqlEditor from '@/components/SqlEditor.vue'
import ProgressPanel from '@/components/ProgressPanel.vue'
import ResultPanel from '@/components/ResultPanel.vue'
import LogPanel from '@/components/LogPanel.vue'

const store = useMigrationStore()

const sourceRef = ref(null)
const targetRef = ref(null)
const executing = ref(false)
const verifying = ref(false)
const resuming = ref(false)
const errorMessage = ref('')
const verifyResult = ref(null)
const logs = ref([])

// 执行迁移
async function handleExecute() {
  // 校验输入
  if (!store.sqlStatement.trim()) {
    ElMessage.warning('请输入 SQL 查询语句')
    return
  }
  if (!store.targetTable.trim()) {
    ElMessage.warning('请输入目标表名')
    return
  }

  try {
    await ElMessageBox.confirm(
      `确认执行数据迁移？\n\n源: ${store.sourceConfig.db_type}://${store.sourceConfig.host}/${store.sourceConfig.database}\n目标: ${store.targetConfig.db_type}://${store.targetConfig.host}/${store.targetConfig.database}\n表名: ${store.targetTable}`,
      '确认迁移',
      { confirmButtonText: '确认执行', cancelButtonText: '取消', type: 'warning' }
    )
  } catch {
    return
  }

  executing.value = true
  errorMessage.value = ''
  verifyResult.value = null
  store.resetProgress()

  try {
    const res = await executeMigration({
      source: { ...store.sourceConfig },
      target: { ...store.targetConfig },
      sql_statement: store.sqlStatement,
      target_table: store.targetTable,
      batch_size: store.batchSize
    })

    if (res.code === 200) {
      const taskId = res.data.task_id
      store.setTask(taskId, 'pending')
      ElMessage.success('迁移任务已创建，开始执行...')
      startPolling(taskId)
    } else {
      ElMessage.error(res.message || '创建迁移任务失败')
    }
  } catch (err) {
    ElMessage.error(err.message || '请求失败')
  } finally {
    executing.value = false
  }
}

// 进度轮询
function startPolling(taskId) {
  store.startPolling(async () => {
    try {
      const res = await getProgress(taskId)
      if (res.code === 200 && res.data) {
        store.updateProgress(res.data)
        errorMessage.value = res.data.error_message || ''
        fetchLogs()

        // 迁移结束，停止轮询
        if (res.data.status === 'completed' || res.data.status === 'failed') {
          store.stopPolling()
          if (res.data.status === 'completed') {
            ElMessage.success('数据迁移完成！')
          } else {
            ElMessage.error('数据迁移失败，可尝试断点续传')
          }
        }
      }
    } catch (err) {
      console.error('轮询进度失败:', err)
    }
  })
}

// 数据校验
async function handleVerify() {
  if (!store.currentTaskId) return
  verifying.value = true
  try {
    const res = await verifyMigration(store.currentTaskId)
    if (res.code === 200 && res.data) {
      verifyResult.value = res.data
      if (res.data.is_match) {
        ElMessage.success('数据校验通过')
      } else {
        ElMessage.warning('数据不一致，请检查')
      }
    } else {
      ElMessage.error(res.message || '校验失败')
    }
  } catch (err) {
    ElMessage.error(err.message || '校验请求失败')
  } finally {
    verifying.value = false
  }
}

// 断点续传
async function handleResume() {
  if (!store.currentTaskId) return
  resuming.value = true
  errorMessage.value = ''
  try {
    const res = await resumeMigration(store.currentTaskId)
    if (res.code === 200) {
      store.setTask(store.currentTaskId, 'pending')
      ElMessage.success('任务已恢复执行')
      startPolling(store.currentTaskId)
    } else {
      ElMessage.error(res.message || '恢复失败')
    }
  } catch (err) {
    ElMessage.error(err.message || '恢复请求失败')
  } finally {
    resuming.value = false
  }
}

// 获取日志
async function fetchLogs() {
  if (!store.currentTaskId) return
  try {
    const res = await getTaskLogs(store.currentTaskId, { page: 1, size: 200 })
    if (res.code === 200 && res.data) {
      // 日志按时间正序排列
      logs.value = (res.data.items || []).reverse()
    }
  } catch {
    // 静默处理
  }
}

onBeforeUnmount(() => {
  store.stopPolling()
})
</script>

<style lang="scss" scoped>
.migration-page {
  max-width: 1400px;
  margin: 0 auto;
}

.config-row,
.result-row {
  // 小屏下 el-col 堆叠时加间距
  :deep(.el-col) {
    @media (max-width: 992px) {
      margin-bottom: 16px;

      &:last-child {
        margin-bottom: 0;
      }
    }
  }
}

.action-card {
  :deep(.el-card__body) {
    padding: 16px 20px;
  }

  .action-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 16px;

    .config-fields {
      .el-form--inline .el-form-item {
        margin-bottom: 0;
        margin-right: 24px;
      }
    }

    .action-buttons {
      .el-button--large {
        min-width: 140px;
        font-size: 15px;
        font-weight: 600;
      }
    }
  }
}

@media (max-width: 768px) {
  .action-card .action-bar {
    flex-direction: column;
    align-items: stretch;

    .config-fields {
      .el-form--inline {
        display: flex;
        flex-direction: column;

        .el-form-item {
          margin-right: 0;
          margin-bottom: 12px;
        }
      }

      :deep(.el-input),
      :deep(.el-input-number) {
        width: 100% !important;
      }
    }

    .action-buttons {
      .el-button--large {
        width: 100%;
      }
    }
  }
}
</style>
