# ZZClaw

ZZClaw 是一个运行在 macOS 本机上的 FastAPI 服务，集成 DeepAgents，提供以下能力：

- 默认将当前项目目录作为代理的工作空间
- 加载本地 skills 和在线导入后缓存的 skills
- 通过 REST 接口管理 skills 与会话
- 通过 WebSocket 提供流式聊天事件
- 提供简单网页，用于查看和新增 skills，并显示流式对话结果

## Quick Start

1. 创建虚拟环境并安装依赖。
1. 当前项目直接在配置代码里初始化模型参数；如果你要改成环境变量模式，再复制 `.env.example` 为 `.env` 并按需覆盖。
1. 启动服务：

```bash
uvicorn app.main:app --port 28765
```

1. 打开浏览器访问 `http://127.0.0.1:28765`。

## Project Layout

- `app/`: FastAPI 应用代码
- `runtime/skills/local/`: 本地 skills
- `runtime/skills/remote/`: 在线 skills 缓存
- `runtime/data/`: SQLite 数据

## Notes

- 默认使用 ChatOpenAI 初始化 LLM。
- 当前默认模型配置为 `deepseek-v3.2`，兼容地址为 `https://dashscope.aliyuncs.com/compatible-mode/v1`。
- 对话上下文通过内存型 checkpointer 管理，按 `session_id` 维持；服务重启后上下文会丢失。
- 默认不启用本地 shell 执行能力。
- `runtime/skills/local/` 和 `runtime/skills/remote/` 下手工放入的 `SKILL.md` 会在列表查询或点击页面“刷新列表”后自动同步到前端。
- 当 DeepAgent 读取某个 skill 的 `SKILL.md` 时，页面会在“思考步骤”和“工具状态”区域显示命中的 skill 名称与路径。
