# Telegram 个人语音转文字机器人

[![English](https://img.shields.io/badge/README-English-blue.svg)](README.md)

个人使用的 Telegram 机器人，将语音和音频消息转换为文字。

## 当前状态

本仓库包含第一版实现：

- Python 项目脚手架
- 运行时配置加载器
- 语言模式辅助工具（支持 `auto`、`en`、`zh`、`yue`）
- Telegram 安全文本分割辅助工具
- Telegram 机器人命令处理器和轮询入口
- Telegram 媒体下载和火山引擎豆包 ASR 转录服务
- 基础组件的单元测试

## 功能特性

- 🎙️ 支持语音消息（Voice）和音频文件（Audio）转录
- 🌐 多语言支持：自动检测、英语、普通话、粤语
- 💬 转录结果**引用回复**原语音消息，清晰明了
- 📁 支持多种音频格式：OGG、MP3、WAV、PCM
- ⚡ 使用火山引擎 ASR 进行快速准确的语音识别
- 🧪 完整的单元测试覆盖

## 快速开始

### 环境要求

- Python 3.8+
- Telegram Bot Token（从 [@BotFather](https://t.me/botfather) 获取）
- 火山引擎 ASR 账号（或 OpenAI API Key）

### 安装步骤

```bash
# 1. 克隆仓库
git clone https://github.com/HonstinII/tg-voice-transcription-bot.git
cd tg-voice-transcription-bot

# 2. 创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
cp .env.example .env
```

### 配置说明

编辑 `.env` 文件，填入以下信息：

```env
# Telegram Bot Token（从 @BotFather 获取）
TELEGRAM_BOT_TOKEN=your_telegram_bot_token

# OpenAI API Key（可选，作为备用方案）
OPENAI_API_KEY=your_openai_api_key

# 火山引擎 ASR 配置（主要方案）
VOLC_APP_ID=your_volc_app_id
VOLC_ACCESS_TOKEN=your_volc_access_token
VOLC_SECRET_KEY=your_volc_secret_key

# 文件大小限制（MB）
MAX_FILE_SIZE_MB=20
```

### 运行测试

```bash
pytest -q
```

### 启动机器人

```bash
python -m app.main
```

## 使用指南

### Bot 命令

| 命令 | 说明 |
|------|------|
| `/start` | 显示当前语言模式和可用命令 |
| `/auto` | 自动语言检测模式 |
| `/en` | 英语优先模式 |
| `/zh` | 普通话优先模式 |
| `/yue` | 粤语优先模式 |

### 使用方法

1. 在 Telegram 中搜索你的 Bot 并开始对话
2. 发送 `/start` 查看欢迎信息
3. 直接发送语音消息或音频文件
4. Bot 会引用回复转录结果

## 项目结构

```
tg-voice-transcription-bot/
├── app/
│   ├── bot/              # Telegram 机器人逻辑
│   │   ├── audio_app.py  # 核心业务逻辑
│   │   ├── handlers.py   # 消息处理器
│   │   ├── responses.py  # 回复模板
│   │   └── state.py      # 用户语言状态
│   ├── services/         # 服务层
│   │   ├── volc_asr.py   # 火山引擎 ASR
│   │   ├── telegram_file.py  # 文件下载
│   │   └── language_hint.py  # 语言模式
│   ├── utils/            # 工具类
│   └── config.py         # 配置管理
├── tests/                # 单元测试
├── docs/                 # 设计文档
├── requirements.txt      # 依赖
└── README.md             # 项目说明
```

## 技术栈

- **Bot 框架**: [aiogram](https://docs.aiogram.dev/) 3.x
- **ASR 服务**: 火山引擎语音识别（Volcengine ASR）
- **配置管理**: Pydantic Settings
- **测试**: pytest + pytest-asyncio

## 设计文档

查看详细设计：[docs/superpowers/specs/2026-04-29-tg-stt-bot-design.md](docs/superpowers/specs/2026-04-29-tg-stt-bot-design.md)

## 注意事项

- ⚠️ `.env` 文件包含敏感信息，**请勿提交到 Git**
- 🔄 语言模式仅保存在内存中，重启后重置为 `auto`
- 📦 当前为个人使用设计，暂不支持多用户持久化

## 许可证

MIT License
