# Configuration Guide

This project uses environment variables for configuration. You can set these in a `.env` file in the project root.
Refer to `.env.example` for a template.

## Core Settings

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `PROJECT_NAME` | Name of the application | "Personal KB Agent" | No |
| `API_V1_STR` | API version prefix | "/api/v1" | No |
| `SECRET_KEY` | Secret key for security (currently unused for auth but good practice) | - | **Yes** |
| `DEBUG` | Enable debug mode | False | No |

## LLM & Embedding (SiliconFlow)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `SILICONFLOW_API_KEY` | API Key for SiliconFlow | - | **Yes** |
| `SILICONFLOW_BASE_URL` | Base URL for API | "https://api.siliconflow.cn/v1/" | No |
| `EMBEDDING_MODEL` | Model ID for embeddings | "BAAI/bge-m3" | No |
| `CHAT_MODEL` | Model ID for chat generation | "Qwen/Qwen3-8B" | No |

## Performance & System

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `MAX_CONCURRENT_TASKS` | Max concurrent background tasks | 1 | No |
| `ENABLE_HEADLESS_BROWSER` | Enable Playwright/Selenium (if implemented) | False | No |
| `BACKEND_CORS_ORIGINS` | CORS allowed origins (JSON list) | ["http://localhost:8999"] | No |

## Paths (Internal)

These are calculated relative to the project root and usually do not need to be changed via env vars, but the logic is in `app/config.py`.

- `DATA_DIR`: `Project/data`
- `DB_PATH`: `Project/data/kb.sqlite`
- `VECTOR_DB_PATH`: `Project/data/chroma_db`
