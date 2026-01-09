# MCP (Model Context Protocol) 集成可行性分析报告

## 1. 现状回顾 (Current Status)

目前项目 **Personal KB Agent** 已经实现了以下核心能力：
1.  **数据采集 (Ingestion)**: 通过 API 或浏览器插件收集网页内容。
2.  **向量化存储 (Vector Memory)**: 使用 ChromaDB 存储文本 Embedding。
3.  **语义检索 (Retrieval)**: 能够通过自然语言查询相关文档片段。
4.  **RAG 问答 (Generation)**: 结合 LLM 生成基于知识库的回答。

**当前缺失能力**:
*   **标准化对外接口**: 虽然有 REST API，但它是专有的，其他 Agent (如 Claude Desktop, Cursor, Trae) 无法直接"发现"并使用它。

## 2. 需求分析 (Requirement Analysis)

您的初衷是让 **其他 Agent 可以直接使用本知识库**。这正是 **MCP (Model Context Protocol)** 协议旨在解决的问题。

### 什么是 MCP?
MCP 是由 Anthropic 开源的一套标准协议，旨在统一 AI 模型与外部数据/工具的连接方式。
*   **Server (服务端)**: 提供数据或工具（即我们的 KB Agent）。
*   **Client (客户端)**: 使用工具的 AI（如 Claude Desktop, IDE AI 助手）。

### 目标场景
用户在 Claude Desktop 或 Cursor 中输入："帮我总结一下我最近保存的关于 RAG 优化的文章。"
*   **Client** 自动调用 KB Agent 的 MCP 接口 `search_knowledge_base`。
*   **KB Agent** 返回相关文档片段。
*   **Client** 生成总结。

## 3. 可行性评估 (Feasibility Assessment)

### 3.1 技术栈兼容性 ✅
*   **Python SDK**: MCP 官方提供了完善的 Python SDK (`mcp` 包)。
*   **FastAPI 集成**: MCP Server 可以作为独立进程运行，也可以通过 SSE (Server-Sent Events) 集成到现有的 FastAPI 服务中。
*   **依赖冲突**: MCP SDK 依赖较轻，与现有 `requirements.txt` 无冲突。

### 3.2 实现难度 🟢 (低)
我们需要实现一个 MCP Server，暴露以下工具：
1.  `search(query: str, limit: int)`: 语义检索。
2.  `add_note(content: str)`: 快速记录笔记（可选）。

代码量预估：**约 100-150 行 Python 代码**。

### 3.3 架构调整建议
我们不需要重写现有代码，只需新增一个适配层 (Adapter)。

```mermaid
graph LR
    Client[外部 Agent (Claude/Cursor)] --MCP Protocol (Stdio/SSE)--> MCPServer[MCP Adapter]
    MCPServer --调用内部函数--> VectorDB[(ChromaDB)]
    MCPServer --调用内部函数--> SQLDB[(SQLite)]
```

## 4. 实施方案 (Implementation Plan)

### 方案 A: 独立 MCP 服务 (推荐用于本地 IDE/Claude Desktop)
创建一个独立的脚本 `mcp_server.py`，通过 Stdio (标准输入输出) 通信。这是目前最主流的本地集成方式。

**优点**:
*   配置简单（只需在 Claude Desktop 配置文件中添加一行命令）。
*   零网络开销。

**缺点**:
*   仅限本地运行的 Agent 使用。

### 方案 B: 基于 SSE 的远程服务
在 `app/main.py` 中挂载 MCP SSE 端点。

**优点**:
*   支持远程调用。
**缺点**:
*   目前 Client 端对 SSE 的支持不如 Stdio 普及。

## 5. 结论 (Conclusion)

**可行性: 极高**

我们完全可以在当前项目中添加 MCP 支持，将其转化为一个标准的 "Knowledge Provider"。这将极大地提升项目的生态价值，使其从一个"孤岛工具"变成"AI 基础设施"。

### 建议下一步
1.  安装 `mcp` 依赖。
2.  编写 `app/mcp_server.py`，封装 `vector_store.query` 为 MCP Tool。
3.  在 `README.md` 中添加配置指南，教用户如何将其连接到 Claude Desktop。
