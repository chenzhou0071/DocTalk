from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain.chains import ConversationalRetrievalChain
from langchain.prompts import PromptTemplate
from config import settings
from models import Message, Conversation
from services.memory_service import init_memory_service, memory_service
from services.web_search_service import init_web_search_service, web_search_service
import time
import uuid
from typing import List, Optional, Dict
import asyncio


class ChatService:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.deepseek_model,
            openai_api_key=settings.deepseek_api_key,
            openai_api_base=settings.deepseek_base_url,
            temperature=0.7,
            streaming=False,  # 禁用流式输出
        )
        
        # 初始化记忆服务
        self.memory_service = init_memory_service(self.llm)
        
        # 初始化联网搜索服务
        self.web_search_service = init_web_search_service()
        
        # 通用系统提示（用于普通对话）
        self.system_prompt = """你是一个专业、友好的 AI 助手。

回答要求：
1. **清晰结构**：使用段落、列表等组织回答，段落之间用一个空行分隔
2. **代码格式**：
   - 完整代码块使用 ```语言名称 ... ``` 格式
   - 行内代码使用反引号 `代码`
   - 不要将单个符号或关键字单独成段
3. **重点突出**：重要概念使用**粗体**
4. **准确简洁**：直接回答问题，避免冗余
5. **友好专业**：保持专业的同时，语气友好易懂

请用清晰、紧凑的 Markdown 格式回答用户的问题（避免过多空行）。"""
        
        # RAG 提示词模板
        self.rag_prompt_template = """你是一个专业的智能助手。请基于提供的参考资料回答用户的问题。

参考资料：
{context}

回答指南：
1. **优先使用参考资料**：仔细阅读参考资料，优先使用其中的信息来回答问题
2. **自然引用来源**：如果使用了参考资料，请自然地提及来源（如"根据参考资料..."）
3. **信息不足时说明**：如果参考资料信息不足，请明确说明，然后可以基于你的知识补充
4. **保持客观准确**：不要编造参考资料中没有的内容
5. **数学公式格式化**（重要！）：
   - 所有数学公式必须使用 LaTeX 格式
   - 行内公式使用单个美元符号：$公式$（例如：$E = mc^2$）
   - 块级公式使用双美元符号并独立成行：$$公式$$
   - 变量、常量、符号都要用公式格式（如 $E$、$\Delta F$、$\pi$）
   - 不要使用括号格式如 (E) 或 [公式]
6. **格式化回答**：
   - 使用清晰的段落结构，段落之间用一个空行分隔
   - 代码示例必须使用完整的 Markdown 代码块格式（```语言名称 ... ```）
   - 行内代码使用反引号（`代码`）
   - 使用列表、标题等 Markdown 格式提高可读性
   - 重要概念可以使用**粗体**强调
   - 不要将单个符号或关键字单独成段
7. **简洁明了**：直接回答问题，避免冗余

对话历史：
{chat_history}

用户问题：{question}

请用清晰、紧凑的 Markdown 格式回答（避免过多空行）："""
    
    def _create_rag_chain(self, knowledge_base_id: str):
        """创建 RAG Chain"""
        from services.knowledge_service import knowledge_service
        
        vector_store = knowledge_service._get_vector_store(knowledge_base_id)
        
        retriever = vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 5}
        )
        
        prompt = PromptTemplate(
            template=self.rag_prompt_template,
            input_variables=["context", "chat_history", "question"]
        )
        
        chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=retriever,
            return_source_documents=True,
            combine_docs_chain_kwargs={"prompt": prompt},
            verbose=False
        )
        
        return chain
    
    def _format_chat_history(self, messages: List[Message]) -> List[tuple]:
        """格式化对话历史"""
        chat_history = []
        for i in range(0, len(messages) - 1, 2):
            if i + 1 < len(messages):
                user_msg = messages[i]
                ai_msg = messages[i + 1]
                if user_msg.role == "user" and ai_msg.role == "assistant":
                    chat_history.append((user_msg.content, ai_msg.content))
        return chat_history
    
    def _convert_messages_to_langchain(self, messages: List[Message]):
        """将消息转换为 LangChain 格式"""
        lc_messages = []
        for msg in messages:
            if msg.role == "user":
                lc_messages.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                lc_messages.append(AIMessage(content=msg.content))
        return lc_messages
    
    def _generate_title(self, first_message: str) -> str:
        """根据第一条消息生成对话标题"""
        title = first_message[:20]
        if len(first_message) > 20:
            title += "..."
        return title
    
    def send_message(
        self, 
        conversation_id: str | None, 
        user_message: str,
        knowledge_base_id: str | None = None,
        enable_web_search: bool = True
    ) -> Dict:
        """
        发送消息并获取 AI 回复（非流式）
        """
        # 如果没有 conversation_id，创建新对话
        if not conversation_id:
            conversation = self.memory_service.create_conversation("新对话", knowledge_base_id)
            conversation_id = conversation.id
        else:
            conversation = self.memory_service.get_conversation(conversation_id)
            if not conversation:
                raise ValueError(f"对话 {conversation_id} 不存在")
            
            # 如果对话有关联的知识库，使用对话的知识库
            if conversation.knowledgeBaseId:
                knowledge_base_id = conversation.knowledgeBaseId
            
            # 从长期记忆加载历史到短期记忆
            self.memory_service.load_history_to_short_term(conversation_id)
        
        # 创建用户消息
        timestamp = int(time.time() * 1000)
        user_msg = Message(
            id=str(uuid.uuid4()),
            role="user",
            content=user_message,
            timestamp=timestamp
        )
        
        # 保存用户消息到数据库
        self.memory_service.add_message(conversation_id, user_msg)
        
        # 获取对话历史
        history_messages = self.memory_service.get_conversation_history(conversation_id)
        
        ai_content = ""
        source_documents = []
        rag_info = None
        
        try:
            # 使用 RAG Chain 或普通 LLM
            if knowledge_base_id:
                try:
                    # 先尝试从知识库检索
                    from services.knowledge_service import knowledge_service
                    
                    # 智能调整检索数量
                    expand_keywords = ['所有', '全部', '每个', '各个', '列出', '哪些']
                    search_top_k = 10 if any(kw in user_message for kw in expand_keywords) else 5
                    
                    rag_results = knowledge_service.search(
                        knowledge_base_id, 
                        user_message, 
                        top_k=search_top_k,
                        expand_context=True
                    )
                    
                    # 判断是否需要联网搜索
                    use_web_search = self.web_search_service.should_use_web_search(
                        rag_results, 
                        user_message,
                        enable_web_search
                    )
                    
                    web_search_result = None
                    if use_web_search:
                        # 执行联网搜索
                        print("🌐 正在进行联网搜索...")
                        web_search_result = asyncio.run(
                            self.web_search_service.search(user_message, max_results=3)
                        )
                    
                    # 构建上下文
                    context_parts = []
                    
                    # 添加 RAG 结果
                    if rag_results:
                        rag_context = knowledge_service.search_with_context(
                            knowledge_base_id,
                            user_message,
                            top_k=search_top_k
                        )
                        context_parts.append(f"【知识库检索结果】\n{rag_context}")
                    
                    # 添加联网搜索结果
                    if web_search_result:
                        web_context = self.web_search_service.format_search_results(web_search_result)
                        context_parts.append(web_context)
                    
                    # 合并上下文
                    full_context = "\n\n---\n\n".join(context_parts) if context_parts else "未找到相关信息"
                    
                    # 格式化对话历史
                    chat_history_text = ""
                    for msg in history_messages[-6:]:  # 最近3轮对话
                        role = "用户" if isinstance(msg, HumanMessage) else "助手"
                        chat_history_text += f"{role}: {msg.content}\n"
                    
                    # 构建完整提示
                    full_prompt = self.rag_prompt_template.format(
                        context=full_context,
                        chat_history=chat_history_text,
                        question=user_message
                    )
                    
                    # 调用 LLM
                    response = self.llm.invoke([HumanMessage(content=full_prompt)])
                    ai_content = response.content
                    
                    # 格式化 RAG 信息
                    info_parts = []
                    if rag_results:
                        info_parts.append(f"📚 知识库: {len(rag_results)} 条")
                    if web_search_result:
                        info_parts.append("🌐 联网搜索: 已启用")
                    
                    rag_info = " | ".join(info_parts) if info_parts else "⚠️ 未找到相关信息"
                        
                except Exception as e:
                    print(f"RAG/搜索执行失败: {e}")
                    import traceback
                    traceback.print_exc()
                    error_msg = str(e)
                    
                    if "dimension" in error_msg.lower() or "维度不匹配" in error_msg:
                        raise ValueError("知识库需要更新：请先删除该知识库的所有文档，然后重新上传。")
                    
                    # 降级到普通对话
                    rag_info = "⚠️ 检索失败，使用普通对话模式"
                    lc_messages = self._convert_messages_to_langchain(
                        [Message(
                            id=str(i),
                            role="user" if isinstance(msg, HumanMessage) else "assistant",
                            content=msg.content,
                            timestamp=0
                        ) for i, msg in enumerate(history_messages)]
                    )
                    
                    if len(lc_messages) == 0:
                        lc_messages.insert(0, SystemMessage(content=self.system_prompt))
                    
                    lc_messages.append(HumanMessage(content=user_message))
                    response = self.llm.invoke(lc_messages)
                    ai_content = response.content
            else:
                # 普通对话模式
                lc_messages = self._convert_messages_to_langchain(
                    [Message(
                        id=str(i),
                        role="user" if isinstance(msg, HumanMessage) else "assistant",
                        content=msg.content,
                        timestamp=0
                    ) for i, msg in enumerate(history_messages)]
                )
                
                if len(lc_messages) == 0:
                    lc_messages.insert(0, SystemMessage(content=self.system_prompt))
                
                lc_messages.append(HumanMessage(content=user_message))
                response = self.llm.invoke(lc_messages)
                ai_content = response.content
            
            # 保存 AI 消息
            ai_msg = Message(
                id=str(uuid.uuid4()),
                role="assistant",
                content=ai_content,
                timestamp=int(time.time() * 1000)
            )
            self.memory_service.add_message(conversation_id, ai_msg)
            
            # 添加到记忆系统
            self.memory_service.add_message_to_memory(
                conversation_id,
                user_message,
                ai_content
            )
            
            # 如果是新对话，生成标题
            conversation = self.memory_service.get_conversation(conversation_id)
            new_title = None
            if conversation and len(conversation.messages) == 2:
                new_title = self._generate_title(user_message)
                self.memory_service.rename_conversation(conversation_id, new_title)
            
            return {
                "conversation_id": conversation_id,
                "message": ai_content,
                "rag_info": rag_info,
                "title": new_title
            }
            
        except Exception as e:
            error_msg = f"抱歉，我遇到了一些问题: {str(e)}"
            print(f"调用 LLM 失败: {e}")
            
            # 保存错误消息
            ai_msg = Message(
                id=str(uuid.uuid4()),
                role="assistant",
                content=error_msg,
                timestamp=int(time.time() * 1000)
            )
            self.memory_service.add_message(conversation_id, ai_msg)
            
            raise


# 全局服务实例
chat_service = ChatService()
