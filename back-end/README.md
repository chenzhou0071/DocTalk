# AI 对话后端

基于 FastAPI + LangChain + DeepSeek API 的 AI 对话后端服务。

## 功能特性

- ✅ 多对话管理
- ✅ 对话历史持久化
- ✅ 使用 DeepSeek API 进行对话
- ✅ 基于 LangChain 框架
- ✅ 自动生成对话标题
- ✅ RESTful API 接口

## 技术栈

- FastAPI - Web 框架
- LangChain - LLM 应用框架
- DeepSeek API - AI 模型
- Pydantic - 数据验证
- Uvicorn - ASGI 服务器

## 安装

### 1. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填入你的配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
HOST=0.0.0.0
PORT=8000
```

## 运行

### 开发模式

```bash
python main.py
```

或使用 uvicorn：

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 生产模式

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

服务将在 http://localhost:8000 启动

## API 接口文档

启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 主要接口

#### 1. 获取所有对话
```
GET /api/conversations
```

#### 2. 获取单个对话详情
```
GET /api/conversations/{conversation_id}
```

#### 3. 创建新对话
```
POST /api/conversations
```

#### 4. 发送消息
```
POST /api/chat
Body: {
  "conversationId": "可选，不传则创建新对话",
  "message": "用户消息内容"
}
```

#### 5. 删除对话
```
DELETE /api/conversations/{conversation_id}
```

#### 6. 重命名对话
```
PATCH /api/conversations/{conversation_id}
Body: {
  "title": "新标题"
}
```

## 数据存储

对话数据存储在 `conversations.json` 文件中，采用 JSON 格式持久化。

数据结构：
```json
{
  "conversation_id": {
    "id": "uuid",
    "title": "对话标题",
    "createdAt": 1234567890000,
    "updatedAt": 1234567890000,
    "messages": [
      {
        "id": "uuid",
        "role": "user",
        "content": "消息内容",
        "timestamp": 1234567890000
      }
    ]
  }
}
```

## 项目结构

```
back-end/
├── main.py              # FastAPI 应用入口
├── config.py            # 配置管理
├── models.py            # 数据模型
├── database.py          # 数据库操作
├── chat_service.py      # AI 对话服务
├── requirements.txt     # Python 依赖
├── .env.example         # 环境变量示例
├── .gitignore          # Git 忽略文件
└── README.md           # 项目文档
```

## DeepSeek API

### 获取 API Key

1. 访问 [DeepSeek 官网](https://platform.deepseek.com/)
2. 注册并登录
3. 在控制台创建 API Key
4. 将 API Key 填入 `.env` 文件

### 支持的模型

- `deepseek-chat` - 对话模型（默认）
- `deepseek-coder` - 代码模型

可在 `config.py` 中修改 `deepseek_model` 配置。

## 注意事项

1. 确保 DeepSeek API Key 有效且有足够的额度
2. 对话历史会保存在本地 JSON 文件中
3. 生产环境建议使用数据库（如 PostgreSQL、MongoDB）替代 JSON 文件
4. 可以根据需要调整 LLM 的 temperature 参数（在 `chat_service.py` 中）

## 开发建议

### 切换到数据库

如需使用数据库，可以：
1. 安装 SQLAlchemy 或 Motor（MongoDB）
2. 修改 `database.py` 实现数据库操作
3. 保持接口不变，只替换底层实现

### 添加流式响应

如需支持流式输出：
1. 使用 `astream` 方法替代 `ainvoke`
2. 使用 FastAPI 的 `StreamingResponse`
3. 前端使用 EventSource 或 fetch stream 接收

### 添加认证

建议添加：
1. JWT 认证
2. 用户系统
3. 对话权限控制

## 故障排查

### 1. 导入错误
确保所有依赖已安装：
```bash
pip install -r requirements.txt
```

### 2. API 调用失败
- 检查 API Key 是否正确
- 检查网络连接
- 查看 DeepSeek API 状态

### 3. CORS 错误
在 `config.py` 中添加前端地址到 `cors_origins`
