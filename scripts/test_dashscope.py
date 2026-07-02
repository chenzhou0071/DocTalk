"""
测试 DashScope Embedding
"""
import sys
sys.path.append('../back-end')

from langchain_community.embeddings import DashScopeEmbeddings
from config import settings

print("=== 测试 DashScope Embedding ===")
print(f"API Key: {settings.dashscope_api_key[:10]}...")
print(f"Model: {settings.dashscope_embedding_model}")

try:
    embeddings = DashScopeEmbeddings(
        model=settings.dashscope_embedding_model,
        dashscope_api_key=settings.dashscope_api_key
    )
    
    print("\n测试文本向量化...")
    test_text = "这是一个测试文本"
    result = embeddings.embed_query(test_text)
    
    print(f"✅ 成功！向量维度: {len(result)}")
    print(f"向量前5个值: {result[:5]}")
    
except Exception as e:
    print(f"❌ 失败: {e}")
    import traceback
    traceback.print_exc()
