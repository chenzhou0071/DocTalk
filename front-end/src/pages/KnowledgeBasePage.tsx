import { useState, useEffect } from 'react'
import { Plus, Upload, Trash2, FileText, Loader } from 'lucide-react'
import * as knowledgeApi from '../api/knowledge'
import './KnowledgeBasePage.css'

function KnowledgeBasePage() {
  const [knowledgeBases, setKnowledgeBases] = useState<knowledgeApi.KnowledgeBase[]>([])
  const [selectedKB, setSelectedKB] = useState<string | null>(null)
  const [documents, setDocuments] = useState<knowledgeApi.Document[]>([])
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [newKBName, setNewKBName] = useState('')
  const [newKBDesc, setNewKBDesc] = useState('')
  const [uploadProgress, setUploadProgress] = useState<{ [key: string]: number }>({})
  const [deleteConfirmKBId, setDeleteConfirmKBId] = useState<string | null>(null)
  const [deleteConfirmDocId, setDeleteConfirmDocId] = useState<string | null>(null)
  const [previewDoc, setPreviewDoc] = useState<{ id: string; filename: string; content: string } | null>(null)
  const [loadingPreview, setLoadingPreview] = useState(false)

  useEffect(() => {
    loadKnowledgeBases()
  }, [])

  useEffect(() => {
    if (selectedKB) {
      loadDocuments(selectedKB)
    }
  }, [selectedKB])

  const loadKnowledgeBases = async () => {
    try {
      const data = await knowledgeApi.getKnowledgeBases()
      setKnowledgeBases(data)
    } catch (error) {
      console.error('加载知识库失败:', error)
    }
  }

  const loadDocuments = async (kbId: string) => {
    try {
      const data = await knowledgeApi.getDocuments(kbId)
      setDocuments(data)
    } catch (error) {
      console.error('加载文档失败:', error)
    }
  }

  const handleCreateKB = async () => {
    if (!newKBName.trim()) return

    try {
      const newKB = await knowledgeApi.createKnowledgeBase({
        name: newKBName,
        description: newKBDesc
      })
      setKnowledgeBases([...knowledgeBases, newKB])
      setShowCreateModal(false)
      setNewKBName('')
      setNewKBDesc('')
      setSelectedKB(newKB.id)
    } catch (error) {
      console.error('创建知识库失败:', error)
    }
  }

  const handleDeleteKB = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation()
    setDeleteConfirmKBId(id)
  }

  const confirmDeleteKB = async (id: string) => {
    try {
      await knowledgeApi.deleteKnowledgeBase(id)
      setKnowledgeBases(knowledgeBases.filter(kb => kb.id !== id))
      if (selectedKB === id) {
        setSelectedKB(null)
        setDocuments([])
      }
      setDeleteConfirmKBId(null)
    } catch (error) {
      console.error('删除知识库失败:', error)
      alert('删除失败，请重试')
    }
  }

  const cancelDeleteKB = () => {
    setDeleteConfirmKBId(null)
  }

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!selectedKB || !e.target.files) return

    const files = Array.from(e.target.files)

    for (const file of files) {
      const tempId = `temp-${Date.now()}-${file.name}`
      
      try {
        await knowledgeApi.uploadDocument(
          selectedKB,
          file,
          (progress) => {
            setUploadProgress(prev => ({ ...prev, [tempId]: progress }))
          }
        )
        
        setUploadProgress(prev => {
          const newProgress = { ...prev }
          delete newProgress[tempId]
          return newProgress
        })
        
        await loadDocuments(selectedKB)
      } catch (error) {
        console.error('上传文档失败:', error)
        setUploadProgress(prev => {
          const newProgress = { ...prev }
          delete newProgress[tempId]
          return newProgress
        })
      }
    }

    e.target.value = ''
  }

  const handleDeleteDocument = async (docId: string, e: React.MouseEvent) => {
    e.stopPropagation()
    setDeleteConfirmDocId(docId)
  }

  const confirmDeleteDocument = async (docId: string) => {
    if (!selectedKB) return

    try {
      await knowledgeApi.deleteDocument(selectedKB, docId)
      setDocuments(documents.filter(doc => doc.id !== docId))
      setDeleteConfirmDocId(null)
    } catch (error) {
      console.error('删除文档失败:', error)
      alert('删除失败，请重试')
    }
  }

  const cancelDeleteDocument = () => {
    setDeleteConfirmDocId(null)
  }

  const handlePreviewDocument = async (doc: knowledgeApi.Document) => {
    if (!selectedKB) return
    
    setLoadingPreview(true)
    try {
      const content = await knowledgeApi.getDocumentContent(selectedKB, doc.id)
      setPreviewDoc({
        id: doc.id,
        filename: doc.filename,
        content: content
      })
    } catch (error) {
      console.error('加载文档内容失败:', error)
      alert('加载文档内容失败')
    } finally {
      setLoadingPreview(false)
    }
  }

  const closePreview = () => {
    setPreviewDoc(null)
  }

  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return bytes + ' B'
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB'
  }

  const getStatusText = (status: string): string => {
    const statusMap: { [key: string]: string } = {
      uploading: '上传中',
      processing: '处理中',
      completed: '已完成',
      failed: '失败'
    }
    return statusMap[status] || status
  }

  return (
    <div className="knowledge-page">
      <aside className="kb-sidebar">
        <div className="kb-sidebar-header">
          <h2>知识库</h2>
          <button className="icon-btn" onClick={() => setShowCreateModal(true)}>
            <Plus size={20} />
          </button>
        </div>
        <div className="kb-list">
          {knowledgeBases.map(kb => (
            <div
              key={kb.id}
              className={`kb-item ${selectedKB === kb.id ? 'active' : ''} ${deleteConfirmKBId === kb.id ? 'deleting' : ''}`}
              onClick={() => setSelectedKB(kb.id)}
            >
              <div className="kb-info">
                <div className="kb-name">{kb.name}</div>
                <div className="kb-meta">{kb.documentCount} 个文档</div>
              </div>
              <button
                className="icon-btn delete-icon"
                onClick={(e) => handleDeleteKB(kb.id, e)}
              >
                <Trash2 size={16} />
              </button>

              {/* 删除确认弹窗 */}
              {deleteConfirmKBId === kb.id && (
                <div 
                  className="delete-confirm-popup"
                  onClick={(e) => e.stopPropagation()}
                >
                  <div className="delete-confirm-content">
                    <p className="delete-confirm-title">确定删除？</p>
                    <p className="delete-confirm-message">
                      将删除知识库 "<strong>{kb.name}</strong>"
                    </p>
                    <p className="delete-confirm-warning">此操作无法撤销</p>
                    <div className="delete-confirm-actions">
                      <button 
                        className="cancel-btn"
                        onClick={(e) => {
                          e.stopPropagation()
                          cancelDeleteKB()
                        }}
                      >
                        取消
                      </button>
                      <button 
                        className="confirm-btn"
                        onClick={(e) => {
                          e.stopPropagation()
                          confirmDeleteKB(kb.id)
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

      <div className="kb-main">
        {!selectedKB ? (
          <div className="empty-state">
            <FileText size={48} />
            <h2>选择或创建知识库</h2>
            <p>从左侧选择一个知识库，或创建新的知识库</p>
          </div>
        ) : (
          <>
            <div className="kb-header">
              <h2>{knowledgeBases.find(kb => kb.id === selectedKB)?.name}</h2>
              <label className="upload-btn">
                <Upload size={18} />
                <span>上传文档</span>
                <input
                  type="file"
                  multiple
                  accept=".pdf,.doc,.docx,.txt,.md,.csv,.xlsx,.xls"
                  onChange={handleFileUpload}
                  style={{ display: 'none' }}
                />
              </label>
            </div>

            <div className="documents-container">
              {Object.entries(uploadProgress).map(([id, progress]) => (
                <div key={id} className="document-card uploading">
                  <div className="doc-icon">
                    <Loader className="spinner" size={24} />
                  </div>
                  <div className="doc-info">
                    <div className="doc-name">上传中...</div>
                    <div className="doc-meta">
                      <div className="progress-bar">
                        <div className="progress-fill" style={{ width: `${progress}%` }} />
                      </div>
                      <span>{progress}%</span>
                    </div>
                  </div>
                </div>
              ))}

              {documents.map(doc => (
                <div 
                  key={doc.id} 
                  className={`document-card ${deleteConfirmDocId === doc.id ? 'deleting' : ''}`}
                  onClick={() => handlePreviewDocument(doc)}
                  style={{ cursor: 'pointer' }}
                >
                  <div className="doc-icon">
                    <FileText size={24} />
                  </div>
                  <div className="doc-info">
                    <div className="doc-name">{doc.filename}</div>
                    <div className="doc-meta">
                      <span>{formatFileSize(doc.fileSize)}</span>
                      <span>{doc.chunkCount} 个分块</span>
                    </div>
                  </div>
                  <button
                    className="icon-btn delete-icon"
                    onClick={(e) => handleDeleteDocument(doc.id, e)}
                  >
                    <Trash2 size={18} />
                  </button>

                  {/* 删除确认弹窗 */}
                  {deleteConfirmDocId === doc.id && (
                    <div 
                      className="delete-confirm-popup"
                      onClick={(e) => e.stopPropagation()}
                    >
                      <div className="delete-confirm-content">
                        <p className="delete-confirm-title">确定删除？</p>
                        <p className="delete-confirm-message">
                          将删除文档 "<strong>{doc.filename}</strong>"
                        </p>
                        <p className="delete-confirm-warning">此操作无法撤销</p>
                        <div className="delete-confirm-actions">
                          <button 
                            className="cancel-btn"
                            onClick={(e) => {
                              e.stopPropagation()
                              cancelDeleteDocument()
                            }}
                          >
                            取消
                          </button>
                          <button 
                            className="confirm-btn"
                            onClick={(e) => {
                              e.stopPropagation()
                              confirmDeleteDocument(doc.id)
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

              {documents.length === 0 && Object.keys(uploadProgress).length === 0 && (
                <div className="empty-docs">
                  <p>还没有上传任何文档</p>
                  <p className="hint">支持 PDF, Word, TXT, Markdown, CSV, Excel 等格式</p>
                </div>
              )}
            </div>
          </>
        )}
      </div>

      {showCreateModal && (
        <div className="modal-overlay" onClick={() => setShowCreateModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>创建知识库</h3>
            <div className="form-group">
              <label>名称</label>
              <input
                type="text"
                value={newKBName}
                onChange={(e) => setNewKBName(e.target.value)}
                placeholder="输入知识库名称"
                autoFocus
              />
            </div>
            <div className="form-group">
              <label>描述（可选）</label>
              <textarea
                value={newKBDesc}
                onChange={(e) => setNewKBDesc(e.target.value)}
                placeholder="输入知识库描述"
                rows={3}
              />
            </div>
            <div className="modal-actions">
              <button className="btn-secondary" onClick={() => setShowCreateModal(false)}>
                取消
              </button>
              <button className="btn-primary" onClick={handleCreateKB}>
                创建
              </button>
            </div>
          </div>
        </div>
      )}

      {/* 文档预览模态框 */}
      {previewDoc && (
        <div className="modal-overlay" onClick={closePreview}>
          <div className="preview-modal" onClick={(e) => e.stopPropagation()}>
            <div className="preview-header">
              <h3>{previewDoc.filename}</h3>
              <button className="close-btn" onClick={closePreview}>×</button>
            </div>
            <div className="preview-content">
              <pre>{previewDoc.content}</pre>
            </div>
          </div>
        </div>
      )}

      {/* 加载预览中 */}
      {loadingPreview && (
        <div className="modal-overlay">
          <div className="loading-spinner">
            <Loader className="spinner" size={48} />
            <p>加载中...</p>
          </div>
        </div>
      )}
    </div>
  )
}

export default KnowledgeBasePage
