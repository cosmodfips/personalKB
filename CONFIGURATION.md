# 配置指南

本项目使用环境变量进行配置。您可以在项目根目录下创建一个 `.env` 文件来设置这些变量。
请参考 `.env.example` 文件作为模板。

## 核心设置 (Core Settings)

| 变量名 (Variable) | 描述 (Description) | 默认值 (Default) | 是否必须 (Required) |
|----------|-------------|---------|----------|
| `PROJECT_NAME` | 应用程序名称 | "Personal KB Agent" | 否 |
| `API_V1_STR` | API 版本前缀 | "/api/v1" | 否 |
| `SECRET_KEY` | 安全密钥 (建议设置以增强安全性) | - | **是** |
| `DEBUG` | 启用调试模式 | False | 否 |

## LLM 与 嵌入模型 (SiliconFlow / Ollama)

支持使用云端 API (如 SiliconFlow) 或本地 Ollama 模型。
相关代码位置：[`app/config.py`](app/config.py) 中的 `Settings` 类。

| 变量名 (Variable) | 描述 (Description) | 默认值 (Default) | 备注 (Notes) |
|----------|-------------|---------|----------|
| `SILICONFLOW_API_KEY` | API 密钥 | - | 使用 Ollama 时填 "ollama" 即可 |
| `SILICONFLOW_BASE_URL` | API 基础 URL | "https://api.siliconflow.cn/v1/" | Ollama 默认为 `http://localhost:11434/v1/` |
| `EMBEDDING_MODEL` | 嵌入模型 ID | "BAAI/bge-m3" | Ollama 示例: "nomic-embed-text" |
| `CHAT_MODEL` | 对话生成模型 ID | "Qwen/Qwen3-8B" | Ollama 示例: "llama3", "mistral" |

### 🏠 如何配置本地 Ollama 模型

如果您希望使用本地运行的 Ollama 模型，请在 `.env` 文件中进行如下修改：

```ini
# --- 使用本地 Ollama 配置示例 ---

# 1. 设置 Base URL 为 Ollama 的地址
SILICONFLOW_BASE_URL="http://localhost:11434/v1/"

# 2. API Key 可以设为任意非空字符串
SILICONFLOW_API_KEY="ollama"

# 3. 设置您的本地模型名称 (需先在 ollama run 过)
CHAT_MODEL="llama3"
EMBEDDING_MODEL="nomic-embed-text"
```

> **注意**: 更改模型后，建议清空向量数据库 (`data/chroma_db`) 重新进行向量化，因为不同模型的 Embedding 维度可能不同。

## 性能与系统 (Performance & System)

| 变量名 (Variable) | 描述 (Description) | 默认值 (Default) | 是否必须 (Required) |
|----------|-------------|---------|----------|
| `MAX_CONCURRENT_TASKS` | 最大并发后台任务数 | 1 | 否 |
| `ENABLE_HEADLESS_BROWSER` | 启用无头浏览器 (Playwright/Selenium，如已实现) | False | 否 |
| `BACKEND_CORS_ORIGINS` | CORS 允许的来源 (JSON 列表) | ["http://localhost:8999"] | 否 |

## 路径设置 (内部)

以下路径是相对于项目根目录计算的，通常不需要通过环境变量更改，逻辑位于 `app/config.py` 中。

- `DATA_DIR`: `Project/data`
- `DB_PATH`: `Project/data/kb.sqlite`
- `VECTOR_DB_PATH`: `Project/data/chroma_db`
