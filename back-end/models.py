"""
数据模型定义

定义 API 请求和响应的数据结构。
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Literal


class Message(BaseModel):
    """聊天消息模型"""
    id: str = Field(..., description="消息唯一标识")
    role: Literal["user", "assistant"] = Field(..., description="消息角色")
    content: str = Field(..., description="消息内容")
    timestamp: int = Field(..., description="消息时间戳（毫秒）")


class Conversation(BaseModel):
    """对话会话模型"""
    id: str = Field(..., description="会话唯一标识")
    title: str = Field(..., description="会话标题")
    createdAt: int = Field(..., description="创建时间戳（毫秒）")
    updatedAt: int = Field(..., description="更新时间戳（毫秒）")
    messages: List[Message] = Field(default_factory=list, description="消息列表")
    knowledgeBaseId: Optional[str] = Field(None, description="关联的知识库 ID")


class SendMessageRequest(BaseModel):
    """发送消息请求"""
    conversationId: Optional[str] = Field(None, description="会话 ID（新会话时为空）")
    message: str = Field(..., description="用户消息内容")
    knowledgeBaseId: Optional[str] = Field(None, description="使用的知识库 ID（可选）")
    enableWebSearch: Optional[bool] = Field(True, description="是否启用联网搜索（默认启用）")


class SendMessageResponse(BaseModel):
    """发送消息响应"""
    conversationId: str = Field(..., description="会话 ID")
    message: Message = Field(..., description="助手回复消息")


class RenameConversationRequest(BaseModel):
    """重命名会话请求"""
    title: str = Field(..., description="新的会话标题")
