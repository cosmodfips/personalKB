import os
import sys
import asyncio
import logging
from typing import List, Optional
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Ensure the app module can be imported
sys.path.append(os.getcwd())

# Explicitly load .env file from the project root
# This is crucial because when run as an MCP tool, the CWD might vary,
# or Pydantic might miss the file if partial env vars are passed.
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env_path = os.path.join(project_root, ".env")
load_dotenv(env_path)

from app.services.vector_store import vector_store

# Configure logging - MUST log to stderr in Stdio mode to avoid breaking the protocol
logging.basicConfig(level=logging.INFO, stream=sys.stderr)
logger = logging.getLogger("mcp_server")

# Initialize FastMCP Server
# "kb-agent" is the name of the server
mcp = FastMCP("kb-agent")

@mcp.tool()
async def search_knowledge_base(query: str, limit: int = 5) -> str:
    """
    Search the Personal Knowledge Base for relevant information.
    
    Args:
        query: The search query string (e.g., "What is RAG?").
        limit: The maximum number of results to return (default: 5).
        
    Returns:
        A string containing the relevant document chunks found in the knowledge base.
    """
    logger.info(f"MCP Search Request: {query} (limit={limit})")
    
    try:
        # Use the existing vector_store service
        # Note: vector_store.query is synchronous in current implementation, 
        # but FastMCP handles sync functions automatically in a thread pool if needed.
        # However, it's better to keep it non-blocking if possible.
        # Since vector_store.query uses ChromaDB which might be blocking, 
        # wrapping it might be safer, but FastMCP does this for us.
        
        results = vector_store.query(query, n_results=limit)
        
        if not results:
            return "No relevant information found in the knowledge base."
            
        # Format the results
        formatted_results = []
        for i, text in enumerate(results):
            formatted_results.append(f"--- Result {i+1} ---\n{text}\n")
            
        return "\n".join(formatted_results)
        
    except Exception as e:
        logger.error(f"Search failed: {e}")
        return f"Error searching knowledge base: {str(e)}"

if __name__ == "__main__":
    # Default to Stdio mode for local use (Claude Desktop, Cursor, etc.)
    # This keeps the connection local and secure.
    print("🚀 Starting MCP Server (Stdio Mode)...", file=sys.stderr)
    mcp.run()

    # --- Configuration for Remote Access (SSE Mode) ---
    # If you need to expose this server to external tools or web-based Agents,
    # you can switch to SSE mode.
    # 
    # To run in SSE mode:
    # 1. Install uvicorn: pip install uvicorn
    # 2. Change the run command to:
    #    mcp.run(transport="sse") 
    #    OR use command line: uvicorn app.mcp_server:mcp.sse_app --port 8001
    # 
    # Security Warning:
    # Exposing this to the network allows anyone with access to the port to query your KB.
    # Please ensure you have proper firewall rules or authentication if deploying remotely.
