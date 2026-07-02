from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from config import settings
from models import (
    Conversation,
    SendMessageRequest,
    SendMessageResponse,
    RenameConversationRequest
)
from services.chat_service import chat_service
from services.knowledge_service import init_knowledge_service
import json

app = FastAPI(title="AI Chat Backend", version="1.0.0")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化知识库服务
knowledge_service = init_knowledge_service()


@app.get("/")
async def root():
    return {"message": "AI Chat Backend API", "status": "running"}


# ==================== 对话管理接口 ====================

@app.get("/api/conversations", response_model=list[Conversation])
async def get_conversations():
    """获取所有对话列表"""
    conversations = chat_service.memory_service.get_all_conversations()
    return conversations


@app.get("/api/conversations/{conversation_id}", response_model=Conversation)
async def get_conversation(conversation_id: str):
    """获取单个对话详情"""
    conversation = chat_service.memory_service.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    return conversation


@app.post("/api/conversations", response_model=Conversation)
async def create_conversation():
    """创建新对话"""
    conversation = chat_service.memory_service.create_conversation()
    return conversation


@app.delete("/api/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """删除对话"""
    success = chat_service.memory_service.delete_conversation(conversation_id)
    if not success:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    return {"message": "删除成功"}


@app.patch("/api/conversations/{conversation_id}")
async def rename_conversation(
    conversation_id: str,
    request: RenameConversationRequest
):
    """重命名对话"""
    success = chat_service.memory_service.rename_conversation(conversation_id, request.title)
    if not success:
        raise HTTPException(status_code=404, detail="对话不存在")
    return {"message": "重命名成功"}


# ==================== 聊天接口 ====================

@app.post("/api/chat")
def send_message(request: SendMessageRequest):
    """发送消息并获取 AI 回复（支持 RAG）"""
    try:
        result = chat_service.send_message(
            request.conversationId,
            request.message,
            request.knowledgeBaseId,
            request.enableWebSearch if request.enableWebSearch is not None else True
        )
        return result
    except Exception as e:
        print(f"发送消息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 记忆管理接口 ====================

@app.get("/api/conversations/{conversation_id}/memory/stats")
async def get_memory_stats(conversation_id: str):
    """获取对话的记忆统计信息"""
    conversation = chat_service.memory_service.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    stats = chat_service.memory_service.get_memory_stats(conversation_id)
    return stats


@app.get("/api/conversations/{conversation_id}/memory/summary")
async def get_memory_summary(conversation_id: str):
    """获取对话的记忆摘要"""
    conversation = chat_service.memory_service.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    summary = chat_service.memory_service.get_memory_summary(conversation_id)
    return {"summary": summary}


@app.post("/api/conversations/{conversation_id}/memory/clear-short-term")
async def clear_short_term_memory(conversation_id: str):
    """清除短期记忆"""
    conversation = chat_service.memory_service.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    chat_service.memory_service.clear_short_term_memory(conversation_id)
    return {"message": "短期记忆已清除"}


@app.post("/api/conversations/{conversation_id}/memory/load")
async def load_memory(conversation_id: str):
    """从长期记忆加载到短期记忆"""
    conversation = chat_service.memory_service.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    chat_service.memory_service.load_history_to_short_term(conversation_id)
    return {"message": "记忆已加载"}


# ==================== 知识库管理接口 ====================

@app.get("/api/knowledge-bases")
async def get_knowledge_bases():
    """获取所有知识库"""
    knowledge_bases = knowledge_service.get_all_knowledge_bases()
    return knowledge_bases


@app.get("/api/knowledge-bases/supported-types")
async def get_supported_file_types():
    """获取支持的文件类型"""
    supported_types = knowledge_service.doc_processor_factory.get_supported_types()
    return {
        "supportedTypes": supported_types,
        "description": {
            "txt": "纯文本文件",
            "pdf": "PDF 文档",
            "docx": "Word 文档",
            "doc": "Word 文档（旧版）",
            "md": "Markdown 文档",
            "markdown": "Markdown 文档"
        }
    }


@app.get("/api/knowledge-bases/{kb_id}")
async def get_knowledge_base(kb_id: str):
    """获取知识库详情"""
    kb = knowledge_service.get_knowledge_base(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    return kb


@app.post("/api/knowledge-bases")
async def create_knowledge_base(
    name: str = Form(...),
    description: str = Form("")
):
    """创建知识库"""
    kb = knowledge_service.create_knowledge_base(name, description)
    return kb


@app.delete("/api/knowledge-bases/{kb_id}")
async def delete_knowledge_base(kb_id: str):
    """删除知识库"""
    success = knowledge_service.delete_knowledge_base(kb_id)
    if not success:
        raise HTTPException(status_code=404, detail="知识库不存在")
    return {"message": "删除成功"}


# ==================== 文档管理接口 ====================

@app.get("/api/knowledge-bases/{kb_id}/documents")
async def get_documents(kb_id: str):
    """获取知识库的所有文档"""
    documents = knowledge_service.get_documents(kb_id)
    return documents


@app.post("/api/knowledge-bases/{kb_id}/documents")
async def upload_document(
    kb_id: str,
    file: UploadFile = File(...)
):
    """上传文档到知识库"""
    try:
        # 检查知识库是否存在
        kb = knowledge_service.get_knowledge_base(kb_id)
        if not kb:
            raise HTTPException(status_code=404, detail="知识库不存在")
        
        # 检查文件类型
        filename = file.filename
        file_ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
        
        # 获取支持的文件类型
        supported_types = knowledge_service.doc_processor_factory.get_supported_types()
        
        if not knowledge_service.doc_processor_factory.is_supported(file_ext):
            raise HTTPException(
                status_code=400, 
                detail=f"不支持的文件类型: {file_ext}。支持的类型: {', '.join(supported_types)}"
            )
        
        # 读取文件内容（二进制）
        file_content = await file.read()
        
        print(f"开始处理文档: {filename}, 类型: {file_ext}, 大小: {len(file_content)} 字节")
        
        # 使用通用文档处理方法
        document = knowledge_service.process_document(kb_id, filename, file_content)
        
        print(f"文档处理成功: {document['id']}, 分块数: {document['chunkCount']}")
        return document
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"上传文档失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"处理文档失败: {str(e)}")


@app.delete("/api/knowledge-bases/{kb_id}/documents/{doc_id}")
async def delete_document(kb_id: str, doc_id: str):
    """删除文档"""
    success = knowledge_service.delete_document(kb_id, doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="文档不存在")
    return {"message": "删除成功"}


@app.post("/api/knowledge-bases/{kb_id}/reset-vectors")
async def reset_vector_store(kb_id: str):
    """重置知识库的向量存储（清理旧数据）"""
    try:
        import shutil
        import os
        
        # 检查知识库是否存在
        kb = knowledge_service.get_knowledge_base(kb_id)
        if not kb:
            raise HTTPException(status_code=404, detail="知识库不存在")
        
        # 清理向量存储缓存
        if kb_id in knowledge_service.vector_stores:
            del knowledge_service.vector_stores[kb_id]
        
        # 删除磁盘上的向量存储
        persist_directory = knowledge_service._get_vector_store_path(kb_id)
        if os.path.exists(persist_directory):
            shutil.rmtree(persist_directory)
            print(f"已清理知识库 {kb_id} 的向量存储")
        
        return {"message": "向量存储已重置，请重新上传文档"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"重置向量存储失败: {e}")
        raise HTTPException(status_code=500, detail=f"重置失败: {str(e)}")


@app.get("/api/knowledge-bases/{kb_id}/documents/{doc_id}/content")
async def get_document_content(kb_id: str, doc_id: str):
    """获取文档内容"""
    content = knowledge_service.get_document_content(kb_id, doc_id)
    if content is None:
        raise HTTPException(status_code=404, detail="文档不存在或无法读取")
    return {"content": content}


# ==================== 检索接口 ====================

@app.post("/api/knowledge-bases/{kb_id}/search")
async def search_knowledge_base(
    kb_id: str,
    query: str = Form(...),
    top_k: int = Form(5),
    score_threshold: float = Form(0.0)
):
    """在知识库中检索"""
    # 检查知识库是否存在
    kb = knowledge_service.get_knowledge_base(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    try:
        results = knowledge_service.search(kb_id, query, top_k, score_threshold)
        return {
            "query": query,
            "results": results,
            "total": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检索失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
