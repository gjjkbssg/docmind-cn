import { apiClient } from './client'

export const askQuestion = async (payload: { question: string; document_ids: string[]; top_k?: number }) => {
  const { data } = await apiClient.post('/qa/ask', payload)
  return data
}
