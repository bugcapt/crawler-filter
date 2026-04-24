import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

// ========== Rules ==========
export const getRules = () => api.get('/rules/')
export const createRule = (data) => api.post('/rules/', data)
export const updateRule = (id, data) => api.put(`/rules/${id}`, data)
export const deleteRule = (id) => api.delete(`/rules/${id}`)
export const toggleRule = (id) => api.post(`/rules/${id}/toggle`)

// ========== Filter ==========
export const checkPost = (data) => api.post('/filter/check', data)
export const batchCheck = (data) => api.post('/filter/batch', data)
export const getHistory = (params) => api.get('/filter/history', { params })

// ========== Settings ==========
export const getLLMConfigs = () => api.get('/settings/llm')
export const createLLMConfig = (data) => api.post('/settings/llm', data)
export const updateLLMConfig = (id, data) => api.put(`/settings/llm/${id}`, data)
export const deleteLLMConfig = (id) => api.delete(`/settings/llm/${id}`)
export const toggleLLMConfig = (id) => api.post(`/settings/llm/${id}/toggle`)
export const testLLM = (id) => api.post(`/settings/llm/test?config_id=${id}`)
export const reloadLLM = () => api.post('/settings/llm/reload')
export const getStats = () => api.get('/settings/stats')

// ========== Health ==========
export const getHealth = () => api.get('/health')

export default api
