<template>
  <el-card class="db-config-card" :class="{ 'is-connected': connected }">
    <template #header>
      <div class="card-header">
        <div class="header-left">
          <el-icon :size="18" :color="connected ? '#67C23A' : '#909399'">
            <component :is="connected ? 'CircleCheckFilled' : 'Monitor'" />
          </el-icon>
          <span>{{ title }}</span>
        </div>
        <el-tag v-if="connected" type="success" size="small" effect="light"> 已连接 </el-tag>
      </div>
    </template>

    <el-form
      ref="formRef"
      :model="config"
      :rules="rules"
      label-width="96px"
      label-position="left"
      size="default"
    >
      <el-form-item label="数据库类型" prop="db_type">
        <el-select
          v-model="config.db_type"
          placeholder="选择数据库类型"
          style="width: 100%"
          @change="onDbTypeChange"
        >
          <el-option label="MySQL" value="mysql">
            <span class="db-option"><span class="db-dot mysql" /> MySQL</span>
          </el-option>
          <el-option label="PostgreSQL" value="postgresql">
            <span class="db-option"><span class="db-dot postgresql" /> PostgreSQL</span>
          </el-option>
          <el-option label="SQL Server" value="sqlserver">
            <span class="db-option"><span class="db-dot sqlserver" /> SQL Server</span>
          </el-option>
        </el-select>
      </el-form-item>

      <el-row :gutter="12">
        <el-col :span="16">
          <el-form-item label="主机地址" prop="host">
            <el-input v-model="config.host" placeholder="例如: 127.0.0.1" clearable>
              <template #prefix>
                <el-icon><Position /></el-icon>
              </template>
            </el-input>
          </el-form-item>
        </el-col>
        <el-col :span="8">
          <el-form-item label="端口" prop="port">
            <el-input-number
              v-model="config.port"
              :min="1"
              :max="65535"
              controls-position="right"
              style="width: 100%"
            />
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item label="数据库名" prop="database">
        <el-input v-model="config.database" placeholder="数据库名称" clearable>
          <template #prefix>
            <el-icon><Coin /></el-icon>
          </template>
        </el-input>
      </el-form-item>

      <el-row :gutter="12">
        <el-col :span="12">
          <el-form-item label="用户名" prop="username">
            <el-input v-model="config.username" placeholder="用户名" clearable>
              <template #prefix>
                <el-icon><User /></el-icon>
              </template>
            </el-input>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="config.password"
              type="password"
              placeholder="密码"
              show-password
              clearable
            >
              <template #prefix>
                <el-icon><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item>
        <el-button
          type="primary"
          :loading="testing"
          :icon="testing ? '' : 'Connection'"
          style="width: 100%"
          @click="handleTestConnection"
        >
          {{ testing ? '测试中...' : '测试连接' }}
        </el-button>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<script setup>
import { ref, reactive, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { testConnection } from '@/api/connection'

const props = defineProps({
  title: { type: String, default: '数据库配置' },
  modelValue: { type: Object, required: true }
})

const emit = defineEmits(['update:modelValue'])

const formRef = ref(null)
const testing = ref(false)
const connected = ref(false)

const config = reactive({ ...props.modelValue })

const defaultPorts = { mysql: 3306, postgresql: 5432, sqlserver: 1433 }

watch(
  config,
  val => {
    emit('update:modelValue', { ...val })
    connected.value = false
  },
  { deep: true }
)

watch(
  () => props.modelValue,
  val => {
    Object.assign(config, val)
  },
  { deep: true }
)

const rules = {
  db_type: [{ required: true, message: '请选择数据库类型', trigger: 'change' }],
  host: [{ required: true, message: '请输入主机地址', trigger: 'blur' }],
  port: [{ required: true, message: '请输入端口号', trigger: 'blur' }],
  database: [{ required: true, message: '请输入数据库名称', trigger: 'blur' }],
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }]
}

function onDbTypeChange(type) {
  config.port = defaultPorts[type] || 3306
}

async function handleTestConnection() {
  try {
    await formRef.value.validate()
  } catch {
    return
  }

  testing.value = true
  connected.value = false
  try {
    const res = await testConnection({ ...config })
    if (res.code === 200 && res.data?.success) {
      connected.value = true
      ElMessage.success(`连接成功 - ${res.data.server_version?.substring(0, 60) || ''}`)
    } else {
      ElMessage.error(res.message || '连接失败')
    }
  } catch (err) {
    ElMessage.error(err.message || '连接测试失败')
  } finally {
    testing.value = false
  }
}

defineExpose({ formRef, connected })
</script>

<style lang="scss" scoped>
.db-config-card {
  transition: all 0.3s ease;

  &.is-connected {
    border-color: #b3e19d !important;
    box-shadow: 0 2px 12px rgba(103, 194, 58, 0.1) !important;
  }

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

  .el-form-item {
    margin-bottom: 14px;
  }
}

.db-option {
  display: flex;
  align-items: center;
  gap: 8px;
}

.db-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;

  &.mysql {
    background-color: #00758f;
  }
  &.postgresql {
    background-color: #336791;
  }
  &.sqlserver {
    background-color: #cc2927;
  }
}

@media (max-width: 768px) {
  .db-config-card {
    :deep(.el-form-item__label) {
      font-size: 13px;
    }

    :deep(.el-row .el-col) {
      // 主机/端口、用户名/密码在极小屏下堆叠
      @media (max-width: 480px) {
        max-width: 100%;
        flex: 0 0 100%;
        margin-bottom: 0;
      }
    }
  }
}
</style>
