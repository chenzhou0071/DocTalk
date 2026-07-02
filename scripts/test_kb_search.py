"""
测试知识库搜索功能
验证向量维度问题是否已修复
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'back-end'))

from services.knowledge_service import KnowledgeService

def test_search():
    """测试知识库搜索"""
    print("=" * 60)
    print("知识库搜索测试")
    print("=" * 60)
    
    # 初始化服务
    service = KnowledgeService()
    
    # 获取所有知识库
    print("\n1. 获取所有知识库...")
    kbs = service.get_all_knowledge_bases()
    print(f"   找到 {len(kbs)} 个知识库")
    
    if not kbs:
        print("\n❌ 没有知识库，请先创建知识库并上传文档")
        return
    
    # 测试每个知识库
    for kb in kbs:
        print(f"\n2. 测试知识库: {kb['name']} (ID: {kb['id']})")
        print(f"   文档数量: {kb['documentCount']}")
        
        if kb['documentCount'] == 0:
            print("   ⚠️  该知识库没有文档，跳过")
            continue
        
        # 测试搜索
        test_query = "python"
        print(f"\n3. 搜索测试: '{test_query}'")
        
        try:
            results = service.search(kb['id'], test_query, top_k=3)
            
            if results:
                print(f"   ✅ 搜索成功，找到 {len(results)} 个结果")
                for i, result in enumerate(results, 1):
                    print(f"\n   结果 {i}:")
                    print(f"   - 文件名: {result['metadata']['filename']}")
                    print(f"   - 相似度: {result['similarity']}")
                    print(f"   - 距离: {result['distance']}")
                    print(f"   - 内容预览: {result['content'][:100]}...")
            else:
                print("   ⚠️  没有找到相关结果")
                print("   可能原因:")
                print("   1. 向量维度不匹配（旧数据需要重新上传）")
                print("   2. 查询词与文档内容不相关")
                
        except Exception as e:
            print(f"   ❌ 搜索失败: {e}")
            print("\n   如果看到维度不匹配错误，说明需要:")
            print("   1. 删除该知识库的所有文档")
            print("   2. 重新上传文档以使用新的向量维度(1536)")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_search()
