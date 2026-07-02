import { useState, useEffect, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Plus, Send, Trash2, User, Bot, Database } from 'lucide-react'
import * as chatApi from '../api/chat'
import * as knowledgeApi from '../api/knowledge'
import MarkdownMessage from '../components/MarkdownMessage'
import './ChatPage.css'

function ChatPage() {
  const { conversationId } = useParams()
  const navigate = useNavigate()
  const [conversations, setConversations] = useState<chatApi.Conversation[]>([])
  const [currentConversation, setCurrentConversation] = useState<chatApi.Conversation | null>(null)
  const [inputMessage, setInputMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [deleteConfirmId, setDeleteConfirmId] = useState<string | null>(null)
  const [ragStatus, setRagStatus] = useState<string | null>(null)
  const [knowledgeBases, setKnowledgeBases] = useState<knowledgeApi.KnowledgeBase[]>([])
  const [selectedKBId, setSelectedKBId] = useState<string | null>(null)
  const [showKBSelector, setShowKBSelector] = useState(false)
  const [enableWebSearch, setEnableWebSearch] = useState(true)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    loadConversations()
    loadKnowledgeBases()
  }, [])

  useEffect(() => {
    if (conversationId) {
      loadConversation(conversationId)
    } else {
      setCurrentConversation(null)
      setSelectedKBId(null)
    }
  }, [conversationId])

  useEffect(() => {
    // 当加载对话时，设置其关联的知识库
    if (currentConversation?.knowledgeBaseId) {
      setSelectedKBId(currentConversation.knowledgeBaseId)
    }
  }, [currentConversation])

  useEffect(() => {
    scrollToBottom()
  }, [currentConversation?.messages])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const loadConversations = async () => {
    try {
      const data = await chatApi.getConversations()
      setConversations(data)
    } catch (error) {
      console.error('加载对话列表失败:', error)
    }
  }

  const loadKnowledgeBases = async () => {
    try {
      const data = await knowledgeApi.getKnowledgeBases()
      setKnowledgeBases(data)
    } catch (error) {
      console.error('加载知识库列表失败:', error)
    }
  }

  const loadConversation = async (id: string) => {
    try {
      const data = await chatApi.getConversation(id)
      setCurrentConversation(data)
    } catch (error) {
      console.error('加载对话失败:', error)
    }
  }

  const handleNewChat = async () => {
    try {
      // 如果当前对话存在且没有消息，保持在当前对话，不创建新的
      if (currentConversation && currentConversation.messages.length === 0) {
        console.log('当前已有空对话，保持不变')
        return
      }
      
      // 立即创建新对话
      const newConversation = await chatApi.createConversation()
      
      // 更新对话列表
      await loadConversations()
      
      // 导航到新对话
      navigate(`/chat/${newConversation.id}`)
      
      // 清空状态
      setSelectedKBId(null)
      setRagStatus(null)
    } catch (error) {
      console.error('创建新对话失败:', error)
      // 如果创建失败，回退到原来的行为
      navigate('/chat')
      setCurrentConversation(null)
      setSelectedKBId(null)
      setRagStatus(null)
    }
  }

  const handleDeleteConversation = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation()
    
    // 显示确认对话框
    setDeleteConfirmId(id)
  }

  const confirmDelete = async (id: string) => {
    try {
      await chatApi.deleteConversation(id)
      setConversations(conversations.filter(c => c.id !== id))
      if (conversationId === id) {
        navigate('/chat')
        setCurrentConversation(null)
      }
      setDeleteConfirmId(null)
    } catch (error) {
      console.error('删除对话失败:', error)
      alert('删除失败，请重试')
    }
  }

  const cancelDelete = () => {
    setDeleteConfirmId(null)
  }

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return

    const message = inputMessage.trim()
    setInputMessage('')
    setIsLoading(true)
    setRagStatus(null)

    // 立即显示用户消息
    const tempUserMsg: chatApi.Message = {
      id: `temp-${Date.now()}`,
      role: 'user',
      content: message,
      timestamp: Date.now()
    }

    // 如果有当前对话，添加到现有消息
    if (currentConversation) {
      setCurrentConversation({
        ...currentConversation,
        messages: [...currentConversation.messages, tempUserMsg]
      })
    } else {
      // 如果是新对话，创建临时对话状态
      setCurrentConversation({
        id: 'temp',
        title: '新对话',
        createdAt: Date.now(),
        updatedAt: Date.now(),
        messages: [tempUserMsg]
      })
    }

    try {
      const result = await chatApi.sendMessage({
        conversationId: conversationId,
        message: message,
        knowledgeBaseId: selectedKBId || undefined,
        enableWebSearch: enableWebSearch
      })
      
      // 如果是新对话，导航到新对话页面
      if (!conversationId && result.conversation_id) {
        navigate(`/chat/${result.conversation_id}`)
      }
      
      // 显示 RAG 信息
      if (result.rag_info) {
        setRagStatus(result.rag_info)
      }
      
      // 重新加载对话和对话列表
      await loadConversations()
      if (result.conversation_id) {
        await loadConversation(result.conversation_id)
      }
    } catch (error) {
      console.error('发送消息失败:', error)
      alert('发送失败，请重试')
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSendMessage()
    }
  }

  return (
    <div className="chat-page">
      <aside className="chat-sidebar">
        <div className="chat-sidebar-header">
          <button className="new-chat-btn" onClick={handleNewChat}>
            <Plus size={18} />
            <span>新对话</span>
          </button>
        </div>
        <div className="conversations-list">
          {conversations.map(conv => (
            <div
              key={conv.id}
              className={`conversation-item ${conversationId === conv.id ? 'active' : ''} ${deleteConfirmId === conv.id ? 'deleting' : ''}`}
              onClick={() => navigate(`/chat/${conv.id}`)}
            >
              <span className="conversation-title">{conv.title}</span>
              <div className="conversation-actions">
                <button
                  className="icon-btn delete-icon"
                  onClick={(e) => handleDeleteConversation(conv.id, e)}
                  title="删除对话"
                >
                  <Trash2 size={16} />
                </button>
              </div>
              
              {/* 删除确认对话框 */}
              {deleteConfirmId === conv.id && (
                <div 
                  className="delete-confirm-popup"
                  onClick={(e) => e.stopPropagation()}
                >
                  <div className="delete-confirm-content">
                    <p className="delete-confirm-title">确定删除？</p>
                    <p className="delete-confirm-message">
                      将删除对话 "<strong>{conv.title}</strong>"
                    </p>
                    <p className="delete-confirm-warning">此操作无法撤销</p>
                    <div className="delete-confirm-actions">
                      <button 
                        className="cancel-btn"
                        onClick={(e) => {
                          e.stopPropagation()
                          cancelDelete()
                        }}
                      >
                        取消
                      </button>
                      <button 
                        className="confirm-btn"
                        onClick={(e) => {
                          e.stopPropagation()
                          confirmDelete(conv.id)
                        }}
                      >
                        删除
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </aside>

      <div className="chat-main">
        <div className="messages-container">
          {!currentConversation || currentConversation.messages.length === 0 ? (
            <div className="empty-state">
              <Bot size={48} />
              <h2>开始新对话</h2>
              <p>输入消息开始与 AI 对话</p>
            </div>
          ) : (
            <>
              {currentConversation.messages.map(msg => (
                <div key={msg.id} className={`message ${msg.role}`}>
                  <div className="message-avatar">
                    {msg.role === 'user' ? <User size={20} /> : <Bot size={20} />}
                  </div>
                  <div className="message-content">
                    {msg.role === 'user' ? (
                      <div className="user-message-text">{msg.content}</div>
                    ) : (
                      <MarkdownMessage content={msg.content} />
                    )}
                  </div>
                </div>
              ))}
              <div ref={messagesEndRef} />
            </>
          )}
        </div>

        <div className="input-container">
          {ragStatus && (
            <div className="rag-status">
              <Bot size={16} />
              <span>{ragStatus}</span>
            </div>
          )}
          
          {/* 知识库选择器和联网搜索开关 */}
          <div className="kb-selector-container">
            <button 
              className="kb-selector-btn"
              onClick={() => setShowKBSelector(!showKBSelector)}
              title="选择知识库"
            >
              <Database size={18} />
              <span>
                {selectedKBId 
                  ? knowledgeBases.find(kb => kb.id === selectedKBId)?.name || '知识库'
                  : '选择知识库'}
              </span>
            </button>
            
            {/* 联网搜索开关 */}
            <div className="web-search-toggle">
              <span className="toggle-label">联网搜索</span>
              <button
                className={`toggle-switch ${enableWebSearch ? 'active' : ''}`}
                onClick={() => setEnableWebSearch(!enableWebSearch)}
                title={enableWebSearch ? '点击关闭联网搜索' : '点击开启联网搜索'}
              >
                <span className="toggle-slider"></span>
              </button>
            </div>
            
            {showKBSelector && (
              <div className="kb-selector-dropdown">
                <div 
                  className={`kb-option ${!selectedKBId ? 'active' : ''}`}
                  onClick={() => {
                    setSelectedKBId(null)
                    setShowKBSelector(false)
                  }}
                >
                  <span>不使用知识库</span>
                </div>
                {knowledgeBases.map(kb => (
                  <div
                    key={kb.id}
                    className={`kb-option ${selectedKBId === kb.id ? 'active' : ''}`}
                    onClick={() => {
                      setSelectedKBId(kb.id)
                      setShowKBSelector(false)
                    }}
                  >
                    <Database size={16} />
                    <div className="kb-option-info">
                      <div className="kb-option-name">{kb.name}</div>
                      <div className="kb-option-meta">{kb.documentCount} 个文档</div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
          
          <div className="input-wrapper">
            <textarea
              className="message-input"
              placeholder="输入消息..."
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={isLoading}
            />
            <button
              className="send-btn"
              onClick={handleSendMessage}
              disabled={!inputMessage.trim() || isLoading}
            >
              <Send size={20} />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ChatPage
