"""
测试记忆系统
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_memory_system():
    print("=" * 60)
    print("测试记忆系统")
    print("=" * 60)
    
    # 1. 创建新对话
    print("\n1. 创建新对话...")
    response = requests.post(f"{BASE_URL}/api/conversations")
    conversation = response.json()
    conversation_id = conversation["id"]
    print(f"   对话ID: {conversation_id}")
    
    # 2. 发送第一条消息
    print("\n2. 发送第一条消息...")
    message1 = "我叫张三，我喜欢编程"
    response = requests.post(
        f"{BASE_URL}/api/chat",
        json={"conversationId": conversation_id, "message": message1},
        stream=True
    )
    
    print(f"   用户: {message1}")
    print("   AI: ", end="", flush=True)
    for line in response.iter_lines():
        if line:
            line = line.decode('utf-8')
            if line.startswith('data: '):
                data = json.loads(line[6:])
                if data["type"] == "content":
                    print(data["data"], end="", flush=True)
                elif data["type"] == "done":
                    print()
    
    time.sleep(1)
    
    # 3. 发送第二条消息（测试记忆）
    print("\n3. 发送第二条消息（测试短期记忆）...")
    message2 = "你还记得我的名字吗？"
    response = requests.post(
        f"{BASE_URL}/api/chat",
        json={"conversationId": conversation_id, "message": message2},
        stream=True
    )
    
    print(f"   用户: {message2}")
    print("   AI: ", end="", flush=True)
    for line in response.iter_lines():
        if line:
            line = line.decode('utf-8')
            if line.startswith('data: '):
                data = json.loads(line[6:])
                if data["type"] == "content":
                    print(data["data"], end="", flush=True)
                elif data["type"] == "done":
                    print()
    
    time.sleep(1)
    
    # 4. 获取记忆统计
    print("\n4. 获取记忆统计...")
    response = requests.get(f"{BASE_URL}/api/conversations/{conversation_id}/memory/stats")
    stats = response.json()
    print(f"   总消息数: {stats['total_messages']}")
    print(f"   用户消息数: {stats['user_messages']}")
    print(f"   AI消息数: {stats['ai_messages']}")
    print(f"   有短期记忆: {stats['has_short_term']}")
    print(f"   有长期记忆: {stats['has_long_term']}")
    
    # 5. 获取记忆摘要
    print("\n5. 获取记忆摘要...")
    response = requests.get(f"{BASE_URL}/api/conversations/{conversation_id}/memory/summary")
    summary = response.json()
    print(f"   摘要: {summary['summary']}")
    
    # 6. 清除短期记忆
    print("\n6. 清除短期记忆...")
    response = requests.post(f"{BASE_URL}/api/conversations/{conversation_id}/memory/clear-short-term")
    print(f"   {response.json()['message']}")
    
    # 7. 重新加载记忆
    print("\n7. 从长期记忆重新加载...")
    response = requests.post(f"{BASE_URL}/api/conversations/{conversation_id}/memory/load")
    print(f"   {response.json()['message']}")
    
    # 8. 再次发送消息（测试长期记忆）
    print("\n8. 发送第三条消息（测试长期记忆）...")
    message3 = "我喜欢什么？"
    response = requests.post(
        f"{BASE_URL}/api/chat",
        json={"conversationId": conversation_id, "message": message3},
        stream=True
    )
    
    print(f"   用户: {message3}")
    print("   AI: ", end="", flush=True)
    for line in response.iter_lines():
        if line:
            line = line.decode('utf-8')
            if line.startswith('data: '):
                data = json.loads(line[6:])
                if data["type"] == "content":
                    print(data["data"], end="", flush=True)
                elif data["type"] == "done":
                    print()
    
    # 9. 最终统计
    print("\n9. 最终记忆统计...")
    response = requests.get(f"{BASE_URL}/api/conversations/{conversation_id}/memory/stats")
    stats = response.json()
    print(f"   总消息数: {stats['total_messages']}")
    print(f"   用户消息数: {stats['user_messages']}")
    print(f"   AI消息数: {stats['ai_messages']}")
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
    print("\n提示：")
    print("- 如果AI能记住你的名字和爱好，说明记忆系统工作正常")
    print("- 短期记忆存储在内存中，长期记忆存储在SQLite数据库")
    print("- 数据库文件位置: back-end/data/chat_history.db")


if __name__ == "__main__":
    try:
        test_memory_system()
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
