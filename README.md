<div align="center">

<img src="assets/mascot/hero.png" alt="pico：一台像素小终端，屏幕就是脸，嘴是一个光标；周围是终端、审批卡、跑分柱状图、trace 纸带和 MCP 插头" width="560">

**一个读得完、测得出、查得清的本地 coding agent。**

9.8K 行 Python，零运行时依赖。和 mini-swe-agent 用同一个模型、同一组题对照跑分，输了也照写；每一步模型看到了什么都能回放。

[![python 3.10+](https://img.shields.io/badge/python-3.10%2B-1f7a5a.svg)](pyproject.toml)
[![version 0.2.1](https://img.shields.io/badge/version-0.2.1-1f7a5a.svg)](CHANGELOG.md)
[![runtime deps: 0](https://img.shields.io/badge/runtime%20deps-0-9fd8bc.svg)](pyproject.toml)
[![tests: 551](https://img.shields.io/badge/tests-551-9fd8bc.svg)](tests)
[![benchmarks: provenance](https://img.shields.io/badge/benchmarks-with%20provenance-FFB38A.svg)](benchmarks/results/index.json)

[30 秒上手](#30-秒上手) · [跑分](#跑分对照-mini-swe-agent) · [能做什么](#能做什么) · [怎么工作](#怎么工作) · [评测](#评测) · [回放](#回放) · [从 600 行读起](#从-600-行读起)

</div>

---

## 为什么是 Pico

- **读得完。** 核心 9.8K 行，没有框架，`dependencies = []`。不想一口气读完，先看 [`examples/mini-pico`](examples/mini-pico)：600 多行，默认用假模型、不要 key 就能跑，同样的 loop、工具和上下文，删掉了其余能力。
- **测得出。** 不是"感觉能用"：真实模型跑自造的小仓库任务，verifier 判 PASS/FAIL，和 [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) 同模型同题对照。每个数字都链到原始结果文件，带 commit、模型版本、任务集哈希和花费。
- **查得清。** 每次运行把模型每一步实际看到的 prompt 和原始输出存成内容寻址的 blob。`pico replay` 不调模型就能复核一次运行，改了解析器也能看出旧运行的行为变没变。

## 跑分：对照 mini-swe-agent

Pico 0.2.0，deepseek-flash，关思考，每道题 3 次，全部计入，不挑。每一行都链到原始结果，完整数据和读法见[评测](#评测)。

| 任务集 | agent | pass@1 | 每次运行花费 |
|---|---|---|---|
| 10 道小修改 | **[Pico · text 协议](benchmarks/results/coding-tasks/0.2.0-6cf0736-text.json)** | **100%（30/30）** | $0.0006 |
| 10 道小修改 | [Pico · native 协议](benchmarks/results/coding-tasks/0.2.0-6cf0736-native.json) | 100%（30/30） | $0.0008 |
| 10 道小修改 | [mini-swe-agent 2.4.5](benchmarks/results/coding-tasks/0.2.0-6cf0736-mini-swe-agent.json) | 83.3%（25/30） | $0.0006 |
| 8 道多文件题 | [Pico · native 协议](benchmarks/results/coding-tasks-hard/0.2.0-6cf0736-native.json) | 95.8%（23/24） | $0.0016 |
| 8 道多文件题 | [Pico · text 协议（默认）](benchmarks/results/coding-tasks-hard/0.2.0-6cf0736-text.json) | 87.5%（21/24） | $0.0023 |
| 8 道多文件题 | [mini-swe-agent 2.4.5](benchmarks/results/coding-tasks-hard/0.2.0-6cf0736-mini-swe-agent.json) | 95.8%（23/24） | $0.0009 |

小修改上 mini-swe-agent 的 5 次失败都是超步数。多文件题上 native 协议和它打平，默认的 text 协议低 8 个点，失败的 3 次都是改错了。

评测本身也抓到过 bug：文本协议下，模型写出自己原生的工具调用标记时，解析器把它当成了最终答案，任务第 2 步就结束了。多文件题上，文本协议修复前 33.3%，修复后 87.5%。

还没做好的也写在这里：

- 题目都是自造夹具，不是真实开源仓库里的任务。
- Pico 每步重新组装 prompt，缓存命中率在 42%–53%，mini-swe-agent 约 86%，所以多文件题上每次运行贵了将近一倍。
- 压缩只留每个文件的开头，末尾的关键事实保留率是 0%。

## 30 秒上手

需要 Python 3.10+ 和一把 DeepSeek key（也支持 OpenAI 兼容、Anthropic 兼容接口和本地 Ollama，见 [docs/providers.md](docs/providers.md)）。

```bash
uv sync
```

```bash
cp .env.example .env   # 填上 PICO_DEEPSEEK_API_KEY
```

```bash
uv run pico "inspect the test failures and propose a fix"
```

不带参数就是交互模式；`--cwd /path/to/repo` 换工作目录；`--resume` 接着上次的会话。

<table>
  <tr>
    <td width="50%"><img src="assets/screenshots/pico-start.png" alt="pico 启动界面"></td>
    <td width="50%"><img src="assets/screenshots/pico-repl.png" alt="pico REPL 内置命令与会话路径"></td>
  </tr>
  <tr>
    <td align="center">启动：工作区、模型、审批模式和会话</td>
    <td align="center">REPL：内置命令和会话文件</td>
  </tr>
</table>

## 能做什么

| | |
|---|---|
| 🛠️ **两种工具调用协议** | `text`：模型写 `<tool>{json}</tool>`，任何模型都能用；`native`：走 provider 的 tool calling。provider 不支持时自动退回文本协议。 |
| 🔌 **MCP 和 Skill** | `--mcp-config` 接 stdio MCP server，外部工具和内置工具走同一道校验、审批和 trace。`.pico/skills/` 里的 skill 按需加载正文。 |
| 🔎 **工具多了不撑爆 prompt** | `--tool-loading deferred`：300 个外部工具时，工具定义从约 66.6K 字符降到约 4.0K，工具选择准确率 84/84。 |
| 🧠 **上下文和记忆** | 每步按预算重新组装 prompt：稳定前缀、提炼后的工作记忆、压缩过的历史、当前请求。关记忆时模型重读文件 16 次，开记忆 2 次。 |
| ✋ **安全闸口** | 只读命令免审批，写入和其他命令要审批，`sudo`、`rm -rf /`、`curl \| sh` 直接拒绝，`auto` 模式也不放行。审批超时按拒绝处理。 |
| 🧩 **只读子 agent** | `delegate` 派一个只读、步数受限的子 agent 去调查，只把结论带回来；子运行的 trace 挂在父运行下面。 |
| 💾 **断点续跑** | session、记忆和运行工件都原子写；最多留 8 个 checkpoint，`--resume` 接着跑；脚本模型测的 10 个中断场景里，开恢复 90%、关恢复 0%，工作区变了 100% 认出来。 |
| 🔁 **trace 和回放** | 每次运行写出 `task_state.json`、`trace.jsonl`、`report.json` 和 prompt/输出 blob，`pico replay` 离线复核。 |
| 📊 **可复现的评测** | 契约测试用脚本化假模型守住 runtime 行为；真实模型评测出 pass@1、格式错误率、token、缓存命中、花费和失败归因。 |

## 怎么工作

```text
          ┌──────────────── 每一步 ────────────────┐
你的任务 → │ 组装 prompt → 调模型 → 解析 → 工具闸口 → 执行 │ → 最终答案
          └────┬───────────────────────────┬──────┘
               │                           │
      前缀 + 记忆 + 历史 + 请求        trace / checkpoint / blob
      （按预算压缩）                   （.pico/runs/<run_id>/）
```

1. 读工作区，生成稳定前缀（工具说明、仓库概况、skill 目录）。
2. 每一步按预算拼出 prompt：前缀、工作记忆、压缩后的历史、当前请求。每一步都是一条新的单轮请求，不回放上一轮的 assistant 消息。
3. 模型回复被解析成三种结果之一：工具调用、格式错误（要求重写）、最终答案。
4. 工具调用先过闸口：参数校验、重复调用拦截、审批，再执行。
5. 每一步写 trace 和 checkpoint；结束时写 report。

更细的模块划分见 [docs/architecture](docs/architecture/agent-harness-v1-overview.md)。

## 从 600 行读起

| 阶段 | 读什么 | 规模 |
|---|---|---|
| 1. 一个能干活的 loop | [`examples/mini-pico`](examples/mini-pico)：provider、工具、上下文、agent loop | 600 多行，自带测试和[导读](examples/mini-pico/README.md) |
| 2. 能放心让它跑 | `pico/security.py`、`pico/tool_executor.py`：审批、只读判定、参数校验 | |
| 3. 能跑很久 | `pico/context_manager.py`、`pico/features/`、`pico/checkpoint.py`：压缩、记忆、断点续跑 | |
| 4. 能接外部世界 | `pico/mcp.py`、`pico/tool_search.py`：MCP、按需加载工具、skill | |
| 5. 能证明它变好了 | `pico/evaluation/`、`scripts/run_real_eval.py`、`pico/replay.py`：评测、对照、回放 | 全量约 9.4K 行 |

## 评测

<img align="right" src="assets/mascot/working.png" alt="pico 举着放大镜检查一串 trace，末尾是一个绿色的勾" width="180">

评测分两层，回答的问题不同：

- **契约测试**（`tests/`、`benchmarks/coding_tasks.json`）：用脚本化的假模型跑，结果完全确定，守的是 runtime 行为不回归。它不能说明真实模型表现怎样。
- **真实模型评测**：两组自造的小仓库任务，每道题配一条只依赖标准库的 verifier。`benchmarks/real_tasks.json` 是 10 道小修改，`benchmarks/hard_tasks.json` 是 8 道要改多个文件或同时满足几条规则的题，verifier 会先确认测试文件没被改过。模型拿到完整工具集自己做，跑完从 trace 里统计 pass@1、格式错误率、token、缓存命中、花费和失败归因。

```bash
uv run python scripts/run_real_eval.py --provider deepseek --model deepseek-flash --benchmark benchmarks/hard_tasks.json --tool-protocol native --repeat 3
uv run python scripts/run_real_eval.py --compare benchmarks/results/coding-tasks-hard/a.json benchmarks/results/coding-tasks-hard/b.json
uv run python scripts/build_results_index.py   # 汇总成 benchmarks/results/index.json
```

真实模型评测会消耗 API 额度。provider 没在 usage 里返回缓存字段时，缓存命中率显示为 `n/a`，表示没测到，而不是 0。

每份结果都写在 `benchmarks/results/<评测>/<版本>-<commit>-<变体>.json`，带 Pico 版本和 commit、模型名和版本、是否开思考、任务集哈希、跑了几次、机器和按 DeepSeek 官方价目估算的花费；`index.json` 列出所有评测和每次的主数字。

参考结果（Pico 0.2.0，commit 6cf0736；deepseek-flash，关思考，每道题 3 次，2026-11-21 非高峰时段）。对照组是 mini-swe-agent 2.4.5：同一模型、同一组题，bash 在 Docker 里执行。模型版本 DeepSeek-V4.1-Flash-1017 取自官方价目页，API 返回的模型名只有 `deepseek-flash`。每一行都链到原始结果：

| 任务集 | agent | pass@1 | 格式错误率 | 缓存命中 token | 每次运行输入 token | 每次运行花费 |
|---|---|---|---|---|---|---|
| 10 道小修改 | [Pico text](benchmarks/results/coding-tasks/0.2.0-6cf0736-text.json) | 100%（30/30） | 0% | 52.8% | 6.0K | $0.0006 |
| 10 道小修改 | [Pico native](benchmarks/results/coding-tasks/0.2.0-6cf0736-native.json) | 100%（30/30） | 0% | 47.5% | 7.7K | $0.0008 |
| 10 道小修改 | [mini-swe-agent](benchmarks/results/coding-tasks/0.2.0-6cf0736-mini-swe-agent.json) | 83.3%（25/30） | — | 86.9% | 10.4K | $0.0006 |
| 8 道多文件 | [Pico text](benchmarks/results/coding-tasks-hard/0.2.0-6cf0736-text.json) | 87.5%（21/24） | 13.2% | 41.9% | 20.2K | $0.0023 |
| 8 道多文件 | [Pico native](benchmarks/results/coding-tasks-hard/0.2.0-6cf0736-native.json) | 95.8%（23/24） | 0% | 42.7% | 13.9K | $0.0016 |
| 8 道多文件 | [mini-swe-agent](benchmarks/results/coding-tasks-hard/0.2.0-6cf0736-mini-swe-agent.json) | 95.8%（23/24） | — | 86.2% | 13.7K | $0.0009 |

怎么读：

- 10 道小修改对 flash 来说太简单，两种协议都是满分，分不出高下；多文件题才拉开差距。
- 多文件题上 text 比 native 差，失败的 3 次都是改错了（`fix_from_ci_log` 2 次、`cache_invalidation` 1 次）。text 的格式错误率是 13.2%，模型写出自己原生的 DSML 工具调用标记时会被判成格式错误、要求重写。native 唯一的失败也是 `fix_from_ci_log` 改错。
- 0.1.0 上解析器会把 DSML 标记当成最终答案，任务第 2 步就结束，格式错误率还显示 0%：同一组题 text 只有 33.3%（[修复前的结果](benchmarks/results/coding-tasks-hard/0.1.0-8afae8a-text.json)）。
- mini-swe-agent 在小修改上的 5 次失败都是超步数，多文件题上的 1 次是连续格式错误。它把对话原样往后追加，缓存命中 86% 左右，所以每次运行比 Pico 便宜；Pico 每步重新组装 prompt，命中率只有一半左右。
- 每道题只跑 3 次，差一两次就是几个百分点；和 0.1.0 那一轮（[da9bb0a 的结果](benchmarks/results/coding-tasks-hard/0.1.0-da9bb0a-native.json)）相比的上下浮动在这个范围里。
- 这些都是自造夹具，不是真实开源仓库里的任务。

**不调模型的上下文指标**（`scripts/run_retention.py`）：

- 关键事实保留率：用真实的工具执行构造长会话，每个文件开头和末尾各放一条事实，看压缩后的 prompt 里还剩哪些。压缩率回答"短了多少"，保留率回答"压掉的是不是有用的"。16 个文件、压缩 82% 时，开头的事实留下 50%，末尾的事实 0%（[结果](benchmarks/results/context-retention/0.2.0-6cf0736-deterministic.json)）：压缩只留开头，这是已知问题。
- 记忆召回：先读一个含事实的文件，再插入若干无关读取把它挤出最近窗口，然后问 follow-up，看事实出现在记忆段、对话历史，还是都不在。加 `--provider` 时，follow-up 交给真实模型，统计它又读了几次文件。判定用的是模型真正收到的 prompt（从 blob 取），重读按"任何工具的参数里出现了这个文件名"算。deepseek-flash 上，读取被挤出最近窗口后（间隔 6 和 12 次读取，共 24 次 follow-up），关记忆时模型重读文件 16 次，开记忆 2 次（[结果](benchmarks/results/memory-recall/0.2.0-6cf0736-deepseek-flash.json)）。

**恢复和写入量**（`scripts/run_recovery_and_writes.py`，脚本模型，不调真实模型）：

- 恢复：10 个中断场景（正常 checkpoint、文件被改过、换了工作区、session 格式不对、上一步只成功了一半等），开 / 关恢复各跑 3 次。脚本模型只有在 prompt 里带齐了恢复状态时才答「恢复成功」，所以测的是 Pico 有没有把状态放回 prompt、有没有认出不该信的 checkpoint，不是真实模型会不会接着干。开恢复 90%、关恢复 0%；工作区变了 100% 认出来，没有一次把过期的 checkpoint 当成有效。没通过的是「没有 checkpoint」场景：这时 prompt 里不写恢复状态（[结果](benchmarks/results/recovery/0.2.0-6cf0736-scripted.json)）。
- 写入量：假模型连续读 50 个文件，session 文件一共写 4.11 MB（104 次保存，最多留 8 个 checkpoint）（[结果](benchmarks/results/session-writes/0.2.0-6cf0736-deterministic.json)）。

## 回放

```bash
pico replay <run_id>            # 只用 .pico/runs/<run_id> 里的工件复核这次运行，不调模型
pico replay <run_id> --step 2   # 打印第 2 次模型调用时模型看到的 prompt 和原始输出
```

复核三件事：trace 引用的 prompt 和输出原文都在、内容和 hash 一致；用当前解析器重新解析每一步原始输出，和当时记录的结果比对（改了解析器后拿旧运行回放，能看出行为变没变）；只从 trace 重算 report 的关键字段，和 `report.json` 比对。有差异时退出码为 1。

## 外部工具：MCP 与 Skill

**MCP**：用 `--mcp-config` 指定一个配置文件，pico 启动里面的 MCP server（stdio），把它们的工具注册成 `mcp__<server>__<tool>`：

```json
{"mcpServers": {"demo": {"command": "python3", "args": ["examples/mcp_demo_server.py"]}}}
```

外部工具和内置工具走同一道闸口：参数按 server 给的 JSON Schema 校验，重复调用拦截、审批、工作区快照和 trace 都照常进行。server 声明 `readOnlyHint` 的工具按只读处理，其余工具默认需要审批。pico 不会自动读取仓库里的 MCP 配置，因为 server 是任意命令。

**工具很多时**：`--tool-loading deferred` 让外部工具先隐藏，模型只看到内置工具和一个 `tool_search`。模型按关键词检索，命中的工具从下一步起才出现在工具列表里。`scripts/run_tool_scaling.py --context-only` 可以不调模型，直接看两种加载方式下工具定义占多少 prompt：原生协议、300 个外部工具时，全部加载约 66.6K 字符，按需加载约 4.0K 字符。去掉 `--context-only` 并指定 provider，就在真实模型上测工具选择准确率。

按需加载时，prefix 里会多一行服务目录（只有服务名和工具数，不列工具）。这一行是用真实模型测出来才加的：deepseek-flash 上，没有它时模型几乎从不调用 `tool_search`，会直接回答"做不到"：需要外部工具的 60 次里只选对 1 次（连同内置工具题合计 29.8%）；加上之后外部工具题选对 59 次，合计 98.8%（这两个数是 11-08 测的，原始文件没有留下）。0.2.0（commit 6cf0736）上重跑，按需加载和全部加载都是 84/84（[结果](benchmarks/results/tool-selection/0.2.0-6cf0736-native.json)）。

**Skill**：`.pico/skills/<name>/SKILL.md`（开头用 `---` 包住 `name` 和 `description`）。prefix 里只列每个 skill 的名字和一句描述，模型需要时调用 `load_skill` 读取正文。

## 安全与持久化

`pico` 不会默认把所有动作都放开。像 shell 执行、文件写入这类高风险操作，会受审批模式控制：

- `--approval ask`
- `--approval auto`
- `--approval never`

另外几条边界：

- `ask` 模式下审批默认等待 120 秒，没人应答按拒绝处理，可以用 `--approval-timeout` 调整。
- `run_shell` 按命令分三级：`ls`、`cat`、`rg`、`git status` 这类只读单条命令免审批（参数里出现绝对路径、`~`、`..` 或 `$` 变量时不算只读，因为 `run_shell` 不做路径检查）；其他命令照常审批；`sudo`、`rm -rf /`、`curl ... | sh` 这类破坏性命令在参数校验阶段直接拒绝，`auto` 模式也不放行。
- session、记忆文件和运行工件都用原子写（先写临时文件再替换），进程中途崩溃不会留下半截 JSON。
- session 里最多保留最近 8 个 checkpoint；`--resume` 遇到损坏或不存在的 session 会给出原因并退出，不会崩溃。

每次运行结束后，都会在 `.pico/runs/<run_id>/` 下写出这些文件：

- `task_state.json`
- `trace.jsonl`
- `report.json`
- `blobs/<sha256>.txt`：模型每一步实际看到的 prompt 和模型的原始输出（已脱敏），trace 里只记 hash

这些内容默认只保存在本地，不需要跟仓库一起提交。

## 常用交互命令

- `/help`：查看内置命令
- `/memory`：查看提炼后的工作记忆
- `/session`：查看当前会话文件路径
- `/reset`：清空当前会话状态
- `/exit` 或 `/quit`：退出 REPL

## 模型后端

默认走 DeepSeek 的 Anthropic 兼容接口，`.env` 里只填 `PICO_DEEPSEEK_API_KEY` 就能跑。也支持：

| provider | 怎么切 | 默认模型 |
|---|---|---|
| `deepseek`（默认） | 不用传 | `deepseek-flash` |
| `openai`（OpenAI 兼容 `/responses`） | `--provider openai` | `gpt-5.4` |
| `anthropic`（Anthropic 兼容 `/messages`） | `--provider anthropic` | `claude-sonnet-4-6` |
| `ollama`（本地） | `--provider ollama` | `qwen3.5:4b` |

环境变量、回退顺序、right.codes 共享 key、`--tool-protocol` 的细节都在 [docs/providers.md](docs/providers.md)。

## 路线图

下一步按评测暴露出的短板排，不按功能清单排：

- [ ] 公开任务试点：先拿 5 道公开基准题，看跑不跑得动、分数能不能拉开差距，再决定要不要换掉自造夹具
- [ ] 缓存命中：prompt 的拼法向追加式靠拢，目标追上 mini-swe-agent 的约 86%
- [ ] 压缩后文件末尾的事实保留率现在是 0%，改压缩策略并用 `scripts/run_retention.py` 验证
- [ ] 代码库检索和 `delegate` 子 agent 各配一组开 / 关的消融数字

## 开发

常用本地检查：

```bash
uv run pytest tests -q
uv run ruff check pico tests scripts
```

内部代码现在按较轻的边界拆分：`pico/evaluation/` 放 benchmark 和 metrics，`pico/providers/` 放模型 provider client，`pico/features/` 放可选运行时能力。新代码应直接使用这些包路径；旧的 `pico.evaluator`、`pico.metrics`、`pico.models` 和 `pico.memory` import 不再作为公共入口保留。
