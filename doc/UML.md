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

`session_id` 定位编辑会话，`job_id` 定位已交接任务。图03/07中的预览不是执行授权；交接失败发现原录音变化或命令过长时保留预览，经既有“返回修改”退出后重新检查。成功交接以原子发布的 `config.json` 为完成标记；会话的handed_off关联新任务，不是同一对象转入执行状态。

图07按用户、Codex、本机工具和百炼四个参与者呈现转写主流程；具体调用见图03、05，记录保存异常见图08。图11区分页面保存变量、持久草稿与当次导出，关页与服务收尾统一放在图10。配置中的status始终为CONFIGURED；`job-status`在execution尚不存在且配置有效时派生CONFIGURED，已有execution目录但记录缺失或不可读时合成OUTCOME_UNKNOWN。磁盘快照可能滞后，不能据PREPARING或RUNNING认定进程仍存活。

HTTP控制回执与SSE由不同请求线程发送，没有固定先后。显式取消先保存 `cancelled.json`，再设置终态事件。图03中连接或HTTP失败先恢复持久结果；仍无结果时，只有缺少连接记录或PID已确认退出才由 `cancel_stopped_session()` 重读终态、保存取消并清理。存活、未知或记录不可读时仍报错，confirm不走此收尾路径。Codex取得结果后等待原serve退出；清理警告按阶段主结果处理。图04省略了HTTP分派生命线，事件发送仍由web完成。会话结束与任务执行是两个生命周期，编辑取消不表示云端取消。

图09中用户提供ZIP时先解压核对，用原Python、工作目录及会话编号调用暂存新包入口收尾，再等待旧安装命令退出并替换资源；新包取消入口不以先完成安装为前提。

图04区分独立的首次登录与原transcribe进程内的凭据恢复。只有账号模式首次识别明确返回HTTP401及`InvalidApiKey`，并成功保存`auth_recovery_error`后，才清除该工作目录BL的模型Key、发起官方登录。用户完成浏览器授权且本地模型凭据已配置后，原进程沿同一job、配置、音频及结果路径再次识别一次；不新建任务，也不等待新的聊天确认。图05用最多两次调用表达这一条件分支；第二次失败、恢复失败或其他错误停止。执行占用始终保留，外部重复调用transcribe只查询已有状态。

图10负责按原job_id打开、复用和关闭回听页；图11负责稿件保存与当次导出。原JSON提供基线，修改保存在同一任务的`review/draft.json`，导出文件交给用户后不再跟踪。两张图分别展开连接生命周期和数据生命周期。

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
