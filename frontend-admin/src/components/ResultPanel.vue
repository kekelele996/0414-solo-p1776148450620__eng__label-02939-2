<template>
  <el-card class="result-card">
    <template #header>
      <div class="card-header">
        <div class="header-left">
          <el-icon :size="18" color="#67C23A">
            <Finished />
          </el-icon>
          <span>执行结果</span>
        </div>
      </div>
    </template>

    <div v-if="!taskId" class="empty-state">
      <el-empty description="暂无执行结果" :image-size="80" />
    </div>

    <div v-else class="result-body">
      <!-- 完成摘要 -->
      <div v-if="status === 'completed'" class="result-summary success">
        <el-icon :size="32" color="#67C23A">
          <CircleCheckFilled />
        </el-icon>
        <div class="summary-info">
          <div class="summary-title">迁移完成</div>
          <div class="summary-detail">
            成功迁移 <strong>{{ formatNumber(progress.migrated_rows) }}</strong> 行数据
          </div>
        </div>
      </div>

      <div v-else-if="status === 'failed'" class="result-summary danger">
        <el-icon :size="32" color="#F56C6C">
          <CircleCloseFilled />
        </el-icon>
        <div class="summary-info">
          <div class="summary-title">迁移失败</div>
          <div class="summary-detail">
            已迁移 {{ formatNumber(progress.migrated_rows) }} /
            {{ formatNumber(progress.total_rows) }} 行
          </div>
        </div>
      </div>

      <div v-else-if="status === 'running'" class="result-summary running">
        <el-icon :size="32" color="#E6A23C" class="rotating">
          <Loading />
        </el-icon>
        <div class="summary-info">
          <div class="summary-title">迁移执行中...</div>
          <div class="summary-detail">
            正在迁移 {{ formatNumber(progress.migrated_rows) }} /
            {{ formatNumber(progress.total_rows) }} 行
          </div>
        </div>
      </div>

      <!-- 数据校验 -->
      <div v-if="status === 'completed'" class="verify-section mt-16">
        <el-button
          type="success"
          plain
          :loading="verifying"
          :icon="verifying ? '' : 'Select'"
          @click="$emit('verify')"
        >
          {{ verifying ? '校验中...' : '数据校验' }}
        </el-button>
        <div v-if="verifyResult" class="verify-result mt-8">
          <el-alert
            :title="verifyResult.message"
            :type="verifyResult.is_match ? 'success' : 'warning'"
            show-icon
            :closable="false"
          />
        </div>
      </div>

      <!-- 断点续传 -->
      <div v-if="status === 'failed'" class="resume-section mt-16">
        <el-button
          type="warning"
          plain
          :loading="resuming"
          icon="RefreshRight"
          @click="$emit('resume')"
        >
          {{ resuming ? '恢复中...' : '断点续传' }}
        </el-button>
      </div>
    </div>
  </el-card>
</template>

<script setup>
defineProps({
  taskId: { type: String, default: null },
  status: { type: String, default: '' },
  progress: {
    type: Object,
    default: () => ({ total_rows: 0, migrated_rows: 0, progress_percent: 0 })
  },
  verifying: { type: Boolean, default: false },
  resuming: { type: Boolean, default: false },
  verifyResult: { type: Object, default: null }
})

defineEmits(['verify', 'resume'])

function formatNumber(num) {
  return (num || 0).toLocaleString()
}
</script>

<style lang="scss" scoped>
.result-card {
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

  .empty-state {
    padding: 8px 0;
  }

  .result-summary {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 16px;
    border-radius: 8px;

    &.success {
      background-color: #f0f9eb;
    }
    &.danger {
      background-color: #fef0f0;
    }
    &.running {
      background-color: #fdf6ec;
    }

    .summary-title {
      font-size: 16px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 4px;
    }

    .summary-detail {
      font-size: 13px;
      color: #606266;

      strong {
        color: #409eff;
        font-size: 15px;
      }
    }
  }

  .verify-section,
  .resume-section {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
  }
}

.rotating {
  animation: spin 1.5s linear infinite;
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
