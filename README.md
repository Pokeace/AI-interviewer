# AI Interviewer

面向求职者的 AI 模拟面试网站。用户可以选择或创建 AI 面试官，上传真实面经，并通过文字或语音完成连续追问训练。

技术栈：Vue 3 + Vite、Django REST Framework、SQLite、阿里云百炼模型与语音服务。

## 核心功能

- AI 面试官广场与个人面试工作台
- 自定义面试官名称、头像、岗位方向、面试风格、语音和场景封面
- 创建或修改面试官时上传面经，支持 `TXT`、`Markdown`、`PDF`、`DOCX`，单文件最大 10 MB
- 面经文本自动提取，并作为私有参考资料加入 AI 面试提示词
- 文字回答、语音识别、流式回复与语音播放
- 回答历史和候选人阶段性记录

## 环境要求

- Python 3.12 以上（本机已使用 3.14 验证）
- Node.js `^20.19.0` 或 `>=22.12.0`
- npm

## 首次安装

在项目根目录执行：

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

Set-Location frontend
npm install

Set-Location ..\backend
..\.venv\Scripts\python.exe manage.py migrate
```

`npm install` 会自动把浏览器语音活动检测需要的 ONNX、WASM 和 Worklet 文件复制到 `frontend/public/vad/`。

## 启动开发环境

打开两个 PowerShell 终端。

后端：

```powershell
Set-Location 'E:\Projects\AI interviewer\aifriends\backend'
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

前端：

```powershell
Set-Location 'E:\Projects\AI interviewer\aifriends\frontend'
npm run dev -- --host 127.0.0.1
```

浏览器打开 <http://127.0.0.1:5173/>。

## 配置 AI 和语音功能

不配置 API Key 时，首页、注册登录、面试官管理和面经上传等基础功能可以运行；AI 问答、语音识别和语音合成需要阿里云百炼 API Key。

```powershell
Set-Location backend
Copy-Item .env.example .env
```

编辑 `backend/.env`，将 `API_KEY` 替换为真实密钥。`.env` 已被 Git 忽略，请勿提交密钥。

## 前端打包到 Django 后端

生产构建会把静态资源写入 `backend/static/frontend/`，并自动更新 Django 使用的 `backend/web/templates/index.html`：

```powershell
Set-Location frontend
npm run build

Set-Location ..\backend
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

此时只需访问 <http://127.0.0.1:8000/>，不需要再启动 5173 端口。

## 常用检查

```powershell
Set-Location backend
..\.venv\Scripts\python.exe manage.py check
..\.venv\Scripts\python.exe manage.py test

Set-Location ..\frontend
npm run build
npm audit
```
