# Chrome 操控说明 — 你的 Chrome（带登录态）

> 这份文档解释：AI 是如何操控你日常使用的 Chrome 的。

## 原理概览

```
你 (VS Code) ──→ AI ──→ Playwright CDP ──→ 你的 Chrome (:9223)
                              ↑
                    直连 Chrome 调试端口
                    不经过 MCP、不经过 CCR、不经过 DeepSeek
```

**关键**：这是 Chrome 自带的调试协议，不是 AI 专利。你的 Chrome 是服务器，AI 是客户端。

## 为什么能操控我的 Chrome？

Chrome 有一个内置功能叫 **Chrome DevTools Protocol (CDP)**，F12 开发者工具就是用它实现的。开启 `--remote-debugging-port` 后，外部程序也能通过 HTTP/WebSocket 连上来调 CDP。

```
Chrome 自带的调试端口 (:9223)
    ↓
本地程序（AI）通过 HTTP 发指令
    ↓
Chrome 执行 → 返回结果
```

## 为什么之前不行？

**Chrome 的安全策略**（2025年3月，Chrome 136+）：
> 默认用户目录禁止开调试端口，防止攻击者窃取 cookie。

解决办法：把你的 profile 复制到独立目录（`~\.chrome-debug-profile`），用这个副本开端口。原始 profile 不动。

## 技术路线对比

| | 这条路线（CDP） | MCP 路线（`ccr code`） |
|---|---|---|
| **用途** | 打开页面、导航、JS操作 | 截图分析、控制台诊断、AI看图判断 |
| **走什么** | Node.js + Playwright → Chrome CDP | DeepSeek AI → CCR → MCP → Chrome |
| **速度** | 1-5 秒 | 30-60 秒 |
| **依赖** | 只有 Chrome，不需要 AI | 需要 DeepSeek API + CCR + MCP 全链 |
| **能干什么** | 确定性操作（打开网页、导航、读变量、点按钮） | 需要AI判断的（看图、读log、诊断问题） |

## 当前架构

```
┌──────────────────────────────────────┐
│  两个 Chrome 实例（端口不同）          │
│                                      │
│  :9223 — 你的 Chrome                 │
│  ┌──────────────────────────────┐    │
│  │ 登录态 ✅ 调试端口 9223       │    │
│  │ profile 复制到               │    │
│  │ ~\.chrome-debug-profile      │    │
│  └──────────────────────────────┘    │
│                                      │
│  :9222 — AI 的 Chrome                │
│  ┌──────────────────────────────┐    │
│  │ 无登录态 调试端口 9222       │    │
│  │ 独立 profile                  │    │
│  │ ~\.chrome-mcp-profile        │    │
│  └──────────────────────────────┘    │
└──────────────────────────────────────┘
```

## 常用操作的实现方式

| 你想做的 | 具体实现 |
|---------|---------|
| 打开你的 Chrome | `start chrome --remote-debugging-port=9223 --user-data-dir=C:\Users\...\.chrome-debug-profile --profile-directory="Profile 11" "URL"` |
| 跳转到新网站 | Playwright `page.goto('URL')` 连 CDP `:9223` |
| 打开新标签页 | Playwright `context.newPage()` 连 CDP `:9223` |
| 在页面执行 JS | Playwright `page.evaluate('JS代码')` |
| 读控制台 / 截图 | 走 MCP 路线（`ccr code`），不走 CDP 直连 |

## 数据安全

| 原始 profile | 副本 profile |
|-------------|-------------|
| `C:\Users\...\Google\Chrome\User Data` | `C:\Users\...\.chrome-debug-profile` |
| 不动它，日常用 | 调试用，AI 连这个 |
| 没有调试端口 | 有调试端口 :9223 |

- 两个 profile 独立，互不影响
- AI 只能通过 `127.0.0.1:9223` 访问副本，不能访问原始数据
- 调试端口只监听本机，外部网络连不上
- 不信任本机环境时不要开调试端口
