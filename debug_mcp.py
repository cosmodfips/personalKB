import os
import sys
import logging

# Ensure the app module can be imported
sys.path.append(os.getcwd())

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("debug_mcp")

try:
    print("1. Importing vector_store...", file=sys.stderr)
    from app.services.vector_store import vector_store
    print("   Success.", file=sys.stderr)

    print("2. Testing vector_store query...", file=sys.stderr)
    results = vector_store.query("test query", n_results=1)
    print(f"   Success. Found {len(results)} results.", file=sys.stderr)

    print("3. Importing FastMCP...", file=sys.stderr)
    from mcp.server.fastmcp import FastMCP
    print("   Success.", file=sys.stderr)

    print("✅ Environment check passed.", file=sys.stderr)

except Exception as e:
    print(f"❌ Error: {e}", file=sys.stderr)
    import traceback
    traceback.print_exc()
