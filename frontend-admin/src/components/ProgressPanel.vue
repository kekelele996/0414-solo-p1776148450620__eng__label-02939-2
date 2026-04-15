<template>
  <el-card class="progress-card">
    <template #header>
      <div class="card-header">
        <div class="header-left">
          <el-icon :size="18" :color="statusColor">
            <Loading v-if="isRunning" /><DataAnalysis v-else />
          </el-icon>
          <span>执行进度</span>
        </div>
        <el-tag :type="statusType" size="small" effect="plain">
          {{ statusLabel }}
        </el-tag>
      </div>
    </template>

    <div class="progress-body">
      <el-progress
        :percentage="progress.progress_percent"
        :status="progressStatus"
        :stroke-width="16"
        striped
        :striped-flow="isRunning"
        :duration="20"
        text-inside
      />

      <el-descriptions :column="2" size="small" border class="progress-info mt-16">
        <el-descriptions-item label="总行数">
          <span class="stat-value">{{ formatNumber(progress.total_rows) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="已迁移">
          <span class="stat-value text-primary">{{ formatNumber(progress.migrated_rows) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="当前批次">
          <span class="stat-value">{{ progress.current_batch }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="进度">
          <span class="stat-value" :class="progressClass">{{ progress.progress_percent }}%</span>
        </el-descriptions-item>
      </el-descriptions>

      <div v-if="errorMessage" class="error-area mt-16">
        <el-alert :title="errorMessage" type="error" show-icon :closable="false" />
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  progress: {
    type: Object,
    default: () => ({
      total_rows: 0,
      migrated_rows: 0,
      progress_percent: 0,
      current_batch: 0
    })
  },
  status: { type: String, default: '' },
  errorMessage: { type: String, default: '' }
})

const statusMap = {
  pending: { label: '等待中', type: 'info', color: '#909399' },
  running: { label: '执行中', type: 'warning', color: '#E6A23C' },
  completed: { label: '已完成', type: 'success', color: '#67C23A' },
  failed: { label: '失败', type: 'danger', color: '#F56C6C' },
  paused: { label: '已暂停', type: 'info', color: '#909399' },
  '': { label: '未开始', type: 'info', color: '#C0C4CC' }
}

const isRunning = computed(() => props.status === 'running' || props.status === 'pending')
const statusLabel = computed(() => statusMap[props.status]?.label || '未开始')
const statusType = computed(() => statusMap[props.status]?.type || 'info')
const statusColor = computed(() => statusMap[props.status]?.color || '#C0C4CC')

const progressStatus = computed(() => {
  if (props.status === 'completed') return 'success'
  if (props.status === 'failed') return 'exception'
  return ''
})

const progressClass = computed(() => {
  if (props.status === 'completed') return 'text-success'
  if (props.status === 'failed') return 'text-danger'
  return 'text-primary'
})

function formatNumber(num) {
  return (num || 0).toLocaleString()
}
</script>

<style lang="scss" scoped>
.progress-card {
  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;

    .header-left {
      display: flex;
      align-items: center;
      gap: 8px;
      font-weight: 600;
      font-size: 15px;
    }
  }

  .progress-info {
    .stat-value {
      font-weight: 600;
      font-size: 14px;
    }

    .text-primary {
      color: #409eff;
    }
  }

  .error-area {
    :deep(.el-alert__title) {
      font-size: 13px;
      line-height: 1.5;
    }
  }
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}
</style>
