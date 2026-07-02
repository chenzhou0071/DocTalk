# 工具脚本说明

本目录包含项目的各种工具脚本，用于测试、清理和维护。

## 🧪 测试脚本

### test_backend.py
测试后端 API 的基本功能。

```bash
python scripts/test_backend.py
```

**测试内容**：
- 创建对话
- 发送消息
- 获取对话列表
- 删除对话

### test_rag.py
测试 RAG 完整流程。

```bash
python scripts/test_rag.py
```

**测试内容**：
- 创建知识库
- 上传文档
- 文档分块
- 向量化存储
- 检索测试

### test_kb_search.py
测试知识库检索功能。

```bash
python scripts/test_kb_search.py
```

**测试内容**：
- 向量相似度检索
- 上下文扩展
- 元数据过滤
- 检索结果排序

### test_memory.py
测试记忆系统功能。

```bash
python scripts/test_memory.py
```

**测试内容**：
- 短期记忆管理
- 长期记忆存储
- 记忆摘要生成
- 记忆统计

### test_dashscope.py
测试阿里云 DashScope API 连接。

```bash
python scripts/test_dashscope.py
```

**测试内容**：
- API Key 验证
- Embedding 模型测试
- 向量化功能测试

### test_graph_rag.py ⭐
测试 GraphRAG 功能。

```bash
python scripts/test_graph_rag.py
```

**测试内容**：
- 章节检测功能
- 文档图构建
- 章节查询
- 结构化搜索

## 🧹 清理脚本

### clean_all.py
清理所有数据（数据库 + 向量存储）。

```bash
python scripts/clean_all.py
```

**警告**：此操作不可逆，会删除所有对话和知识库数据！

**清理内容**：
- SQLite 数据库
- 向量存储目录
- GraphRAG 缓存

### clean_vector_store.py
仅清理向量存储。

```bash
python scripts/clean_vector_store.py
```

**清理内容**：
- 向量存储目录
- GraphRAG 缓存
- 保留数据库记录

## 📝 使用建议

### 开发测试流程

1. **首次测试**：
```bash
# 测试后端连接
python scripts/test_backend.py

# 测试 DashScope API
python scripts/test_dashscope.py

# 测试 RAG 完整流程
python scripts/test_rag.py
```

2. **功能测试**：
```bash
# 测试知识库检索
python scripts/test_kb_search.py

# 测试记忆系统
python scripts/test_memory.py

# 测试 GraphRAG
python scripts/test_graph_rag.py
```

3. **清理数据**：
```bash
# 清理所有数据（重新开始）
python scripts/clean_all.py

# 仅清理向量存储
python scripts/clean_vector_store.py
```

### 故障排查

**问题 1：测试脚本无法运行**
- 确认已安装后端依赖：`pip install -r back-end/requirements.txt`
- 确认后端服务已启动：`python back-end/main.py`

**问题 2：API 测试失败**
- 检查 `.env` 文件中的 API Keys
- 确认网络连接正常
- 查看后端日志错误信息

**问题 3：清理脚本失败**
- 确认没有程序正在使用数据库
- 停止后端服务后再运行清理脚本
- 检查文件权限

## 🔧 脚本开发

### 添加新的测试脚本

1. 在 `scripts/` 目录创建新文件
2. 添加必要的导入：
```python
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'back-end'))
```

3. 编写测试逻辑
4. 更新本 README

### 脚本规范

- 使用清晰的函数名
- 添加详细的注释
- 打印测试进度和结果
- 处理异常情况
- 提供使用示例

## 📚 相关文档

- [快速修复指南](../docs/快速修复指南.md) - 常见问题解决
- [RAG系统说明](../docs/RAG系统说明.md) - RAG 架构说明
- [GraphRAG功能说明](../docs/GraphRAG功能说明.md) - GraphRAG 详解
