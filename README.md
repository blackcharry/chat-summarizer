# ChatSummarizer

聊天记录总结工具，基于 Claude API。上传微信/QQ导出的聊天记录文件（支持 TXT 和 CSV），自动生成结构化每日总结，支持导出 PDF 和 Markdown。

## 功能特点

- 📄 **多格式支持**: 支持 `.txt` 和 `.csv` 两种输入格式
- 🖥️ **多平台识别**: 自动识别微信/QQ 聊天记录格式
- 🔄 **智能编码**: 自动检测 UTF-8、GBK、GB2312、UTF-16
- 🤖 **AI 总结**: 调用 Claude API 生成结构化总结
- 📦 **大文件支持**: 聊天记录分块处理，突破上下文限制
- 📥 **多格式导出**: 支持导出 PDF 和 Markdown
- 🎨 **拖拽上传**: 友好的拖拽上传体验，实时预览

## 技术栈

- **后端**: Python 3.8+ / Flask
- **AI**: Anthropic Claude API
- **前端**: 原生 HTML/CSS/JavaScript
- **PDF**: Pandoc + XeLaTeX

## 环境要求

| 组件 | 版本 | 说明 |
|:---|:---|:---|
| **Python** | >= 3.8 | 后端运行时 |
| **Pandoc** | 最新版 | PDF 导出必需 |
| **XeLaTeX** | 最新版 | PDF 渲染引擎（macOS 装 mactex-no-gui）|

### 安装依赖

```bash
# macOS
brew install pandoc
brew install --cask mactex-no-gui

# Ubuntu/Debian
sudo apt install pandoc texlive-xetex
```

## 编译步骤

```bash
# 1. 克隆仓库
git clone https://github.com/blackcharry/chat-summarizer.git
cd chat-summarizer

# 2. 创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
export ANTHROPIC_API_KEY="your-api-key"

# 5. 启动
python app.py
```

然后浏览器打开 http://localhost:5050

## 支持的聊天记录格式

### TXT 格式

**微信格式：**
```
张三 2024-03-15 09:00:00
消息内容
```

**QQ格式：**
```
张三(12345) 2024-03-15 09:00:00
消息内容
```

### CSV 格式

| 字段 | 支持的列名 |
|------|-----------|
| 发送者 | sender, user, nickname, name, 昵称, 发送者, 用户, 用户名 |
| 时间 | time, date, timestamp, datetime, 时间, 日期, 发送时间 |
| 内容 | content, message, text, msg, 内容, 消息, 消息内容 |

**示例（英文表头）：**
```csv
sender,time,content
张三,2024-03-15 09:00:00,早上好大家
李四,2024-03-15 09:01:00,早啊
```

**示例（中文表头）：**
```csv
昵称,发送时间,消息内容
张三,2024-03-15 09:00:00,早上好大家
李四,2024-03-15 09:01:00,早啊
```

## 环境变量说明

| 变量 | 必填 | 默认值 | 说明 |
|------|------|--------|------|
| `ANTHROPIC_API_KEY` | 是 | - | Anthropic API 密钥 |
| `ANTHROPIC_MODEL` | 否 | `claude-sonnet-4-6` | 模型名称 |
| `ANTHROPIC_BASE_URL` | 否 | 官方地址 | 自定义 API 地址（代理）|

## 项目结构

```
chat-summarizer/
├── app.py              # Flask 主应用
├── chat_parser.py      # 聊天记录解析器
├── summarizer.py       # Claude API 调用与总结
├── converter.py        # Markdown 转 PDF
├── templates/
│   └── index.html      # 前端界面
├── requirements.txt    # Python 依赖
└── output/             # 导出文件目录
```

## License

MIT
