import { apiClient } from './client'

export const listDocuments = async () => {
  const { data } = await apiClient.get('/documents')
  return data
}

export const uploadDocument = async (file: File) => {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await apiClient.post('/documents/upload', formData)
  return data
}

export const deleteDocument = async (documentId: string) => {
  const { data } = await apiClient.delete(`/documents/${documentId}`)
  return data
}

export const reindexDocument = async (documentId: string) => {
  const { data } = await apiClient.post(`/documents/${documentId}/reindex`)
  return data
}
