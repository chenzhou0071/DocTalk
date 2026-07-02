import axios from 'axios'

const API_BASE_URL = '/api'

export interface KnowledgeBase {
  id: string
  name: string
  description: string
  documentCount: number
  createdAt: number
  updatedAt: number
}

export interface Document {
  id: string
  knowledgeBaseId: string
  filename: string
  fileType: string
  fileSize: number
  chunkCount: number
  createdAt: number
}

export interface CreateKnowledgeBaseRequest {
  name: string
  description?: string
}

export interface SearchResult {
  content: string
  metadata: {
    knowledge_base_id: string
    document_id: string
    filename: string
    chunk_index: number
    total_chunks: number
  }
  similarity: number
}

export interface SearchResponse {
  query: string
  results: SearchResult[]
  total: number
}

// 获取所有知识库
export const getKnowledgeBases = async (): Promise<KnowledgeBase[]> => {
  const response = await axios.get(`${API_BASE_URL}/knowledge-bases`)
  return response.data
}

// 创建知识库
export const createKnowledgeBase = async (data: CreateKnowledgeBaseRequest): Promise<KnowledgeBase> => {
  const formData = new FormData()
  formData.append('name', data.name)
  if (data.description) {
    formData.append('description', data.description)
  }
  
  const response = await axios.post(`${API_BASE_URL}/knowledge-bases`, formData)
  return response.data
}

// 删除知识库
export const deleteKnowledgeBase = async (id: string): Promise<void> => {
  await axios.delete(`${API_BASE_URL}/knowledge-bases/${id}`)
}

// 获取知识库文档列表
export const getDocuments = async (knowledgeBaseId: string): Promise<Document[]> => {
  const response = await axios.get(`${API_BASE_URL}/knowledge-bases/${knowledgeBaseId}/documents`)
  return response.data
}

// 上传文档
export const uploadDocument = async (
  knowledgeBaseId: string,
  file: File,
  onProgress?: (progress: number) => void
): Promise<Document> => {
  const formData = new FormData()
  formData.append('file', file)

  const response = await axios.post(
    `${API_BASE_URL}/knowledge-bases/${knowledgeBaseId}/documents`,
    formData,
    {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total && onProgress) {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          onProgress(progress)
        }
      },
    }
  )
  return response.data
}

// 删除文档
export const deleteDocument = async (knowledgeBaseId: string, documentId: string): Promise<void> => {
  await axios.delete(`${API_BASE_URL}/knowledge-bases/${knowledgeBaseId}/documents/${documentId}`)
}

// 获取文档内容
export const getDocumentContent = async (knowledgeBaseId: string, documentId: string): Promise<string> => {
  const response = await axios.get(`${API_BASE_URL}/knowledge-bases/${knowledgeBaseId}/documents/${documentId}/content`)
  return response.data.content
}

// 检索知识库
export const searchKnowledgeBase = async (
  knowledgeBaseId: string,
  query: string,
  topK: number = 5,
  scoreThreshold: number = 0.0
): Promise<SearchResponse> => {
  const formData = new FormData()
  formData.append('query', query)
  formData.append('top_k', topK.toString())
  formData.append('score_threshold', scoreThreshold.toString())
  
  const response = await axios.post(
    `${API_BASE_URL}/knowledge-bases/${knowledgeBaseId}/search`,
    formData
  )
  return response.data
}
