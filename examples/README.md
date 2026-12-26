# examples/ —— 接入示例

| 目录 | 内容 | 计划周 | 备注 |
|---|---|---|---|
| `mcp_client/` | 最小 MCP 客户端调用示例（stdio + HTTP），演示 `memory_add` / `memory_search` / `memory_forget` / `memory_explain` | W9 | 可先用 MCP Inspector；再补 Python 客户端 demo |
| `langgraph_agent/` | LangGraph 示例：一个跨会话的小 Agent，用 MemTrace 作为长期记忆后端（工具调用或 store 形式） | W9 | Should（S1），已排进计划 |

## 约定

- 示例不依赖生产代码里的私有函数，只通过 REST / MCP 公开接口调用。
- 每个示例配 `README.md`：前置条件（服务已起、.env 配置）、运行命令、期望输出、演示脚本（录视频用）。
- 示例里不写真实 API Key；用 `.env`。
