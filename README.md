# AI Interviewer

一个面向求职者的 AI 模拟面试训练平台。用户可以创建不同岗位和风格的 AI 面试官，上传真实面经，并通过文字或语音完成连续追问训练。

当前版本已经把面经处理从“整篇文本注入提示词”升级为真正的 RAG：上传后切块并写入 LanceDB，聊天时只检索当前面试官、当前生效版本中的相关片段。

## 主要功能

- 用户注册、登录、JWT 鉴权与个人资料维护
- AI 面试官广场、面试工作台和历史会话管理
- 自定义面试官名称、岗位方向、面试风格、头像、语音和场景封面
- 上传 `TXT`、`Markdown`、`PDF`、`DOCX` 面经，单文件最大 10 MB
- 面经解析、结构化切块、向量化、版本化索引和相似度检索
- 文字回答、浏览器端语音活动检测、ASR 语音识别
- 大模型流式回复、TTS 语音播放和回答历史记录
- RAG 状态展示、手动重建、完整性检查和过期数据清理
- 本地同步索引，以及可选的 Redis + Celery 异步索引

## 技术栈

| 层级 | 技术 |
| --- | --- |
| 前端 | Vue 3、Vite、Pinia、Vue Router、Axios、Tailwind CSS、DaisyUI |
| 后端 | Python、Django、Django REST Framework、SimpleJWT |
| 关系数据 | SQLite |
| 向量检索 | LanceDB、LangChain RecursiveCharacterTextSplitter |
| AI 服务 | 阿里云百炼 OpenAI 兼容接口、`text-embedding-v4`、ASR、TTS |
| 异步任务 | Celery、Redis（可选） |
| 实时交互 | Server-Sent Events（SSE） |

## 系统概览

```mermaid
flowchart LR
    U[浏览器 / Vue 3] -->|REST + JWT| D[Django REST Framework]
    U -->|SSE| C[流式面试对话]
    D --> S[(SQLite)]
    D --> M[面经解析与切块]
    M --> E[Embedding 服务]
    E --> L[(LanceDB)]
    C --> R[RAG 检索]
    R --> L
    R --> A[大模型]
    U --> V[VAD / 录音]
    V --> ASR[语音识别]
    A --> TTS[语音合成]
```

面试问答的关键链路是：

```text
用户回答 -> 构造检索查询 -> 按 character_id + active_version 预过滤
        -> 向量召回候选片段 -> 距离重排并截断上下文
        -> 注入受边界保护的 RAG 上下文 -> 大模型流式追问
```

## 项目结构

```text
aifriends/
├─ backend/                         Django 后端
│  ├─ backend/                     配置、路由、Celery 入口
│  ├─ web/
│  │  ├─ documents/rag/            RAG 配置、切块、索引、检索、提示词
│  │  ├─ management/commands/      RAG 运维命令
│  │  ├─ migrations/               数据库迁移
│  │  ├─ models/                   Character、Friend、Message 等模型
│  │  ├─ tasks/                    Celery 索引任务
│  │  ├─ views/                    REST、SSE、ASR 接口
│  │  └─ tests.py                  后端测试
│  └─ .env.example                 环境变量模板
├─ frontend/                        Vue 前端
│  ├─ scripts/                     VAD 资源复制脚本
│  └─ src/                         页面、组件、状态管理与路由
├─ requirements.txt                 Python 依赖
├─ PROJECT_TECHNICAL_GUIDE_CN.md    技术学习与面试手册
└─ RAG_IMPLEMENTATION_PLAN_CN.md    RAG 设计和实施方案
```

## 环境要求

- Python 3.12 或更高版本
- Node.js `^20.19.0` 或 `>=22.12.0`
- npm
- 阿里云百炼 API Key：AI 问答、Embedding、ASR 和 TTS 必需
- Redis：仅在启用异步 RAG 索引时需要

项目已在 Python 3.14 和 Node.js 24 环境完成验证。Python 3.14 下 LangChain 可能打印 Pydantic V1 兼容性警告，不影响现有测试，但推荐日常开发优先使用 Python 3.12 或 3.13。

## 快速开始

以下命令均从项目根目录 `aifriends/` 开始执行。

### 1. 创建 Python 环境并安装依赖

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

如果本机安装的是其他受支持版本，请把 `-3.12` 替换为实际版本。

### 2. 安装前端依赖

```powershell
Set-Location frontend
npm install
Set-Location ..
```

`npm install` 的 `postinstall` 脚本会自动把浏览器 VAD 所需的 ONNX、WASM 和 Worklet 文件复制到 `frontend/public/vad/`。

### 3. 创建环境配置

```powershell
Copy-Item backend\.env.example backend\.env
```

编辑 `backend/.env`，至少替换以下配置：

```dotenv
API_KEY=你的阿里云百炼APIKey
```

`.env` 已被 Git 忽略，不要把真实密钥提交到仓库。

### 4. 初始化数据库

```powershell
Set-Location backend
..\.venv\Scripts\python.exe manage.py migrate
Set-Location ..
```

### 5. 启动开发服务

打开两个 PowerShell 终端。

终端一：

```powershell
Set-Location backend
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

终端二：

```powershell
Set-Location frontend
npm run dev -- --host 127.0.0.1
```

访问 <http://127.0.0.1:5173/>。前端开发服务器调用 `127.0.0.1:8000` 上的 Django API。

## 环境变量

完整模板见 [`backend/.env.example`](backend/.env.example)。RAG 的主要配置如下：

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `INTERVIEW_RAG_ENABLED` | `true` | 是否启用面经 RAG |
| `INTERVIEW_RAG_ASYNC` | `false` | 是否通过 Celery 异步建索引 |
| `INTERVIEW_RAG_DB_URI` | `backend/web/documents/interview_lancedb` | LanceDB 存储目录 |
| `INTERVIEW_RAG_TABLE_NAME` | `interview_experience_chunks` | 共享向量表名称 |
| `INTERVIEW_RAG_EMBEDDING_MODEL` | `text-embedding-v4` | Embedding 模型 |
| `INTERVIEW_RAG_EMBEDDING_DIMENSIONS` | `1024` | 向量维度 |
| `INTERVIEW_RAG_RETRIEVAL_CANDIDATES` | `12` | 初始召回数量 |
| `INTERVIEW_RAG_RETRIEVAL_TOP_K` | `5` | 最终注入片段数 |
| `INTERVIEW_RAG_MAX_CONTEXT_CHARS` | `4000` | 单轮 RAG 上下文字符上限 |
| `CELERY_BROKER_URL` | `redis://127.0.0.1:6379/0` | Celery Broker |
| `CELERY_RESULT_BACKEND` | 同 Broker | Celery 结果后端 |

不配置 API Key 时，注册登录、页面浏览、面试官管理和面经上传等基础功能仍可使用；AI 问答、向量索引、语音识别和语音合成会不可用。面经原文仍保存在关系数据库中，补充密钥后可以重新建立索引。

## 面经 RAG 机制

### 建立索引

1. 后端解析上传文件并保存面经原文。
2. 文本按标题、段落和重叠窗口切块，默认目标块大小为 600 字符、重叠 100 字符。
3. 使用 `text-embedding-v4` 生成 1024 维向量。
4. 所有面试官共用一张 LanceDB 表，通过 `character_id` 和 `document_version` 隔离数据。
5. 新版本完整写入后才切换 `active_version`；建立失败时保留旧版本继续提供检索。

RAG 状态包含 `EMPTY`、`DISABLED`、`PENDING`、`INDEXING`、`READY` 和 `ERROR`。创建或编辑面试官页面会展示状态，并在需要时允许手动重建。

### 对话检索

每轮聊天只查询当前会话对应的面试官，并限定为其 `active_version`。系统先召回 12 个候选片段，再按距离和位置去重选取最多 5 个片段，并把总上下文限制在 4000 字符内。

检索失败不会中断普通面试流程：系统会记录错误并退化为不带面经上下文的大模型对话，不会重新把整篇面经塞回提示词。

### 本地同步模式

默认配置是：

```dotenv
INTERVIEW_RAG_ASYNC=false
```

创建或更新面经时，请求会同步建立索引，适合本地开发和演示，无需 Redis。

### Celery 异步模式

生产或大文档场景可修改为：

```dotenv
INTERVIEW_RAG_ASYNC=true
```

启动 Redis 后，在项目根目录执行：

```powershell
Set-Location backend
..\.venv\Scripts\celery.exe -A backend worker --loglevel=INFO --pool=solo
```

Windows 下建议使用 `--pool=solo`。Linux 部署可根据并发需求使用 Celery 的默认 prefork 池。

### RAG 运维命令

在 `backend/` 目录执行：

```powershell
# 为全部已有面经补建缺失索引
..\.venv\Scripts\python.exe manage.py rebuild_interview_rag --all --only-missing

# 重建指定面试官
..\.venv\Scripts\python.exe manage.py rebuild_interview_rag --character-id 123

# 检查数据库状态与向量数据是否一致
..\.venv\Scripts\python.exe manage.py verify_interview_rag

# 预览将被清理的孤儿或旧版本向量
..\.venv\Scripts\python.exe manage.py cleanup_interview_rag --dry-run

# 执行清理
..\.venv\Scripts\python.exe manage.py cleanup_interview_rag
```

## 前端生产构建

```powershell
Set-Location frontend
npm run build
```

构建产物会写入 `backend/static/frontend/`，并更新 Django 使用的 `backend/web/templates/index.html`。随后可以只启动后端：

```powershell
Set-Location ..\backend
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

访问 <http://127.0.0.1:8000/>。这只是当前项目的整合构建方式；正式公网部署前还必须关闭 `DEBUG`、外置 `SECRET_KEY`、收紧 `ALLOWED_HOSTS`，并配置正式 WSGI/ASGI 服务、HTTPS 和持久化数据库。

## 测试与质量检查

后端：

```powershell
Set-Location backend
..\.venv\Scripts\python.exe manage.py check
..\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
..\.venv\Scripts\python.exe manage.py test
..\.venv\Scripts\python.exe manage.py verify_interview_rag
Set-Location ..
```

前端：

```powershell
Set-Location frontend
npm run build
npm audit
```

当前 RAG 测试覆盖切块、版本隔离、检索范围、状态接口、重建接口、Prompt 边界和真实临时 LanceDB 读写。测试使用 Fake Embeddings，避免消耗真实模型额度。

## 技术文档

- [`PROJECT_TECHNICAL_GUIDE_CN.md`](PROJECT_TECHNICAL_GUIDE_CN.md)：完整项目架构、数据模型、21 个 API、核心调用链、RAG 原理、风险分析和面试问答
- [`RAG_IMPLEMENTATION_PLAN_CN.md`](RAG_IMPLEMENTATION_PLAN_CN.md)：从提示词全文注入升级到 RAG 的设计方案、阶段拆分和验收标准

建议先读 README 完成运行，再按技术文档中的“代码导读顺序”阅读源码，最后用“面试问答”章节进行口述练习。

## 当前边界

- 项目使用 SQLite，适合学习、演示和单机部署，不适合直接承担高并发生产流量。
- SSE 接口的令牌续期、错误结构和断线恢复仍有改进空间。
- RAG 目前采用向量召回加轻量距离重排，尚未接入独立的 Cross-Encoder Reranker。
- 自动化测试覆盖核心 RAG 流程，但端到端浏览器测试、负载测试和真实外部 AI 服务集成测试仍需补充。
- 当前 Django 配置保留开发环境默认值，不能未经安全加固直接用于公网生产。
