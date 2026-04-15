<template>
  <div class="log-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>全局操作日志</span>
          <div class="header-actions">
            <el-select
              v-model="filterLevel"
              placeholder="日志级别"
              clearable
              size="small"
              style="width: 120px"
              @change="fetchLogs"
            >
              <el-option label="全部" value="" />
              <el-option label="INFO" value="INFO" />
              <el-option label="WARN" value="WARN" />
              <el-option label="ERROR" value="ERROR" />
              <el-option label="DEBUG" value="DEBUG" />
            </el-select>
            <el-button type="primary" plain size="small" :icon="Refresh" @click="fetchLogs">
              刷新
            </el-button>
          </div>
        </div>
      </template>

      <el-table
        v-loading="loading"
        :data="tableData"
        stripe
        style="width: 100%"
        empty-text="暂无日志"
        max-height="600"
      >
        <el-table-column prop="created_at" label="时间" width="180">
          <template #default="{ row }">
            <span class="log-time">{{ formatDateTime(row.created_at) }}</span>
          </template>
        </el-table-column>

        <el-table-column prop="level" label="级别" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="levelType(row.level)" size="small" effect="dark">
              {{ row.level }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="task_id" label="任务ID" width="130">
          <template #default="{ row }">
            <el-tooltip :content="row.task_id" placement="top">
              <span class="task-id-cell">{{ row.task_id?.substring(0, 8) }}...</span>
            </el-tooltip>
          </template>
        </el-table-column>

        <el-table-column prop="message" label="日志内容" min-width="300">
          <template #default="{ row }">
            <span :class="`msg-${row.level?.toLowerCase()}`">{{ row.message }}</span>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper mt-16">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[50, 100, 200]"
          layout="total, sizes, prev, pager, next"
          background
          @current-change="fetchLogs"
          @size-change="fetchLogs"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { getAllLogs } from '@/api/migration'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(100)
const filterLevel = ref('')

const levelType = level => {
  const map = { INFO: 'primary', WARN: 'warning', ERROR: 'danger', DEBUG: 'info' }
  return map[level] || 'info'
}

function formatDateTime(isoStr) {
  if (!isoStr) return '-'
  return new Date(isoStr).toLocaleString('zh-CN', { hour12: false })
}

async function fetchLogs() {
  loading.value = true
  const start = Date.now()
  try {
    const params = { page: page.value, size: pageSize.value }
    if (filterLevel.value) params.level = filterLevel.value
    const res = await getAllLogs(params)
    if (res.code === 200 && res.data) {
      tableData.value = res.data.items || []
      total.value = res.data.total || 0
    }
  } catch {
    ElMessage.error('获取日志失败')
  } finally {
    const elapsed = Date.now() - start
    const remain = Math.max(300 - elapsed, 0)
    setTimeout(() => {
      loading.value = false
    }, remain)
  }
}

onMounted(() => {
  fetchLogs()
})
</script>

<style lang="scss" scoped>
.log-page {
  max-width: 1400px;
  margin: 0 auto;

  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-weight: 600;
    font-size: 16px;

    .header-actions {
      display: flex;
      align-items: center;
      gap: 8px;
    }
  }

  .log-time {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #909399;
  }

  .task-id-cell {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #909399;
    cursor: pointer;
  }

  .msg-error {
    color: #f56c6c;
  }
  .msg-warn {
    color: #e6a23c;
  }
  .msg-info {
    color: #303133;
  }
  .msg-debug {
    color: #909399;
  }

  .pagination-wrapper {
    display: flex;
    justify-content: flex-end;
  }
}

@media (max-width: 768px) {
  .log-page {
    .card-header {
      flex-wrap: wrap;
      gap: 8px;
      font-size: 14px;
    }

    :deep(.el-table) {
      font-size: 12px;
    }

    .pagination-wrapper {
      justify-content: center;

      :deep(.el-pagination) {
        flex-wrap: wrap;
        justify-content: center;
        gap: 4px;
      }
    }
  }
}
</style>
