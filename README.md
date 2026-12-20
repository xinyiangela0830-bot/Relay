# Relay

A local Python dashboard for routing text prompts to Codex CLI and Kimi Code CLI.

在一个输入框里提交任务。发送前可以查看或更换接收方，先返回的回答会先显示。

| 模式 | 工作方式 |
| --- | --- |
| 自动 | 根据关键词和文本长度在本机选择服务，用户可手动改选 |
| Codex / Kimi Code | 仅调用指定的命令行客户端 |
| 双模型汇总 | 两端各回答一次，再由 Codex 对照原任务合并。若一端失败，保留另一端的结果 |

## 阅读与任务历史

- 在左侧 Recents 按标题搜索、切换任务。点击「新对话」可以在等待结果时继续提问。手机上点 ☰ 展开侧栏。
- 默认排版标题、强调、引用、列表、表格和代码块。可切换查看或复制 Markdown 原文。底部输入框始终可见。Enter 发送，Shift + Enter 换行。回答生成期间可编辑下一条，完成后再发。页面内切换对话保留草稿，刷新会丢失未发送的内容。
- 追问自动附带本对话最近最多 12 轮的上下文，长内容会截断。双模型优先引用综合结论。切换模型也会转发这些上下文，请在发送前查看接收方。要隔离上下文请新建对话。旧版任务可以直接续聊。
- 新任务和回答保存在本机用户目录的 `.relay/history.sqlite3`，未加密。旧版未保存的记录无法自动恢复。已结束的任务可以逐条删除。客户端可能单独记录日志。请勿分享数据库。
- 浏览器使用内嵌的 Marked 15.0.12 和 DOMPurify 3.5.1 渲染文本，无需 CDN。第三方许可见「安装与本机存储」。

## Windows 11 快速开始

使用 Python 3.9+，无需安装 Python 第三方包。按官方指南安装 [Codex CLI](https://github.com/openai/codex) 和 [Kimi Code CLI](https://www.kimi.com/code/docs/kimi-code-cli/guides/getting-started.html) 的独立版本。Kimi Code 在 Windows 上还需要 [Git for Windows](https://git-scm.com/download/win)。

在新 PowerShell 窗口中检查安装并登录。请确认账户权限和计费方式。

```powershell
codex --version
kimi --version
codex login
kimi login
```

在项目目录运行以下命令。

```powershell
python Relay.py
```

浏览器会打开本地页面。如未打开，请访问终端打印的 127.0.0.1 地址。先分别选中两个客户端，发送“只回复 OK”测试。要停止服务，在终端按 Ctrl+C。

## 数据与限制

- 本地页面仅监听回环地址。推理需要联网，会使用相应账户的额度。双模型模式会将原文发给双方，并把两份回答交给 Codex。
- 当前只支持文本，每次最多 16,000 个 UTF-16 代码单元。可关闭或刷新网页，任务执行时需保持 Python 服务运行。客户端可能另存日志，Kimi 的输入会出现在进程参数中。请勿输入密钥、私人档案或未脱敏材料。
- 每次调用超时 15 分钟。Kimi 的自定义配置禁用工具，Codex 使用只读模式。请仅处理可信任务，不要将本地端口公开到互联网。
- 页面显示“已检测到”仅说明找到可执行文件。登录是否有效需要实际调用验证。
- 自动分配采用规则，未读取桌面应用中的聊天记录。网页端功能和会员权益可能与命令行不同。

## 离线测试

运行 `python -m unittest -v`，用模拟回答验证分配后的调用流程，无需登录或消耗额度。
