import { apiClient } from './client'

export const getSettings = async () => {
  const { data } = await apiClient.get('/settings')
  return data
}

export const saveSettings = async (payload: {
  deepseek_api_key: string
  deepseek_base_url: string
  model_name: string
  embedding_api_key: string
  embedding_base_url: string
  embedding_model: string
  embedding_dimensions: number
}) => {
  const { data } = await apiClient.post('/settings', payload)
  return data
}
