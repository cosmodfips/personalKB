# Personal KB Agent (个人知识库代理)

这是一个基于 RAG (检索增强生成) 的本地个人知识库 Agent。它允许你通过浏览器插件一键剪藏网页，自动进行向量化处理，并通过聊天界面或 IDE (如 Trae) 与你的知识库进行对话。

## ✨ 主要功能

- **网页剪藏**: Chrome 插件一键保存网页内容，自动去除广告杂质。
- **RAG 检索**: 使用 BAAI/bge-m3 模型进行语义检索，Qwen 大模型生成回答。
- **本地优先**: 数据存储在本地 SQLite 和 ChromaDB 中，安全可控。
- **IDE 集成**: 支持 MCP (Model Context Protocol)，可在 Trae 等编辑器中直接调用知识库。
- **可视化管理**: 提供 Web Dashboard 管理任务和查看对话历史。

---

## 🚀 快速开始

### 1. 环境准备

确保已安装 Python 3.10+。

```bash
# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境

复制配置文件模板并修改：

```bash
cp .env.example .env
```

打开 `.env` 文件，填入必要的配置（主要是 SiliconFlow API Key）：

```ini
SILICONFLOW_API_KEY="sk-your-api-key-here"
```

### 3. 启动服务

**方式一：使用脚本 (推荐)**
双击运行项目根目录下的 `start_server.bat`。

**方式二：命令行启动**
```bash
python -m uvicorn app.main:app --reload --port 8000
```

启动成功后访问：
- **Dashboard**: [http://localhost:8000/dashboard](http://localhost:8000/dashboard)
- **API 文档**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 🧩 安装 Chrome 剪藏插件

本项目包含一个 Chrome 浏览器插件，用于将当前网页保存到知识库。

1. 打开 Chrome 浏览器，在地址栏输入 `chrome://extensions/` 并回车。
2. 打开右上角的 **"开发者模式" (Developer mode)** 开关。
3. 点击左上角的 **"加载已解压的扩展程序" (Load unpacked)**。
4. 选择本项目目录下的 `extension` 文件夹。
5. 安装完成后，将插件固定在浏览器工具栏。

**使用方法**：
浏览任意网页时，点击插件图标，点击 "Save to Knowledge Base" 即可。

---

## 🤖 在 Trae 中使用知识库 (MCP 集成)

本程序实现了 MCP (Model Context Protocol) 服务，可以让 Trae 编辑器直接读取你的知识库。

### 配置步骤

1. 确保已安装 `uv` (推荐) 或直接使用系统 python。
2. 打开 Trae 设置 -> **MCP Servers**。
3. 点击 **Add Server**，配置如下：

   - **Name**: `Personal KB` (或任意名称)
   - **Type**: `stdio`
   - **Command**: `python` (或你的 python 绝对路径)
   - **Args**:
     - `..\Project\app\mcp_server.py` (请修改为你的实际绝对路径)

4. 保存后，确保状态显示为 **Connected**。

### 使用方法

在 Trae 的聊天窗口中，你可以直接问：
> "帮我搜索知识库里关于 RAG 的内容"
> "总结一下我最近保存的关于 Docker 的文章"

Trae 会自动调用 `search_knowledge_base` 工具从你的本地数据库中检索信息。

---

## 🖥️ Windows 后台长期运行

如果你希望服务在后台长期运行，并在开机时自动启动，可以使用以下简单方法：

### 方法一：放入"启动"文件夹 (最简单)

1. 右键点击 `start_server.bat`，选择 **"发送到" -> "桌面快捷方式"**。
2. 按 `Win + R`，输入 `shell:startup` 并回车，打开系统的启动文件夹。
3. 将桌面上生成的快捷方式拖入这个文件夹中。
4. (可选) 右键点击快捷方式 -> 属性 -> 运行方式选为 **"最小化"**，这样开机启动时窗口会最小化到任务栏。

### 方法二：使用任务计划程序 (无窗口运行)

1. 按 `Win + R`，输入 `taskschd.msc` 打开任务计划程序。
2. 点击右侧 **"创建基本任务"**。
3. 名称填写 "KB Agent Service"，触发器选择 **"计算机启动时"**。
4. 操作选择 **"启动程序"**。
5. 程序或脚本选择你的 `start_server.bat` 路径。
6. 完成后，双击该任务，在 **"常规"** 选项卡中勾选 **"不管用户是否登录都要运行"** 和 **"使用最高权限运行"**，这样可以实现完全后台静默运行。

---

## 🛠️ 高级配置

详见 [CONFIGURATION.md](CONFIGURATION.md) 了解所有可配置的环境变量。
