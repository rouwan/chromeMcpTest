# chromeMcpTest - Chrome DevTools MCP 演示项目

> **⚠️ 进入本项目的 AI 助手必须遵守以下规则。**

## 操作路由（稳定优先 > 速度优先）

不同任务走不同的通道。禁止所有操作都绕 AI 全程。

| 任务类型 | 用哪条路 | 为什么 |
|---------|---------|--------|
| 打开/关闭浏览器 | `start chrome ...` 直接启进程 | 不需要 AI，3 秒搞定 |
| 读 JS 变量、调函数 | Playwright CDP 直连 → `evaluate()` | 不需要 AI 思考，3-5 秒 |
| 点击按钮、填输入框 | Playwright CDP 直连 | 确定性操作，不需要 AI |
| 截图 + 分析视觉问题 | `ccr code` + MCP 路线 | **需要 AI 眼睛判断** |
| 读控制台 + 诊断报错 | `ccr code` + MCP 路线 | **需要 AI 阅读和推理** |
| 改代码 → 验证闭环 | `ccr code` + MCP 标准调试流程 | 多步骤需要 AI 协调 |

**判断原则**：如果答案是一个确定的值（数字、字符串、true/false），走快通道。如果答案需要"看"和"判断"，走 AI 通道。

## 项目目标

验证并演示 Chrome DevTools MCP 的端到端工作流：
**AI 写代码 → MCP 打开浏览器 → AI 看到渲染结果 → AI 发现问题 → AI 修复 → 验证**

## 启动项目

```bash
node 待办事项应用/server.js
# 访问 http://localhost:3000
```

---

## 触发词 — 以下任一短语触发完整 MCP 检查流程

用户说以下短语时，**必须**执行下方的"标准调试流程"：

- "检查页面" / "看看效果" / "看看现在长什么样"
- "帮我调试" / "这有个 bug" / "帮我修一下"
- "改完没？" / "好了吗？" / "再改改"
- **任何涉及修改 index.html / styles.css / app.js 的请求**

---

## 标准调试流程（逐步骤执行，不可跳过）

```
步骤 1: navigate_page
  → type: "url", url: "http://localhost:3000"
  → 目的：打开/刷新页面

步骤 2: list_console_messages
  → types: ["error", "warn"]
  → 目的：捕获 JS 报错
  → 决策：有 error → 读报错详情 → 定位源码 → 修复 → 回到步骤 1

步骤 3: take_screenshot
  → format: "png"
  → 目的：查看页面实际渲染效果
  → 决策：有视觉问题 → 修复 CSS/HTML → 回到步骤 1

步骤 4: (可选) take_snapshot
  → verbose: true
  → 当截图难以判断时，获取结构化 DOM 确认元素是否存在/位置是否正确

步骤 5: (可选) 交互验证
  → 用 click/fill 模拟用户操作 → 触发 JS 逻辑 → 再截图确认状态变化
  → 有交互 bug → 修复 JS → 回到步骤 1

步骤 6: 报告
  → 如果步骤 2 无 error 且步骤 3 视觉正常 → 报告"✅ 页面检查通过"
  → 否则 → 列出发现的问题 + 已修复的内容
```

---

## MCP 工具速查表

| 想做的事 | MCP 工具 | 关键参数 |
|----------|----------|----------|
| 打开/刷新页面 | `navigate_page` | `type="url", url="http://localhost:3000"` |
| 看页面长什么样 | `take_screenshot` | `format="png"` |
| 看 DOM 结构 | `take_snapshot` | `verbose=true` |
| 看控制台报错 | `list_console_messages` | `types=["error","warn"]` |
| 看特定报错详情 | `get_console_message` | `msgid="<id>"` |
| 模拟点击按钮 | `click` | `uid="<element-uid>"` |
| 模拟输入文本 | `fill` | `uid="<element-uid>", value="测试文本"` |
| 在页面执行 JS | `evaluate_script` | `function="() => document.title"` |
| 检查网络请求 | `list_network_requests` | `resourceTypes=["fetch","xhr"]` |
| 等待元素出现 | `wait_for` | `text="加载完成"` |

---

## 已知 Bug 清单（定位时参考）

本项目预埋了 6 个 bug，用于验证 MCP 闭环：

| # | 文件 | 行号 | 现象 | MCP 发现方式 |
|---|------|------|------|-------------|
| 1 | styles.css | 16 | body 缺少 `align-items: center`，卡片不能垂直居中 | `take_screenshot` → 卡片偏上 |
| 2 | styles.css | 56-62 | `.todo-item` 缺少 `transition` 属性，删除无动画 | 交互后截图对比 |
| 3 | app.js | 29 | `onclick` 绑定的是 `removTodo`（拼写错误），真实函数名是 `removeTodo` | `click` 删除按钮 → `list_console_messages` → ReferenceError |
| 4 | app.js | 35 | `renderTodos()` 调用了 `updatStats()`（拼写错误），真实函数名是 `updateStats()` | `list_console_messages` → ReferenceError |
| 5 | app.js | 50-58 | `updateStats` 函数体用 `var` 声明，且函数从未被正确调用 | 步骤 2 + `evaluate_script` 查 DOM 显示值 vs 数据长度 |
| 6 | index.html | 31 | 初始列表项是硬编码的 `removeTodo(0)`，而 JS 动态渲染后用的是 `removTodo(index)` | 混合现象：初始删除按钮行为与新增的不同 |

---

## 首次接入 MCP 验证

### 步骤 1：启动 Chrome 调试窗口

双击项目根目录的 **`启动Chrome调试.bat`**，或在终端运行：

```bash
start "" "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" ^
  --remote-debugging-port=9222 ^
  --user-data-dir="%USERPROFILE%\.chrome-mcp-profile" ^
  "http://localhost:3000"
```

> 这个 Chrome 窗口是持久进程，MCP 通过端口 9222 操控它。你不关它就一直开着。
> 关闭后 MCP 无法操控——重新双击 bat 即可。

### 步骤 2：验证 MCP 连通

在终端执行：

```bash
ccr code -p "take_screenshot" --dangerously-skip-permissions
```

如果给出截图分析结果 → MCP 正常。如果报 `chrome-devtools MCP not available` → 检查：
1. `ccr status` 是否 Running
2. `curl http://127.0.0.1:9222/json` 是否有响应
3. 全局 `~/.claude/settings.json` 中 `mcpServers.chrome-devtools` 是否配置为 `--browserUrl http://127.0.0.1:9222`

### 为什么不用 `--isolated`？

`--isolated` 会让 MCP 自己启动一个临时 Chrome，命令结束就杀掉——导致"Chrome 闪一下就没了"。改为持久 Chrome + `--browserUrl` 连接方案后，Chrome 与 MCP 命令解耦，互不干扰。

---

## 项目结构

```
chromeMcpTest/
├── CLAUDE.md               # 本文件 — AI 工作流指令
├── _kc.py                  # Chrome 精准关闭工具
├── ds_send.py              # DeepSeek 自动发送消息
├── ChromeMyDebug.bat       # 你的 Chrome（调试模式，双击启动）
├── 启动Chrome调试.bat       # AI Chrome（调试模式，双击启动）
├── 文档/                   # 项目文档
│   ├── 架构说明.md          # 架构总览 + 组件清单 + 排障指南
│   ├── MCP能力测试.md       # 四项能力测试用例
│   ├── 浏览器操作手册.md    # 常用操作 → AI 执行规范
│   └── Chrome操控说明.md    # CDP 直连原理 + 数据流向
├── 待办事项应用/            # 验证用前端项目
│   ├── index.html          # 主页面
│   ├── styles.css          # 样式
│   ├── app.js              # 前端逻辑
│   ├── server.js           # 静态文件服务器 → http://localhost:3000
│   └── test.html           # 计数器测试页面
├── 截图/                   # MCP 截图存档
├── 测试脚本.txt             # MCP 调试流程脚本
├── .claude/
│   └── settings.json       # 项目权限配置
└── node_modules/           # 依赖
```

> 启动服务器：`node 待办事项应用/server.js`

---

## 注意事项

- MCP Chrome 使用独立 profile（`--user-data-dir`），不影响日常浏览器。关闭后重新双击 `启动Chrome调试.bat` 即可恢复
- 截图和快照会消耗 token，非必要不重复。优先用 `take_snapshot`（结构化 DOM），布局问题再用 `take_screenshot`
- **不要跳过步骤 2**（控制台检查）— 即使页面"看起来正常"，JS 报错也说明有隐藏 bug
- 修复 bug 后**必须回到步骤 1**，形成闭环验证
