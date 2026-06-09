import http from './http'

export const authApi = {
  login: (data) => http.post('/auth/login', data),
  register: (data) => http.post('/auth/register', data),
  getMe: () => http.get('/auth/me'),
}

export const workloadApi = {
  create: (data) => http.post('/workloads', data),
  update: (id, data) => http.put(`/workloads/${id}`, data),
  getById: (id) => http.get(`/workloads/${id}`),
  getList: (params) => http.get('/workloads', { params }),
  delete: (id) => http.delete(`/workloads/${id}`),
}

export const statisticsApi = {
  personal: (params) => http.get('/statistics/personal', { params }),
  team: (params) => http.get('/statistics/team', { params }),
  category: (params) => http.get('/statistics/category', { params }),
}

export const exportApi = {
  excel: (data) =>
    http.post('/export/excel', data, { responseType: 'blob' }).then((res) => res),
  pdf: (data) =>
    http.post('/export/pdf', data, { responseType: 'blob' }).then((res) => res),
}

export const userApi = {
  getList: (params) => http.get('/users', { params }),
  update: (id, data) => http.put(`/users/${id}`, data),
  toggleStatus: (id) => http.put(`/users/${id}/status`),
}

export const dashboardApi = {
  personal: () => http.get('/dashboard/personal'),
  admin: () => http.get('/dashboard/admin'),
  getCardConfig: () => http.get('/dashboard/card-config'),
  saveCardConfig: (data) => http.put('/dashboard/card-config', data),
}
