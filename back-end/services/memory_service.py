"""
记忆服务
管理短期记忆、长期记忆和对话元数据
统一使用 SQLite 数据库
"""
from langchain.memory import ConversationBufferMemory
from langchain_community.chat_message_histories import SQLChatMessageHistory
from langchain.schema import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from typing import Dict, List, Optional
from models import Conversation, Message
from sqlalchemy import create_engine, Column, String, Integer, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import os
import time
import uuid

Base = declarative_base()


class ConversationModel(Base):
    """对话元数据表"""
    __tablename__ = 'conversations'
    
    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    created_at = Column(Integer, nullable=False)
    updated_at = Column(Integer, nullable=False)
    knowledge_base_id = Column(String, nullable=True)  # 关联的知识库 ID


class MessageModel(Base):
    """消息表"""
    __tablename__ = 'messages'
    
    id = Column(String, primary_key=True)
    conversation_id = Column(String, nullable=False, index=True)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    timestamp = Column(Integer, nullable=False)


class MemoryService:
    """记忆服务类 - 统一管理对话、消息和记忆"""
    
    def __init__(self, llm: ChatOpenAI, db_path: str = "data/chat.db"):
        self.llm = llm
        self.db_path = db_path
        
        # 短期记忆缓存 {conversation_id: memory}
        self.short_term_memories: Dict[str, ConversationBufferMemory] = {}
        
        # 确保数据库目录存在
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # 创建数据库引擎和会话
        self.engine = create_engine(f'sqlite:///{db_path}')
        
        # 运行数据库迁移
        self._migrate_database()
        
        # 创建表
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    def _migrate_database(self):
        """数据库迁移：添加缺失的字段"""
        import sqlite3
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # 检查 conversations 表是否存在 knowledge_base_id 字段
            cursor.execute("PRAGMA table_info(conversations)")
            columns = [row[1] for row in cursor.fetchall()]
            
            if 'knowledge_base_id' not in columns:
                print("正在迁移数据库：添加 knowledge_base_id 字段...")
                cursor.execute("ALTER TABLE conversations ADD COLUMN knowledge_base_id TEXT")
                conn.commit()
                print("✅ 数据库迁移完成")
        except Exception as e:
            print(f"数据库迁移错误: {e}")
        finally:
            conn.close()
    
    def _get_session(self) -> Session:
        """获取数据库会话"""
        return self.SessionLocal()
    
    # ==================== 对话管理 ====================
    
    def create_conversation(self, title: str = "新对话", knowledge_base_id: str = None) -> Conversation:
        """创建新对话"""
        session = self._get_session()
        try:
            conv_id = str(uuid.uuid4())
            timestamp = int(time.time() * 1000)
            
            conv_model = ConversationModel(
                id=conv_id,
                title=title,
                created_at=timestamp,
                updated_at=timestamp,
                knowledge_base_id=knowledge_base_id
            )
            session.add(conv_model)
            session.commit()
            
            return Conversation(
                id=conv_id,
                title=title,
                createdAt=timestamp,
                updatedAt=timestamp,
                messages=[],
                knowledgeBaseId=knowledge_base_id
            )
        finally:
            session.close()
    
    def get_conversation(self, conv_id: str) -> Optional[Conversation]:
        """获取对话详情（包含消息）"""
        session = self._get_session()
        try:
            conv_model = session.query(ConversationModel).filter_by(id=conv_id).first()
            if not conv_model:
                return None
            
            # 获取消息
            message_models = session.query(MessageModel).filter_by(
                conversation_id=conv_id
            ).order_by(MessageModel.timestamp).all()
            
            messages = [
                Message(
                    id=msg.id,
                    role=msg.role,
                    content=msg.content,
                    timestamp=msg.timestamp
                )
                for msg in message_models
            ]
            
            return Conversation(
                id=conv_model.id,
                title=conv_model.title,
                createdAt=conv_model.created_at,
                updatedAt=conv_model.updated_at,
                messages=messages,
                knowledgeBaseId=conv_model.knowledge_base_id
            )
        finally:
            session.close()
    
    def get_all_conversations(self) -> List[Conversation]:
        """获取所有对话列表（不包含消息）"""
        session = self._get_session()
        try:
            conv_models = session.query(ConversationModel).order_by(
                ConversationModel.updated_at.desc()
            ).all()
            
            conversations = []
            for conv_model in conv_models:
                conversations.append(Conversation(
                    id=conv_model.id,
                    title=conv_model.title,
                    createdAt=conv_model.created_at,
                    updatedAt=conv_model.updated_at,
                    messages=[],  # 列表不返回消息内容
                    knowledgeBaseId=conv_model.knowledge_base_id
                ))
            
            return conversations
        finally:
            session.close()
    
    def delete_conversation(self, conv_id: str) -> bool:
        """删除对话及其所有消息"""
        session = self._get_session()
        try:
            # 删除对话
            conv_model = session.query(ConversationModel).filter_by(id=conv_id).first()
            if not conv_model:
                return False
            
            # 删除所有消息
            session.query(MessageModel).filter_by(conversation_id=conv_id).delete()
            session.delete(conv_model)
            session.commit()
            
            # 清除记忆
            self.clear_short_term_memory(conv_id)
            self.clear_long_term_memory(conv_id)
            
            return True
        finally:
            session.close()
    
    def rename_conversation(self, conv_id: str, title: str) -> bool:
        """重命名对话"""
        session = self._get_session()
        try:
            conv_model = session.query(ConversationModel).filter_by(id=conv_id).first()
            if not conv_model:
                return False
            
            conv_model.title = title
            conv_model.updated_at = int(time.time() * 1000)
            session.commit()
            return True
        finally:
            session.close()
    
    def add_message(self, conv_id: str, message: Message) -> bool:
        """添加消息到对话"""
        session = self._get_session()
        try:
            # 检查对话是否存在
            conv_model = session.query(ConversationModel).filter_by(id=conv_id).first()
            if not conv_model:
                return False
            
            # 添加消息
            msg_model = MessageModel(
                id=message.id,
                conversation_id=conv_id,
                role=message.role,
                content=message.content,
                timestamp=message.timestamp
            )
            session.add(msg_model)
            
            # 更新对话时间
            conv_model.updated_at = int(time.time() * 1000)
            session.commit()
            return True
        finally:
            session.close()
    
    # ==================== 记忆管理 ====================
    
    def get_short_term_memory(self, conversation_id: str) -> ConversationBufferMemory:
        """
        获取短期记忆
        使用 ConversationBufferMemory 存储当前会话的完整上下文
        """
        if conversation_id not in self.short_term_memories:
            # 创建新的短期记忆
            memory = ConversationBufferMemory(
                return_messages=True,
                memory_key="chat_history"
            )
            self.short_term_memories[conversation_id] = memory
        
        return self.short_term_memories[conversation_id]
    
    def get_long_term_memory(self, conversation_id: str) -> SQLChatMessageHistory:
        """
        获取长期记忆
        使用 SQLChatMessageHistory 持久化存储到 SQLite
        """
        connection_string = f"sqlite:///{self.db_path}"
        return SQLChatMessageHistory(
            session_id=f"memory_{conversation_id}",  # 使用前缀避免与对话表冲突
            connection_string=connection_string
        )
    
    def add_message_to_memory(
        self, 
        conversation_id: str, 
        user_message: str, 
        ai_message: str
    ):
        """
        将消息添加到记忆中
        同时更新短期记忆和长期记忆
        """
        # 添加到短期记忆
        short_memory = self.get_short_term_memory(conversation_id)
        short_memory.chat_memory.add_user_message(user_message)
        short_memory.chat_memory.add_ai_message(ai_message)
        
        # 添加到长期记忆
        long_memory = self.get_long_term_memory(conversation_id)
        long_memory.add_user_message(user_message)
        long_memory.add_ai_message(ai_message)
    
    def get_conversation_history(
        self, 
        conversation_id: str,
        use_short_term: bool = True
    ) -> List:
        """
        获取对话历史
        
        Args:
            conversation_id: 对话ID
            use_short_term: 是否使用短期记忆（更快），否则从长期记忆加载
        
        Returns:
            消息列表
        """
        if use_short_term and conversation_id in self.short_term_memories:
            # 从短期记忆获取
            memory = self.short_term_memories[conversation_id]
            return memory.chat_memory.messages
        else:
            # 从长期记忆加载
            long_memory = self.get_long_term_memory(conversation_id)
            messages = long_memory.messages
            
            # 同步到短期记忆
            if messages:
                memory = ConversationBufferMemory(
                    return_messages=True,
                    memory_key="chat_history"
                )
                for msg in messages:
                    memory.chat_memory.add_message(msg)
                self.short_term_memories[conversation_id] = memory
            
            return messages
    
    def clear_short_term_memory(self, conversation_id: str):
        """
        清除短期记忆
        会话结束后可以调用此方法释放内存
        """
        if conversation_id in self.short_term_memories:
            del self.short_term_memories[conversation_id]
    
    def clear_long_term_memory(self, conversation_id: str):
        """
        清除长期记忆
        删除对话时调用
        """
        long_memory = self.get_long_term_memory(conversation_id)
        long_memory.clear()
    
    def get_memory_summary(self, conversation_id: str) -> str:
        """
        获取记忆摘要
        使用 AI 总结对话历史
        """
        messages = self.get_conversation_history(conversation_id)
        
        if not messages:
            return "暂无对话历史"
        
        # 构建摘要提示
        history_text = "\n".join([
            f"{'用户' if isinstance(msg, HumanMessage) else 'AI'}: {msg.content}"
            for msg in messages
        ])
        
        summary_prompt = f"""请简要总结以下对话的主要内容（不超过100字）：

{history_text}

摘要："""
        
        try:
            response = self.llm.invoke([HumanMessage(content=summary_prompt)])
            return response.content.strip()
        except Exception as e:
            print(f"生成摘要失败: {e}")
            return f"对话包含 {len(messages)} 条消息"
    
    def get_memory_stats(self, conversation_id: str) -> dict:
        """
        获取记忆统计信息
        """
        messages = self.get_conversation_history(conversation_id)
        
        user_count = sum(1 for msg in messages if isinstance(msg, HumanMessage))
        ai_count = sum(1 for msg in messages if isinstance(msg, AIMessage))
        
        return {
            "total_messages": len(messages),
            "user_messages": user_count,
            "ai_messages": ai_count,
            "has_short_term": conversation_id in self.short_term_memories,
            "has_long_term": len(messages) > 0
        }
    
    def load_history_to_short_term(self, conversation_id: str):
        """
        从长期记忆加载历史到短期记忆
        用于恢复会话
        """
        self.get_conversation_history(conversation_id, use_short_term=False)
    
    def save_short_term_to_long_term(self, conversation_id: str):
        """
        将短期记忆保存到长期记忆
        通常在会话结束时调用
        """
        if conversation_id not in self.short_term_memories:
            return
        
        short_memory = self.short_term_memories[conversation_id]
        long_memory = self.get_long_term_memory(conversation_id)
        
        # 清空长期记忆
        long_memory.clear()
        
        # 保存所有消息
        for msg in short_memory.chat_memory.messages:
            long_memory.add_message(msg)


# 全局记忆服务实例（将在 chat_service 中初始化）
memory_service: Optional[MemoryService] = None


def init_memory_service(llm: ChatOpenAI):
    """初始化记忆服务"""
    global memory_service
    memory_service = MemoryService(llm)
    return memory_service
