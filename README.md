# docmind-cn

> 中文本地知识库问答系统，支持 DeepSeek、Embedding-3 与文档引用追踪。

`docmind-cn` 是一个面向中文场景的本地知识库问答系统。它支持上传 PDF / Markdown / TXT 文档，自动进行解析、切分、向量索引，并基于检索结果生成带引用来源的回答。

当前版本重点解决这几个问题：
- 中文文档问答
- 本地单用户部署
- 引用来源追踪
- 前端配置模型 API
- 大文件异步索引与进度展示
- embedding 切换后的重建索引

## 功能特性

- 支持 PDF / Markdown / TXT 上传
- 支持异步索引与进度条展示
- 支持 DeepSeek 问答
- 支持智谱 `embedding-3`（可配置）
- 支持引用来源展示
- 支持前端设置 API Key
- 支持重建索引

## 技术栈

### Frontend
- Vue 3
- Vite
- Element Plus
- TypeScript
- Axios

### Backend
- FastAPI
- SQLAlchemy
- SQLite
- ChromaDB
- PyMuPDF
- pytest

### AI / Retrieval
- DeepSeek Chat API
- Zhipu `embedding-3`
- Chroma 向量检索

## 当前能力边界

当前版本定位为：
- 单机
- 单用户
- 本地部署
- 轻量工程化

暂不包含：
- 多用户系统
- 云端同步
- 权限体系
- 分布式任务队列

## 快速开始

### 1. 安装依赖

#### Backend
```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
```

#### Frontend
```bash
cd frontend
npm install
cd ..
```

### 2. 配置环境变量
复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

至少配置：

```env
DEEPSEEK_API_KEY=your_deepseek_key
```

如果你想启用更好的语义检索，可以在前端设置页配置：
- Embedding API Key
- Embedding Base URL
- Embedding 模型（默认 `embedding-3`）

### 3. 启动项目

#### Backend
```bash
cd backend
PYTHONPATH=/Users/gaojunjie/docmind-cn/backend /Users/gaojunjie/docmind-cn/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

#### Frontend
```bash
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

### 4. 访问地址
- Frontend: http://127.0.0.1:5173/
- Backend: http://127.0.0.1:8000/
- API Docs: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/api/v1/health

## 使用说明

### 上传文档
在文档管理页上传文件后，系统会进入异步处理流程：
- `processing`
- `indexed`
- `failed`

上传大文档时会显示：
- 当前步骤
- 进度条
- 错误信息（如果失败）

### API 设置
在前端设置页中可以配置：
- DeepSeek API Key
- Embedding API Key
- Base URL
- 模型名
- Embedding 维度

### 重建索引
如果你切换了 embedding provider / model / dimensions，旧索引可能不再兼容。你可以直接使用文档列表中的 **重建索引** 按钮重新生成该文档索引。

## 测试

```bash
cd backend
PYTHONPATH=/Users/gaojunjie/docmind-cn/backend /Users/gaojunjie/docmind-cn/.venv/bin/python -m pytest
```

当前已覆盖的测试方向包括：
- settings API
- retrieval quality
- embedding config
- embedding batching
- async upload status
- reindex API

## 当前已知限制

- 当前仍是单进程异步任务，不适合高并发场景
- 大 PDF 的最终效果仍依赖 embedding 质量与 chunk 策略
- 若切换 embedding 配置，历史索引需要重建

## 后续规划

- 更精细的中文 chunk 策略
- 更可靠的 PDF 清洗
- 更强的引用定位与展示
- 更真实的检索相关度排序
- 文档级索引重建历史记录

## License

MIT
