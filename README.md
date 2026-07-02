# AI 对话与知识库系统

一个功能完整的 AI 对话系统，支持多对话管理、RAG 知识库、数学公式渲染、智能联网搜索和双层记忆系统。

## 🚀 一键启动

### 快速开始（3 步）

1. **安装环境**：双击 `setup.bat`
2. **配置 API Keys**：编辑 `back-end\.env`
3. **启动项目**：双击 `start.bat`

详细说明：[快速开始.md](快速开始.md)

### 批处理文件

- **setup.bat** ⭐ - 一键安装所有依赖
- **start.bat** ⭐ - 一键启动前后端服务
- **stop.bat** - 一键停止所有服务

## ✨ 核心功能

### 🤖 AI 对话
- 多对话会话管理（智能防重复创建）
- 实时流式响应
- 对话历史隔离
- AI 智能生成标题
- Markdown 渲染 + 代码高亮
- **LaTeX 数学公式支持**（KaTeX）
- 双层记忆系统（短期 + 长期）

### 📚 RAG 知识库
- 创建和管理多个知识库
- **多格式文档支持**（TXT, PDF, Word, Markdown）
- **智能分块**（按段落分块，支持章节检测）
- **增强元数据**（自动提取章节信息、层级、位置等）⭐
- **GraphRAG**（章节级别的精准检索，按需启用）⭐
- **智能检索**（自动调整检索数量，支持扩展查询）⭐
- 向量化存储和检索
- 上下文扩展检索
- **智能联网搜索**（知识库不足时自动触发）
- **联网搜索开关**（用户手动控制）
- **数学公式自动格式化**（RAG 回答中的公式自动转为 LaTeX）
- 基于知识库的问答

### 🧠 记忆系统
- 短期记忆：对话上下文管理
- 长期记忆：关键信息提取和存储
- 智能记忆摘要
- 记忆统计和管理

## 🚀 快速开始

### 一键安装和启动

#### 第一次使用

1. **安装环境**：双击运行 `setup.bat`
2. **配置 API Keys**：编辑 `back-end\.env` 文件
3. **启动项目**：双击运行 `start.bat`

详细说明请查看：[快速开始.md](快速开始.md)

### 批处理文件

- **setup.bat** - 安装所有依赖（首次使用）
- **start.bat** - 启动前后端服务
- **stop.bat** - 停止所有服务

### 手动安装（可选）

如果批处理文件无法使用，可以手动安装：

### 前置要求
- Node.js 18+
- Python 3.11+
- DeepSeek API Key（对话）
- 阿里云 DashScope API Key（向量化）

### 1. 克隆项目
```bash
git clone <repository-url>
cd <project-directory>
```

### 2. 配置后端

```bash
cd back-end

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的 API Keys
```

`.env` 配置示例：
```env
# DeepSeek API（对话）
DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat

# 阿里云 DashScope API（向量化）
DASHSCOPE_API_KEY=your_dashscope_api_key
DASHSCOPE_EMBEDDING_MODEL=text-embedding-v1

# 服务器配置
HOST=0.0.0.0
PORT=8000
```

### 3. 配置前端

```bash
cd front-end

# 安装依赖
npm install
```

### 4. 启动服务

**后端：**
```bash
cd back-end
python main.py
# 或使用启动脚本
run.bat  # Windows
./run.sh # Linux/Mac
```

**前端：**
```bash
cd front-end
npm run dev
# 或使用启动脚本
run.bat  # Windows
```

### 5. 访问应用

- 前端界面：http://localhost:3000 或 http://localhost:3001
- 后端 API：http://localhost:8000
- API 文档：http://localhost:8000/docs

## 📁 项目结构

详细的项目结构说明请查看：[STRUCTURE.md](STRUCTURE.md)

完整的清理和优化记录请查看：[项目优化完成报告.md](项目优化完成报告.md)

```
.
├── back-end/              # 后端服务
│   ├── services/          # 业务逻辑
│   │   ├── chat_service.py         # AI 对话服务
│   │   ├── knowledge_service.py    # 知识库服务
│   │   ├── memory_service.py       # 记忆系统服务
│   │   ├── graph_rag_service.py    # GraphRAG 服务
│   │   ├── web_search_service.py   # 联网搜索服务
│   │   └── document_processors.py  # 文档处理器
│   ├── data/              # 数据存储（自动生成）
│   │   ├── chat.db        # SQLite 数据库
│   │   └── vector_store/  # 向量存储
│   ├── config.py          # 配置管理
│   ├── models.py          # 数据模型
│   ├── main.py            # 应用入口
│   └── requirements.txt   # Python 依赖
│
├── front-end/             # 前端应用
│   ├── src/
│   │   ├── api/           # API 接口
│   │   ├── components/    # React 组件
│   │   ├── pages/         # 页面组件
│   │   └── App.tsx        # 应用入口
│   ├── package.json       # Node 依赖
│   └── vite.config.ts     # Vite 配置
│
├── docs/                  # 项目文档
│   ├── 快速修复指南.md
│   ├── RAG系统说明.md
│   ├── 记忆系统说明.md
│   └── README.md          # 文档导航
│
├── scripts/               # 工具脚本
│   ├── clean_all.py       # 清理所有数据
│   ├── clean_vector_store.py  # 清理向量存储
│   ├── test_backend.py    # 测试后端 API
│   ├── test_rag.py        # 测试 RAG 流程
│   └── README.md          # 脚本说明
│
├── setup.bat              # 一键安装依赖
├── start.bat              # 一键启动服务
├── stop.bat               # 一键停止服务
├── STRUCTURE.md           # 详细项目结构
└── 快速开始.md            # 快速开始指南
```

## 📚 详细文档

### 快速开始
- [环境配置说明](docs/环境配置说明.md) - API Key 配置详解
- [启动说明](docs/启动说明.md) - 完整启动流程

### 核心功能
- [RAG系统说明](docs/RAG系统说明.md) - RAG 知识库架构
- [元数据与GraphRAG更新说明](docs/元数据与GraphRAG更新说明.md) - ⭐ 元数据标记和 GraphRAG 功能
- [GraphRAG功能说明](docs/GraphRAG功能说明.md) - GraphRAG 详细说明
- [RAG对话使用指南](docs/RAG对话使用指南.md) - 如何使用知识库对话
- [RAG分块优化说明](docs/RAG分块优化说明.md) - 智能分块策略
- [RAG数学公式支持说明](docs/RAG数学公式支持说明.md) - 数学公式自动格式化
- [记忆系统说明](docs/记忆系统说明.md) - 双层记忆架构
- [Markdown功能说明](docs/Markdown功能说明.md) - Markdown 渲染
- [数学公式支持说明](docs/数学公式支持说明.md) - LaTeX 公式渲染
- [多格式文档支持说明](docs/多格式文档支持说明.md) - PDF/Word/Markdown 支持
- [联网搜索功能说明](docs/联网搜索功能说明.md) - 智能联网搜索
- [联网搜索开关功能说明](docs/联网搜索开关功能说明.md) - 搜索开关控制
- [新对话功能优化说明](docs/新对话功能优化说明.md) - 防重复创建

### 开发指南
- [项目结构说明](docs/项目结构说明.md) - 代码组织
- [数据库统一说明](docs/数据库统一说明.md) - 数据库设计

### 故障排查
- [快速修复指南](docs/快速修复指南.md) - 常见问题
- [向量维度问题解决方案](docs/向量维度问题解决方案.md) - 向量维度问题

## 🛠️ 技术栈

### 前端
- React 18 + TypeScript
- Vite
- React Router 6
- Axios
- react-markdown + remark-gfm
- KaTeX（数学公式渲染）
- highlight.js（代码高亮）

### 后端
- FastAPI
- LangChain
- DeepSeek API（对话）
- 阿里云 DashScope（向量化 + 联网搜索）
- Chroma（向量数据库）
- SQLAlchemy + SQLite
- pypdf + python-docx（文档处理）

## 🔧 开发工具

### 测试脚本
```bash
# 测试后端 API
python scripts/test_backend.py

# 测试知识库检索
python scripts/test_kb_search.py

# 测试记忆系统
python scripts/test_memory.py

# 测试 RAG 完整流程
python scripts/test_rag.py
```

### 维护脚本
```bash
# 清理所有数据
python scripts/clean_all.py

# 仅清理向量存储
python scripts/clean_vector_store.py
```

## 📝 API 接口

### 对话 API
- `GET /api/conversations` - 获取对话列表
- `POST /api/chat` - 发送消息（流式）
- `DELETE /api/conversations/{id}` - 删除对话

### 知识库 API
- `GET /api/knowledge-bases` - 获取知识库列表
- `POST /api/knowledge-bases` - 创建知识库
- `POST /api/knowledge-bases/{id}/documents` - 上传文档
- `POST /api/knowledge-bases/{id}/search` - 检索知识库

### 记忆 API
- `GET /api/conversations/{id}/memory/stats` - 记忆统计
- `POST /api/conversations/{id}/memory/clear-short-term` - 清除短期记忆

完整 API 文档：http://localhost:8000/docs

## 🐛 常见问题

### 前端无法连接后端
检查后端是否运行在 http://localhost:8000

### AI 不回复
1. 检查 DeepSeek API Key 是否正确
2. 查看后端日志错误信息
3. 确认 API 额度充足

### 知识库检索失败
1. 检查 DashScope API Key 是否正确
2. 确认文档已成功上传
3. 查看后端日志中的向量化错误

### 向量维度不匹配
参考 [向量维度问题解决方案](docs/向量维度问题解决方案.md)

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
