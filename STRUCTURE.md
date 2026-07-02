# 项目结构说明

## 📂 目录结构

```
AI-Chat-Knowledge-System/
│
├── 📁 back-end/                    # 后端服务（Python + FastAPI）
│   ├── 📁 services/                # 核心业务逻辑
│   │   ├── chat_service.py         # AI 对话服务
│   │   ├── knowledge_service.py    # 知识库管理
│   │   ├── memory_service.py       # 记忆系统
│   │   ├── graph_rag_service.py    # GraphRAG 服务
│   │   ├── web_search_service.py   # 联网搜索
│   │   └── document_processors.py  # 文档处理
│   ├── 📁 data/                    # 数据存储（自动生成）
│   │   ├── chat.db                 # SQLite 数据库
│   │   └── vector_store/           # 向量数据库
│   ├── config.py                   # 配置管理
│   ├── models.py                   # 数据模型
│   ├── main.py                     # 应用入口
│   ├── requirements.txt            # Python 依赖
│   ├── .env.example                # 环境变量模板
│   └── run.bat/run.sh              # 启动脚本
│
├── 📁 front-end/                   # 前端应用（React + TypeScript）
│   ├── 📁 src/
│   │   ├── 📁 api/                 # API 接口封装
│   │   │   ├── chat.ts             # 对话接口
│   │   │   └── knowledge.ts        # 知识库接口
│   │   ├── 📁 components/          # 公共组件
│   │   │   ├── Layout.tsx          # 布局组件
│   │   │   └── MarkdownMessage.tsx # Markdown 渲染
│   │   ├── 📁 pages/               # 页面组件
│   │   │   ├── ChatPage.tsx        # 对话页面
│   │   │   └── KnowledgeBasePage.tsx # 知识库页面
│   │   ├── App.tsx                 # 应用入口
│   │   └── main.tsx                # React 入口
│   ├── package.json                # Node 依赖
│   ├── vite.config.ts              # Vite 配置
│   └── run.bat                     # 启动脚本
│
├── 📁 docs/                        # 项目文档
│   ├── README.md                   # 文档导航
│   ├── 快速修复指南.md             # 故障排查
│   ├── RAG系统说明.md              # RAG 架构
│   ├── 记忆系统说明.md             # 记忆系统
│   ├── GraphRAG功能说明.md         # GraphRAG 详解
│   └── ...                         # 其他文档
│
├── 📁 scripts/                     # 工具脚本
│   ├── README.md                   # 脚本说明
│   ├── clean_all.py                # 清理所有数据
│   ├── clean_vector_store.py       # 清理向量存储
│   ├── test_backend.py             # 测试后端
│   ├── test_rag.py                 # 测试 RAG
│   └── ...                         # 其他测试脚本
│
├── 📄 README.md                    # 项目主文档
├── 📄 快速开始.md                  # 快速开始指南
├── 📄 setup.bat                    # 一键安装脚本
├── 📄 start.bat                    # 一键启动脚本
├── 📄 stop.bat                     # 一键停止脚本
└── 📄 .gitignore                   # Git 忽略文件

```

## 🔑 核心文件说明

### 后端核心文件

| 文件 | 说明 |
|------|------|
| `main.py` | FastAPI 应用入口，定义所有 API 路由 |
| `config.py` | 配置管理，读取环境变量 |
| `models.py` | 数据模型定义（Pydantic） |
| `services/chat_service.py` | AI 对话逻辑，集成 DeepSeek API |
| `services/knowledge_service.py` | 知识库管理，文档处理和检索 |
| `services/memory_service.py` | 双层记忆系统实现 |
| `services/graph_rag_service.py` | GraphRAG 章节检索 |
| `services/web_search_service.py` | 联网搜索功能 |
| `services/document_processors.py` | 多格式文档处理器 |

### 前端核心文件

| 文件 | 说明 |
|------|------|
| `App.tsx` | 应用主组件，路由配置 |
| `pages/ChatPage.tsx` | AI 对话页面 |
| `pages/KnowledgeBasePage.tsx` | 知识库管理页面 |
| `components/Layout.tsx` | 页面布局组件 |
| `components/MarkdownMessage.tsx` | Markdown 渲染组件 |
| `api/chat.ts` | 对话 API 接口 |
| `api/knowledge.ts` | 知识库 API 接口 |

### 配置文件

| 文件 | 说明 |
|------|------|
| `back-end/.env` | 后端环境变量（API Keys） |
| `back-end/.env.example` | 环境变量模板 |
| `front-end/vite.config.ts` | Vite 配置，包含代理设置 |
| `front-end/package.json` | Node.js 依赖配置 |
| `back-end/requirements.txt` | Python 依赖配置 |

## 📊 数据流向

### 对话流程
```
用户输入 → ChatPage → chat.ts API → 
FastAPI /api/chat → chat_service.py → 
DeepSeek API → 流式响应 → 前端显示
```

### RAG 流程
```
上传文档 → KnowledgeBasePage → knowledge.ts API →
FastAPI /api/knowledge-bases/{id}/documents →
knowledge_service.py → document_processors.py →
文档分块 → 向量化 → Chroma 存储

用户提问 → 向量检索 → 上下文扩展 →
GraphRAG（可选）→ 组装 Prompt → 
DeepSeek API → 回答
```

### 记忆系统流程
```
对话消息 → memory_service.py →
短期记忆（最近 N 条）+ 长期记忆（关键信息）→
定期摘要 → 存储到数据库
```

## 🗄️ 数据存储

### SQLite 数据库（chat.db）
- `conversations` - 对话会话
- `messages` - 对话消息
- `knowledge_bases` - 知识库
- `documents` - 文档记录
- `short_term_memory` - 短期记忆
- `long_term_memory` - 长期记忆

### 向量存储（Chroma）
- 每个知识库一个独立的 Collection
- 存储文档分块的向量表示
- 包含元数据（章节、位置等）

## 🚀 启动流程

### 开发环境
1. `setup.bat` - 安装所有依赖
2. 配置 `back-end/.env` 文件
3. `start.bat` - 启动前后端服务

### 手动启动
```bash
# 后端
cd back-end
python main.py

# 前端
cd front-end
npm run dev
```

## 📝 开发建议

### 添加新功能
1. 后端：在 `services/` 添加新服务
2. 前端：在 `pages/` 或 `components/` 添加组件
3. API：在 `main.py` 添加路由
4. 文档：在 `docs/` 添加说明

### 测试
1. 使用 `scripts/` 中的测试脚本
2. 访问 http://localhost:8000/docs 查看 API 文档
3. 使用浏览器开发者工具调试前端

### 清理数据
```bash
# 清理所有数据
python scripts/clean_all.py

# 仅清理向量存储
python scripts/clean_vector_store.py
```

## 🔗 相关文档

- [README.md](README.md) - 项目主文档
- [快速开始.md](快速开始.md) - 快速开始指南
- [docs/README.md](docs/README.md) - 完整文档导航
- [scripts/README.md](scripts/README.md) - 工具脚本说明
