"""
测试 GraphRAG 功能

测试章节检测、文档图构建和结构化检索
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'back-end'))

from services.graph_rag_service import GraphRAGService


def test_chapter_detection():
    """测试章节检测"""
    print("=== 测试章节检测 ===\n")
    
    service = GraphRAGService()
    
    test_cases = [
        "第一章 相遇",
        "第二十三章 分离",
        "序章",
        "后记",
        "第一节 基础知识",
        "第二卷 新的开始",
        "番外 那些年",
        "这不是章节标题，只是普通文本",
    ]
    
    for text in test_cases:
        result = service.detect_chapter_title(text)
        if result:
            title, level = result
            print(f"✅ '{text}' -> 标题: {title}, 层级: {level}")
        else:
            print(f"❌ '{text}' -> 不是章节标题")
    
    print()


def test_document_graph():
    """测试文档图构建"""
    print("=== 测试文档图构建 ===\n")
    
    service = GraphRAGService()
    
    # 模拟小说文档
    chunks = [
        {'index': 0, 'content': '第一章 相遇', 'metadata': {}},
        {'index': 1, 'content': '那是一个下雨的午后，天空灰蒙蒙的。', 'metadata': {}},
        {'index': 2, 'content': '他在咖啡馆里等待着什么。', 'metadata': {}},
        {'index': 3, 'content': '第二章 分离', 'metadata': {}},
        {'index': 4, 'content': '时光飞逝，转眼已是三年后。', 'metadata': {}},
        {'index': 5, 'content': '他们在机场告别。', 'metadata': {}},
        {'index': 6, 'content': '第三章 重逢', 'metadata': {}},
        {'index': 7, 'content': '命运总是喜欢开玩笑。', 'metadata': {}},
    ]
    
    # 构建文档图
    graph = service.build_document_graph(
        document_id='test-doc-001',
        filename='test_novel.txt',
        chunks=chunks
    )
    
    print(f"文档ID: {graph.document_id}")
    print(f"文件名: {graph.filename}")
    print(f"章节数: {len(graph.chapters)}")
    print(f"顶层章节: {len(graph.root_chapters)}\n")
    
    # 显示所有章节
    print("章节列表:")
    for chapter in graph.chapters:
        summary = chapter.get_summary()
        print(f"  - {summary['title']}")
        print(f"    层级: {summary['level']}, 段落数: {summary['chunk_count']}")
        print(f"    范围: {summary['start_index']} - {summary['end_index']}")
    
    print()


def test_chapter_query():
    """测试章节查询"""
    print("=== 测试章节查询 ===\n")
    
    service = GraphRAGService()
    
    # 构建测试文档
    chunks = [
        {'index': 0, 'content': '第一章 相遇', 'metadata': {}},
        {'index': 1, 'content': '那是一个下雨的午后，天空灰蒙蒙的。', 'metadata': {}},
        {'index': 2, 'content': '他在咖啡馆里等待着什么。', 'metadata': {}},
        {'index': 3, 'content': '第二章 分离', 'metadata': {}},
        {'index': 4, 'content': '时光飞逝，转眼已是三年后。', 'metadata': {}},
    ]
    
    graph = service.build_document_graph(
        document_id='test-doc-002',
        filename='test_novel.txt',
        chunks=chunks
    )
    
    # 测试查询
    test_queries = [
        "第一章",
        "第二章",
        "第一章 相遇",
        "不存在的章节",
    ]
    
    for query in test_queries:
        print(f"查询: '{query}'")
        result = service.query_chapter('test-doc-002', query)
        
        if result:
            print(f"✅ 找到章节: {result['title']}")
            print(f"   段落数: {result['summary']['chunk_count']}")
            print(f"   内容预览: {result['content'][:100]}...")
        else:
            print(f"❌ 未找到匹配的章节")
        
        print()


def test_structure_search():
    """测试结构化搜索"""
    print("=== 测试结构化搜索 ===\n")
    
    service = GraphRAGService()
    
    # 构建测试文档
    chunks = [
        {'index': 0, 'content': '第一章 相遇', 'metadata': {}},
        {'index': 1, 'content': '那是一个下雨的午后。', 'metadata': {}},
        {'index': 2, 'content': '第二章 分离', 'metadata': {}},
        {'index': 3, 'content': '时光飞逝。', 'metadata': {}},
    ]
    
    graph = service.build_document_graph(
        document_id='test-doc-003',
        filename='test_novel.txt',
        chunks=chunks
    )
    
    # 测试不同的查询
    test_queries = [
        "第一章讲什么",
        "第二章的内容",
        "这是普通查询，不涉及章节",
    ]
    
    for query in test_queries:
        print(f"查询: '{query}'")
        result = service.search_with_structure('test-doc-003', query)
        
        if result:
            print(f"✅ GraphRAG 匹配成功")
            print(f"   返回内容长度: {len(result)} 字符")
            print(f"   内容预览:\n{result[:200]}...")
        else:
            print(f"❌ GraphRAG 未匹配（将使用向量检索）")
        
        print()


def main():
    """运行所有测试"""
    print("=" * 60)
    print("GraphRAG 功能测试")
    print("=" * 60)
    print()
    
    try:
        test_chapter_detection()
        test_document_graph()
        test_chapter_query()
        test_structure_search()
        
        print("=" * 60)
        print("✅ 所有测试完成")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
