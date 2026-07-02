import sqlite3
import shutil
import os

# 清空数据库
print("清空数据库...")
conn = sqlite3.connect('back-end/data/chat.db')
cursor = conn.cursor()
cursor.execute('DELETE FROM documents')
cursor.execute('DELETE FROM knowledge_bases')
cursor.execute('DELETE FROM conversations')
cursor.execute('DELETE FROM messages')
cursor.execute('DELETE FROM message_store')
conn.commit()
conn.close()
print("✅ 数据库已清空")

# 删除向量存储
vector_path = 'back-end/data/vector_store'
if os.path.exists(vector_path):
    shutil.rmtree(vector_path)
    print("✅ 向量存储已删除")
else:
    print("✅ 向量存储不存在")

print("\n所有数据已清理完成！")
