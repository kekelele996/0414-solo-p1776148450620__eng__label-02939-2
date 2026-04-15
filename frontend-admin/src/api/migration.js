import request from './connection'

/**
 * 执行数据迁移
 */
export function executeMigration(data) {
  return request.post('/migration/execute', data)
}

/**
 * 查询迁移进度
 */
export function getProgress(taskId) {
  return request.get(`/migration/progress/${taskId}`)
}

/**
 * 恢复迁移任务（断点续传）
 */
export function resumeMigration(taskId) {
  return request.post(`/migration/resume/${taskId}`)
}

/**
 * 校验迁移数据
 */
export function verifyMigration(taskId) {
  return request.post(`/migration/verify/${taskId}`)
}

/**
 * 查询迁移历史
 */
export function getHistory(params) {
  return request.get('/migration/history', { params })
}

/**
 * 查询任务详情
 */
export function getDetail(taskId) {
  return request.get(`/migration/detail/${taskId}`)
}

/**
 * 删除迁移任务
 */
export function deleteTask(taskId) {
  return request.delete(`/migration/${taskId}`)
}

/**
 * 查询任务日志
 */
export function getTaskLogs(taskId, params) {
  return request.get(`/logs/${taskId}`, { params })
}

/**
 * 查询全部日志
 */
export function getAllLogs(params) {
  return request.get('/logs', { params })
}

/**
 * 清除任务日志
 */
export function clearTaskLogs(taskId) {
  return request.delete(`/logs/${taskId}`)
}
