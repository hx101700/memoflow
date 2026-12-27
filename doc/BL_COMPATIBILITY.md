# 百炼 CLI 2.28.0 适配与复用审查

2026-12-27 核对 [GitHub 最新正式版](https://github.com/modelstudioai/cli/releases/tag/v2.28.0)、[npm 正式包](https://registry.npmjs.org/bailian-cli/2.28.0) 与 [2.14.0 至 2.28.0 的源码差异](https://github.com/modelstudioai/cli/compare/v2.14.0...v2.28.0)。Git 标签 `v2.28.0` 指向 `69a899146aa3089bcf399953cc527ef7f6772957`。以下结论针对本地 dev 上的适配，已发布的 MemoFlow v0.1.7 仍使用 BL 2.14.0。

## 集成决定

本次保留转写工单、固定模型、临时 OSS、同任务执行和回听交付。主要改动集中在账号登录与首次模型调用的衔接。两种认证方式共享原有上传、识别、轮询与保存实现。

| 关切 | 源码核对与选择 |
| --- | --- |
| 控制台授权 | [登录回调](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/commands/src/commands/auth/login-console.ts) 可只保存会话。[auth status](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/commands/src/commands/auth/status.ts) 提供本地状态，账号模式只接受已配置的模型 Key 或中国站北京控制台会话。保留现有系统浏览器入口，用户无需另行授予 OpenAPI 权限。 |
| 首次模型调用 | [授权中间件](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/runtime/src/middleware.ts) 在命令主体之前调用 [ensureModelApiKey](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/auth/model-api-key.ts)。缺 Key 时先按已保存身份解析工作空间，再由 BL 申请和持久化普通 Key。官方请求指定 `authSetMode: All`。用户如需指定权限范围，可自行提供相应 Key。未增加测试性模型调用。 |
| 固定北京 | 识别时显式覆盖地址会禁用建 Key。账号模式通过工作区 default 的 `base_url` 固定北京。登录后及账号转写准备时，仅在地址缺失或不同时调用 [config set](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/config/store.ts)。[配置加载器](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/config/loader.ts) 遇到损坏 JSON 可回退空对象，因此地址迁移先核对原件可读。安装、更新、回听均不迁移该地址。指定 Key 仍通过环境注入并显式传北京地址。 |
| 代理与预发 | [control-plane.ts](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/config/control-plane.ts) 在启用预发后能改写共享和空间推理主机。只剔除启用开关 `BAILIAN_PRE` 即可使预发分支失效。用户代理和证书继续原样继承。 |
| 失效 Key 与重试 | BL 对缺失 Key 能自动创建，对已保存且遭拒的 Key 则[提供错误提示](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/runtime/src/error-handler.ts)。保留 MemoFlow 已授权的账号模式首次 401＋InvalidApiKey 单次恢复。BL 在[鉴权兑换](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/auth/exchange.ts)中可对临时错误重试一次，持续失败可冷却至少五分钟。该行为限于兑换凭据，Python 不追加兑换重试，也不扩大 ASR 重传范围。 |
| 诊断和额度 | `bl doctor ask` 可发起付费模型请求。`benefit free-tier` 查账号额度，写入开关还涉及付费选择。现有 doctor 只检查私有运行环境，错误按 ASR 回执解释。保留本地诊断和错误字典，无自动问诊、改计费或工单操作。 |
| ASR 及本机交付 | 识别、路由、即时热词、JSON 请求及轮询实现与基线相同。临时上传新增的支持检查供其他入口使用。热词仍只接收 JSON 参数，保留 Windows 命令长度检查。单文件 `--out`、退出码和空结果核验保持。当前 CLI 没有可替代本机回听、编辑草稿、三格式排版或工作目录准备的等价入口。 |

## 来源与依赖边界

- 逐项对照前一轮的 44 个上游路径，按 LF 统一换行后 11 个内容相同、33 个变化，含配置、打包元数据、依赖锁和运行时代码。新增核对模型 Key 创建、鉴权兑换、预发路由、配置存储及 Windows 退出处理。完整检查结果见 [验证记录](ACCEPTANCE.md)。
- 私有 npm 按官方源维护锁，CLI、core、commands、runtime 四个包均为 2.28.0。锁含根条目从 59 项变为 68 项。其余版本变化涉及 `@openagentpack/sdk`、`b4a`、`bare-buffer`、`bare-events`、`bare-fs`、`bare-url`、`undici`。新增九个间接依赖见[锁文件](../skills/asr-transcription/scripts/bailian/package-lock.json)。CLI 要求 Node ≥18.17.0，现有私有 Node 24.21.0 满足，无需更换运行时。
- 保持 `npm ci --ignore-scripts`、`DO_NOT_TRACK=1` 和 `NO_UPDATE_NOTIFIER=1`。BL 的安装钩子、遥测及后台检查不会替代 MemoFlow 的轻量包更新。BL 版本仍以安装锁与入口回执核验，无全局安装。
- 本地取证存放在忽略目录 `.runtime/bl-2.28.0-upstream/`。GitHub API 匿名查询本次触及限流，改用官方 Release 最新页重定向、Git 标签、标签源码和 npm 元数据交叉核对。清单以固定标签的中英文日志为准。

## 2.14.0 → 2.28.0 的逐版变更与处理

以 [2.28.0 中文日志](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L9-L312) 为清单，与 [英文日志](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.md?plain=1#L9-L312) 的版本和顶层条数核对。基线之后共 **19 个正式版本、107 条**。每版按日志顺序逐条列出，2.16.0 的 `--no-browser` 子项随 OAuth 登录记录。预发布标签 `v2.27.1-beta.459` 没有独立的正式版日志段落，不重复计数。

版本链接定位到目标日志中的原文，日期取日志标题。提交列记录各自的正式版标签指向。标为候选的功能本次不引入，其他非转写功能按右列说明保留现行流程。

| 官方变更 | 日期 | 标签提交 | 下表编号 |
| --- | --- | --- | --- |
| [2.14.0 基线](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/CHANGELOG.zh.md) | 2026-11-27 | `5ef7a89adc4437aac7c8cf122428f0148c59973b` | — |
| [2.14.1](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L295-L311) | 2026-12-01 | `7bfba6ae4fdab98a3360c941b0ce8e602aac185d` | 1–7 |
| [2.15.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L289-L293) | 2026-12-01 | `a65a1c254028d87f56f96a7cc64bfd751b6fca08` | 8 |
| [2.15.1](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L276-L287) | 2026-12-02 | `9b3d6f04a8a454be9bb5cd42b3501a18690832c2` | 9–13 |
| [2.16.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L258-L274) | 2026-12-02 | `8a309162bc0ad18a041f55e6de062d6be192cc03` | 14–17 |
| [2.17.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L245-L256) | 2026-12-03 | `d274924ac4d8fd89d11ea6cdad3f0d4d3f7b0388` | 18–22 |
| [2.18.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L231-L243) | 2026-12-03 | `874be4065a884e442fe96e618b8beaae1b3d0533` | 23–28 |
| [2.18.1](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L224-L229) | 2026-12-04 | `ae2c61fe2dafbb6ab9940f210a496fa5e3923db3` | 29–30 |
| [2.18.2](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L218-L222) | 2026-12-04 | `3a27f4b6188781a4ae27a504b5a281dfd206cce7` | 31 |
| [2.19.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L212-L216) | 2026-12-07 | `41b27e19faa5c3ee3d5708d7514e94f1f27ab69e` | 32 |
| [2.20.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L204-L210) | 2026-12-08 | `1a30c19827ac770560f3346392f6d887763aa331` | 33–35 |
| [2.21.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L193-L202) | 2026-12-09 | `2dbad6dcdc936f7df1e425b0ca4a238825acfe03` | 36–38 |
| [2.22.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L177-L191) | 2026-12-11 | `22387bccf65147286aee9aca9c74242048efae1d` | 39–43 |
| [2.23.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L150-L175) | 2026-12-15 | `b4ed305ab2745019a4693c4675798c1385ae5d3a` | 44–56 |
| [2.24.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L128-L148) | 2026-12-16 | `da3f6fc42bd5ac3f18aa99b93c29fe76cf4f345e` | 57–64 |
| [2.25.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L98-L126) | 2026-12-17 | `b06918b02a30b63fbf82b97a1c3c7660c3626292` | 65–74 |
| [2.26.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L75-L96) | 2026-12-23 | `b65a522a9f833f8d0be006e1d1f38ccdd79e3749` | 75–83 |
| [2.27.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L51-L73) | 2026-12-23 | `e8c3e396802f9e242f3bd4e9d6ac55aeaabc515b` | 84–93 |
| [2.27.1](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L39-L49) | 2026-12-24 | `0a2a6dff8f17afd00106ff60ab626567e85f3091` | 94–97 |
| [2.28.0](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/CHANGELOG.zh.md?plain=1#L9-L37) | 2026-12-25 | `69a899146aa3089bcf399953cc527ef7f6772957` | 98–107 |

| # | 版本 | 官方变化 | 对 MemoFlow 的影响和处理 |
| --- | --- | --- | --- |
| 1 | 2.14.1 | `finetune create` 用 `parameter_sources` 区分用户值、配置默认或推荐值、训练选项与 Profile 默认值。 | 转写配置由用户预览确认，不读取训练超参来源。 |
| 2 | 2.14.1 | `finetune price` 新增批大小、最大长度，回显估价超参。 | 训练估价不能给出按录音计量的 ASR 费用。 |
| 3 | 2.14.1 | `dataset upload/validate` 将文本、CPT、决策、TTS 上限调至 300 MB，图像/视频 ZIP 至 1 GB，可从首条 `data.jsonl` 推断类型。 | 适用于训练集。录音走临时 OSS，大小限制保持。 |
| 4 | 2.14.1 | 整数型文本训练 `batch_size` 必须为正整数且是 2 的幂。 | 单文件识别不配置训练批量。 |
| 5 | 2.14.1 | RL 合并配置与 `--hp` 后要求 `max_prompt_length < max_length`，预演同样检查。 | ASR 上下文按识别规则校验，不能套用训练长度约束。 |
| 6 | 2.14.1 | 控制台空间匹配失败的 `hint` 增加目标 ID、命中数及至多 10 个可见 ID。 | **共享鉴权**。建 Key 时若 Profile 指定空间，BL 可走[空间查询](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/console/workspace.ts)。保留脱敏错误字段，不转发含空间清单的 `hint`。 |
| 7 | 2.14.1 | 数据集上传失败增加拒绝文件、数量、错误码、响应结构、大小和格式诊断。 | 录音上传不走数据集接口，不改 ASR 错误解析。 |
| 8 | 2.15.0 | `connector tools/schema/call` 支持查工具和授权账号、读参数、按账号调用。 | **后续集成候选**。本机交付文件不需要代用户调用外部账号。 |
| 9 | 2.15.1 | `deploy price` 支持 LoRA、CU、PTU、TPM-MU、MU、PTU-v2 六类目录或订单询价。 | 使用公共模型，不采购专属部署。 |
| 10 | 2.15.1 | `finetune price` 可按 MTU 规格、数量和时长估算后付费，无需数据集。 | 识别不占用预购或按时计价的训练单元。 |
| 11 | 2.15.1 | 视觉与混合训练估价增加像素、步数、Token 长度和混合比例，万相图像按模型规则估算，未知费用省略。 | 录音转写不创建视觉或混训任务。 |
| 12 | 2.15.1 | 精调费用查询、任务详情和跟踪可用控制台单价补齐目录缺价。 | 本地执行记录不计算精调费用。 |
| 13 | 2.15.1 | MTU 任务查询和跟踪停止按 Token 估费。 | 不改变识别额度或欠费错误的解释。 |
| 14 | 2.16.0 | `auth login --oauth` 增加国内/国际站浏览器授权、控制台及 OpenAPI 续期，可与其他凭据共存。`--no-browser` 可异机授权后粘贴回调，无本地监听。 | **登录候选**。保留现用国内 `--console`，避免额外引入 OpenAPI 授权或传递回调。模型 Key 的处理见 2.23.0。 |
| 15 | 2.16.0 | `auth generate-access-token` 可复用已存的 OpenAPI 凭据，包括 OAuth，缺凭据时才需显式 AK/SK。 | 该令牌不直接用于模型推理，保留官方建 Key 路径。 |
| 16 | 2.16.0 | `auth status` 展示 OAuth 会话及其托管的控制台、OpenAPI 凭据。 | **直接影响**。解析 [status](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/commands/src/commands/auth/status.ts) 的 `api_key` 和 `console` 时区分本机可用条件，不能只凭 `authenticated`、OpenAPI 或 OAuth 存在判定可转写。 |
| 17 | 2.16.0 | `token-plan` 正确识别新加坡 Model Studio 并路由国际站 OpenAPI。 | 固定北京普通模型接口，不启用国际套餐。 |
| 18 | 2.17.0 | 新增 `eval`，管理对象、基线、维度、任务、用例、标注、分桶、报告及排行。 | **后续评测候选**。本轮合约检查不上传用户录音做人审或模型评测。 |
| 19 | 2.17.0 | 评测集增加按 schema 的本地验证、创建、发布、分组筛选和版本轮询。 | 本地热词表和草稿不属于评测集，继续使用现有校验。 |
| 20 | 2.17.0 | 评测任务校验合并配置与基线，依场景设置并发并跨页找对象。 | 单个 ASR 工单没有评测基线或多对象调度。 |
| 21 | 2.17.0 | 评测异步操作覆盖在途超时和中断，失败、过期任务按失败处理。 | **核对共享轮询**。[`recognize.ts`](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/commands/src/commands/speech/recognize.ts) 和 [`polling.ts`](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/runtime/src/utils/polling.ts) 与基线相同，仍按剩余预算睡眠，未增加在途硬截止或云端取消。保留进程时限。 |
| 22 | 2.17.0 | 修复评测集空行采样、未采样媒体引用、按目录匹配及大文件同步读取。 | 录音仍经 [`files/upload.ts`](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/files/upload.ts) 整文件读取，不能据此解除本机内存限制。 |
| 23 | 2.18.0 | `embedding create` 支持文本、图像、视频及融合向量，可输出完整向量。 | **后续语义检索候选**。查本机任务只需录音名和时间，不外发转写正文。 |
| 24 | 2.18.0 | `rerank` 可按文本或多模态模型重排参数或文件提供的候选文档。 | **后续检索候选**。任务选择按原始元信息确认，不以相关性替换身份匹配。 |
| 25 | 2.18.0 | `text chat` 支持网页检索、抓取、代码执行、图片搜索等工具，Responses 可向末条用户消息附图。 | **后续纪要候选**。识别与校对不需要 Chat、联网检索或执行代码。 |
| 26 | 2.18.0 | `vision describe --ocr-task` 可走原生 OCR，覆盖通用识别、关键字段、表格、文档、公式、文本及多语种。 | 热词 Excel 本地解析有结构化单元格，不改用云端 OCR。 |
| 27 | 2.18.0 | 横幅、配置页、文档和恢复提示优先引导 OAuth，保留控制台登录和模型 Key 提示。 | **登录引导变化**。现用 `--console` 仍受支持，不从提示文本推断模型 Key。首次推理的新版语义见 2.23.0。 |
| 28 | 2.18.0 | `BAILIAN_PRE` 可改写 DashScope、批处理和空间 MaaS 主机。RL/OPD 沙箱管理网关例外。 | **直接影响**。[预发改写](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/config/control-plane.ts)也覆盖显式北京主机，子进程需隔离预发设置，保留正常网络代理与证书继承。 |
| 29 | 2.18.1 | `usage freetier --all` 未指定模型且开启用尽即停时只处理有额度的模型。 | 识别仅解释服务端额度拒绝，不代用户修改计费开关。 |
| 30 | 2.18.1 | ParseX 帮助移除预发空间域名。 | 文档解析帮助不决定 ASR 路由，预发隔离见上一版。 |
| 31 | 2.18.2 | `finetune mtu` 查询规格、库存、适配、实例与用量，支持购买、扩缩、续费、退订、预演和订单跟踪，计费操作须确认。 | 公共识别不办理训练资源订单，不增加询价或购买步骤。 |
| 32 | 2.19.0 | AEM 统计改用已验证的主账号 ID 作为 `uid`，原安装标识移至 `device_id`。 | **共享遥测**。继续设置 `DO_NOT_TRACK=1`，BL 跳过[命令统计](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/telemetry/tracker.ts)及登录时为统计查询账号 ID，无需新增本地标识或清理历史配置。 |
| 33 | 2.20.0 | `managed-agent usage` 增加空间、Agent 和会话汇总及空间、Agent 趋势，支持表格与 JSON。 | MemoFlow 的本机编辑会话没有托管 Agent 用量，不能用于统计 ASR 任务。 |
| 34 | 2.20.0 | 托管 Agent 创建参数或 `agents.yaml` 可绑定已发布的知识检索服务。 | **后续知识检索候选**。当前识别增强直接传热词与上下文，不新建云端 Agent。 |
| 35 | 2.20.0 | 托管会话可经 `--resource` 或 YAML 默认资源挂载记忆库。 | **后续个性化候选**。回听草稿按本机任务持久化，不挂载云记忆。 |
| 36 | 2.21.0 | **不兼容**。视频生成与参考生成默认 HappyWan，要求空间域名，异步返回主机和配置。可指定旧模型，套餐及旧专用参数另有选模规则。时长改由模型决定，HappyWan 接受 −1 或 2–45 的整数。 | 视频模型才有这些空间和时长要求。固定 ASR 不接收视频生成参数，也不切换到 HappyWan。 |
| 37 | 2.21.0 | 尾帧选用 Profile 图生视频模型，帮助和界面说明时长默认值并保留空配置。 | MemoFlow 表单独立于 BL 视频配置页，录音时长仍由本机探测。 |
| 38 | 2.21.0 | 视频预演不上传、隐藏 Data URI 并校验画音配对。编辑限制模型，套餐允许显式 HappyWan，地区型号复用时长和参考音频规则，旧模型继续省略零时长。 | 视频预演不能代替本机转写预览或音轨合并。ASR 不走视频编辑、参考素材或套餐分支。 |
| 39 | 2.22.0 | `memory library/rule/entity` 管理记忆库与抽取规则，查统计和用户。删规则须库及项目 ID，删库走控制台。 | **后续反馈学习候选**。任务 ID 和本机校对稿不映射到云端记忆实体。 |
| 40 | 2.22.0 | `memory sync` 可按用户导入本机文件或目录，支持预演、正文或事实抽取，每次重提所选内容。 | 不能替代草稿增量保存，重复同步还会重复外发。保留本机校对。 |
| 41 | 2.22.0 | 知识 Agent 六个开关使用布尔值并兼容旧字符串，服务按草稿、已发布、已编辑筛选，删除需按 ID 查空。 | ASR 快照和状态查询未使用知识服务字段，不迁移配置。 |
| 42 | 2.22.0 | 记忆搜索 `top-k` 限整数 1–100，Pro/Lite 版本名忽略大小写。 | 本机任务按元信息查找，不消费记忆搜索参数。 |
| 43 | 2.22.0 | 类 Unix 下 OAuth 无浏览器登录可用 Ctrl+Z 退出隐藏输入并恢复终端。 | Windows 控制台浏览器授权没有隐藏回调输入，不改取消流程。 |
| 44 | 2.23.0 | **不兼容**。`bl update --to` 持续锁定版本，直到再次执行不带 `--to` 的更新。 | 不能替代项目锁。MemoFlow 还要配套安装整组依赖并核验入口版本。 |
| 45 | 2.23.0 | **不兼容**。非交互命令只提示新版，不再静默安装。 | **共享启动流程**。只提示仍可能查询版本，继续用 `NO_UPDATE_NOTIFIER=1` [跳过查询](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/runtime/src/middleware.ts)。 |
| 46 | 2.23.0 | 更新退出成功可能已回滚，`restored` 或 `unchanged` 分别说明恢复旧版或未更新。 | 项目通过私有 npm 安装并核对实际 `--version`，不解析 `bl update` 回执。 |
| 47 | 2.23.0 | 普通更新可替换已撤回版本，保留仍在发布的较新版本并标记 `ahead`。 | 不自动降级工作目录。目标版本仍由 MemoFlow 锁和安装校验决定。 |
| 48 | 2.23.0 | npm 更新改用配置的 registry。 | BL 自更新保持关闭。项目自行隔离 npm 配置与安装源。 |
| 49 | 2.23.0 | Windows 按 PowerShell 启动 `.ps1` 入口，失败时恢复全部发布的二进制。 | 本项目直接用私有 Node 运行 BL 的 `.mjs`，ZIP 更新器仍负责 Skill 资源。 |
| 50 | 2.23.0 | 新增 Qwen-Audio 3.0 TTS 全参 SFT，可用 OSS 或文件 ID。验证集只接受 OSS，至多 100 条，训练轮数 5–15，预演可估费。 | 语音合成训练不能替代文件识别或说话人区分，不提交录音训练。 |
| 51 | 2.23.0 | `dataset validate` 支持 `tts-eval`，按 WAV 头、说话人一致性、短片段和每人 30 分钟门槛检查 TTS 数据。 | 训练数据要求不适用于单次录音，保留本机探测与声道准备。 |
| 52 | 2.23.0 | 首次模型命令可按已存控制台身份建普通 Key、写回 Profile 并按需解析空间域名。显式 Key、主机或对应环境覆盖会阻止建 Key。 | **直接影响，复用原生能力**。账号模式仅有会话时，原有 `--base-url` 会[阻断建 Key](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/auth/model-api-key.ts)。须限定北京配置并让 BL 自行兑换。指定 `.env` Key 保留北京地址，不建 Key。 |
| 53 | 2.23.0 | `auth login --console` 不再主动建 Key，改到模型调用时创建，也可单独导入。 | **直接影响**。[登录回调](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/commands/src/commands/auth/login-console.ts)可能只含会话，也仍可带 Key。登录及首次 401/`InvalidApiKey` 后的恢复均须识别可供 BL 建 Key 的会话。`status` 只检查本机配置，不额外发起推理。 |
| 54 | 2.23.0 | 控制台续期绑定原 Profile 并保留地域，切换或登出后阻止延迟写回。 | **复用官方保护**。继续隔离工作目录和 `default`。会话续期不能代替模型 Key 被拒后的单次重新授权。 |
| 55 | 2.23.0 | 调试日志和个人记忆插件完整隐藏 V4 Key。 | **共享脱敏**。BL [保护其日志](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/utils/token.ts)。MemoFlow 的错误回执还要隐藏参数、URL 与凭据，保留本机过滤。 |
| 56 | 2.23.0 | `text chat --batch` 优先使用批处理主机，显式主机仍优先，拒绝国际、套餐及实时地址。 | 异步录音识别走语音接口，任务轮询不使用 Batch Chat。 |
| 57 | 2.24.0 | **不兼容**。聊天、搜索、数据集生成、文本流水线和托管 Agent 模板默认从 `qwen3.8-max` 切换到 `qwen4-max`。 | 固定 ASR 型号不读取默认文本模型，未来增加纪要时再选型。 |
| 58 | 2.24.0 | **不兼容**。用 Token Plan Key 重新登录重置文本和视频预设为 `qwen4-max`、HappyWan，未重登的 Profile 不变。 | 账号模式使用普通控制台登录，指定 Key 由环境注入，不执行套餐 Key 登录。 |
| 59 | 2.24.0 | HappyWan 或自动选模下使用旧视频参数时，未指定模型可改选 `wan3.0-video`。 | 识别显式传模型，音频路径也不参与视频选模。 |
| 60 | 2.24.0 | 视频默认模型为空白时回归默认选择。 | ASR 不读取 Profile 的视频默认值。 |
| 61 | 2.24.0 | 版本检查和手工恢复改读 npm 配置源，二进制仍走 CDN 并回退官方 npm。 | BL 自检查已禁用。私有 Node 归档依项目清单安装，不用 BL 二进制发现。 |
| 62 | 2.24.0 | 撤回由官方 npm 确认，目标版本需配置源和官方源同时可用。 | 本项目更新核对锁定包版本和完整性，不依据 BL 镜像撤回判断改锁。 |
| 63 | 2.24.0 | 镜像较新但官方不可达时仅提示 `official_confirm_required`，主动更新也可能返回 `unchanged`。 | 安装走 `npm ci`，不以 BL 的更新提示判定工作目录已就绪。 |
| 64 | 2.24.0 | 部分 Windows Node 23–26 版本联网后退出前增加网络句柄收尾，绕开 libuv 断言。 | **核对运行时**。[`force-exit.ts`](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/runtime/src/force-exit.ts) 对 Node 24 仅在 24.20 之前启用。本项目固定 24.21.0，无需额外等待或替换运行时。 |
| 65 | 2.25.0 | 新增 `usage` 用量总览、模型、趋势、分解、维度查询及 `billing` 费用总览、趋势、明细、分解、维度查询，可筛选、分组和分页，需 OpenAPI。 | **后续费用查询候选**。不为一次转写扩展 OpenAPI 授权或预查账单。 |
| 66 | 2.25.0 | `billing export` 可等待下载、异步提交、按任务 ID 续查下载或列记录。 | 账单导出记录不属于校对稿，不能替代按 `job_id` 的三格式导出。 |
| 67 | 2.25.0 | 弃用 `usage free/freetier/stats/summary`，分别导向新额度、开关或用量查询，保留空间范围需显式指定。 | 当前按 ASR 错误码解释额度，无旧查询命令需迁移。 |
| 68 | 2.25.0 | `benefit free-tier` 查询账号余额、到期及用尽即停。修改开关要明确开关值和 `--yes`。 | **后续只读查询候选**。当前不改账号计费策略，不能根据一次拒绝自动切换付费。 |
| 69 | 2.25.0 | 大账号的额度和开关状态按最多 100 个模型拆批。 | 单模型识别无账号级批量额度查询，不增加本机分页。 |
| 70 | 2.25.0 | `cmodel import` 增加新加坡，导入主机和未显式选区的训练预检可跟随 Profile。 | 固定北京识别无自定义模型导入或训练能力预检。 |
| 71 | 2.25.0 | `finetune rl` 在非北京官方端点提前拒绝。 | 只约束强化学习，不能替代 MemoFlow 对识别地域的限定。 |
| 72 | 2.25.0 | **不兼容**。`workspace init` 使用已存或显式 OpenAPI 凭据，支持预演，脚本省略 `--yes` 会退出 7。 | 本机工作目录由 bootstrap 准备，不创建云工作空间。登录不补 `--yes`。 |
| 73 | 2.25.0 | 非流式 `speech synthesize` 将音频下载纳入超时，同时终止并发请求和下载。 | 合成与 `speech recognize` 结果 JSON 分属不同实现，不削减 ASR 的上传、轮询或进程预算。 |
| 74 | 2.25.0 | `skill init` 增加用量与账单 Skill，共享协议加入分级能力触达和推荐。 | 本地 `asr-transcription` 随 ZIP 交付，不运行官方 Skill 初始化或引入推荐步骤。 |
| 75 | 2.26.0 | `usage/billing analyze` 默认按 UTC+8 比较近 7 天与上期，可选 1–31 天及模型，默认一次付费 `qwen4-max` Chat。 | **后续成本分析候选**。一次 ASR 授权不包含额外付费分析。 |
| 76 | 2.26.0 | 分析可输出不覆盖的 HTML/PDF，PDF 需要 Chromium 类浏览器。实时查询用 OpenAPI，也能复用离线查询 JSON。 | 面向用量数据，不能将转写 JSON 转成 Word、Excel、Markdown，保留本机生成器。 |
| 77 | 2.26.0 | `monitor summary` 按本机时区、深度汇总近 30 天（最多 31 天）的调用、失败、根因证据和待办，缺数标未知。 | **后续运维候选**。聚合统计无法恢复某次未落盘的转写结果，保留任务记录。 |
| 78 | 2.26.0 | 监控报告可设告警退出级别、独立 JSON 归档，样本模式在未指定时使用深度分析。 | 监控退出码不参与 ASR 进程判断，不新增报告文件。 |
| 79 | 2.26.0 | 国际站拒绝 MCP 管理和 `mcp tool`，`tools/call` 需显式可信地址且会传 Key。北京路由保持。 | 当前模型走北京 REST，不转发凭据到 MCP 服务。 |
| 80 | 2.26.0 | `skill search` 支持免凭据的公共 OSS，国际站默认 OSS。列表合并 store/OSS，同名分行并标识本地目录。 | 项目按固定清单装包，不从目录搜索同名 Skill 或据列表识别安装状态。 |
| 81 | 2.26.0 | **不兼容**。`skill update` 默认及 `--all` 覆盖 store 和 OSS。有 store 时需 Key，可按来源限定，国际站只走 OSS。 | `scripts/update.py` 更新受管 ZIP，不执行 `bl skill update`，不增加 Key 要求。 |
| 82 | 2.26.0 | **不兼容**。`skill list/get` 的 `source` 从 `cloud` 改为 `store`，更新行增加来源，合并列表增加各目录状态，旧输入名仍可用。 | MemoFlow 更新回执来自自身更新器，不解析这些目录字段。 |
| 83 | 2.26.0 | `bailian-cli-core` 补导出 `SkillLocation` 类型。 | Python 调用独立 CLI，前端不导入该库类型，不改 TypeScript 依赖。 |
| 84 | 2.27.0 | `doctor ask` 按问题诊断，已有 Key 时可由付费 `qwen4-max` 规划 1–30 天取证并给出引用。 | **后续诊断候选**。MemoFlow 的 `doctor` 核对本机运行时和依赖，凭据由独立状态命令查询。 |
| 85 | 2.27.0 | 无 Key 且问题含错误码或 HTTP 状态时，可离线检索已安装的官方文档 wiki。 | 现有错误字典随包交付，不要求用户另装 wiki 或清除 Key 才能离线解释错误。 |
| 86 | 2.27.0 | `doctor export` 从最近诊断或指定报告导出含错误码、请求 ID、检查摘要的脱敏支持包。 | **后续支持候选**。只消费 BL 诊断报告，无法直接替代 MemoFlow 的任务错误回执。 |
| 87 | 2.27.0 | `ticket` 支持查询、创建、回复、重开、关闭和评价阿里云工单，需 OpenAPI 身份。 | 阿里云支持工单与本机转写工单生命周期独立，不代用户提交。 |
| 88 | 2.27.0 | 工单写入需脚本确认，可预演，国内、国际站分开。 | 不因转写失败增加确认、切换站点或写入外部工单。 |
| 89 | 2.27.0 | `doctor ask` 提供按诊断预填的工单命令，供用户另行发起。 | 本机帮助不执行该命令，不自动发送问题内容。 |
| 90 | 2.27.0 | 审计及推理日志按单次请求查找时，缺省时间窗由 24 小时扩为 15 天，显式时间优先。 | 本地任务查找基于持久记录，不据云日志窗口限制历史稿件。 |
| 91 | 2.27.0 | `skill_fanout=false` 可关闭默认 Agent 链接，仅装入 BL 目录，显式 Agent 选择仍生效。 | MemoFlow 使用独立安装路径，不改变 BL 全局分发设置。 |
| 92 | 2.27.0 | advisor 静默同步 wiki 只更新 BL 副本，Agent 链接需显式添加。 | 私有依赖安装跳过脚本，转写不调用 advisor，不创建 wiki 链接。 |
| 93 | 2.27.0 | 缩短官方 CLI 和微调 Skill 的描述，回归检查 1024 字符上限。 | 修复只涉及这两份上游说明，本仓库继续独立校验自己的 `SKILL.md`。 |
| 94 | 2.27.1 | 用量和账单分析保留已核实数据、图表，省略未证实解读，用 `partial` 和 `issues` 表示。 | 分析报告的部分成功语义不用于转写 JSON 或本次文档交付判定。 |
| 95 | 2.27.1 | 用量查询对 2026-09-01 之前的日期给出按粒度重试参数，超限按含首尾区间分段，修复跨夏令时计算。 | 录音时间轴和任务检索不走用量区间 API，保持本机时间规则。 |
| 96 | 2.27.1 | OAuth 刷新中断后先读并发续期结果，仅余旧令牌可再试一次，被服务端拒绝才要求重登。 | **共享鉴权**。现用控制台登录不依赖 OAuth 刷新，已有 OAuth 状态交给 BL 处理。不能覆盖模型 Key 失效恢复。 |
| 97 | 2.27.1 | 控制台令牌被拒时，空间列表、额度、模型列表、套餐用量等只读请求可用同一 OAuth 身份续期后重查一次，写操作不参加该重放。 | **复用官方查询机制**。空间解析可能受益。建 Key 另有[鉴权兑换机制](https://github.com/modelstudioai/cli/blob/69a899146aa3089bcf399953cc527ef7f6772957/packages/core/src/auth/exchange.ts)，此处不重放 ASR 上传或提交，不放宽本机重试条件。 |
| 98 | 2.28.0 | HappyShrimp 2.0 新增 `music generate/ref/edit/task get`，支持生成、参考创作、编辑、查询及下载。 | 音乐创作不参与录音转写或本机回听，不接入生成服务。 |
| 99 | 2.28.0 | 可自定义歌词和标题，最多三段 MP3/WAV 参考音频，支持标签及成对时间范围，单段 320 KB–25 MB、10–600 秒。 | 这些限制只用于音乐参考素材，不更改 ASR 格式、大小或时长校验。 |
| 100 | 2.28.0 | 音乐默认等待并保存 MP3，可选 WAV，也可异步提交后在同一空间查询，链接 24 小时有效。 | 不套用到 ASR 的 `--out`、JSON 保留期限或本机播放副本。 |
| 101 | 2.28.0 | 音乐仅支持北京空间专属域名，需中国站单独开通，默认含可听水印。 | 同为北京地域不代表端点要求相同，ASR 无需为此开通音乐服务。 |
| 102 | 2.28.0 | ParseX 解析和抽取可经 `--file-url` 直传本地文件，需 OAuth，控制台 OSS 对象提交后不自动删除。 | 不能替代识别的临时 OSS。热词 Excel 保持内存解析，不上传到文档服务。 |
| 103 | 2.28.0 | Wan/Happy 未开通时提供开通链接，失败任务查询仍可退出 0 并在 JSON 带 `hint`。 | 针对图像和视频。识别仍依据自身退出码、错误及原始 JSON，不套用该成功语义。 |
| 104 | 2.28.0 | 视频帮助按型号列出分辨率档位，4K 限 Prime，Wan 2.7 限 720P/1080P，校验不变。 | 本机仅处理录音音轨，无视频分辨率参数。 |
| 105 | 2.28.0 | 固定共享主机且模型强制要求空间域名时，提前拒绝并阻止自动建 Key。 | **核对共享鉴权**。`speech recognize` 未声明 `requiresModelWorkspace`，此拦截不强制 ASR 改用专属主机。显式地址阻止自动建 Key 的条件仍见 2.23.0。 |
| 106 | 2.28.0 | `bailian-gen` 遇未开通错误需给链接并等待用户开通，不自行换模型或生成替代品。 | 规则针对生成 Skill。本项目固定 ASR，未开通错误不会触发 401/`InvalidApiKey` 专用恢复。 |
| 107 | 2.28.0 | 遥测中 `--download` 路径改记为布尔意图。 | **共享遥测**。MemoFlow 使用 `--out` 并禁用遥测，继续隐藏原始录音路径和签名 URL，不把修复范围扩大到全部参数。 |

## 历史批次：2.10.5 → 2.14.0

核对日期：2026-11-29。本轮从当时固定2.10.5适配到官方最新正式版2.14.0，适配时MemoFlow项目版本为0.1.6；随后纳入v0.1.7发布准备。本节记录上游证据及适配决定，最终安装、全量测试与双包结果见本节验证摘要及ACCEPTANCE，文末历史结果单独保留。

### 2.14.0 适配结论

现有固定ASR参数、北京地域、浏览器登录及原始JSON保存契约无需改写。`speech/recognize.ts`、ASR路由和即时热词解析与2.10.5逐字相同，但其共享依赖有实际变化：2.12.0调整轮询末尾的等待，2.13.0增加退出前输出刷新，2.14.0扩展HTTP业务错误解析。直接复用这些官方实现，不增加本机轮询、输出刷新或错误兼容层。随后用户要求的单次账号鉴权恢复由MemoFlow编排既有BL命令实现，属于产品流程变更，不是BL升级强制要求或BL自带的自动重登。

本轮未发现可删除的本地生产补丁或重复云端实现。新增语音生成/音色、翻译、视频、训练、MCP及云Skill管理均有明确独立消费者，不能替代MemoFlow的录音识别、热词校验、Word/Excel/Markdown生成、持久本机校对稿或ZIP更新器。MCP与Skill的破坏性默认值和可能产生费用的服务激活已完整记录；当前执行路径不会调用它们。

MemoFlow继续设置`DO_NOT_TRACK=1`、`NO_UPDATE_NOTIFIER=1`，并以`npm ci --ignore-scripts`安装工作目录的固定BL。上游新增安装统计与遥测归因不要求增加本机统计配置；现有禁用路径仍在。BL新增的OpenAPI `hint`不被MemoFlow的状态/错误回执透传，不能宣传为已实现的页面改善或现场网络故障修复。

### 本轮固定版本与来源

2026-11-29实际读取官方GitHub `releases/latest`、版本Release API、npm packument及`bailian-cli/latest`，并执行`git ls-remote --tags`及明确标签fetch。GitHub最新正式Release与npm `latest`均为**2.14.0**；前者发布于2026-11-27 09:19:38 UTC，npm发布于同日09:57:36.136 UTC。npm的其他命名dist-tag含预览构建，本轮不选择它们。

| 版本 | CHANGELOG日期 | 固定标签提交 | 发布依据 |
| --- | --- | --- | --- |
| 2.10.5（基线） | 2026-11-23 | `84e54dc3497c1576bce51a6977c61847e0d5450f` | [Release](https://github.com/modelstudioai/cli/releases/tag/v2.10.5) |
| 2.11.0 | 2026-11-24 | `58789dbef1d20cef2192b16d51b82e952f8c953c` | [固定版本日志](https://github.com/modelstudioai/cli/blob/58789dbef1d20cef2192b16d51b82e952f8c953c/CHANGELOG.zh.md)、[npm版本](https://registry.npmjs.org/bailian-cli/2.11.0) |
| 2.11.1 | 2026-11-24 | `9bcdc5714bf66dc4dfa4f34f2b801c596cb62cc9` | [Release](https://github.com/modelstudioai/cli/releases/tag/v2.11.1) |
| 2.11.2 | 2026-11-24 | `c6c97545974e30a783455aa3ca750a155584d6d4` | [Release](https://github.com/modelstudioai/cli/releases/tag/v2.11.2) |
| 2.12.0 | 2026-11-25 | `cd88751d74cb9cd6d5a8408ca0ff2dc9afa713ab` | [Release](https://github.com/modelstudioai/cli/releases/tag/v2.12.0) |
| 2.13.0 | 2026-11-27 | `a62ebcc5a11b3fbf7227806bf6f8cd93525d02db` | [Release](https://github.com/modelstudioai/cli/releases/tag/v2.13.0) |
| 2.14.0（目标） | 2026-11-27 | `5ef7a89adc4437aac7c8cf122428f0148c59973b` | [Release](https://github.com/modelstudioai/cli/releases/tag/v2.14.0)、[npm版本](https://registry.npmjs.org/bailian-cli/2.14.0) |

来源：[目标中文CHANGELOG](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/CHANGELOG.zh.md)、[英文CHANGELOG](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/CHANGELOG.md)、[完整源码比较](https://github.com/modelstudioai/cli/compare/v2.10.5...v2.14.0)。区间共六个版本、**29个顶层日志条目（5+2+4+3+9+6）**；下表每行对应一个顶层条目，子能力完整写在行内。

2.11.0的Git标签和npm版本存在，npm发布时间为2026-11-24 07:38:12.683 UTC；但本轮按tag读取Release API返回404，官方最近100条Release列表中也没有该项。故该版以固定CHANGELOG、标签源码和npm记录补齐，不虚构Release正文。其余五份Release与目标英文CHANGELOG对应条目已逐项核对。公开API正文、中英日志、npm元数据、标签源码及消费文件blob比较保存在被忽略的`.runtime/bl-2.14.0-upstream/`；Git缓存复用上轮`.runtime/bl-2.10.5-upstream/cli`，原检出保持。

### 2.10.5之后的完整变化与决定

| # | 版本 | 官方变化（含子项） | MemoFlow影响、复用机会与处理 |
| --- | --- | --- | --- |
| 1 | 2.11.0 | 新`speech voice`组：clone用参考音频注册；CosyVoice/Qwen-Audio走voice-enrollment并由同target-model的synthesize使用，Omni指定qwen3.5-omni-flash/plus及日期后缀走qwen-voice-enrollment并由omni使用，拒绝realtime目标；design以文字设计CosyVoice/Qwen-Audio音色并保存一次性预览，不支持Omni；list/get/update/delete/preview管理音色，Omni仅支持clone/list/delete。 | **后续语音合成候选，当前无调用。** 说话人区分/人工姓名是转写标注，不是克隆音色；不上传参考声音或引入音色资源。若未来生成语音，应复用原生注册与型号匹配，不改当前ASR模型。 |
| 2 | 2.11.0 | 新`speech generate`：text-prompt及可选@voice1…@voice3参考音频生成播客/对话音频，audio仅WAV/MP3/OGG Opus；默认北京MaaS端点要求Workspace ID，不接受系统或克隆voice ID。 | **后续内容生成候选。** 当前读取录音而不生成云端语音，本机回听MP3是现有录音的播放副本，不能由生成模型替代；不增加workspace参数。 |
| 3 | 2.11.0 | 新Qwen-MT入口：`text translate`支持flash/plus/lite、term术语对及可选流式；`image translate`默认qwen-mt-image，可选2.0，保留图片排版，支持等待/async；`omni translate`用qwen-mt-uni翻译文档/图片/音频，支持术语表、敏感词及等待/async。 | **后续翻译候选。** 页面双语来自本地文案，转写原稿保留原语言；这些云端翻译不能替代当前界面i18n、ASR上下文或文档writer。新增服务不在单次录音授权内。 |
| 4 | 2.11.0 | 全局`--biz-from`让skill/agent/产品声明调用来源，用于按来源统计PV/UV。 | **共享参数新增，当前关闭遥测。** 参数可省略，不改变现有argv；不因上游统计建议而添加来源标识或开启遥测。`buildSettings`只读取本次flag，不写Profile；args解析器不变。 |
| 5 | 2.11.0 | `bl update`及自动更新从官方npm registry安装，与版本检测同源，避免镜像滞后造成误报升级成功。 | **不能替换MemoFlow安装更新。** 当前禁用BL后台更新，并通过本机bootstrap以精确锁安装；MemoFlow的update.py还负责Skill资源和版本边界。保留原生npm锁及已有测速/失败处理，不改成全局BL更新。 |
| 6 | 2.11.1 | 通用文件下载穿过符号链接写真实文件，保留链接，不把链接替换为普通文件。 | **共享下载工具已核对，ASR不经过该工具。** recognize直接fetch转写JSON后writeFileSync保存out；本机结果路径明确拒绝重定向。不能用该变化取消本机路径保护，也不能声称ASR out新增链接写入或原子下载。 |
| 7 | 2.11.1 | speech generate云端生成成功但下载失败时，错误包含可重新下载URL，无需再次生成。 | **当前无调用。** 此恢复指引不等于ASR task_id恢复；当前单次账号鉴权恢复也不依赖该能力，不透传可能含签名URL的hint。 |
| 8 | 2.11.2 | 决策模型流水线：dataset generate从workload.json合成带标注样本；dataset split切分JSONL训练/评估集；finetune decision create提交LoRA/efficient_sft，dataset validate支持决策样本。 | **后续训练候选。** 当前热词Excel/原始转写JSON/校对草稿不是决策训练样本；不以训练数据合成替代真实录音或本机校对，当前不提交训练。 |
| 9 | 2.11.2 | 新finetune train-options从Console查询动态选项定义、默认值及合法组合，training-type默认sft；该版以training_options:null表示无选项。 | **后续训练配置候选。** 当前固定公共ASR不查训练选项；目标版对null与未知模型的细化见第19/20项，不能沿用本条历史null语义处理目标版。 |
| 10 | 2.11.2 | finetune text create增加modality/reasoning-mode，供动态训练选项模型使用。 | **当前无影响。** MemoFlow识别language、speaker-count和diarization不是训练模态/推理模式；不增加表单字段。 |
| 11 | 2.11.2 | finetune params/text create有Console登录时查询一次动态选项，补默认并拒绝非法值/组合；无登录时warning并透传；params JSON新增precheck。 | **后续训练前检候选。** 当前ASR无该接口消费者，API Key模式不因此需要Console登录；继续本机已有媒体/热词规则，不引入训练前检。 |
| 12 | 2.12.0 | 新video retalk，videoretalk模型、仅北京，video/audio接受URL或本地文件；多人输入可用ref-image/face-threshold，音频更长可用video-extension。 | **当前无影响。** 当前音视频输入仅取音轨识别，不生成口型视频；不替代声道合并或回听。此版带来的共享轮询调整另见源码补充。 |
| 13 | 2.12.0 | 新video style，video-style-transform、仅北京，style 0–7八种预设，输入公网视频URL；可选fps/animate-emotion/min-len/super-resolution，提示词编辑仍video edit。 | **当前无影响。** 当前不编辑视频画面，不能用生成服务代替媒体探测或本机音频准备。 |
| 14 | 2.12.0 | speech synthesize及Profile default_speech_model默认由cosyvoice-v3-flash改为qwen-audio-3.1-tts-flash；CosyVoice音色须显式使用原型号。 | **当前无影响。** 这是TTS默认值，当前显式固定qwen-audio-3.1-asr-flash-filetrans，不跟随更换ASR型号或Profile。 |
| 15 | 2.13.0 | 新finetune preset-datasets，以base-model/training-type及可选model-version列预置数据集；原样保留dataset_code/title/desc，空清单也成功。 | **后续训练资料候选。** 当前音频、热词及草稿均是本机用户资料，不从预置训练目录获取。 |
| 16 | 2.13.0 | text create增加augmentation-types及按位置对应的augmentation-ratio，两者同时提供，倍率0.0–2.0，编码转小写；提供types即开启数据增强。 | **当前无影响。** 云端训练混合倍率与本产品识别增强无关，不改变热词权重或上下文。 |
| 17 | 2.13.0 | text create的datasets/validations接受oss://bucket/object key，服务端原地读取，跳过本地校验、上传及样本数前检；oss-region默认cn-beijing并原样发送。 | **不能替代当前临时OSS上传。** 此为训练集挂载，不是speech recognize的录音上传policy或结果地址；当前本机录音校验、单次上传和固定地域保持。 |
| 18 | 2.13.0 | auth login --open-api不带AK/SK时打开AccessKey配置页，no-browser只打印，并给后续命令；同时提供两key仍校验保存；auth status缺OpenAPI凭据时提供该引导。 | **共享登录/status入口已核对。** MemoFlow调用--console或读取.env中的模型Key，没有--open-api调用；status既有api_key/console结构保持，仅hint扩展。不能把OpenAPI配置引导当成当前浏览器授权的新步骤。 |
| 19 | 2.13.0 | BREAKING：train-options未知模型且无动态选项，不再成功返回null，改用法退出码2且stdout为空。 | **当前无调用，破坏性变化保留。** 固定ASR不动态查询训练目录；未来训练消费者必须处理退出码，不用空stdout推断无需选项。 |
| 20 | 2.13.0 | train-options成功结果新增status，区分configured、not_configured（目录确认但无选项）、unverified（目录查询失败）。 | **后续训练候选。** 该status不是本机任务执行状态，不替代JSON_READY或已保存校对草稿版本。 |
| 21 | 2.13.0 | text create缺省n_epochs/batch_size/max_length时，按模型参数配置默认值补齐，满足创建接口必填要求。 | **当前无影响。** 不为ASR选项引入训练默认值或更改已确认快照；未来训练可复用原生补值。 |
| 22 | 2.13.0 | 命令退出前刷完stdout/stderr，慢管道/重定向不再因过早退出截断输出。 | **直接相关，复用官方修复。** MemoFlow使用Popen.communicate读取状态JSON和stderr错误；保留现有等待与脱敏解析。成功及普通错误路径无flush硬时限；SIGINT另有短deadline，JSON模式不添加纯文本flush警告。不能据此移除外层7500秒ASR上限或自动重启命令。 |
| 23 | 2.13.0 | OpenAPI后续命令保留console-site/config，慢系统浏览器打开报告未确认而非失败。 | **共享浏览器工具有新增可选参数，当前console调用保持。** openPath新增可选timeoutMs，默认不启用；login-console源码不变，其调用不传新超时。不要宣传当前console登录超时已修复；目标源码还修正AK/SK实际保存分支的console-site传递，当前不使用。 |
| 24 | 2.14.0 | MCP get查看详情；自定义服务可create/update/delete，官方/自定义服务支持批量activate/deactivate；mcp tool search/list/call通过OpenAPI搜索、列出和调用工具。 | **后续外部工具候选。** 当前指定ASR模型走REST而非auto/MCP，不注册、管理或调用MCP服务。不得用其替代本机工具调用或在转写中新增资源操作。 |
| 25 | 2.14.0 | skill search搜索官方和工作空间私有Skill；code选云端、name选公共OSS；安装可选Agent和用户/项目范围；云Skill支持固定版本、更新差异预览和离线移除。 | **不能替代MemoFlow的ZIP安装与更新协议。** 当前交付本地asr-transcription ZIP、固定受管清单和私有运行时，不是百炼云Skill目录安装；不迁移用户安装或凭据。未来若增加云Skill分发才评估原生生命周期。 |
| 26 | 2.14.0 | BREAKING：mcp list改用普通百炼API Key，并返回本地Agent注册信息。 | **当前无调用。** 当前ASR本就使用模型Key，但不读取MCP清单；不能把该要求扩大为登录新增授权或读取用户Agent配置。 |
| 27 | 2.14.0 | BREAKING：skill list/update默认云端目录；保持OSS行为须分别用list --source oss和update --all。 | **当前无调用，迁移路径已记录。** MemoFlow更新调用scripts/update.py，不调用bl skill update；不改变日检来源。上游自身更新的Skill同步命令也改为--all，当前禁用BL自更新。 |
| 28 | 2.14.0 | mcp connect及skill add默认激活所需未启用MCP，可能计费；dry-run可预览，分别用and-activate=false或with-mcp false跳过。 | **当前无调用，新增副作用边界明确。** 本轮只安装CLI包和运行ASR/本机合约，不执行连接或Skill安装命令；不把包升级当成服务开通授权。若未来采用这些能力须按具体任务选择，不能默认为无外部副作用。 |
| 29 | 2.14.0 | mcp tools读取后续分页，返回多页完整工具清单。 | **后续MCP发现候选，当前无影响。** ASR不消费工具列表；不替换本机任务查找或转写结果解析。 |

### 共享源码的额外变化与兼容边界

沿用上次44个消费/配置/依赖路径，比较2.10.5与2.14.0 Git blob：**20个相同、24个变化**；变化项包含四个仅改版本字符串的包元数据。清单位于`consumer-comparison.json`。源码证据与声明的Release功能分别看待，下列变化虽未都独立列为顶层发布条目，也已纳入适配判断。

| 版本／范围 | 源码证据与实际行为 | 处理决定 |
| --- | --- | --- |
| 2.12.0轮询 | [polling.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/runtime/src/utils/polling.ts)每次非终态响应后先查剩余时间，sleep取interval与剩余预算较小值；耗尽则抛TIMEOUT=5。 | **直接消费。** 避免最后再完整等待5秒，复用官方实现。未给正在进行的HTTP请求附剩余总预算，不能称严格3600秒墙钟截止，也没有重传或云端取消。 |
| 2.14.0模型HTTP错误 | [http.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/core/src/client/http.ts)、[errors/api.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/core/src/errors/api.ts)增加requestId及error_code/errorCode/error_msg/errorMsg别名，HTTP成功但success=false且有这些错误字段时也抛业务错误。 | **直接消费。** 既有error.message/api_code/http_status/request_id输出字段保持，MemoFlow解析器可直接接收；不把服务端业务失败当成功，也不额外复制上游判断。建议本机合约覆盖此新响应形状。 |
| 2.11.1首次安装统计 | [postinstall.js](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/cli/postinstall.js)新增全局npm首次安装install.json及一次上报；[tracker.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/core/src/telemetry/tracker.ts)新增显式安装事件入口；后续普通命令不补报首次安装。 | **安装边界已核对。** 本项目私有npm安装带ignore-scripts，且DO_NOT_TRACK=1使安装记录及上报提前返回。旧文档“postinstall只预取Wiki”不再是目标源码的完整描述，应同步现行来源说明；无需新增禁用层或清理器。 |
| 2.13.0遥测站点 | [client.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/core/src/client/client.ts)、[request-signals.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/core/src/client/request-signals.ts)记录本次请求origin/service plane；[sink.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/core/src/telemetry/sink.ts)按国内/国际站点建立Tracker并等待本地JSONL/远端上报。 | **共享代码变化但遥测关闭。** 内存请求归因可执行，tracker在telemetry=false时直接执行业务并返回，不调用sink、不创建uid；flush不主动初始化。继续既有DO_NOT_TRACK，不把内存记录误说成持久或远端上报。 |
| 2.13.0Key校验常量提取 | [login-api-key.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/commands/src/commands/auth/login-api-key.ts)将既有普通地域/已知端点移入[model-endpoints.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/core/src/config/model-endpoints.ts)供遥测复用，候选值不变。 | **现行凭据选择无行为变化。** 网页仍保存.env，console回调仍直接持久化凭据，不增加在线Key验证。 |
| 2.14.0通用命令执行边界 | [middleware.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/runtime/src/middleware.ts)增加requiresApiKey/defaultApiBaseUrl；[preparation.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/runtime/src/preparation.ts)用finally释放prepare临时资源，并支持自定义dry-run。 | **共享入口已核对。** recognize无这些可选声明、无prepare，仍强制apiKey后直接run；MemoFlow显式base-url保持优先。MCP/Skill的自动激活不会从此扩散到ASR。 |
| 上传及下载工具 | [upload.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/core/src/files/upload.ts)只扩展带codecs/charset的DataURI脱敏和导出audioMimeForPath；[download.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/runtime/src/utils/download.ts)改为临时part+pipeline+最终重命名，并保留链接目标权限。 | **当前OSS上传实现不变，ASR不调用downloadFile。** 临时上传policy仍15秒，上传预算、原生HTTP及外层进程时限保持；本机write原稿/校验稿是独立消费者，不能直接删掉。 |

保持相同的核心路径包括：`speech/recognize.ts`、`client/asr-routes.ts`、`speech/vocabulary-input.ts`、`client/transport.ts`、`auth/resolver.ts`、`refresh-token.ts`、`store.ts`、`auth/login-console.ts`、`config/set.ts`、`proxy.ts`、`args.ts`、`output/reporter.ts`、`console/gateway.ts`、`client/console-session.ts`、`errors/base.ts`与`codes.ts`。recognize仍下载`transcription_url`后将单结果对象写入`--out`；当前固定型号不进入auto/MCP分支。保持原始JSON契约，不新增task_id恢复；仅账号模式首次HTTP401且InvalidApiKey时，由本机用例保存原错误、重新授权并在同一执行流程再识别一次，详见[认证与执行](DEVELOPMENT.md#认证与执行)。

输出刷新证据：[create-cli.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/runtime/src/create-cli.ts)、[flush.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/runtime/src/output/flush.ts)、[error-handler.ts](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/runtime/src/error-handler.ts)。入口runToExit跟踪每次写入回调，成功后flush再退出；普通错误也先flush；SIGINT短预算收尾，EPIPE仍直接退出。MemoFlow communicate本就持续读取管道，无需为此自建刷新或重启命令。

Node与依赖：[CLI package.json](https://github.com/modelstudioai/cli/blob/5ef7a89adc4437aac7c8cf122428f0148c59973b/packages/cli/package.json)及其core/commands/runtime发布包engines仍`>=18.17.0`，四份源码package.json只改版本。官方pnpm锁、workspace配置和根开发Node要求保持，MemoFlow Node24.21.0满足。本项目npm锁由包管理器从官方registry重新生成，59个entries数量不变，共6个版本变化：四个BL包2.10.5→2.14.0、bare-fs 4.8.5→4.8.7、tar-stream 3.2.2→3.3.0；没有新增包名，Undici仍6.29.1。差异证据在`.runtime/bl-2.14.0-lock-changes.json`；不能由官方pnpm锁未变推断本机锁完全相同。

### 本轮实现与验证范围

本轮最小适配为npm精确锁定CLI/core/commands/runtime 2.14.0，更新固定版本常量、当前来源链接及版本图注；不改变固定ASR模型和用户工作目录/已安装Skill。合约测试的bad port修复属于本机HTTP夹具：Fetch禁止端口可能在网络请求前拒绝，不能通过更换云端模型、代理或重传录音解决，也不能归因于本次BL升级。

上游调查已完成版本/来源确认、六版29条日志核对及相关源码差异阅读。独立工作目录`.runtime/bl-2.14.0-workspace`已完成BL2.14.0安装，bootstrap返回installed，doctor的issues为空；使用私有Python3.12.10/Node24.21.0。升级适配阶段595项Python、77项前端、5项Edge及类型检查通过，覆盖现有上传/提交/轮询/out、固定参数、default Profile、console登录参数/status JSON、代理继承、错误JSONL及包边界。新增HTTP200业务失败两种字段形式均由真实BL规范化并进入现有额度提示；本机合成登录验证凭据和独立status，不要求同进程模拟浏览器先完成响应。两包源码/CRC/运行时SHA及解压后bootstrap、doctor、网页启动与取消通过。该阶段未执行真实授权或云端ASR。

随后2026-11-30完成真实账号模式的新旧BL对照，并验证首次401/InvalidApiKey后，原transcribe自动发起官方授权、授权成功后同任务再次识别并交付三格式。自动恢复实现后的Python全量609项通过；详细前提、测试范围及候选包摘要见[ACCEPTANCE](ACCEPTANCE.md)。未专门测试慢消费者管道，也未执行上游训练/MCP服务。

## 历史批次：2.10.1 → 2.10.5

以下保留2026-11-23的当时调查与验证事实。其中“当前”“本轮”均指该历史批次；现行版本、源码变化与验证范围以上方2.14.0章节为准，不将旧批次结论套用到新版本。

### 百炼 CLI 2.10.5 适配与复用审查

核对日期：2026-11-23。当前本地适配2.10.1→2.10.5，MemoFlow版本保持0.1.6；尚未提交或发布。下方逐项记录官方变化及当前调用边界，历史审查保留在文末。

## 结论

没有发现要求 MemoFlow 修改 ASR、浏览器登录、上传、超时、轮询或原始 JSON 保存协议的破坏性变化。共享入口的直接变化是 2.10.4 支持小写代理变量作为兜底，以及网络拒绝错误的恢复提示；可直接使用官方代理行为，无需本地增加代理转换。MemoFlow 当前回执有意不透传 BL `hint`，因此新版网络指引不会自动成为 MemoFlow 用户可见改进，不能宣传为现场网络故障已解决。

2.10.4 的 CPython/dashscope 运行时仅服务 RL/OPD 沙箱提交，支持 macOS/Linux，不能替换 MemoFlow Windows 私有 Python/Node 或 bootstrap/doctor。新增训练、蒸馏、路由及容量计费操作没有当前业务消费者；不接入现有单录音流程。不需要修改固定 ASR 模型或北京地域，也未发现可删除的本地补丁或重复实现。

## 固定版本与完整来源

实际执行 `git ls-remote --tags https://github.com/modelstudioai/cli.git 'v2.10.*'`；随后将五个明确标签 fetch 到 `.runtime/bl-2.10.5-upstream/cli`，检出目标固定提交。

| 版本 | CHANGELOG 日期 | 标签提交 | Release |
| --- | --- | --- | --- |
| 2.10.1（基线） | 2026-11-13 | `98ceadc00e00bd5043f266ba3781268e6b83b12f` | [基线发布](https://github.com/modelstudioai/cli/releases/tag/v2.10.1) |
| 2.10.2 | 2026-11-17 | `4f562d087362ec457dc4d7dbd9dbc2069b0d7113` | [2.10.2 发布](https://github.com/modelstudioai/cli/releases/tag/v2.10.2) |
| 2.10.3 | 2026-11-18 | `55a5eec03af31018294b339c032173c649bb31ab` | [2.10.3 发布](https://github.com/modelstudioai/cli/releases/tag/v2.10.3) |
| 2.10.4 | 2026-11-20 | `50e66d2bde6935ae32d2ed4f7b3d512a2ef88a6b` | [2.10.4 发布](https://github.com/modelstudioai/cli/releases/tag/v2.10.4) |
| 2.10.5 | 2026-11-23 | `84e54dc3497c1576bce51a6977c61847e0d5450f` | [2.10.5 发布](https://github.com/modelstudioai/cli/releases/tag/v2.10.5) |

固定 [中文 CHANGELOG](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/CHANGELOG.zh.md)、[英文 CHANGELOG](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/CHANGELOG.md)、[完整比较](https://github.com/modelstudioai/cli/compare/v2.10.1...v2.10.5)。四版共 **12 个顶层日志条目（1+1+5+5）**，为完整呈现子能力，下面展开 **20 行**，不是 20 个独立 Release 条目。2.10.2 Release 只有简短的 PR #324 链接，细节取固定 CHANGELOG 与 [PR #324](https://github.com/modelstudioai/cli/pull/324) 对应提交；不能称四份 Release 正文全部与 CHANGELOG 一致。

官方 GitHub API Release JSON 已保存 `release-2.10.{2,3,4,5}.json`，目标两份 CHANGELOG 保存于审查目录。GitHub API 匿名读取成功；浏览器 web 工具对这些 URL 返回 DisabledError，已用官方 API/raw/git 正常取得证据，没有读取或打印认证凭据。

## 完整变化、关联能力与处理决定

| # | 版本 | 官方变化（包含全部子项） | MemoFlow 影响、复用机会与处理 |
| --- | --- | --- | --- |
| 1 | 2.10.2 | `monitor delivery enable`、`log audit enable`、`log inference enable` 不再自动创建服务关联角色；先查角色状态，缺失时中止并给出双语手工授权及模型可观测文档指引。 | **当前无调用，权限语义变化已记录。** 这是云端监控/日志投递的 SLR，不是 CLI 匿名遥测、API Key 校验或浏览器授权。当前不初始化 SLS 或授予跨服务角色；未来若增加云端可观测能力应直接复用官方检查，不恢复自动创建。 |
| 2 | 2.10.3 | `workspace list` 不再只读网关默认首 10 条；分页列出可访问空间。遥测、告警、日志、数据集、文件、部署命令的 Console 空间解析也覆盖后续页。 | **共享 Console 能力改善，当前 ASR 路径不依赖空间清单。** 当前凭据固定工作目录/default，清理外部 BAILIAN_WORKSPACE_ID，不动态选择 Console 空间。浏览器回调仍直接持久化凭据，auth status 仍读本地；不新增业务空间发现或迁移。未来查询可复用原生分页。 |
| 3 | 2.10.4 | 新 `finetune rl authorize` 检查白名单、SLR、业务开通；缺角色给手工授权指导，绝不自动创建。`--authorize` 开通 RL 训练模式，高风险需 `--yes`。 | **后续训练候选，当前无影响。** 热词、上下文及纪要偏好不是云端 RL 授权；不在录音确认中顺带开通训练或授权资源。 |
| 4 | 2.10.4 | 新 `finetune rl run` 可用 flag/YAML 提交并打包 Rollout/Reward 代码，在托管 OS 沙箱 Python 运行时执行，仅 macOS/Linux；消耗计费 MTU，经过 dry-run→明确确认→yes；watch 到终态，超时不取消云任务。 | **后续训练候选，当前 Windows 产品不适用该提交运行时。** 不用它替换 ASR 提交/轮询、一次执行边界或会话确认；当前不创建训练任务。 |
| 5 | 2.10.4 | 新 RL `get/list/watch/logs/cancel/delete` 通过共享 fine-tunes 后端管理任务；get 保留完整 OpenAPI 响应，包括数据集和 MTU 规格/容量。 | **后续训练管理候选。** fine-tunes 任务不是 ASR task_id/job_id；这些取消/删除操作不能用于恢复或取消现有转写。原始转写 JSON 保存保持 recognize 原生实现。 |
| 6 | 2.10.4 | 新 `finetune opd authorize/run/params/get/watch/logs/cancel/delete`，以平台注册教师模型执行纯模型在线蒸馏 `pg_opd`；run 支持计费提交前 dry-run，params 查学生基座支持的训练超参数。 | **后续模型蒸馏候选。** 当前使用公共固定 ASR，无教师/学生模型、训练数据或 MTU 消费者；不把偏好反馈学习提前实现为 OPD，不替换热词校验。 |
| 7 | 2.10.4 | 新 `finetune runtime prepare` 从审查后的多源清单下载固定 CPython+dashscope，SHA256 校验、镜像回退、缓存复用；支持 BAILIAN_RL_PYTHON_MIRROR、BAILIAN_RL_PIP_INDEX_URL、BAILIAN_RL_RUNTIME 开发运行时覆盖。 | **原生运行时能力，但不能替换现有安装器。** 它服务 RL/OPD，清单仅 darwin/linux，Python 3.11.9、dashscope 1.25.23；MemoFlow 用 Windows Python 3.12.10、Node 24.21.0 及文档/媒体依赖。保留既有 runtimes.json、bootstrap 和锁依赖，不引入第二套运行时。 |
| 8 | 2.10.4 | 新 runtime doctor 验证凭据禁读、home 重定向、SDK 导入、代理出口管控；宿主出站可达性是增强检查，网络被 agent 沙箱阻断时给指导。 | **不能替换 MemoFlow doctor。** 检查对象是 RL/OPD 执行沙箱，不是安装、BL 版本和文件转写前提；不为 ASR 增加网络探测、训练 SDK 或权限流程。 |
| 9 | 2.10.4 | 新 runtime clean 回收孤儿任务目录和旧运行时，支持 dry-run，当前基线运行时不删。 | **当前无影响。** 其目录不属于 MemoFlow 原录音、任务和结果管理；不调用它清理用户工作区，也不增设清理器。 |
| 10 | 2.10.4 | EPERM/EACCES/ENETUNREACH/EHOSTUNREACH 连接级拒绝增加双语执行环境/出站网络指引，建议放行网络、普通终端或 HTTPS_PROXY；运行时下载错误保留底层 errno。 | **直接涉及共享错误提示，实际传播边界已核对。** BL 的网络分类/退出码/JSON 字段未改，只改 hint；MemoFlow explain_cli_error 读取 message/api_code/request_id/http_status，不透传 hint/cause。沿用脱敏回执和人工按证据恢复，不自行诊断所有拒绝都是沙箱，不声称网页获得该 hint。RL 下载 errno 不进入现有安装链。 |
| 11 | 2.10.4 | 大写 HTTP_PROXY/HTTPS_PROXY/NO_PROXY 未设置时，小写 http_proxy/https_proxy/no_proxy 作为兜底，大写优先。 | **直接相关，可直接复用。** MemoFlow child_environment 原样继承网络设置，BL 自己安装 EnvHttpProxyAgent；不新增代理规范化、全局设置或重试。源码用 nullish coalescing：已存在的空白大写值不会触发小写兜底；Windows 环境本身大小写不敏感，不能凭此宣称 Windows 新增两套独立变量优先级。建议执行现有代理继承回归，必要时纯对象验证 pick 规则。 |
| 12 | 2.10.5 | 新 `deploy router versions` 分页返回后付费模型路由 plan=mr 的版本、支持策略、候选模型。 | **后续模型路由候选。** 当前显式固定 ASR 模型，不选择候选模型或路由版本；不修改模型来源。 |
| 13 | 2.10.5 | `deploy router create` 接收 name/route-version/strategy（EFFECT_FIRST/COST_FIRST）/candidates；创建即 RUNNING，dry-run→确认→yes。 | **后续部署候选，当前无影响。** 现有 ASR 使用公共模型不创建部署，不引入计费路由或动态模型选择。 |
| 14 | 2.10.5 | `deploy router list/get` 查询路由，get 验证目标 plan=mr。 | **后续资源管理候选。** 本地任务列表和识别回执不是模型部署，不替换本地查询。 |
| 15 | 2.10.5 | `deploy router update` 更新 RUNNING 路由的指定项，保留省略字段；candidates 整体替换候选列表。 | **当前无影响。** 无路由配置消费者，不能将可变路由更新引入已冻结转写任务；未来使用时注意整表替换语义。 |
| 16 | 2.10.5 | `deploy router delete` 确认后永久删除路由，RUNNING 不必先停止。 | **当前无影响。** 当前不创建或删除部署，不能用于删除 MemoFlow 转写记录。 |
| 17 | 2.10.5 | 新 `deploy capacity auto-renew enable/disable` 对单个预付费容量实例控制自动续费，cycle Day/auto-renewal-duration；两者均高风险计费，支持 dry-run 和实例能力预检；不支持 8 小时闲时实例。 | **当前无影响。** 当前公共 ASR 不购买预付费容量，不接入自动续费或与免费额度错误恢复混用。 |
| 18 | 2.10.5 | `deploy capacity create`、`deploy text create --plan ptu` 可用 pricing-cycle Hour/duration 8/auto-renewal false 买预付费 8 小时闲时容量；PTU 还需 service-tier ptu_default；服务端验证北京 22:00–24:00 售卖窗口和模型支持；不许变配、续订、自动续费、释放、退订，到期自动失效。 | **当前无影响。** 这是模型部署计费窗口，不是 ASR 音频时长、上传有效期或等待超时；不改当前录音限制和 PROCESS_SECONDS。 |
| 19 | 2.10.5 | PTU `deploy text create --thinking-output-tpm` 不再被本地一概拒绝，由服务端依模型校验。 | **后续文本模型部署候选。** 当前文件识别无 thinking-output-tpm，后续纪要也不因此需要 PTU；不加思考容量选项。 |
| 20 | 2.10.5 | 通用 `deploy delete` 识别 plan=mr，允许 RUNNING 模型路由不经停机直接删除。 | **当前无影响，删除语义单独记录。** 当前无 deploy delete 调用，既有任务取消边界不变；未来路由删除复用官方能力，不自写绕过停机。 |

## 当前消费路径与源码补充

对旧审查的 29 路径逐项比较标签 Git blob，**26 相同、3 变化**。证据文件 `consumer-comparison.json` 同时记录基线与目标 blob；额外 15 路径在 `extra-comparison.json`（6 变化、9 相同）。两者路径没有重复，共 44 个核对路径，35 相同、9 变化。生产包版本文件只是版本字符串变化。

- 完全相同：speech/recognize.ts、client/asr-routes.ts、speech/vocabulary-input.ts、files/upload.ts、client/client.ts、client/http.ts、client/transport.ts、utils/polling.ts；固定 filetrans 路由、即时热词、context、说话人、提交、上传和结果下载保持。
- 完全相同：auth/login.ts、login-console.ts、login-api-key.ts、status.ts、core auth/resolver.ts、refresh-token.ts、store.ts、shared/local-server.ts、config/loader.ts、paths.ts；浏览器授权/本地状态与模型凭据解析保持。
- 完全相同：runtime args.ts、create-cli.ts、middleware.ts、output/reporter.ts、types/command.ts、errors/base.ts、codes.ts、api.ts、config/schema.ts；全局参数、错误码、JSON 字段及 stdout/stderr 边界保持。
- 完全相同：telemetry/tracker.ts、sink.ts、utils/update-checker.ts、packages/cli/postinstall.js、pnpm-lock.yaml、pnpm-workspace.yaml；现有 DO_NOT_TRACK=1、NO_UPDATE_NOTIFIER=1 和跳过 Wiki 预取的处理仍适用，未引入新的外部运行依赖。
- `runtime/proxy.ts`、`runtime/error-handler.ts` 的全部改动对应第 10/11 行；错误分类保持 NETWORK=6、TIMEOUT=5，BailianError 直通逻辑和 hint 与 message 分离保持。网络提示不是新增连接超时、重试或代理自动发现。
- `core/console/gateway.ts` 仅把 cornerstoneParam 构造与 HTTP/业务响应解释提取为函数；字段顺序/覆盖规则、请求时限及错误透传行为保持。额外检查 `client/console-session.ts`：request 通过新 dispatch 闭包共享惰性凭据签发与过期刷新；先执行请求、成功后提交凭据的顺序保持。不能笼统写所有共享鉴权文件字节未变。
- `client/endpoints.ts` 只新增部署自动续费和路由版本路径，不改变 ASR 路径。
- 2.10.3 工作空间“全量”有实现边界：每页 100，最多 100 页；无法识别新响应或缺 total 时回退旧单页读取，服务端错误继续抛出。正常网关可跨页，不能承诺任意旧网关都全量。此点来自 shared/workspace.ts。
- 除日志顶层条目外，2.10.4 源码伴随训练功能增加 `supports: {fineTune:true}` 的训练目录查询，训练/数据集 API 可选 X-DashScope-WorkSpace，finetune get 加 teacher_model、training_datasets、validation_datasets、MTU 字段，提取 dataset-input 供复用；这些在训练消费者内，不替换临时 OSS 上传或固定 ASR 模型解析。新增官方 `skills/bailian-opd` 的 preflight/submit/wait 资料和脚本也属于 OPD，MemoFlow 不随包附带或执行。

## 关键固定源码链接

- [recognize](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/commands/src/commands/speech/recognize.ts)：上传 L281、提交/轮询 L455 起、转写地址读取 L530、out 写入 L569 起；对单结果仍直接保存对象，多结果保存数组。
- [upload](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/core/src/files/upload.ts)、[http](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/core/src/client/http.ts)、[polling](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/runtime/src/utils/polling.ts)：时限实现均与基线一致。
- [proxy](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/runtime/src/proxy.ts)、[代理单测](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/runtime/tests/proxy.test.ts)：nullish 小写兜底和大写优先。
- [error-handler](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/runtime/src/error-handler.ts)、[network-diagnostics](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/core/src/client/network-diagnostics.ts)：四种拒绝码和 hint；后者的多层 cause 提取用于 RL 运行时，不等于既有所有命令错误都新增多层提取。
- [workspace](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/commands/src/commands/shared/workspace.ts)、[SLR 检查](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/commands/src/commands/shared/telemetry.ts)：分页及角色检查语义。
- [gateway](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/core/src/console/gateway.ts)、[console-session](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/core/src/client/console-session.ts)：等价提取。
- [Windows 隔离占位](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/core/src/isolation/os-isolation/windows.ts)、[RL 清单](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/core/src/rl-runtime/manifest.ts)：Windows RL 提交 fail-closed，不能据此说整个 BL 不支持 Windows。
- [CLI package.json](https://github.com/modelstudioai/cli/blob/84e54dc3497c1576bce51a6977c61847e0d5450f/packages/cli/package.json)：发布包 Node engines 仍 >=18.17.0；core/commands/runtime 同样保持。官方源码 monorepo package.json 的开发要求 ^22.18.0 || >=24.11.0 也未变；MemoFlow 私有 Node 24.21.0 满足，不能将 monorepo 开发要求误写成新运行要求。

## 适配与验证范围

最小适配是四个官方包锁定 2.10.5、同步固定版本常量和固定来源文档；现有 ASR、凭据、进程、网络、轮询、导出调用保持。正式项目版本是否递增属于发布任务，不由本次审查决定。

本轮采用隔离安装/doctor 及现有 BL 合约用例：模拟上传→提交→轮询→out，固定模型/热词/context/说话人；auth login 的 text 参数及 auth status JSON；default Profile/环境隔离；代理继承；错误 JSONL、退出码与脱敏字段；包内文件边界。新增小写代理行为可用官方 readProxyEnv 的纯对象 case 检查，不需要云识别；若只按现有 Windows 环境验证，应准确说明没有验证 POSIX 大小写并存环境。

无需为未调用的训练、路由、计费能力执行会产生资源的验证，也无需为相同 ASR 算法重跑真实录音。不能将源码一致性/模拟结果称为真实网络、用户授权、云端识别或 Windows RL 训练验收。保持上传 policy 的 15 秒、BL 请求/轮询、结果下载和外层进程时限各自边界；本轮没有“统一延长超时”的变化。



### 已执行检查

本项目npm锁由包管理器更新：除四个BL包外，原有间接依赖bare-buffer 3.7.2→3.7.3、bare-fs 4.8.4→4.8.5、bare-url 2.5.7→2.5.8按既有版本范围重新解析，没有新增包名。下述安装与合约测试使用这份实际锁；“官方pnpm锁未变”不等同于本项目npm锁的间接版本完全不变。

独立工作目录 `.runtime/bl-2.10.5-workspace` 通过官方归档准备Python3.12.10/Node24.21.0，创建新venv并联网安装BL2.10.5；复用已核对的运行时ZIP及wheel缓存，未复用旧BL安装。bootstrap成功，doctor的issues为空。`test_bl_contract/test_bl_upload/test_bailian/test_environment/test_bootstrap/test_installation/test_npm_install_contract/test_runtime_bootstrap/test_package` 共158项通过（240.037秒、无跳过）。覆盖实际新版BL与本机模拟服务、代理继承、凭据和输出/错误合约；没有真实云端识别或未使用训练能力调用。

BL版本适配只改固定版本、npm锁和官方来源元数据；额外项目审查及后续获准的业务修正记录在[REVIEW](REVIEW.md)。

## 历史审查记录

## 百炼 CLI 2.10.1 适配与复用审查

核对日期：2026-11-15。当前在dev适配官方2.8.4→2.10.1，MemoFlow项目版本沿用0.1.5；尚未发布本轮改动。上次记录见[v0.1.5的审查](https://github.com/hx101700/memoflow/blob/v0.1.5/doc/BL_COMPATIBILITY.md)。

### 结论

未从官方完整发布记录及当前消费文件比对中发现要求 MemoFlow 改写 ASR 调用或登录流程的破坏性变化。当前显式 `--output json/text`、`--config default` 与固定模型/北京URL符合新版要求。主要共享变化是参数校验、错误恢复提示及遥测延迟初始化；ASR、上传、HTTP、轮询、浏览器登录、状态响应和凭据解析相关实现保持。没有发现可以删除的本地重复实现，也不需要接入新的应用管理、训练、部署或额度控制命令。

两个必须准确记载的边界：

1. 2.10.0 将2.9.0新增应用控制面移至 `flow-agent`，旧 `app call/list` 仅弃用；此为外部应用管理命令变化，当前文件识别不调用。
2. 2.9.0官方日志称遥测uid替代device_id，但目标源码和测试表明新增持久匿名uid、底层Tracker仍保留device_id。MemoFlow的 `DO_NOT_TRACK=1` 使事件和sink调用被跳过，且初始化延迟至首次远端上报，因此不会创建新uid。不能照抄“device_id完全移除”。

### 固定版本与来源

`git ls-remote --tags https://github.com/modelstudioai/cli.git 'v2.8.*' 'v2.9.*' 'v2.10.*'` 已执行。区间 `(2.8.4,2.10.1]` 只有以下五个版本；目标中英 CHANGELOG 与五个 Release 正文一致，共 **21个顶层条目**（5+5+6+2+3）。为了完整覆盖应用管理的子项，下面展开为 **26行**，并非26条独立Release条目。

| 版本 | 日期 | 官方提交 |
| --- | --- | --- |
| 2.8.4（基线） | 2026-11-06 | `cadc301d078f0fd1f2c56f7bf94f32c55bbb055d` |
| 2.8.5 | 2026-11-10 | `fa8330c27862635f7d769c5488c33a06a47063d5` |
| 2.8.6 | 2026-11-12 | `0f870ab9053023844b410ae53ee11ffda7fba1df` |
| 2.9.0 | 2026-11-12 | `971a1cc91004c2cf7d92626c28af0f7c8c4a25da` |
| 2.10.0 | 2026-11-13 | `eef8336f608ef1681570f07c1d98096b01f2b6ea` |
| 2.10.1 | 2026-11-13 | `98ceadc00e00bd5043f266ba3781268e6b83b12f` |

官方资料：[固定中文CHANGELOG](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/CHANGELOG.zh.md)、[固定英文CHANGELOG](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/CHANGELOG.md)、[2.8.5 Release](https://github.com/modelstudioai/cli/releases/tag/v2.8.5)、[2.8.6 Release](https://github.com/modelstudioai/cli/releases/tag/v2.8.6)、[2.9.0 Release](https://github.com/modelstudioai/cli/releases/tag/v2.9.0)、[2.10.0 Release](https://github.com/modelstudioai/cli/releases/tag/v2.10.0)、[2.10.1 Release](https://github.com/modelstudioai/cli/releases/tag/v2.10.1)。

中英日志、逐版Release与源码归档均保存在被忽略的.runtime目录。目标提交由Git标签和官方API核对；29个主流程消费文件与tar.gz归档成员逐字一致，中文日志也与归档相同。

### 完整变化、关联能力与处理决定

| # | 版本 | 官方变化（含所有子项） | MemoFlow影响、复用机会与处理 |
| --- | --- | --- | --- |
| 1 | 2.8.5 | 精调创建先查询权威训练超参配置，仅校验用户显式覆盖且有约束的值；查询/校验失败不上传/提交，未指定参数不再本地补值或裁剪 | **后续训练候选，当前无影响。** 当前调用公共固定ASR模型，不提交精调任务，热词/上下文也不是训练超参。后续若训练模型可直接复用官方前检，当前不新增训练配置或替换本地热词规则。 |
| 2 | 2.8.5 | 部署删除优先显式计划，忽略残留PTU形状字段；计划不明确时拒绝删除 | **当前无影响。** 当前录音识别不创建或删除模型部署，不依赖PTU/部署计划推断；后续若增加部署管理应复用该原生安全判断，不自写删除逻辑。 |
| 3 | 2.8.5 | `text chat --enable-thinking=false` 可显式关闭思考，省略和裸参数行为保持；关闭时不发送thinking_budget | **后续纪要生成候选，共享参数解析已核对。** 当前不调用Chat/思考参数。runtime布尔隐式值支持不改变当前ASR的switch/string/number参数；不为当前转写新增思考开关。 |
| 4 | 2.8.5 | 模型示例代码必须精确匹配型号，不再回退到同系列其他型号 | **开发资料能力改善，当前无运行影响。** MemoFlow模型参数由固定官方源码和模型规格核对，不动态使用sample-code生成调用；后续查示例可复用精确匹配，不能因此替换本机已核实规则。 |
| 5 | 2.8.5 | 数据集上传帮助移除不支持的evaluation purpose，默认仍fine-tune | **当前无影响。** 当前临时OSS上传由 `speech recognize` 触发，不调用训练数据集上传，无evaluation purpose参数；不更改录音上传器或用途。 |
| 6 | 2.8.6 | `dataset groups` 支持分页/名称筛选；`dataset version` 通过dataset-group-id列组内版本或dataset-id查单版本，include-status可补状态 | **后续训练资料管理候选。** 此为Console数据集资源查询，与当前本机录音、热词Excel和转写JSON不同；API Key域dataset list/get保留，不需要现有数据迁移。 |
| 7 | 2.8.6 | `file url --file-key` 将Console文件键解析为下载URL，不自动下载 | **后续Console资料读取候选，不能替代当前下载。** 当前识别结果地址来自ASR任务，录音上传使用临时OSS；两者均不是Console file key。继续直接复用recognize的结果下载，不增加第二次地址解析。 |
| 8 | 2.8.6 | `deploy instances` 查询Console部署，支持分页、关键词和模型服务ID筛选；原API Key域deploy list保持 | **后续部署管理候选，当前无影响。** 当前固定公共ASR模型没有部署实例消费者，地域和模型来源保持既有约束，不新增实例发现。 |
| 9 | 2.8.6 | Console嵌套成功/失败响应解析改进，保留服务消息、错误码、请求ID，修复有效工作空间列表被读成空 | **共享依赖路径已核对，当前常规ASR/浏览器回调不触发新增解析。** 新unwrapConsoleResponse用于Console类型化查询及工作空间/应用读取；gateway改进其业务失败透传。正常浏览器回调直接persistApiKey，auth status读本地状态，ASR走模型HTTP。保留官方能力，不把它称为转写HTTP或网页Key校验新功能。 |
| 10 | 2.8.6 | 显式空白 `--workspace-id` 被拒绝，不再回退到已配置空间 | **共享入口直接相关，当前参数符合。** MemoFlow不传该flag，且清理外部BAILIAN_WORKSPACE_ID；本地 `--workspace` 是另一入口的文件目录。无需新增重复空值校验，也不删除工作区绑定。 |
| 11 | 2.9.0 | 新应用控制面 `app create/get/update/publish/delete/copy/versions`，通过Console网关管理app-control 2.0智能体及工作流；delete高风险需yes | **后续云端应用编排候选。** 当前本机两步表单和单任务执行不是百炼应用控制面，不能替代session_id/job_id或用户上传确认。本轮不创建云端资源；目标版本对应flow-agent，见19/23。 |
| 12 | 2.9.0 | `app workflow get/save/publish/export` 管理画布；save整幅替换草稿并带乐观锁，publish按控制台逻辑规范化触发器 | **后续工作流候选，当前无影响。** MemoFlow既有UML和执行记录不是云端画布，没有草稿版本消费者；不将工作流发布接入当前一次识别。目标命令位置见20/23。 |
| 13 | 2.9.0 | 更新应用智能体时先读取当前草稿，再合并model/instructions/config-json/config-file | **后续应用配置候选。** 当前转写交接冻结的是本机任务，不能借用“合并草稿”改动已授权配置；不新增云端Agent配置或改写固定模型。 |
| 14 | 2.9.0 | `app list --type workflow` 按控制台排除法列出工作流 | **后续工作流发现候选。** 当前不查询应用清单，已有本地任务查询语义不同，不替代job-status；目标位置见22/23。 |
| 15 | 2.9.0 | Omni默认模型从qwen3.5-omni-plus改为qwen3.8-omni-flash | **当前无影响。** MemoFlow显式固定qwen-audio-3.1-asr-flash-filetrans，使用文件识别，既不调用omni也不依赖其默认模型；不跟随更换产品ASR模型。 |
| 16 | 2.9.0 | 免费额度模型操作收紧确认闸门和错误处理，恢复操作在闸门之后 | **额度管理当前无调用；共享错误提示已核对。** 新FreeTierOnly hint给出usage free及停用自动停止的指引，后者不带yes、仍需确认。MemoFlow不消费/执行hint，不自动改为付费、不自动重试，继续解释原错误码与保留任务。不能将新增提示称为已实施额度恢复。 |
| 17 | 2.9.0 | API Key回退后的恢复提示保留显式config，命名Profile提示附config | **直接涉及共享错误呈现，当前无需兼容层。** MemoFlow固定 `--config default`，新版recoveryConfigName会让提示保留default而非意外选择活动Profile；实际凭据解析链不变。本地回执不透传hint，模型Key隔离和现有错误JSON字段保持。 |
| 18 | 2.9.0 | 官方日志概述匿名uid替代device_id并原子发布，避免短写/陈旧锁竞争 | **共享遥测实现变化，当前关闭。** 源码是新增持久uid及延迟初始化，底层device_id仍存在；DO_NOT_TRACK=1在事件/sink之前返回，不创建telemetry-uid。继续原禁用配置，不新增清理器或身份管理层。详见下方差异记录。 |
| 19 | 2.10.0 | 新flow-agent组：create/get/update/publish/delete/copy/versions管理智能体/工作流，delete需yes | **2.9控制面的目标命令迁移，后续候选。** 当前不调用旧app控制面，无需改ASR；未来应用管理应使用flow-agent，不在本轮引入原生SDK或应用生命周期。 |
| 20 | 2.10.0 | `flow-agent workflow get/save/publish/export`；保留整幅草稿替换、乐观锁和触发器规范化 | **迁移后的工作流候选。** 与12相同业务边界，当前不接入；避免用此云端工作流替代本机上传确认/单次任务状态。 |
| 21 | 2.10.0 | flow-agent智能体更新先读当前草稿，再合并model/instructions/config-json/config-file | **迁移后的配置候选。** 与13相同边界，当前没有草稿消费者，不添加可变云端配置。 |
| 22 | 2.10.0 | `flow-agent list --type workflow` 使用控制台排除法 | **迁移后的发现候选。** 与14相同边界，不改变本地任务记录和查询。 |
| 23 | 2.10.0 | `app call/list`弃用，建议flow-agent call/list，未来移除；2.9新增控制面仅保留在flow-agent | **外部命令破坏性迁移已记录，当前无调用方。** MemoFlow只调用speech recognize/auth及必要config恢复，不需要应用兼容别名；未来调用新路径，不把“弃用call/list”错误表述为本版已移除全部app组。 |
| 24 | 2.10.1 | `--output`仅接受text或json，其余执行前拒绝 | **直接涉及所有BL命令参数，当前满足。** MemoFlow浏览器登录text、识别/状态json，固定值不受拒绝；版本探针无output。保留现有参数，不新增本机输出格式校验层。 |
| 25 | 2.10.1 | usage free/freetier对全部模型且清单未解析时，dry-run明确all/unresolved范围 | **当前无影响。** 当前产品不操作免费额度配置或消费其预览，不可把未解析范围当实际模型清单；未来额度诊断可复用官方准确预览，当前不增加此命令。 |
| 26 | 2.10.1 | API Key登录校验遵循配置的请求超时，不再被固定短期限提前中断 | **共享登录模块已核对，当前路径不经过校验函数。** 旧上限为min(settings.timeout,5s)，现在settings.timeout。网页仅保存.env，浏览器回调直接persistApiKey，不能宣传为当前网页登录超时修复，更不等于延长Undici连接或ASR下载时限。 |

### 当前消费源码比对

独立复核的26个路径中19个相同、7个不同；主流程扩大到29个消费路径并核对官方归档成员。各清单在.runtime保存，范围不同分别计数。相同的核心范围包括：

- `speech/recognize.ts`、`client/asr-routes.ts`、`speech/vocabulary-input.ts`；固定模型映射、即时热词、上下文及说话人参数保持。
- `files/upload.ts`、`client/client.ts`、`client/http.ts`、`client/transport.ts`、`runtime/utils/polling.ts`；上传、请求、轮询和下载机制保持。
- `auth/login.ts`、`login-console.ts`、`status.ts`、core的`auth/resolver.ts`、`store.ts`、`refresh-token.ts`；浏览器登录和本地状态/凭据结构保持。
- `shared/local-server.ts`、runtime的`proxy.ts`、`utils/update-checker.ts`、core的`errors/base.ts`及`codes.ts`。

不同的7个消费文件：`login-api-key.ts`、`config/loader.ts`、runtime的`args.ts`、`create-cli.ts`、`middleware.ts`、`error-handler.ts`、`output/reporter.ts`。已阅读对应完整变化，分别落在上表布尔参数、输出/工作空间校验、Profile恢复提示和Key校验超时范围。JSON error序列化和stdout/stderr分离仍保持；错误代码/字段未变。不把源码比对说成真实云端验收。

主要固定源码依据：

- [recognize](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/commands/src/commands/speech/recognize.ts)：识别入口和out契约。
- [login-api-key](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/commands/src/commands/auth/login-api-key.ts)、[login-console](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/commands/src/commands/auth/login-console.ts)：校验超时与浏览器回调分别处理。
- [Console response](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/core/src/console/response.ts)、[Console gateway](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/core/src/console/gateway.ts)：类型化读取解包及业务错误透传。
- [create-cli](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/runtime/src/create-cli.ts)、[global flag定义](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/core/src/types/command.ts)：空workspace-id及output枚举校验。
- [error-handler](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/runtime/src/error-handler.ts)、[reporter](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/runtime/src/output/reporter.ts)、[loader](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/core/src/config/loader.ts)：FreeTierOnly提示、Profile固定及输出合同。

### 遥测文档与源码差异

官方2.9.0 Release/CHANGELOG写“以持久化的匿名uid替代匿名device_id”。目标[uid.ts](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/core/src/telemetry/uid.ts)注释却明确 `built-in Tracker device_id is unchanged`；[telemetry-send测试](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/core/tests/telemetry-send.test.ts)也叫 `constructor uid reaches send config without replacing built-in device_id`。底层 `packages/core/lib/remote-telemetry/tracker.cjs` 仍含device_id计算。因此按可执行源码记录“新增持久化uid、底层device_id保留”。

MemoFlow仍设置DO_NOT_TRACK=1；目标loader强制settings.telemetry=false，[tracker](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/core/src/telemetry/tracker.ts)在创建事件和sink前直接执行业务并返回。[sink](https://github.com/modelstudioai/cli/blob/98ceadc00e00bd5043f266ba3781268e6b83b12f/packages/core/src/telemetry/sink.ts)的Tracker和ensureUid改为首次remoteSink才初始化；flush不会主动初始化。对应官方测试包含“importing sink without reporting does not create the uid file”和“telemetry disabled does not create the uid file”，本报告只阅读，未将其记为本机已运行通过。

### 实现及验证范围

CLI、core、commands、runtime通过npm原生锁定官方2.10.1；MemoFlow运行代码仅修改固定版本常量，没有修改鉴权、参数、错误解析、上传、轮询、导出或更新流程。当前参考资料与错误字典指向目标固定提交；04/05 UML仅更新版本并按原主题渲染。模型保持Qwen-Audio-3.1-ASR-Flash-Filetrans。

独立工作目录重新解压运行时、创建venv及安装BL2.10.1，bootstrap与doctor通过。现有152项相关测试通过，覆盖当前ASR参数/输出、模拟上传、登录text与status JSON、JSONL错误、default Profile、环境继承、安装、更新和包边界。严格类型、Skill格式、文档及候选包检查通过，实际命令与证据见[ACCEPTANCE](ACCEPTANCE.md)。

未重复真实授权或云端识别，未运行未使用能力的上游测试；前端、本机文档排版及未变化算法沿用已有验证。上传policy、Undici连接、BL请求/轮询和外层进程时限保持各自原有边界，本次不宣称解决现场网络可达性。当前没有新的业务消费者要求增加流程、校验或重试。
