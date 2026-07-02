"""
清理向量存储
解决向量维度不匹配问题
"""
import os
import shutil

VECTOR_STORE_PATH = "../back-end/data/vector_store"

def clean_vector_store():
    print("=" * 60)
    print("清理向量存储")
    print("=" * 60)
    
    if not os.path.exists(VECTOR_STORE_PATH):
        print("✅ 向量存储目录不存在，无需清理")
        return
    
    print(f"\n目录: {VECTOR_STORE_PATH}")
    
    # 列出所有知识库
    kb_dirs = [d for d in os.listdir(VECTOR_STORE_PATH) 
               if os.path.isdir(os.path.join(VECTOR_STORE_PATH, d))]
    
    if not kb_dirs:
        print("✅ 没有找到向量存储数据")
        return
    
    print(f"\n找到 {len(kb_dirs)} 个知识库的向量存储:")
    for kb_dir in kb_dirs:
        print(f"  - {kb_dir}")
    
    # 确认删除
    print("\n⚠️  警告：这将删除所有向量存储数据！")
    print("   文档元数据会保留，但需要重新上传文档以重建向量索引。")
    
    confirm = input("\n确定要删除吗？(yes/no): ")
    
    if confirm.lower() == 'yes':
        for kb_dir in kb_dirs:
            kb_path = os.path.join(VECTOR_STORE_PATH, kb_dir)
            try:
                shutil.rmtree(kb_path)
                print(f"✅ 已删除: {kb_dir}")
            except Exception as e:
                print(f"❌ 删除失败 {kb_dir}: {e}")
        
        print("\n✅ 清理完成！")
        print("\n下一步:")
        print("1. 重启后端服务")
        print("2. 在前端重新上传文档")
        print("3. 向量存储将使用正确的维度（1536）重建")
    else:
        print("\n❌ 已取消")

if __name__ == "__main__":
    clean_vector_store()
