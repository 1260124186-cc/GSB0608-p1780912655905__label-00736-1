import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const http = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

// 请求拦截器
http.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器
http.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const { response, config } = error
    if (response) {
      const { status, data } = response
      const msg = data?.message || data?.detail || '请求失败'
      // 登录接口不显示"登录已过期"，直接显示接口返回的错误信息
      const isLoginRequest = config?.url?.includes('/auth/login')
      if (status === 401) {
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        if (!isLoginRequest) {
          ElMessage.error('登录已过期，请重新登录')
          router.push('/login')
        }
        // 登录接口的401错误由调用方处理，不在这里提示
      } else if (status === 403) {
        ElMessage.error(msg)
      } else if (status === 422) {
        const errors = data?.errors?.map((e) => e.message).join('; ') || msg
        ElMessage.error(`参数校验失败: ${errors}`)
      } else {
        // 非登录接口才在拦截器中提示错误
        if (!isLoginRequest) {
          ElMessage.error(msg)
        }
      }
    } else {
      ElMessage.error('网络连接异常')
    }
    return Promise.reject(error)
  }
)

export default http
