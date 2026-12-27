# UML 设计视图

图稿描述第一阶段 asr-transcription 的实际对象、调用与状态。第二阶段个性化纪要生成及反馈学习尚未实现，不在图中预设服务。

源码是实现与完整字段的权威。类图摘录关键字段；TypedDict 和 TypeScript interface 表示数据协议，函数模块使用生命线，Session、ReviewSession、Runtime、PathPicker及HTTP服务器表示实际对象。Python 路径相对于 `skills/asr-transcription/scripts/asr_runtime/`，前端路径相对于仓库根。

## 按问题选择图稿

| 视图 | 关注边界与对应实现 | 图像 / 源稿 |
| --- | --- | --- |
| 01A 对象职责与依赖 | 配置/回听服务器、Session/ReviewSession、Runtime、PathPicker与共享HTTP边界 | [PNG](uml/01-classes.png) / [Mermaid](uml/01-classes.mmd) |
| 01B 共享数据与进程契约 | `models.py`、`frontend/types.ts`；音频、热词、双语诊断与转写结果 | [PNG](uml/01b-data.png) / [Mermaid](uml/01b-data.mmd) |
| 01C 确认配置与交付回执 | 配置、交接、取消、执行结果、校对草稿及当次导出回执 | [PNG](uml/01c-protocol.png) / [Mermaid](uml/01c-protocol.mmd) |
| 02 准备工作目录 | `bootstrap.ps1`、`asr.py`、`application/bootstrap.py`、`utils/installation.py` | [PNG](uml/02-install.png) / [Mermaid](uml/02-install.mmd) |
| 03 本机配置 | `web.py`、Session、recovery、前端用例；填写、预览、交接与退出 | [PNG](uml/03-configure.png) / [Mermaid](uml/03-configure.mmd) |
| 04 凭据来源与登录 | 本机Key、初次BL登录及执行中的单次账号凭据恢复 | [PNG](uml/04-auth.png) / [Mermaid](uml/04-auth.mmd) |
| 05 转写与交付 | transcription、BL、单次账号恢复与delivery／文档writer | [PNG](uml/05-transcribe.png) / [Mermaid](uml/05-transcribe.mmd) |
| 06 重新导出与状态查询 | 仅明确原始稿使用export，其余从同job回听页导出；`job_status()`读取本机记录 | [PNG](uml/06-export.png) / [Mermaid](uml/06-export.mmd) |
| 07 转写流程 | 用户、Codex、本机工具、百炼的职责；交接、执行占用、账号恢复及按回听开关交付 | [PNG](uml/07-workflow.png) / [Mermaid](uml/07-workflow.mmd) |
| 08 记录保存失败 | `_save_status()`失败时的当次回执、磁盘状态与停止位置 | [PNG](uml/08-failure.png) / [Mermaid](uml/08-failure.mmd) |
| 09 Skill 自动更新 | `scripts/update.py`、共享读取保护、ZIP安装前收尾及后续分派 | [PNG](uml/09-update.png) / [Mermaid](uml/09-update.mmd) |
| 10 人工回听与校验稿 | 任务查询、`review_web.py`、ReviewSession、useReview；音频Range、版本保存、选目录导出及页面在场连接 | [PNG](uml/10-review.png) / [Mermaid](uml/10-review.mmd) |
| 11 回听稿保存与导出 | 页面保存状态、草稿revision及一次导出的边界 | [PNG](uml/11-review-state.png) / [Mermaid](uml/11-review-state.mmd) |

图03与图07中，`session_id` 定位编辑会话，`validation_id` 标识一版预览。用户核对后发送复制的确认消息，Codex 用本次消息中的 `session_id.validation_id` 执行 `confirm --code`。交接及回执恢复都核对预览版本。原录音变化或命令过长时保留预览，用户可返回修改后重新检查。原子发布 `config.json` 后交接完成，会话进入 `handed_off`，新任务由 `job_id` 定位。

图07按用户、Codex、本机工具和百炼四个参与者呈现转写主流程；具体调用见图03、05，记录保存异常见图08。图11区分页面保存变量、持久草稿与当次导出，关页与服务收尾统一放在图10。配置中的status始终为CONFIGURED；`job-status`在execution尚不存在且配置有效时派生CONFIGURED，已有execution目录但记录缺失或不可读时合成OUTCOME_UNKNOWN。磁盘快照可能滞后，不能据PREPARING或RUNNING认定进程仍存活。

图03中 `cancel --session` 仍使用启动回执的会话编号。显式取消先保存 `cancelled.json`，再设置终态事件。HTTP 控制回执和 SSE 由不同线程发送，没有固定先后。请求失败时先读持久结果。没有终态也没有连接记录时返回 `not_found`，须核对原工作目录。只有残留连接中的 PID 已确认退出，才由 `cancel_stopped_session()` 重读终态并在必要时保存取消结果、清理暂存。进程存活、状态未知或记录不可读时报告错误。收到结束结果后等待原 `serve` 退出。取消编辑只影响尚未交接的会话。

图09中用户提供 ZIP 时先解压核对。使用原 Python 和原工作目录运行暂存新包入口，按会话编号取消编辑，或按任务编号关闭回听。等待旧安装的命令退出后再替换资源。图02中，工作目录已有完整受管旧版 BL 时，安装器在同级临时目录安装并验证新版，再切换目录。旧版不完整或归属不明时保留原件并提示处理。

图04登录回调后和图05账号转写准备阶段共用 `ensure_console_endpoint()`。仅当工作目录已有配置且北京地址尚未固定时调用 BL 更新。环境安装和指定 Key 模式均不迁移账号配置。已有模型 Key 或国内北京控制台会话即可就绪，`verified_online=false`。账号模式省略 `--base-url`，首次实际识别时由 BL 在上传前创建并保存缺失的模型 Key。指定 Key 模式从 `.env` 读取凭据，显式传入北京地址。

图04区分普通登录、手动修复和运行中的自动恢复。账号状态不明时，Codex 先用 `console-status` 查询。需要登录时，Codex 等待原 `login` 进程处理浏览器回调，配置就绪后继续已交接任务，用户无需另发“已完成”。普通登录保留已有模型 Key。用户明确要求修复已停止任务的凭据时，`login --reset-model-key` 清空失效 Key 后重新登录，历史任务保持停止。

图05的自动恢复仅适用于账号模式首次识别明确返回 HTTP 401 和 `InvalidApiKey`，且 `auth_recovery_error` 已保存的情况。授权成功且配置就绪后，原进程沿用同一任务、配置、音频及结果路径再次识别一次，无需新的聊天确认。第二次失败、恢复失败或其他错误均停止。外部重复调用 `transcribe` 只查询已有状态。

图10中，复用探测只取 `job_id` 和 `closed`，浏览器开页时再读取完整稿件。关闭与重开共用断连后的进程状态判断。图11中，原 JSON 提供基线，实际修改保存在同一任务的 `review/draft.json`。用户在导出时选择校验稿目录，失败时页面展示本次失败格式与原因。导出文件交给用户后不再跟踪。

状态字段、恢复操作和运行限制分别维护在 [errors.md](../skills/asr-transcription/references/errors.md)、[DEVELOPMENT](DEVELOPMENT.md) 与 [ISSUES](ISSUES.md)，不在此复制完整说明。已执行验证见 [ACCEPTANCE](ACCEPTANCE.md)。

## 统一渲染

受管入口为 [scripts/render_uml.ts](../scripts/render_uml.ts)，唯一主题为 [uml/theme.json](uml/theme.json)。全部图沿用已有浅蓝灰风格、微软雅黑、白色背景与1.5倍像素密度；主题只使用Mermaid公开参数，不在单张图里覆盖。Mermaid固定为开发依赖11.12.0，tsx和Playwright使用根锁文件版本，浏览器为本机Microsoft Edge。

在已有开发环境的仓库根运行：

```powershell
npm ci
npm run check:uml
npm run render:uml
# 仅重建受影响图稿，图名也可带.mmd后缀：
npm run render:uml -- 03-configure 07-workflow
```

入口只从本项目依赖和共享主题读取，不回退 `.runtime`、其他缓存或另一套配色。依赖、主题或Edge缺失，以及Mermaid解析失败时，命令明确失败。未知图名也会报错。

每张图保存PNG前检查全部SVG文字与foreignObject边界；输出该图PNG的实际尺寸和文字节点数。边界检查不代表没有重叠或足够易读，修改后仍需查看整图与相关局部。PNG是由对应 `.mmd` 和共享主题生成的阅读产物；修改图稿或主题后重新运行入口，连同PNG一起审阅。

## 图像

### 01A 对象职责与依赖

![对象职责与依赖](uml/01-classes.png)

### 01B 共享数据与进程契约

![共享数据与进程契约](uml/01b-data.png)

### 01C 确认配置与交付回执

![确认配置与交付回执](uml/01c-protocol.png)

### 02 准备工作目录

![工作目录环境准备](uml/02-install.png)

### 03 本机配置

![填写、预览与交接](uml/03-configure.png)

### 04 凭据来源与登录

![凭据与官方登录](uml/04-auth.png)

### 05 转写与交付

![转写、账号恢复与文件交付](uml/05-transcribe.png)

### 06 重新导出与状态查询

![本地重导与状态查询](uml/06-export.png)

### 07 转写流程

![用户、Codex、本机工具和百炼的转写职责](uml/07-workflow.png)

编辑取消/到期不进入ASR；交接后每个job保留一次执行占用。成功JSON记录保存后，按已确认开关分派：开启回听则直接按同一job_id打开图10，用户校对后按需导出；未开启则自动生成三格式原稿。此处不再次询问或授权，也不重新识别。详细失败回执和磁盘记录的区别见图08。

原稿与校验稿共用当次导出回执：三格式全部READY时为COMPLETE，部分成功为PARTIAL，没有成功格式时为FAILED；中断后保留已生成文件。这些结果不持久保存，也不改写执行JSON_READY。`documents_ready`只附在当次CLI导出回执中，`job-status`仅查询ASR与已保存草稿，不读取导出历史或成品。

### 08 记录保存失败

![执行记录保存失败](uml/08-failure.png)

### 09 Skill 自动更新

![版本检查、更新与业务衔接](uml/09-update.png)

### 10 人工回听与校验稿

![回听、保存、独立导出与关闭](uml/10-review.png)

### 11 回听稿保存与导出

![页面修改、草稿保存与当次文件导出](uml/11-review-state.png)
