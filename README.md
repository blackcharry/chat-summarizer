# 聊天记录总结工具

一个基于 Claude API 的本地聊天记录总结工具。上传微信/QQ导出的聊天记录文件（支持 TXT 和 CSV），自动生成结构化每日总结，支持导出PDF和Markdown。

## 功能

- 支持 `.txt` 和 `.csv` 两种输入格式
- TXT格式：自动识别微信/QQ平台
- CSV格式：自动识别列名（支持中英文表头）
- 智能编码检测（UTF-8、GBK、GB2312、UTF-16）
- 调用Claude API生成结构化总结
- 聊天记录分块处理，支持大文件
- 导出PDF（需安装Pandoc）和Markdown
- 拖拽上传、实时预览

## 界面预览

```
今日总结 2024-03-15

### 主要内容：
- **项目会议准备**：张三宣布今天有重要项目会议...
- **Bug修复与部署**：张三确认某个Bug已修复...

### 工作与决策
- 确定项目上线计划为周四提测、周五发布

### 今日亮点
- 团队协作积极，成员主动认领任务

### 其他重要信息
- 今日项目会议需携带上周的测试报告
```

## 安装

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/chat-summarizer.git
cd chat-summarizer
```

### 2. 创建虚拟环境并安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
# 必填：Anthropic API Key
export ANTHROPIC_API_KEY="your-api-key"

# 可选：自定义API地址（代理/中转服务）
export ANTHROPIC_BASE_URL="https://your-proxy-url"

# 可选：模型名称（默认 claude-sonnet-4-6）
export ANTHROPIC_MODEL="claude-sonnet-4-6"
```

持久化配置（添加到 `~/.zshrc` 或 `~/.bashrc`）：

```bash
echo 'export ANTHROPIC_API_KEY="your-api-key"' >> ~/.zshrc
echo 'export ANTHROPIC_BASE_URL="your-url"' >> ~/.zshrc
echo 'export ANTHROPIC_MODEL="your-model"' >> ~/.zshrc
source ~/.zshrc
```

### 4. PDF导出（可选）

如需PDF导出功能，安装Pandoc和XeLaTeX：

```bash
# macOS
brew install pandoc
brew install --cask mactex-no-gui

# Ubuntu/Debian
sudo apt install pandoc texlive-xetex
```

## 使用

```bash
source .venv/bin/activate
python app.py
```

浏览器打开 http://localhost:5050

1. 上传微信/QQ导出的 `.txt` 文件或 `.csv` 文件
2. 查看解析预览和统计信息
3. 点击「开始总结」生成AI总结
4. 点击「导出PDF」或「导出Markdown」下载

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

CSV文件需要包含三列：发送者、时间、内容。支持以下表头名称（自动识别）：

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

如果没有表头，程序会按列顺序假设：第1列=发送者，第2列=时间，第3列=内容。

## 项目结构

```
chat-summarizer/
├── app.py              # Flask主应用
├── chat_parser.py      # 聊天记录解析器
├── summarizer.py       # Claude API调用与总结
├── converter.py        # Markdown转PDF
├── templates/
│   └── index.html      # 前端界面
├── requirements.txt    # Python依赖
├── output/             # 导出文件目录
└── .venv/              # 虚拟环境（已gitignore）
```

## 环境变量说明

| 变量 | 必填 | 默认值 | 说明 |
|------|------|--------|------|
| `ANTHROPIC_API_KEY` | 是 | - | Anthropic API密钥 |
| `ANTHROPIC_MODEL` | 否 | `claude-sonnet-4-6` | 模型名称 |
| `ANTHROPIC_BASE_URL` | 否 | 官方地址 | 自定义API地址 |

## 依赖

- Python 3.8+
- Flask
- anthropic
- Pandoc（PDF导出）
- XeLaTeX（PDF导出）

## License

MIT
