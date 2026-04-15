<template>
  <el-card class="sql-editor-card">
    <template #header>
      <div class="card-header">
        <div class="header-left">
          <el-icon :size="18" color="#409EFF">
            <EditPen />
          </el-icon>
          <span>SQL 查询语句</span>
        </div>
        <div class="header-actions">
          <el-tooltip content="清空编辑器" placement="top">
            <el-button size="small" :icon="Delete" text @click="handleClear" />
          </el-tooltip>
        </div>
      </div>
    </template>

    <div class="editor-wrapper">
      <codemirror
        v-model="code"
        :style="{ height: editorHeight }"
        :extensions="extensions"
        :tab-size="2"
        placeholder="请输入 SELECT 查询语句，例如：SELECT * FROM users WHERE status = 1"
        @change="handleChange"
      />
    </div>

    <div class="editor-footer">
      <span class="hint-text">仅支持 SELECT 查询语句，禁止 DROP / DELETE / UPDATE 等危险操作</span>
    </div>
  </el-card>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { Codemirror } from 'vue-codemirror'
import { sql, MySQL, PostgreSQL, MSSQL } from '@codemirror/lang-sql'
import { oneDark } from '@codemirror/theme-one-dark'
import { Delete } from '@element-plus/icons-vue'

const props = defineProps({
  modelValue: { type: String, default: '' },
  dbType: { type: String, default: 'mysql' },
  height: { type: String, default: '200px' }
})

const emit = defineEmits(['update:modelValue'])

const code = ref(props.modelValue)

const editorHeight = computed(() => props.height)

const dialectMap = {
  mysql: MySQL,
  postgresql: PostgreSQL,
  sqlserver: MSSQL
}

const extensions = computed(() => {
  const dialect = dialectMap[props.dbType] || MySQL
  return [sql({ dialect }), oneDark]
})

watch(
  () => props.modelValue,
  val => {
    if (val !== code.value) {
      code.value = val
    }
  }
)

function handleChange(value) {
  emit('update:modelValue', value)
}

function handleClear() {
  code.value = ''
  emit('update:modelValue', '')
}
</script>

<style lang="scss" scoped>
.sql-editor-card {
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

  .editor-wrapper {
    border: 1px solid #dcdfe6;
    border-radius: 6px;
    overflow: hidden;

    :deep(.cm-editor) {
      font-family: 'JetBrains Mono', 'Fira Code', 'Source Code Pro', Consolas, monospace;
      font-size: 14px;
      line-height: 1.6;

      &.cm-focused {
        outline: none;
        box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.2);
      }

      .cm-placeholder {
        color: #909399;
        font-style: italic;
      }

      .cm-gutters {
        border-right: 1px solid rgba(255, 255, 255, 0.08);
      }
    }
  }

  .editor-footer {
    margin-top: 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;

    .hint-text {
      font-size: 12px;
      color: #909399;
    }
  }
}
</style>
