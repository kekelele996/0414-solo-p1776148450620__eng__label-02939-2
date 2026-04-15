<template>
  <el-container class="app-layout">
    <!-- 移动端遮罩 -->
    <div
      v-if="isMobile && mobileMenuOpen"
      class="sidebar-overlay"
      @click="mobileMenuOpen = false"
    />

    <!-- 侧边栏 -->
    <el-aside
      :width="actualSidebarWidth"
      class="app-sidebar"
      :class="{
        'mobile-open': isMobile && mobileMenuOpen,
        'mobile-hidden': isMobile && !mobileMenuOpen
      }"
    >
      <div class="sidebar-logo">
        <el-icon :size="24" color="#409EFF">
          <Connection />
        </el-icon>
        <span v-show="(!isCollapsed && !isMobile) || (isMobile && mobileMenuOpen)" class="logo-text"
          >DB Migration</span
        >
      </div>
      <el-menu
        :default-active="activeMenu"
        :collapse="!isMobile && isCollapsed"
        router
        class="sidebar-menu"
        background-color="#001529"
        text-color="#ffffffb3"
        active-text-color="#409EFF"
        @select="onMenuSelect"
      >
        <el-menu-item index="/migration">
          <el-icon><Switch /></el-icon>
          <template #title> 数据迁移 </template>
        </el-menu-item>
        <el-menu-item index="/history">
          <el-icon><Clock /></el-icon>
          <template #title> 迁移历史 </template>
        </el-menu-item>
        <el-menu-item index="/logs">
          <el-icon><Document /></el-icon>
          <template #title> 操作日志 </template>
        </el-menu-item>
      </el-menu>
      <div v-if="!isMobile" class="sidebar-toggle" @click="isCollapsed = !isCollapsed">
        <el-icon>
          <Fold v-if="!isCollapsed" />
          <Expand v-else />
        </el-icon>
      </div>
    </el-aside>

    <!-- 主内容区 -->
    <el-container class="app-main-container">
      <el-header class="app-header">
        <div class="header-left">
          <el-icon
            v-if="isMobile"
            class="mobile-menu-btn"
            :size="22"
            @click="mobileMenuOpen = !mobileMenuOpen"
          >
            <Fold v-if="mobileMenuOpen" />
            <Expand v-else />
          </el-icon>
          <h2 class="page-title">
            {{ currentTitle }}
          </h2>
        </div>
        <div class="header-right">
          <el-tag type="success" effect="plain" size="small">
            <el-icon><CircleCheck /></el-icon>
            服务正常
          </el-tag>
        </div>
      </el-header>

      <el-main class="app-main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const isCollapsed = ref(false)
const isMobile = ref(false)
const mobileMenuOpen = ref(false)

const MOBILE_BREAKPOINT = 768

function checkMobile() {
  isMobile.value = window.innerWidth < MOBILE_BREAKPOINT
  if (!isMobile.value) {
    mobileMenuOpen.value = false
  }
}

onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', checkMobile)
})

const actualSidebarWidth = computed(() => {
  if (isMobile.value) return '220px'
  return isCollapsed.value ? '64px' : '220px'
})

const activeMenu = computed(() => route.path)
const currentTitle = computed(() => route.meta?.title || '数据迁移工具')

function onMenuSelect() {
  if (isMobile.value) {
    mobileMenuOpen.value = false
  }
}
</script>

<style lang="scss" scoped>
.app-layout {
  height: 100vh;
  overflow: hidden;
}

.sidebar-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  z-index: 999;
}

.app-sidebar {
  background-color: #001529;
  display: flex;
  flex-direction: column;
  transition: width 0.3s ease;
  overflow: hidden;

  .sidebar-logo {
    height: 56px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    padding: 0 16px;

    .logo-text {
      color: #fff;
      font-size: 18px;
      font-weight: 700;
      white-space: nowrap;
      letter-spacing: 0.5px;
    }
  }

  .sidebar-menu {
    flex: 1;
    border-right: none;
    overflow-y: auto;
    padding-top: 8px;

    .el-menu-item {
      margin: 4px 8px;
      border-radius: 6px;
      height: 44px;

      &.is-active {
        background-color: rgba(64, 158, 255, 0.15) !important;
      }

      &:hover {
        background-color: rgba(255, 255, 255, 0.06) !important;
      }
    }

    // 收起状态下图标居中
    &.el-menu--collapse {
      :deep(.el-menu-item) {
        margin: 4px auto;
        padding: 0 !important;
        justify-content: center;
        width: 48px;
        min-width: auto;
      }

      :deep(.el-menu-tooltip__trigger) {
        padding: 0 !important;
        display: flex !important;
        justify-content: center;
        align-items: center;
      }
    }
  }

  .sidebar-toggle {
    height: 44px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    color: rgba(255, 255, 255, 0.5);
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    transition: color 0.2s;

    &:hover {
      color: #fff;
    }
  }

  // 移动端侧边栏
  &.mobile-hidden {
    position: fixed;
    left: -220px;
    top: 0;
    bottom: 0;
    z-index: 1000;
    transition: left 0.3s ease;
    width: 220px !important;
  }

  &.mobile-open {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    z-index: 1000;
    transition: left 0.3s ease;
    width: 220px !important;
  }
}

.app-main-container {
  flex-direction: column;
}

.app-header {
  height: 56px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  z-index: 10;

  .header-left {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .page-title {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
  }

  .mobile-menu-btn {
    cursor: pointer;
    color: #606266;
    transition: color 0.2s;

    &:hover {
      color: #409eff;
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 12px;

    .el-tag {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      line-height: 1;

      .el-icon {
        display: inline-flex;
        align-items: center;
        vertical-align: middle;
      }
    }
  }
}

.app-main {
  padding: 20px;
  overflow-y: auto;
  background-color: #f0f2f5;
}

// 响应式
@media (max-width: 768px) {
  .app-header {
    padding: 0 12px;

    .page-title {
      font-size: 16px;
    }
  }

  .app-main {
    padding: 12px;
  }
}
</style>
