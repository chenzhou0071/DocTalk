"""
联网搜索服务
当 RAG 知识库无法找到答案时，使用 DashScope WebSearch 进行联网搜索
"""
import httpx
import json
from typing import List, Dict, Optional
from config import settings


class WebSearchService:
    """联网搜索服务类"""
    
    def __init__(self):
        self.api_key = settings.dashscope_api_key
        self.endpoint = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        self.timeout = 30.0
    
    async def search(self, query: str, max_results: int = 5) -> Optional[Dict]:
        """
        执行联网搜索
        
        Args:
            query: 搜索查询
            max_results: 最大结果数量
        
        Returns:
            搜索结果字典，包含搜索结果列表
        """
        try:
            print(f"\n=== 开始联网搜索 ===")
            print(f"查询: {query}")
            print(f"最大结果数: {max_results}")
            
            async with httpx.AsyncClient() as client:
                # 使用 DashScope 的通义千问模型进行联网搜索
                response = await client.post(
                    self.endpoint,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "qwen-plus",
                        "input": {
                            "messages": [
                                {
                                    "role": "system",
                                    "content": "你是一个专业的搜索助手，请根据用户的问题进行联网搜索，并提供准确、详细的答案。"
                                },
                                {
                                    "role": "user",
                                    "content": query
                                }
                            ]
                        },
                        "parameters": {
                            "result_format": "message",
                            "enable_search": True,  # 启用联网搜索
                            "max_tokens": 1500
                        }
                    },
                    timeout=self.timeout
                )
                
                if response.status_code != 200:
                    print(f"❌ 搜索请求失败: {response.status_code}")
                    print(f"响应: {response.text}")
                    return None
                
                result = response.json()
                
                # 提取搜索结果
                if "output" in result and "choices" in result["output"]:
                    choices = result["output"]["choices"]
                    if choices and len(choices) > 0:
                        message = choices[0].get("message", {})
                        content = message.get("content", "")
                        
                        # 提取引用的搜索结果
                        references = []
                        if "references" in result["output"]:
                            references = result["output"]["references"]
                        
                        print(f"✅ 搜索成功")
                        print(f"内容长度: {len(content)} 字符")
                        print(f"引用数量: {len(references)}")
                        
                        return {
                            "content": content,
                            "references": references,
                            "query": query
                        }
                
                print(f"⚠️  未找到搜索结果")
                return None
                
        except httpx.TimeoutException:
            print(f"❌ 搜索超时")
            return None
        except Exception as e:
            print(f"❌ 搜索失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def format_search_results(self, search_result: Dict) -> str:
        """
        格式化搜索结果为可读文本
        
        Args:
            search_result: 搜索结果字典
        
        Returns:
            格式化后的文本
        """
        if not search_result:
            return ""
        
        content = search_result.get("content", "")
        references = search_result.get("references", [])
        
        # 构建格式化文本
        formatted = f"【联网搜索结果】\n\n{content}"
        
        # 添加引用来源
        if references:
            formatted += "\n\n【参考来源】\n"
            for i, ref in enumerate(references, 1):
                title = ref.get("title", "未知标题")
                url = ref.get("url", "")
                if url:
                    formatted += f"{i}. {title}\n   {url}\n"
                else:
                    formatted += f"{i}. {title}\n"
        
        return formatted
    
    def should_use_web_search(self, rag_results: List[Dict], query: str, enable_web_search: bool = True) -> bool:
        """
        判断是否需要使用联网搜索
        
        Args:
            rag_results: RAG 检索结果
            query: 用户查询
            enable_web_search: 是否启用联网搜索（用户手动控制）
        
        Returns:
            是否需要联网搜索
        """
        # 如果用户手动关闭了联网搜索，直接返回 False
        if not enable_web_search:
            print("🚫 用户已关闭联网搜索")
            return False
        
        # 如果没有 RAG 结果，使用联网搜索
        if not rag_results or len(rag_results) == 0:
            print("📡 RAG 未找到结果，将使用联网搜索")
            return True
        
        # 统计高质量结果数量（相似度 >= 0.5）
        high_quality_results = [r for r in rag_results if r.get("similarity", 0) >= 0.5]
        
        # 如果有 3 个或以上高质量结果，不需要搜索
        if len(high_quality_results) >= 3:
            print(f"✅ RAG 找到 {len(high_quality_results)} 个高质量结果，不需要联网搜索")
            return False
        
        # 如果相似度都很低，使用联网搜索
        max_similarity = max([r.get("similarity", 0) for r in rag_results])
        if max_similarity < 0.5:  # 相似度阈值
            print(f"📡 RAG 结果相似度过低 (最高: {max_similarity:.2f})，将使用联网搜索")
            return True
        
        # 检查是否是实时性问题（包含时间相关词汇）
        time_keywords = [
            "最新", "现在", "今天", "最近", "当前", "今年", 
            "2024", "2025", "2026", "本月", "本周", "昨天", "明天"
        ]
        if any(keyword in query for keyword in time_keywords):
            print(f"📡 检测到实时性问题（关键词: {[k for k in time_keywords if k in query]}），将使用联网搜索")
            return True
        
        # 如果有 1-2 个高质量结果，但不是实时性问题，不搜索
        if len(high_quality_results) > 0:
            print(f"✅ RAG 找到 {len(high_quality_results)} 个高质量结果，不需要联网搜索")
            return False
        
        # 默认不搜索
        print("✅ RAG 结果充足，不需要联网搜索")
        return False


# 全局 WebSearch 服务实例
web_search_service: Optional[WebSearchService] = None


def init_web_search_service():
    """初始化联网搜索服务"""
    global web_search_service
    web_search_service = WebSearchService()
    return web_search_service
