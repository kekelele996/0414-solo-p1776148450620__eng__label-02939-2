<template>
  <el-card class="log-card">
    <template #header>
      <div class="card-header">
        <div class="header-left">
          <el-icon :size="18" color="#909399">
            <Notebook />
          </el-icon>
          <span>实时日志</span>
        </div>
        <div class="header-actions">
          <el-select
            v-model="filterLevel"
            size="small"
            placeholder="级别"
            clearable
            style="width: 100px"
          >
            <el-option label="全部" value="" />
            <el-option label="INFO" value="INFO" />
            <el-option label="WARN" value="WARN" />
            <el-option label="ERROR" value="ERROR" />
            <el-option label="DEBUG" value="DEBUG" />
          </el-select>
          <el-button size="small" :icon="RefreshRight" text @click="$emit('refresh')" />
        </div>
      </div>
    </template>

    <div ref="logContainer" class="log-container" :style="{ height: height }">
      <div v-if="!logs.length" class="log-empty">暂无日志</div>
      <div v-else class="log-list">
        <div
          v-for="log in filteredLogs"
          :key="log.id"
          class="log-item"
          :class="`level-${log.level?.toLowerCase()}`"
        >
          <span class="log-time">{{ formatTime(log.created_at) }}</span>
          <el-tag :type="levelType(log.level)" size="small" effect="dark" class="log-level">
            {{ log.level }}
          </el-tag>
          <span class="log-message">{{ log.message }}</span>
        </div>
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import { RefreshRight } from '@element-plus/icons-vue'

const props = defineProps({
  logs: { type: Array, default: () => [] },
  height: { type: String, default: '240px' }
})

defineEmits(['refresh'])

const filterLevel = ref('')
const logContainer = ref(null)

const filteredLogs = computed(() => {
  if (!filterLevel.value) return props.logs
  return props.logs.filter(l => l.level === filterLevel.value)
})

const levelType = level => {
  const map = { INFO: 'primary', WARN: 'warning', ERROR: 'danger', DEBUG: 'info' }
  return map[level] || 'info'
}

function formatTime(isoStr) {
  if (!isoStr) return ''
  const d = new Date(isoStr)
  return d.toLocaleTimeString('zh-CN', { hour12: false })
}

// 自动滚动到底部
watch(
  () => props.logs.length,
  async () => {
    await nextTick()
    if (logContainer.value) {
      logContainer.value.scrollTop = logContainer.value.scrollHeight
    }
  }
)
</script>

<style lang="scss" scoped>
.log-card {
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

    .header-actions {
      display: flex;
      align-items: center;
      gap: 8px;
    }
  }

  .log-container {
    overflow-y: auto;
    background: #1e1e2e;
    border-radius: 6px;
    padding: 12px;
    font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace;
    font-size: 12px;
    line-height: 1.8;

    .log-empty {
      color: #636674;
      text-align: center;
      padding: 40px 0;
      font-style: italic;
    }

    .log-item {
      display: flex;
      align-items: flex-start;
      gap: 8px;
      padding: 2px 0;
      border-bottom: 1px solid rgba(255, 255, 255, 0.04);

      &.level-error {
        .log-message {
          color: #f56c6c;
        }
      }
      &.level-warn {
        .log-message {
          color: #e6a23c;
        }
      }
      &.level-info {
        .log-message {
          color: #ced4da;
        }
      }
      &.level-debug {
        .log-message {
          color: #909399;
        }
      }

      .log-time {
        color: #636674;
        white-space: nowrap;
        min-width: 70px;
      }

      .log-level {
        font-size: 10px;
        min-width: 50px;
        text-align: center;
        flex-shrink: 0;
      }

      .log-message {
        word-break: break-all;
        flex: 1;
      }
    }
  }
}

@media (max-width: 768px) {
  .log-card .log-container .log-item {
    flex-wrap: wrap;

    .log-time {
      min-width: auto;
      font-size: 11px;
    }

    .log-message {
      flex-basis: 100%;
      margin-top: 2px;
    }
  }
}
</style>
