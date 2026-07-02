import axios from 'axios'

const API_BASE_URL = '/api'

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: number
}

export interface Conversation {
  id: string
  title: string
  createdAt: number
  updatedAt: number
  messages: Message[]
  knowledgeBaseId?: string
}

export interface SendMessageRequest {
  conversationId?: string
  message: string
  knowledgeBaseId?: string
  enableWebSearch?: boolean
}

export interface SendMessageResponse {
  conversation_id: string
  message: string
  rag_info?: string
  title?: string
}

// 获取所有对话历史
export const getConversations = async (): Promise<Conversation[]> => {
  const response = await axios.get(`${API_BASE_URL}/conversations`)
  return response.data
}

// 获取单个对话详情
export const getConversation = async (id: string): Promise<Conversation> => {
  const response = await axios.get(`${API_BASE_URL}/conversations/${id}`)
  return response.data
}

// 发送消息（普通请求）
export const sendMessage = async (data: SendMessageRequest): Promise<SendMessageResponse> => {
  const response = await axios.post(`${API_BASE_URL}/chat`, data)
  return response.data
}

// 创建新对话
export const createConversation = async (): Promise<Conversation> => {
  const response = await axios.post(`${API_BASE_URL}/conversations`)
  return response.data
}

// 删除对话
export const deleteConversation = async (id: string): Promise<void> => {
  await axios.delete(`${API_BASE_URL}/conversations/${id}`)
}

// 重命名对话
export const renameConversation = async (id: string, title: string): Promise<void> => {
  await axios.patch(`${API_BASE_URL}/conversations/${id}`, { title })
}
