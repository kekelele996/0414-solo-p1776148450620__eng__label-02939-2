import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/migration'
  },
  {
    path: '/migration',
    name: 'Migration',
    component: () => import('@/views/MigrationView.vue'),
    meta: { title: '数据迁移', icon: 'Switch' }
  },
  {
    path: '/history',
    name: 'History',
    component: () => import('@/views/HistoryView.vue'),
    meta: { title: '迁移历史', icon: 'Clock' }
  },
  {
    path: '/logs',
    name: 'Logs',
    component: () => import('@/views/LogView.vue'),
    meta: { title: '操作日志', icon: 'Document' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = `${to.meta.title || '数据迁移工具'} - DB Migration`
  next()
})

export default router
