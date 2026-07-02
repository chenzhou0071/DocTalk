"""
RAG 系统测试脚本
"""
import requests
import os

BASE_URL = "http://localhost:8000"

def test_create_knowledge_base():
    """测试创建知识库"""
    print("=== 测试创建知识库 ===")
    response = requests.post(
        f"{BASE_URL}/api/knowledge-bases",
        data={
            "name": "测试知识库",
            "description": "这是一个测试知识库"
        }
    )
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    return response.json()['id']

def test_get_knowledge_bases():
    """测试获取知识库列表"""
    print("\n=== 测试获取知识库列表 ===")
    response = requests.get(f"{BASE_URL}/api/knowledge-bases")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")

def test_upload_document(kb_id):
    """测试上传文档"""
    print("\n=== 测试上传文档 ===")
    
    # 创建测试文件
    test_content = """
Python 是一种高级编程语言。
Python 具有简洁的语法和强大的功能。
Python 广泛应用于 Web 开发、数据分析、人工智能等领域。

函数定义使用 def 关键字。
例如：
def hello():
    print("Hello, World!")

变量不需要声明类型，Python 会自动推断。
列表使用方括号 [] 定义。
字典使用花括号 {} 定义。
    """
    
    # 保存到临时文件
    with open("test_python.txt", "w", encoding="utf-8") as f:
        f.write(test_content)
    
    # 上传文件
    with open("test_python.txt", "rb") as f:
        response = requests.post(
            f"{BASE_URL}/api/knowledge-bases/{kb_id}/documents",
            files={"file": ("test_python.txt", f, "text/plain")}
        )
    
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    
    # 删除临时文件
    os.remove("test_python.txt")
    
    return response.json()['id']

def test_get_documents(kb_id):
    """测试获取文档列表"""
    print("\n=== 测试获取文档列表 ===")
    response = requests.get(f"{BASE_URL}/api/knowledge-bases/{kb_id}/documents")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")

def test_search(kb_id):
    """测试检索"""
    print("\n=== 测试检索 ===")
    
    queries = [
        "Python 是什么？",
        "如何定义函数？",
        "Python 有哪些数据类型？"
    ]
    
    for query in queries:
        print(f"\n查询: {query}")
        response = requests.post(
            f"{BASE_URL}/api/knowledge-bases/{kb_id}/search",
            data={
                "query": query,
                "top_k": 3,
                "score_threshold": 0.0
            }
        )
        print(f"状态码: {response.status_code}")
        result = response.json()
        print(f"找到 {result['total']} 个结果:")
        for i, item in enumerate(result['results'], 1):
            print(f"\n结果 {i}:")
            print(f"  内容: {item['content'][:100]}...")
            print(f"  相似度: {item['similarity']}")

def test_delete_document(kb_id, doc_id):
    """测试删除文档"""
    print("\n=== 测试删除文档 ===")
    response = requests.delete(
        f"{BASE_URL}/api/knowledge-bases/{kb_id}/documents/{doc_id}"
    )
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")

def test_delete_knowledge_base(kb_id):
    """测试删除知识库"""
    print("\n=== 测试删除知识库 ===")
    response = requests.delete(f"{BASE_URL}/api/knowledge-bases/{kb_id}")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")

if __name__ == "__main__":
    try:
        # 1. 创建知识库
        kb_id = test_create_knowledge_base()
        
        # 2. 获取知识库列表
        test_get_knowledge_bases()
        
        # 3. 上传文档
        doc_id = test_upload_document(kb_id)
        
        # 4. 获取文档列表
        test_get_documents(kb_id)
        
        # 5. 检索测试
        test_search(kb_id)
        
        # 6. 删除文档
        # test_delete_document(kb_id, doc_id)
        
        # 7. 删除知识库
        # test_delete_knowledge_base(kb_id)
        
        print("\n✅ 所有测试完成！")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
