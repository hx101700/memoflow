# 运行与使用

此Skill将单个本地录音转写为原始JSON和Word、Excel、Markdown转写校对稿。模型固定为`qwen-audio-3.1-asr-flash-filetrans`，地域为北京。

[最新 Release](https://github.com/hx101700/memoflow/releases/latest) 中的完整版 `asr-transcription.zip` 用于首次安装，附带 Python、Node.js 及配套 npm。后续更新由工具自动下载 `asr-transcription-lite.zip`，复用原工作目录中的运行时。Python依赖与百炼 CLI（BL）仍按锁文件联网安装。

## 运行准备

手动安装或更新时，将 ZIP 和 README「安装」一节的请求一起交给 Codex。先核对是否为带系统 curl 的 Windows 10/11 x64，再分别检查 Skill 安装目录和本次工作目录。已有安装按 [ZIP 重新安装](#zip重新安装)替换发行资源。

Skill 目录只放代码和参考资料。工作目录沿用本次会话约定的位置，未约定时使用当前任务文件夹并告知用户。目录不可用或位于 Skill 内时另选。之后所有 `scripts/asr.py` 命令都显式传入同一个 `--workspace`，凭据、任务和结果留在对应工作目录。

即使 Skill 已安装，全新工作目录也要先准备运行时。已有私有 Python 和 Node.js 时可[直接复用](#复用已有运行时)。首次准备使用完整版提供的 Python 3.12.10 和 Node.js 24.21.0（含 npm 11.19.0），无需预装或更改系统版本。

在 PowerShell 中准备独立运行环境。下载使用 Windows 的 TLS 实现，需要正常网络执行权限；Codex 工具支持时，从首次安装就传 `sandbox_permissions=require_escalated`，避免受限令牌导致 `SEC_E_NO_CREDENTIALS`。遵循宿主工具权限机制，普通 Windows 终端可直接运行：

```powershell
$skillDir = '替换为此Skill的安装目录'
$workspaceDir = '替换为用户工作目录'
$scriptPath = Join-Path $skillDir 'scripts/asr.py'
$bootstrapPath = Join-Path $skillDir 'scripts/bootstrap.ps1'
& "$env:SystemRoot/System32/WindowsPowerShell/v1.0/powershell.exe" -NoProfile -ExecutionPolicy Bypass -File $bootstrapPath -Workspace $workspaceDir
$pythonPath = Join-Path $workspaceDir '.asr-transcription/.venv/Scripts/python.exe'
```

首次安装的 `bootstrap.ps1` 使用完整版 `assets/runtimes` 中的原始 Python/Node ZIP，核对固定摘要后解压到工作目录 `.asr-transcription/.tools/python` 与 `.tools/node`，随后调用 Python `bootstrap` 安装依赖。基础 Python 包含 tkinter、venv 与 ensurepip，Node.js 附带 npm。正常轻量更新保留这些已安装目录和包内归档，直接使用原绝对路径。

从源码准备环境或显式修复时，缺少包内运行时归档的安装器仍可复用工作目录缓存、从官方来源下载。完整 ZIP 保存在 `.asr-transcription/.runtime/runtime-downloads`；未完成的 `.part` 由 curl 续接，摘要失败时丢弃。连续120秒几乎没有数据传输时按curl有限重试处理。两个包均不附带已安装的业务依赖。ExecutionPolicy Bypass 仅影响本次PowerShell进程。

Python `bootstrap` 从 Skill 中的 Python/npm 依赖锁安装到工作目录，完成检查后返回安装状态及 `key_file`。成功后即可使用，后续步骤复用此次结果；`doctor` 用于主动诊断和排障，无需在成功后再跑一遍。API Key 和任务保留。安装进度输出到 stderr，依赖安装日志保存在本机，stdout 输出最终 JSON。等待同一次进程结束，正常下载没有总耗时上限。

`asr.py` 和独立更新器 `update.py` 的标准输出使用 ASCII 转义的 JSON，按标准 JSON 解析即可还原中文。捕获输出时显式指定 UTF-8，进度与最终回执分别读取。HTTP 和磁盘文本仍使用 UTF-8。

需要下载Python依赖时，先比较官方PyPI和阿里云镜像的文件前缀速度，优先使用较快来源，并准备锁定的pip 26.2.1。pip自行恢复中断下载，单个业务依赖最多恢复5次；该来源最终失败后，自动尝试另一个来源一次。已完整下载的wheel保存在`.asr-transcription/.runtime/wheels`供后续安装复用，换源不跨进程续接未完成的文件。两个来源都失败时停止并保留`python-install.log`，不要在Codex中额外循环重跑或改动摘要。

首次安装 BL 时，也先比较 npm 官方源和 npmmirror 的包文件前缀速度，再由 `npm ci` 按锁文件安装。BL、core、commands、runtime 均固定官方 `2.28.0`，上传使用该版本原生支持的 BL timeout。下载失败先由 npm 处理有限重试；收到已识别的下载或来源错误（如连接中断、404/5xx、下载校验失败）后，安装器换到另一来源。每源至多启动一次安装进程；权限、磁盘、依赖锁或未知错误直接停止。npm 自行校验和复用工作目录中的缓存，不承诺续接未完成文件。最终失败时保留 `bootstrap.log`，不修改全局源、不放宽完整性校验，也不额外循环重装。

需要诊断环境时运行：

```powershell
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir doctor
```

虚拟环境解释器缺失或无法运行、但私有基础 Python 仍可用时，使用 `& (Join-Path $workspaceDir '.asr-transcription/.tools/python/python.exe') -E -S -B -X utf8 $scriptPath --workspace $workspaceDir doctor`。基础运行时尚未准备时，先执行上面的 PowerShell 入口。诊断只报告问题，修复按实际回执处理。

安装只使用工作目录中的运行时和缓存，不修改系统 PATH、注册表或全局包。遇到组织策略、访问权限或环境绑定问题，按[常见问题处理](errors.md#常见问题处理)修复具体目录。虚拟环境记录基础 Python 路径，请保留原工作目录。

### 复用已有运行时

更新后的依赖准备使用现有基础 Python，直接进入同一个 Python bootstrap：

```powershell
$basePythonPath = Join-Path $workspaceDir '.asr-transcription/.tools/python/python.exe'
& $basePythonPath -E -S -B -X utf8 $scriptPath --workspace $workspaceDir bootstrap
```

| 组件 | 工作目录内的固定位置 | 用途 |
| --- | --- | --- |
| 基础 Python | `.asr-transcription/.tools/python/python.exe` | 更新 Skill、准备依赖及诊断修复 |
| 虚拟环境 Python | `.asr-transcription/.venv/Scripts/python.exe` | 执行网页、转写与导出 |
| Node.js | `.asr-transcription/.tools/node/node.exe` | 执行 BL 与配套 npm |
| npm | `.asr-transcription/.tools/node/node_modules/npm/bin/npm-cli.js` | 由上述 Node.js 按依赖锁安装 BL |

上述路径均相对于本次工作目录。依赖符合当前锁时直接复用。若检测到 MemoFlow 安装的完整旧版 BL，安装器会在同一工作目录的临时目录中按新锁安装，核验通过后再切换。下载或核验失败时旧版保持原位，目录被占用或来源无法确认时按[环境修复](errors.md#常见问题处理)处理。无需预先删除旧版。

升级后在上述 bootstrap 命令末尾加 `--cleanup-old-cache`，环境准备成功后清理本工作目录的旧依赖下载缓存；实际安装了Python依赖或BL时也会自动执行清理。当前锁对应的版本与当前pip wheel保留，常规已就绪环境的bootstrap不额外扫描缓存。

Python下载文件位于 `.asr-transcription/.runtime/wheels`，安装一直使用 `--no-cache-dir`；npm缓存限定在 `.asr-transcription/.runtime/npm-cache`。npm通过其原生命令删除已识别的旧版本键，镜像CDN和作用域包按实际下载格式识别，未知键保留。系统级pip/npm缓存、已安装运行时、凭据、任务及结果均不在清理范围内。清理失败通过 `cache_cleanup_warning` 说明未完成项，环境准备成功结果不因此改为失败。

## ZIP重新安装

先告知用户将更新，在独立暂存目录完整解压新 ZIP，检查 `SKILL.md` 和 `skill-manifest.json`。若当前对话还有旧页面，用**该页面原工作目录**的虚拟环境 Python 执行暂存新包入口。配置页用原启动回执中的 `session_id`。回听页先等修改保存，再用同一入口执行 `review-close --job JOB_ID`。

```powershell
$newEntry = '替换为新包解压目录/scripts/asr.py的绝对路径'
& $pythonPath -X utf8 $newEntry --workspace $workspaceDir cancel --session $sessionId
```

取得[取消结果](errors.md#取消编辑与回执)或回听关闭回执，再等原服务和其他使用这份安装的命令退出。确认旧目录只存放 Skill 资源后，用新包重建该目录并清除旧更新记录。混有其他文件时先核对归属并保留，不能整目录删除。原工作目录及其中的环境、凭据、任务和结果保持原位。

重新读取新 `SKILL.md`。本次工作目录已有私有运行时时，按[复用已有运行时](#复用已有运行时)执行 `bootstrap --cleanup-old-cache`。新工作目录按[运行准备](#运行准备)从完整版开始。完成后清理本次解压的暂存目录，保留用户提供的源 ZIP。

按实际结果说明安装和环境准备情况。手动更换同版本候选包时，只依据该包可核实的内容说明变化，不能把同号公开 Release 当作候选包的变更说明。

## 自动更新

从 v0.1.2 起，正式安装包可自动更新到更高的正式版本。v0.1.0 和 v0.1.1 先通过新 ZIP 更新。没有发行清单的源码目录不参与自动更新。

开始新一轮使用前告知用户将检查更新。明确转写新录音时，先结束当前对话尚未交接的旧配置页并等待原服务退出，保留新附件和回听要求。主动更新时，还要等回听页保存后关闭本次回听服务。继续原填写、确认、登录或转写时沿用原进程，不重复检查。

独立更新器只依赖工作目录的基础 Python 和标准库，启动时无需虚拟环境。尚无基础 Python 时先按[运行准备](#运行准备)安装。

```powershell
$updatePython = Join-Path $workspaceDir '.asr-transcription/.tools/python/python.exe'
& $updatePython -I -X utf8 (Join-Path $skillDir 'scripts/update.py')
```

只有用户明确要求检查或更新本 Skill 时才加 `--check-now`。它越过当天缓存，也会计入当日记录。自动检查按本地日期每天最多一次，同一安装目录共用 `.skill-update-state.json`。首次联网前记录日期，后续自动调用返回 `checked_today`，上次检查失败也会复用。

更新器必须独占 `assets/update.lock`。其他命令正在使用同一安装时，检查暂缓且不占用当天机会。业务命令持有共享锁，更新器独占期间无法启动新命令。

发现新版本后，按进度向用户说明当前版本和目标版本。更新器下载正式 Release 的 `asr-transcription-lite.zip`，核对大小、GitHub SHA-256、包内版本及文件清单后替换发行文件，移除旧清单中已退役的运行文件。已有运行时归档、工作目录及数据保留。覆盖失败时尝试用内存中的原件恢复，结束后清理暂存，不保留备份。等待同一次命令完成，重试、恢复和记录异常见[更新问题](errors.md#skill更新问题)。

1. 先看 `repair_required`。为 `true` 时停止业务并修复安装。其余情况报告实际结果，检查失败、暂缓或附带记录警告不取消原请求。
2. 收到 `updated` 后重新读取新 `SKILL.md`，按[复用已有运行时](#复用已有运行时)运行 `bootstrap --cleanup-old-cache`。共享安装的检查结果不能替代当前工作目录的环境准备。无论是否更新，缺少该目录已按当前版本准备成功的证据时运行一次 `bootstrap`。
3. 实际更新且环境准备成功后，依据当次 `release_notes` 简述两三条变化并附 `release_url`。正文为空时只附链接。旧更新器缺少这些字段时，可核对所安装正式版的 [Release](https://github.com/hx101700/memoflow/releases)。日检缓存、无新版、检查失败和暂缓时不重复介绍版本。
4. 仅要求检查或更新时，报告后结束。原请求为转写时，继续[打开转写页面](#打开转写页面)，带入本次录音和回听选择。

## 认证与运行

先在本机完成[配置与预览](#网页配置)，把当前预览的确认消息发给 Codex。成功交接后按任务的认证方式继续。环境诊断 `doctor` 不执行登录。

### 控制台登录

未勾选“使用指定 API Key”时，复用当前工作目录的百炼账号配置。状态未知时运行一次 `console-status`。若结果为 `configured=false`，或用户明确要求重新登录，运行以下命令。登录需要正常的 Windows 桌面权限，Codex 执行工具支持时从首次调用使用 `sandbox_permissions=require_escalated`。

```powershell
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir login
```

BL 在系统默认浏览器发起官方授权。收到 stderr 的 `WAITING_FOR_LOGIN` 进度后，请用户在浏览器完成授权，继续等待同一 `login` 进程。BL 负责回调和凭据保存，无需用户再回复“已完成”。不另开登录页，也不通过浏览器自动化操作账号。

stdout 只返回一个最终 JSON。`configured=true` 表示当前工作目录有模型 Key 或中国站北京控制台会话，直接继续已交接任务。进度提示不能证明授权已成功，登录失败或配置未就绪时按[鉴权问题](errors.md#鉴权失败与重新配置)处理。授权时限见[固定版本依据](model.md#windows控制台登录)。

凭据位于工作目录的 `.asr-transcription/.state/bailian`。只有北京控制台会话时，BL 会在已确认任务的首次识别前创建并保存普通模型 Key。账号无权创建时，可在新配置页指定自己的北京地域 API Key。账号准备见[官方指引](https://help.aliyun.com/zh/model-studio/first-api-call-to-qwen)。

### 指定 API Key

在页面选择“使用指定 API Key”，填写或修改北京地域的百炼 API Key。已有 API Key 加载到密码输入框，默认遮蔽。点击“保存 API Key”可单独保存到工作目录的 `.asr-transcription/.env`；普通转写点击“确认并预览”时也会保存待提交的修改。

此模式不运行 login。正式执行读取该文件当时的 API Key，通过 BL 子进程环境传入。API Key 不进入任务配置、聊天、命令参数或浏览器持久存储。单独更换 API Key 时无需录音或创建任务；保存后告知 Codex 完成，由它取消本次编辑会话。

### 后续使用与凭据有效性

两种模式都由 BL 使用模型 API Key 调用 ASR：控制台模式读取当前工作目录的 BL 配置，指定 API Key 模式读取私有 `.env`。控制台 access_token 服务于控制台能力，不能替代模型 API Key。

`console-status` 复用 `bl auth status`，`api-key-status` 检查本机 `.env`；都不发起在线验证。已有凭据直接用于实际转写，由 BL 返回的 HTTP 状态、API code 和说明判断结果。普通 API Key 没有固定有效期，删除 API Key、账号或权限变化会影响可用性；临时 API Key 另有有效期，见[官方说明](https://help.aliyun.com/zh/model-studio/get-api-key)。修复方式与新任务边界见[凭据修复](errors.md#鉴权失败与重新配置)。

### 账号模式自动恢复

仅账号模式首次识别明确返回 HTTP 401 且错误码为 `InvalidApiKey` 时，原 `transcribe` 进程先保存首次错误，检查桌面权限，再清除本工作目录中已失效的账号模型 Key，发起官方授权。

收到 stderr 的 `WAITING_FOR_LOGIN` 后，请用户在浏览器授权并等待原进程。配置就绪后，工具沿用同一 `job_id`、已确认设置和已准备音频，自动再识别一次。无需重新确认，也不要并行清除 Key、登录或重跑转写。授权失败、取消、再次识别失败或记录保存失败时停止。指定 Key 和其他错误均不自动恢复。

## 打开转写页面

```powershell
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir serve
```

保留原进程并等待 `event=listening`。命令默认请求系统浏览器打开页面。宿主能打开链接时加 `--no-browser`，收到回执后由宿主打开 `url` 一次。已收到监听回执并提交打开请求后，再请用户填写并保留服务。正常使用无需截图或浏览器自动化。原生文件和目录窗口需要正常的 Windows 交互桌面。

当前版本支持将用户本次提供的录音附件或本机路径带入同一配置页：

```powershell
$audioPath = '替换为本次录音的绝对路径'
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir serve --audio $audioPath
```

告诉Codex“转写这段录音，并且需要校验”即可在打开页面时预先开启“转写后回听校对”。Codex在同一 `serve` 命令加 `--review`：

```powershell
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir serve --audio $audioPath --review
```

多个录音时先确定本次处理的一个。只使用用户提供或宿主明确标注的本机绝对路径。没有可读路径时省略 `--audio`，保留用户要求的 `--review`，开页后再选择录音。带入时登记原路径和大小，读取失败时可在页面重选。媒体检测与完整摘要在“确认并预览”时完成。

启动回执 `event=listening` 提供 `session_id`、`url`、`expires_at`、`pid` 及启动清理的 `cleanup`。根据 `audio_selected` 判断录音是否带入，未带入时请用户在页面选择。`initial_review_enabled` 只表示回听初始选择，用户可在页面调整，最终以已确认的预览为准。

`browser_request=skipped` 表示宿主负责开页，`requested` 表示已请求系统打开，`failed` 表示打开请求失败。只有打开报错或用户反馈异常时，按[页面打开问题](errors.md#页面打开问题)排查。

本机 URL 不含令牌。页面使用本机 Cookie，CLI 从私有连接文件读取令牌。`session_id` 标识编辑会话，取消时使用。交接需要本次预览的完整确认码，成功后返回独立的转写任务编号 `job_id`。

## 网页配置

页面有“填写”和“预览”两步。右上角可切换中文、English 及系统、浅色、深色外观。界面语言与音频语言分别设置。宽屏右侧的“当前设置”会跟随滚动，便于核对。

1. 核对带入的录音。点击音频区域可通过系统窗口选择或更换原文件。
2. 选择音频语言、说话人区分和参考人数。说话人区分初始开启，多声道会提示生成单声道 FLAC 副本，原文件保留。
3. 按需启用热词和上下文增强。在“热词增强”中可直接填写，也可点击“下载模板”，填好后通过“导入 Excel”载入。表格下方显示权重范围、当前行数和上限。文件在内存中解析，去除表头和完全空白行，保留错误值供修改。无法读取文件或表头不符时立即提示。热词与上下文内容只在“确认并预览”时检查。
4. 选择原始 JSON 的保存位置，默认根目录为工作目录的 `transcriptions`。未开启回听时，还可指定三格式原稿的保存位置。开启回听后，第二项是“导出时默认打开的文件夹”，实际位置在校对后导出时选择。取消选择会保留原设置。
5. 点击“确认并预览”，按页面提示修正问题。进入预览后核对录音、识别选项、回听开关、增强内容、认证方式及保存位置。此时尚未创建转写任务，可点击“返回修改”。

热词行从 1 连续编号，删除后重排。长表可在表格内滚动。重复项都会标红，即使权重相同，也要选择保留其中一行。上下文错误会提示长度或字符位置。导入后使用页面内的词表，原文件保持不变。外部修改 Excel 后需重新导入。

修改一个单元格会清除该格的旧提示，其他错误继续保留。重复组删到一行才移除重复提示；新修改的内容在下次预览时检查。切换语言保留当前表格、滚动及错误位置，提示同步切换。关闭热词或上下文增强开关会清空对应内容，API Key 不受影响。

填写规则参见阿里云的[即时热词格式](https://help.aliyun.com/zh/model-studio/improve-asr-accuracy#hw_instant_fmt_h4)与[上下文增强](https://help.aliyun.com/zh/model-studio/improve-asr-accuracy#ctx_enhance_h2)，页面两个区域也提供入口。

预览页会说明录音和启用的增强内容将发往百炼北京地域，可能产生调用费用。核对无误后，点击“复制给 Codex”，将包含确认码的完整消息发回打开该页面的原对话。

```text
确认将本次预览中的录音发送至阿里云百炼北京地域，使用 qwen-audio-3.1-asr-flash-filetrans 转写，确认码：<SESSION_ID>.<VALIDATION_ID>
```

确认码绑定当前会话和本次预览。点击“返回修改”后旧码立即失效，即使录音未变，也要从新预览重新复制。只发送“继续”、会话编号或旧消息都不能交接新的预览。

编辑会话从打开起有效 **2 小时**，操作不会延长。交接、取消或到期后，页面显示对应结束提示，网页服务退出，标签页由用户自行关闭。到期与取消清理会话临时记录，保留原文件和已经保存的 API Key；原录音直接供任务读取，转写结束前请保留文件及原路径。期限不影响已经交接的登录或转写。

同一服务可恢复仍在内存中的预览。填写过程没有逐次自动保存，浏览器只持久保存当前页面的语言和主题。短暂断线时留在原页等待重连，避免刷新丢失输入。若“返回修改”的响应中断，页面会核对一次会话状态。确认同一录音已回到填写状态时，会保留本页输入继续编辑。

| 输入 | 当前要求 |
| --- | --- |
| 本机音频 | 对话中带入或通过系统窗口选择原文件，支持 MP3、WAV、M4A、FLAC 等；时长不超过 12 小时 |
| BL 实际上传文件 | 不超过 1 GB，需要合并声道时按转换后文件检查 |
| 热词表格 | 最多 2,000 个词；直接填写，或导入不超过 5 MB 的两列 `.xlsx` |
| 上下文增强 | 输入最多 400 个字符，包含期望识别的具体词语 |

GB 和 MB 按十进制计量。开启说话人区分时，官方建议不超过 2 小时。完整规则见[模型依据](model.md)。引号、换行和反斜杠按原文输入，无需手工转义。Windows 整条命令也有长度限制；交接时按实际任务路径检查，超限会保留预览，请返回修改、减少词条或缩短保存路径后重新预览。

## 交接与执行

Codex 只使用用户本次确认消息中完整的 `SESSION_ID.VALIDATION_ID`，在原工作目录执行以下命令。

```powershell
$confirmationCode = '替换为用户本次消息中的完整确认码'
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir confirm --code $confirmationCode
```

确认码与当前已展示的预览一致，且录音核对通过后，工具固定设置并返回 `job_id`、认证方式、回听开关和保存位置。未就绪、已到期、确认码不符或 Windows 命令过长时不会创建任务或上传。交接成功但响应丢失时，用同一确认码读取原回执。详见[会话交接恢复](errors.md#会话交接恢复)。

按所选认证方式准备后，只启动一次下列命令。账号模式可能在进程内恢复浏览器授权，因此从首次调用就使用正常Windows网络／桌面执行权限；Codex工具支持时传 `sandbox_permissions=require_escalated`：

```powershell
$jobId = '替换为交接回执中的转写任务编号'
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir transcribe --job $jobId
```

Codex 告知已开始后，等待同一进程结束。BL 负责临时上传、提交、轮询和原始 JSON 保存。未开启回听时自动交付三格式原稿。开启回听时，在 JSON 和任务记录都保存成功后打开回听页。若记录写入失败，保留结果并按当次回执说明。

除[账号模式自动恢复](#账号模式自动恢复)外，转写失败或结果未知时停止，不重新上传。超时后按[转写超时](errors.md#转写超时)核对原任务和已生成的文件。

填写或预览期间可告诉 Codex“取消本次转写”。Codex 在开页时的工作目录，用原启动回执中的 `session_id` 执行 `cancel --session SESSION_ID`，取得结果再等待原服务退出。取消保留原录音和已保存凭据，不撤回已交接任务。收到 `not_found` 时核对原工作目录和服务状态，见[取消与回执](errors.md#取消编辑与回执)。

原JSON位于所选根目录的 `JOB_ID/json/transcription.json`；生成原稿时，文件位于 `JOB_ID/documents/transcription.{docx,xlsx,md}`。开启回听的转写不预先创建文档目录。转写校对稿保留原文、时间戳和启用时的说话人编号，标题为“源文件名 录音转写”。Word、Excel 使用等线字体。

原稿和人工校验稿的Word、Excel、Markdown文件在导出后即交给用户，可自行改名、移动和编辑。MemoFlow只报告当次各格式的生成结果，不保存导出历史，也不继续检查这些文件。原JSON、音频引用及必要播放副本、校对草稿和ASR任务记录继续用于回听、恢复及再次导出；已有导出记录和文件不会被自动清理或迁移。

## 人工回听校验

配置页的“转写后回听校对”未预先指定时默认关闭。开启后保存原JSON并自动打开回听页，校对完成后由用户选择目录导出。没有开启，也可之后告诉Codex“打开昨天周会录音的回听校对”；Codex在原工作目录按录音名和确认时间找到已有任务，多份匹配时请用户选择。查询方式见[查询与重新导出](#查询与重新导出)。

每次转写任务固定对应一份本机校对稿，网页只是临时编辑窗口。重新打开同一任务会恢复最新已保存内容；尚未修改时显示原转写内容。导出、取消目录选择、未修改或关闭页面都不会删除稿件，也不会重新识别。

```powershell
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir review --job $jobId
```

已打开同一任务的页面时直接沿用。重新调用 `review` 会复用有效服务，`reused=true` 时保留原服务进程。命令默认请求系统浏览器开页，使用 `--no-browser` 时由宿主在收到 `event=listening` 后打开回执 URL 一次。

正文按原句顺序展示。播放器首行显示文件名、当前时间和总时长。底部按钮连续播放，按时间高亮当前句，句间空档定位到时间上最近的下一句。行内“回听本句”保持所选句子高亮，即使其他音轨有重叠，也会在所选句末暂停。可调整倍速或切换跟随，编辑期间不自动滚动。拖动进度条后松开才跳转，暂停时跳转也会定位。

修改正文或说话人归属后可逐句重置为原值。长姓名在播放或编辑该句时自动展开。统一更名用“说话人名称”，窄窗口中点击页首人形图标。重置单句不影响全局姓名。

底部“下一处修改”按句子顺序循环定位已修改内容，跳转时暂停播放并将焦点移到正文；没有修改时按钮禁用。改过的句子显示绿色底色和“重置”按钮。播放时当前句以蓝色高亮，改过的句子仍可重置。当前句的时间加粗。播放时说话人姓名也会加粗，切换到下一句或暂停后恢复。点击正文可从点击的文字位置开始编辑。

说话人名称较多时，在对话框内滚动列表。底部“新增说话人”和“完成”按钮保持可见。新增后自动滚动到新名称输入框。新编号即使未命名也会保留。原有说话人的空姓名维持默认编号显示，未发生实际变化时不会递增校对版本。

输入停止约800毫秒或离开正文输入框时自动保存，页首右侧显示“正在保存…”或“已保存”，异常另有提示。保存失败保留输入，使用“重试保存”；版本冲突时先保留未保存内容，再刷新核对。修改保存在本机任务的 `review/draft.json`，与导出独立；误关页面、退出Codex或重启电脑后，重新打开同一任务可继续处理最新保存的校对稿。请保留原工作目录中的任务文件及原JSON。Cookie只用于页面访问认证。

点击“导出校验稿”先保存修改，再打开目录选择窗口。从配置的默认位置开始，位置不存在时找最近可用的上级目录，原盘不可用时回退到工作目录。取消选择不生成文件，已保存的校对内容保留。

选定目录后生成 `录音名-reviewed-JOB_ID.docx`、`.xlsx` 和 `.md`。文件名使用去扩展名后最多 80 个字符的录音名和完整任务编号，标题保留完整录音名。同一任务在同一目录重导会覆盖自己的同名文件。如需保留外部修改，请先另存或改名。

导出期间可以暂停播放。全部成功后页面短暂提示一次。发生错误时，告示区列出本次失败的格式和原因，若目录不可用则直接提示目录问题。按提示处理后可再次导出，原始 JSON、原稿和已完成的文件保留。

重新打开回听时，依次尝试上次重选的录音位置、原配置位置、已有单声道FLAC和已有MP3播放副本；都不可读时才提示“重新选择录音”，不会为了恢复开页重新转码。移动或改名后的原录音经SHA核对后可以重新绑定，不修改原任务配置、校对内容或文字版本。浏览器不支持当前原格式时，仍可按需在任务目录生成并复用一份MP3播放副本。文字编辑和导出仍可分别处理。

等待页面显示已保存后，直接关闭回听标签页即可。最后一个页面连接断开后，服务等待10秒；期间刷新或重新连接会继续使用原服务，另有页面打开时也不会退出。已保存草稿和文件保留。用户也可明确要求Codex结束本次校验：

```powershell
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir review-close --job $jobId
```

回听服务没有填写页的两小时期限。`review-close` 无法提交浏览器尚未保存的输入。原进程已确认退出时可直接完成关闭，无需重开再关。进程仍存活或状态未知时，按[人工回听问题](errors.md#人工回听问题)处理。

## 查询与重新导出

不记得任务编号时，Codex可查询原工作目录中的任务：

```powershell
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir jobs --query '录音名的一部分'
```

省略 `--query` 列出全部任务。完整任务编号命中时直接返回该任务，其他查询按录音名或编号做不区分大小写的包含匹配。结果按确认时间倒序列出 `job_id`、`audio_name`、`confirmed_at` 和 `status`，不读取正文或凭据。用户按时间描述时核对确认时间，存在多个候选时请用户选择。`issues` 只说明相应记录的问题，其余候选仍可用。

```powershell
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir job-status --job $jobId
```

`job-status` 只读本机任务和草稿记录。`CONFIGURED` 给出已确认任务的 `auth_mode` 和 `review_enabled`。`RUNNING` 不能证明进程仍存活或反映云端实时状态。`JSON_READY` 表示原始 JSON 可用，`review` 只反映已保存的草稿版本或读取问题。只有 `transcribe` 或 `export` 的当次回执中 `delivery.status=COMPLETE` 且 `documents_ready=true` 才表示本次三格式均已生成。

只有明确要“原始稿／未校对版本”时使用 `export`，它核对已保存成功记录与原JSON，在固定目录生成三种原稿，不包含网页保存的修改。要“已校对稿／最新稿”或只说“再导出一份”时，统一从同一任务的回听页导出当前稿件；已有活动页面继续使用，否则按原任务重新打开。没有修改时原JSON就是基线，无需根据revision选择入口。回听入口发现草稿损坏时先处理问题，不静默改导原始稿，也不重新识别。

原始稿导出命令：

```powershell
& $pythonPath -X utf8 $scriptPath --workspace $workspaceDir export --job $jobId
```

两种导出都不重新识别。同任务同目录的同名文件会被覆盖，需保留外部修改时先另存或改名，并等待本次导出结束。历史成功任务使用原模型标签；新识别固定当前模型。状态和失败处理见[错误说明](errors.md)。

## 中断与临时文件

转写配置页关闭标签不会终止本机服务。正常交接、取消或到期后，服务等当前请求结束，再清理会话暂存；原录音、正式 API Key、BL 凭据及结果保留。回听页则按上方的最后页面断开规则收尾，已保存草稿保留。

服务被强制关闭时，清理可能未运行。下次在同一工作目录打开配置页时，工具回收已到期且原进程已结束的会话，以及已结束进程留下的本机状态和 Python 临时文件。原稿目录的文档暂存在对应任务导出原稿时清理。进程仍在运行、状态不明或文件归属不清时保留文件。此过程不会重新识别或删除已完成的文档。

不要为清理残留删除整个 `.asr-transcription`：其中还有凭据、环境、已交接任务与执行记录。工具不清扫系统 Temp，也不清除安装缓存或无归属的旧文件。未交接编辑仍需重新填写；已有任务用原 job_id 查询。

## 本机文件

| 内容 | 位置 |
| --- | --- |
| 独立 Python / Node.js | `WORKSPACE/.asr-transcription/.tools/python/` / `.tools/node/` |
| Python 依赖与 pip | `WORKSPACE/.asr-transcription/.venv/` |
| 百炼 CLI | `WORKSPACE/.asr-transcription/.tools/bailian/` |
| API Key | `WORKSPACE/.asr-transcription/.env` |
| BL 配置 | `WORKSPACE/.asr-transcription/.state/bailian/` |
| 活动编辑会话连接信息 | `WORKSPACE/.asr-transcription/.state/sessions/SESSION_ID/connection.json` |
| 成功交接回执 | 同一会话目录的 `receipt.json` |
| 编辑取消结果 | 同一会话目录的 `cancelled.json`，仅记录取消状态 |
| 转写任务配置与记录 | `WORKSPACE/.asr-transcription/.state/jobs/JOB_ID/` |
| 人工校对草稿 | 同一任务目录的 `review/draft.json`，保存正文改动、说话人及版本 |
| 人工校验稿 | 用户本次选择的目录中的 `录音名-reviewed-JOB_ID.docx`、`.xlsx`、`.md` |
| 默认输出 | `WORKSPACE/transcriptions/JOB_ID/` |

连接令牌在会话结束时移除。会话回执与任务编号用于定位这次交接；凭据、录音和结果不写入 Skill 安装目录。工作目录可能属于用户自己的仓库，其敏感文件不能假定受 MemoFlow 的 Git 忽略规则保护。
