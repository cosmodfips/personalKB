# Personal Knowledge Base Agent (KB Agent)

Build your second brain with local AI. Capture web content, store it in a vector database, and chat with your knowledge base using RAG technology.

## 🚀 Features

*   **Web Clipper**: Browser extension to save articles and blogs.
*   **Vector Memory**: Semantic search powered by ChromaDB.
*   **RAG Chat**: Intelligent Q&A grounded in your data.
*   **MCP Support**: Connect your knowledge base directly to Claude Desktop or Cursor.
*   **Docker Ready**: Easy deployment with Docker Compose.

## 📦 Installation

### Prerequisites
*   Python 3.10+
*   Chrome Browser (for extension)

### 1. Setup Environment
```bash
# Clone the repo
git clone <repo-url>
cd Project

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install mcp  # For MCP support
```

### 2. Configuration
Create a `.env` file in the `Project` directory:
```ini
SILICONFLOW_API_KEY=your_api_key_here
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1/
EMBEDDING_MODEL=BAAI/bge-m3
CHAT_MODEL=Qwen/Qwen3-8B
```

### 3. Run Locally
```bash
python -m uvicorn app.main:app --reload
```
Access the dashboard at `http://localhost:8000/`.

## 🐳 Docker Deployment

```bash
# Set API Key
export SILICONFLOW_API_KEY="your_key"

# Start services
docker-compose up -d
```

## 🤖 MCP Integration (Claude Desktop / Cursor)

You can connect this Knowledge Base to Claude Desktop or Cursor as a local tool.

### Claude Desktop Configuration
Edit `%APPDATA%\Claude\claude_desktop_config.json` (Windows) or `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac):

```json
{
  "mcpServers": {
    "kb-agent": {
      "command": "path/to/your/python",
      "args": [
        "path/to/Project/app/mcp_server.py"
      ],
      "env": {
        "SILICONFLOW_API_KEY": "your_api_key",
        "PYTHONPATH": "path/to/Project"
      }
    }
  }
}
```
*Note: Replace paths with absolute paths to your python executable and project directory.*

### Remote Access (SSE Mode)
To expose the MCP server for remote access (e.g., public web):
1.  Modify `app/mcp_server.py` to use `mcp.run(transport="sse")`.
2.  Run with Uvicorn: `uvicorn app.mcp_server:mcp.sse_app --port 8001`.
3.  **Warning**: This exposes your data. Ensure you implement authentication.
