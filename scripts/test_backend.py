import requests

# 测试后端是否运行
try:
    response = requests.get("http://localhost:8000/")
    print("✅ 后端运行正常")
    print(f"响应: {response.json()}")
    
    # 测试获取对话列表
    response = requests.get("http://localhost:8000/api/conversations")
    print(f"\n✅ 对话列表接口正常")
    print(f"对话数量: {len(response.json())}")
    
except Exception as e:
    print(f"❌ 后端连接失败: {e}")
