<template>
  <div class="history-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>迁移历史记录</span>
          <el-button type="primary" plain size="small" :icon="Refresh" @click="fetchHistory">
            刷新
          </el-button>
        </div>
      </template>

      <el-table
        v-loading="loading"
        :data="tableData"
        stripe
        style="width: 100%"
        empty-text="暂无迁移记录"
        row-key="id"
      >
        <el-table-column prop="id" label="任务ID" width="120">
          <template #default="{ row }">
            <el-tooltip :content="row.id" placement="top">
              <span class="task-id">{{ row.id.substring(0, 8) }}...</span>
            </el-tooltip>
          </template>
        </el-table-column>

        <el-table-column label="源数据库" min-width="160">
          <template #default="{ row }">
            <div class="db-info">
              <el-tag size="small" :type="dbTagType(row.source_type)" effect="plain">
                {{ row.source_type }}
              </el-tag>
              <span class="db-host">{{ row.source_host }}/{{ row.source_database }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="目标数据库" min-width="160">
          <template #default="{ row }">
            <div class="db-info">
              <el-tag size="small" :type="dbTagType(row.target_type)" effect="plain">
                {{ row.target_type }}
              </el-tag>
              <span class="db-host">{{ row.target_host }}/{{ row.target_database }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="target_table" label="目标表" width="120" />

        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small" effect="light">
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="进度" width="140">
          <template #default="{ row }">
            <div class="progress-cell">
              <span
                >{{ row.migrated_rows?.toLocaleString() }} /
                {{ row.total_rows?.toLocaleString() }}</span
              >
              <el-progress
                :percentage="
                  row.total_rows ? Math.round((row.migrated_rows / row.total_rows) * 100) : 0
                "
                :status="
                  row.status === 'completed'
                    ? 'success'
                    : row.status === 'failed'
                      ? 'exception'
                      : ''
                "
                :stroke-width="4"
                :show-text="false"
              />
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="created_at" label="创建时间" width="170">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="150" fixed="right" align="center">
          <template #default="{ row }">
            <el-button size="small" text type="primary" @click="viewDetail(row)"> 详情 </el-button>
            <el-button size="small" text type="danger" @click="handleDelete(row)"> 删除 </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper mt-16">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          background
          @current-change="fetchHistory"
          @size-change="fetchHistory"
        />
      </div>
    </el-card>

    <!-- 详情抽屉 -->
    <el-drawer v-model="drawerVisible" title="任务详情" :size="drawerSize">
      <div v-if="currentDetail" class="detail-content">
        <el-descriptions :column="1" border size="small">
          <el-descriptions-item label="任务ID">
            {{ currentDetail.id }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="statusType(currentDetail.status)" size="small">
              {{ statusLabel(currentDetail.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="源数据库">
            {{ currentDetail.source_type }}://{{ currentDetail.source_host }}:{{
              currentDetail.source_port
            }}/{{ currentDetail.source_database }}
          </el-descriptions-item>
          <el-descriptions-item label="目标数据库">
            {{ currentDetail.target_type }}://{{ currentDetail.target_host }}:{{
              currentDetail.target_port
            }}/{{ currentDetail.target_database }}
          </el-descriptions-item>
          <el-descriptions-item label="目标表">
            {{ currentDetail.target_table }}
          </el-descriptions-item>
          <el-descriptions-item label="SQL语句">
            <div class="sql-preview">
              {{ currentDetail.sql_statement }}
            </div>
          </el-descriptions-item>
          <el-descriptions-item label="总行数">
            {{ currentDetail.total_rows?.toLocaleString() }}
          </el-descriptions-item>
          <el-descriptions-item label="已迁移">
            {{ currentDetail.migrated_rows?.toLocaleString() }}
          </el-descriptions-item>
          <el-descriptions-item label="批次大小">
            {{ currentDetail.batch_size }}
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            {{ formatDateTime(currentDetail.created_at) }}
          </el-descriptions-item>
          <el-descriptions-item label="更新时间">
            {{ formatDateTime(currentDetail.updated_at) }}
          </el-descriptions-item>
          <el-descriptions-item v-if="currentDetail.error_message" label="错误信息">
            <span class="text-danger">{{ currentDetail.error_message }}</span>
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { getHistory, getDetail, deleteTask } from '@/api/migration'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const drawerVisible = ref(false)
const currentDetail = ref(null)

const drawerSize = computed(() => (window.innerWidth < 768 ? '90%' : '500px'))

const statusMap = {
  pending: { label: '等待中', type: 'info' },
  running: { label: '执行中', type: 'warning' },
  completed: { label: '已完成', type: 'success' },
  failed: { label: '失败', type: 'danger' },
  paused: { label: '已暂停', type: 'info' }
}

const statusLabel = s => statusMap[s]?.label || s
const statusType = s => statusMap[s]?.type || 'info'

const dbTagType = type => {
  const map = { mysql: '', postgresql: 'success', sqlserver: 'warning' }
  return map[type] || 'info'
}

function formatDateTime(isoStr) {
  if (!isoStr) return '-'
  return new Date(isoStr).toLocaleString('zh-CN', { hour12: false })
}

async function fetchHistory() {
  loading.value = true
  const start = Date.now()
  try {
    const res = await getHistory({ page: page.value, size: pageSize.value })
    if (res.code === 200 && res.data) {
      tableData.value = res.data.items || []
      total.value = res.data.total || 0
    }
  } catch (err) {
    ElMessage.error('获取历史记录失败')
  } finally {
    const elapsed = Date.now() - start
    const remain = Math.max(300 - elapsed, 0)
    setTimeout(() => {
      loading.value = false
    }, remain)
  }
}

async function viewDetail(row) {
  try {
    const res = await getDetail(row.id)
    if (res.code === 200 && res.data) {
      currentDetail.value = res.data
      drawerVisible.value = true
    }
  } catch {
    ElMessage.error('获取详情失败')
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm('确认删除该迁移任务及其日志？此操作不可恢复。', '确认删除', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning'
    })
    const res = await deleteTask(row.id)
    if (res.code === 200) {
      ElMessage.success('删除成功')
      fetchHistory()
    } else {
      ElMessage.error(res.message || '删除失败')
    }
  } catch {
    // 取消操作
  }
}

onMounted(() => {
  fetchHistory()
})
</script>

<style lang="scss" scoped>
.history-page {
  max-width: 1400px;
  margin: 0 auto;

  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-weight: 600;
    font-size: 16px;
  }

  .task-id {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #909399;
    cursor: pointer;
  }

  .db-info {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;

    .db-host {
      font-size: 13px;
      color: #606266;
    }
  }

  .progress-cell {
    font-size: 12px;
    color: #606266;

    .el-progress {
      margin-top: 4px;
    }
  }

  .pagination-wrapper {
    display: flex;
    justify-content: flex-end;
  }

  .sql-preview {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    background: #f5f7fa;
    padding: 8px;
    border-radius: 4px;
    max-height: 120px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-all;
  }
}

@media (max-width: 768px) {
  .history-page {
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

    :deep(.el-drawer) {
      width: 90% !important;
    }
  }
}
</style>
