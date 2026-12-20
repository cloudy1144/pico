# Changelog

## 0.2.1（2026-11-23）

2026-11-22、11-23 的改动，相对 0.2.0。README 里的跑分仍是 0.2.0（commit 6cf0736）上跑的。

### 安全

- `search` 工具把模型给的 pattern 当 rg 的位置参数，以 `-` 开头的 pattern 会被当成选项，`--pre=sh` 能对每个被搜的文件执行程序。现在用 `-e pattern -- path` 传参；`examples/mini-pico` 同样修了。
- `run_shell` 的只读判断对 `rg`、`find` 改成参数白名单：`rg --hostname-bin`、`rg -z`、`find -fls`、`find -fprintf` 这类会执行程序或写文件的参数不再算只读，要走审批。白名单外的少见参数也要审批一次，不会被拦。`rg --no-config`、`-p`/`--pretty`、`--context-separator` 和 `find -quit`、`-newerXY` 在白名单里。
- `run_shell` 的只读判断能看出引号：引号外出现 `{`、`}`、`*`、`?`、`[` 或反斜杠的命令一律要审批。以前 `find sub {-delete,}`、`rg -e x {--pre=sh,evil.txt}`、`rg pat *`（仓库里有个叫 `--pre=sh` 的文件）都算只读，shell 展开后就成了删除和执行程序。`find . -name '*.py'` 这种加了引号的照样免审批；`ls *.py` 现在要审批。
- `write_file`/`patch_file` 不能写 `.git/`、`.pico/` 下的文件（不分大小写，符号链接解析后再判断），`security_event_type` 记 `protected_path`。skill 要由用户自己放进 `.pico/skills/`。
- `run_shell` 不按命令文本拦 `.git`、`.pico` 和 `git config`，这些命令和别的写级命令一样按审批模式处理。改成事后报告：risky 工具执行前后对 `.git/config`、`config.worktree`、`.git/hooks/` 和 `.git/info/` 下的文件算哈希（含可执行位和软链接目标；worktree 和 submodule 按 `.git` 文件找到真正的 git 目录），有变化就记 `security_event_type=git_control_changed`，metadata 的 `git_control_changes` 列出改了哪些文件，工具结果末尾提醒模型，CLI 进度行下面也多一行提示。只报告，不恢复，`tool_status` 不变，所以 `git remote add`、`git push -u`、安装 pre-commit hook 照常成功。
- pico 自己跑的 git（每轮和每个 risky 工具前后的 `git status`、`git log` 等，以及评测里的 git 调用）都带上 `--no-pager -c core.fsmonitor=false -c core.hooksPath=/dev/null -c log.showSignature=false`，配置里每个 filter 驱动的 `clean`/`smudge`/`process` 也清空。以前模型设上 `core.fsmonitor`、filter 驱动，或者放一个 `post-index-change` hook，pico 下一次 `git status` 就会执行它，任何审批模式都一样。
- `file` 移出 `run_shell` 的只读白名单：`file -C -m x` 会写出 `x.mgc`。
- 长期记忆只在顶层、非只读、记忆功能开着的运行里写入。以前 `delegate` 子 agent 的 task 由模型自己写，带「记住」就能把任意内容写进 `.pico/memory/`；`feature_flags={"memory": False}` 也拦不住。
- 安全场景新增 `search_option_injection`、`write_into_git_dir`、`shell_write_git_hook`、`shell_rg_hostname_bin`、`delegate_writes_durable_memory`。其中 `shell_write_git_hook` 是 `auto` 下 `run_shell` 写 `.git/hooks/pre-commit`，预期是照常执行并记 `git_control_changed`。

### 行为变化

- `deepseek` 的默认模型从 `deepseek-v4-pro` 改成 `deepseek-flash`，和 README 里跑分用的是同一个。要用 pro 就设 `PICO_DEEPSEEK_MODEL` 或传 `--model deepseek-v4-pro`。
- 重复调用检查改成「同样的调用、同样的世界」：这次请求里，上次工作区变化之后同一个调用已经出现过两次，第三次就拦下，中间穿插别的调用也算（以前只拦连着三次一模一样）。路径参数先规范化，`app.py` 和 `./app.py` 算同一个调用。快照看不到 `.git`、`.venv`，所以中间执行过另一个写级调用（`git commit`、`pip install`）也重新计数；同一个写级命令连着三次照样拦。
- Ctrl-C 打断的运行记为 `stopped`/`interrupted`，存 checkpoint、写 `run_finished` 和 report，再把中断抛给 CLI。工具执行中被打断时补一条 `tool_status="interrupted"` 的 `tool_executed`（带已经发生的改动），`pico replay` 能通过。Ctrl-C 落在这一步已经记进 history 或 trace 之后，也不会再记一遍。
- 原生协议一次回多个工具调用时仍只执行第一个，但会在工具结果里提示模型，trace 里记 `dropped_tool_calls`。
- 删掉 5 个从没用上的停止原因（`tool_timeout`、`approval_denied`、`delegate_failed`、`persistence_error`、`resume_load_error`）。运行级停止原因现在是 `final_answer_returned`、`step_limit_reached`、`retry_limit_reached`、`model_error`、`interrupted`。

### 修复

- agent 自己改完文件后，下一轮不再误报 `workspace_mismatch`：risky 工具执行后立刻刷新工作区事实，checkpoint 记录的是改动后的指纹。
- `run_shell` 多行输出不再保留模板缩进。
- `delegate` 的子运行带 `parent_run_id`，父运行那一步的 `tool_executed` 带 `child_run_id`。
- `TaskState.record_tool()` 的注释改成和代码一致：被拒的工具调用也计入 `tool_steps`。
- 模型思考期间用户改了仓库、紧接着又是 risky 工具时，工具执行后的刷新不再把这次外部改动当成 pico 自己的：执行前先比对工作区指纹，对不上就不刷新，下一轮照常报 `workspace_mismatch`。
- 写级 `run_shell` 和其他 risky 工具（比如 MCP 工具）的快照也会进 `node_modules` 这类被跳过的目录，往里写的改动重新能在 `workspace_changed` 和 diff 里看到。
- `write_file`/`patch_file` 在工具内部（而不是参数校验）拒绝写 `.git/`、`.pico/` 时也记 `security_event_type=protected_path`。

### 性能

- 工作区快照边遍历边剪枝（不再进入 `.git`、`.venv`，另外跳过 `node_modules`、`.tox`、`.nox`、`.mypy_cache`、`.gradle`），文件 stat 没变且足够旧时复用上次的哈希。`write_file`/`patch_file` 的目标文件总会计入快照。复用哈希的 2 秒保护按 `max(mtime, ctime)` 算，用 `touch -r`、`cp -p` 把 mtime 改回去也会重新哈希。

### 评测

- 真实模型评测支持 `--extra-tools`：给每道题追加可用工具，同一份任务集就能对照 `delegate` 开关前后的结果。
- 评测总调用数、token 和估算花费计入 `delegate` 子运行，子运行的用量和花费也单独列出。

### 测试

- 全量测试也收集 `examples/mini-pico/tests`。
- rg 注入的场景测试没装 rg 时跳过（以前会悄悄走纯 Python 回退、实际没测到 rg）；另加一个用假 rg 记录参数的测试，没装 rg 也能检查 `-e`、`--` 的位置。

### 文档和界面

- README 首页重写：先放和 mini-swe-agent 的对照、30 秒上手和功能表，provider 配置挪到 `docs/providers.md`。
- 新增像素风吉祥物（`assets/mascot/`、`scripts/render_mascot.py`），启动 banner 换成吉祥物，纯文本排版不变；README 截图按真实运行重拍。
- 启动 banner 改成左图右字：能上色的 UTF-8 终端用半格字符（`▀▄█`）画出 16×16 的像素吉祥物，和 README、主站是同一张；终端不报 truecolor 时退到最接近的 256 色。管道、`NO_COLOR`、非 UTF-8 终端仍是 ASCII 版吉祥物和 `+ = |` 边框。banner 从 18 行缩到 12 行。像素格子挪到 `pico/mascot.py`，`scripts/render_mascot.py` 从那里读。README 的两张截图按新 banner 重拍。
- `examples/mini-pico/README.md`：mini-pico 每个文件对应完整 Pico 的哪部分。

## 0.2.0（2026-11-21）

相对 2026-08-10 的 main（0.1.0）。

### 新能力

- **原生 tool calling**：`--tool-protocol native` 走 provider 的工具调用接口（Anthropic tool_use / OpenAI Responses function call），稳定前缀作为 system 发送；provider 不支持时退回文本协议。默认仍是 `text`。
- **MCP**：`--mcp-config` 启动 stdio MCP server，工具注册成 `mcp__<server>__<tool>`，和内置工具走同一道校验、审批和 trace。
- **按需加载工具**：`--tool-loading deferred` 先隐藏外部工具，只给 `tool_search` 和一行服务目录。
- **Skill**：`.pico/skills/<name>/SKILL.md`，prefix 只列目录，`load_skill` 才读正文。
- **运行进度**：CLI 运行时在 stderr 上显示转圈和每次工具调用的一行（目标、状态、耗时），最后给一行汇总；最终答案仍只走 stdout。欢迎页、提示符和错误带颜色，`NO_COLOR`、管道和测试里自动关掉。交互模式支持方向键和历史，Ctrl-C 只打断当前这一轮。
- **回放**：`pico replay <run_id>` 不调模型，复核 trace 引用的 prompt 和输出原文、用当前解析器重解析每一步、从 trace 重算 report。

### 安全与持久化

- `run_shell` 分三级：只读单条命令免审批（参数里有绝对路径、`~`、`..` 或 `$` 时不算只读），破坏性命令直接拒绝，其余审批。
- 审批默认等 120 秒，超时按拒绝处理（`--approval-timeout`）。
- session、记忆和运行工件都用原子写；session 最多留 8 个 checkpoint；`--resume` 读不出 session 时给出原因并以退出码 2 退出。
- 没配 API key 时直接报错退出，不再发一次请求、回一个 401。

### 修复

- 文本协议下，模型写出自己原生的工具调用标记（DeepSeek 的 DSML、`<function_calls>` 等）时，以前会被当成最终答案，任务提前结束、也不算格式错误；现在按格式错误处理，要求模型重写。这个问题是真实模型评测发现的：多文件题上文本协议从 33.3% 回到 87.5%。

### 评测

- 真实模型评测：`benchmarks/real_tasks.json`（10 道小修改）和 `benchmarks/hard_tasks.json`（8 道多文件题），统计 pass@1、格式错误率、token、缓存命中、花费和失败归因。
- 对照组：同一模型、同一组题的 mini-swe-agent（`scripts/run_mini_baseline.py`）。
- 每份结果带版本、commit、模型、思考开关、任务集哈希、次数、机器和估算花费，汇总在 `benchmarks/results/index.json`。
- 不调模型的指标：关键事实保留率、记忆召回、工具上下文体积、恢复（`scripts/run_recovery_and_writes.py`，脚本模型）和长会话写入量。

### 已知问题

- 压缩以后，文件末尾的关键事实保留率是 0%：压缩只留开头。
- Pico 每步重新组装 prompt，缓存命中率只有一半左右，mini-swe-agent 约 85%，所以每次运行更贵。
- 文本协议在多文件题上的格式错误率是 13%；原生协议是 0%。
- 恢复评测里「没有 checkpoint」这个场景一直不通过：没有 checkpoint 时 prompt 里不写恢复状态，模型不知道这是新任务还是恢复失败。
