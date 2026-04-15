import axios from 'axios'

const request = axios.create({
  baseURL: '/api',
  timeout: 30000
})

// 响应拦截器
request.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    const message = error.response?.data?.message || error.message || '网络请求失败'
    return Promise.reject(new Error(message))
  }
)

/**
 * 测试数据库连接
 * @param {Object} connection 连接配置
 */
export function testConnection(connection) {
  return request.post('/connection/test', { connection })
}

export default request
