# 验证记录

## 2026-12-28 v0.1.8 发行验收

使用 [开发与验证](DEVELOPMENT.md#开发与验证) 的命令、项目 `.venv` 和 `.runtime/bl-2.28.0-workspace` 内的 Node.js 24.21.0、npm 11.19.0、BL 2.28.0。两处 `package.json` 及锁文件由 npm 同步到 0.1.8。全量 Python 623 项通过，无跳过。版本同步后另跑 `python -X utf8 -m unittest tests.test_package -q`，15 项通过。前端 82 项、Edge 5 项、Vue 类型与构建、mypy 36 个源文件、UML 工具类型及 Skill 格式检查通过。Vite 仍提示 app.js 超过 500 kB。未操作真实账号或发起云端识别。

用 `scripts/build_zip.py` 构建到 `dist/release-v0.1.8/`。两包的 55 个共用文件逐字节一致。已核对源码、双语 README、文件清单、CRC 和两个运行时归档的 SHA-256。分别解压复用测试环境，执行 bootstrap、doctor、serve --no-browser --review，核对 HTTP 200、页面版本 0.1.8、回听预选、取消回执和服务正常退出。

| 文件 | 字节 | 文件数 | SHA-256 |
| --- | ---: | ---: | --- |
| asr-transcription-lite.zip | 416256 | 55 | `a3695162947f740d3637f5380da06e33ca2ebb6cfc89448199652f68ea0b5349` |
| asr-transcription.zip | 70434850 | 57 | `b42abe912340231e16e4914defc4e758853b751b8c1d03cfba8dc581b8d18a93` |

## 2026-12-28 热词编辑与示意图

`npm run build:web`、`npm run test:web`（82 项）、`npm run test:browser`（5 项）通过。Edge 实测 390px 窗口中热词表容器与表格均宽 316px，四列可同时看到。在 905px 窗口的 815px 表格中热词列约 605px，权重列固定 88px。核对中英文、深浅色、错误单元格关联提示、导入、增删和 2,000 行输入。

用构建后的页面及虚构产品评审数据，在 Edge 中分别捕获中英文的填写、预览、交接、回听八张 PNG。示例中的版本号 0.1.8、文件路径、编号和转写内容为发布演示数据。未提交真实转写。两份 README 图片地址已逐一核对。`dist/hotword-layout/` 两包通过文件清单、README、运行代码、CRC、解压后环境、开页与取消检查。正式版本与发布标签均未更改。

## 2026-12-28 说话人和热词表

`npm run build:web`、`npm run test:web`（82 项）和 `npm run test:browser`（5 项）通过。连续播放跨句时只有当前句说话人加粗，暂停后恢复。Edge 悬停实测填写、预览两页的表头与普通悬停行分别为浅色 `#F5F5F5` / `#EBEDF0`、深色 `#1B1B1B` / `#39393A`。错误行继续使用独立的红色悬停变量。

`dist/playback-hover/` 两个候选包的源码、清单、CRC、环境、开页和取消已核对。清单版本 0.1.7，BL 2.28.0。使用本机合成示例，未请求云端识别。

## 2026-12-28 标题和播放器

`npm run build:web`、`npm run test:web` 82 项及 `npm run test:browser` 5 项通过。核对英文标题省略、中文窄屏导出按钮尺寸、文件名保留扩展名、时间与文件名同排、长姓名在播放或编辑时展开且离开后收起。另用合成演示稿对照 320、390 和 800px 下的长姓名、时间和重置操作。完整包和轻量包已核对清单、源码、README、运行时摘要、CRC、解压后环境、开页和取消。使用本机演示内容，未上传录音。

`dist/review-responsive/` 仍为 0.1.7 开发清单，BL 2.28.0。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| `asr-transcription-lite.zip` | 416038 | `43f266f3bc55ac26cacbc2fe79276447284eeeda98417162ba50a11c71d3c3ce` |
| `asr-transcription.zip` | 70434632 | `bc9b5e0ee11a6219a64d89a17313cb3fd93889e950766d59ad1e5826ed96a3b6` |

## 2026-12-28 回听聚焦与定位

在独立合成演示稿的末句实测。原说话人下拉框宽 170px，在 800px 视口将时间右推 86px，在 390px 视口将正文下推 38px。现有姓名与 Element Plus 下拉框共用 96px，展开、按 Esc 收起时，两种窗口的时间和正文坐标均保持。正文与编辑框同用 24px 行高、上下 4px 和左右 8px 内边距，实测本机单行和双行样本的字形上、下空隙约 9px 和 10px。时间按钮在宽窄窗口均保留 8px 水平留白。

`npm run build:web`、`npm run test:web` 82 项、`npm run test:browser` 5 项通过。核对内边距、列表展开和收起、说话人改选、播放、保存和重置。`dist/review-aligned/` 双包均核对资源清单、源码、README、CRC、环境、开页及取消。完整包另验证 7 句合成稿与音频范围读取。开发清单仍为 0.1.7，BL 2.28.0。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| `asr-transcription-lite.zip` | 415830 | `c57b45ea9b575f14f20877c9a74b21db951d885d5bd2a3592e02e32b4c481a00` |
| `asr-transcription.zip` | 70434424 | `6b4401b9ee4cfb90d7a8d76266ada54df7d821399d59134f62e91d32bdead2b3` |

## 2026-12-28 页首与回听排版

本地 `dev`，`npm run build:web`（包括 Vue 类型检查）、`npm run test:web` 82 项和 `npm run test:browser` 5 项通过。用本机合成录音及演示稿检查中英文、深浅色、窄窗口和长文件名。覆盖填写与预览的当前步骤、摘要和首卡对齐、保存状态、文件名保留扩展名、姓名与正文左对齐、时间列、滚动留白、逐句重置和读屏说明。主构建块仍有超过 500 kB 的提示。

两个 `dist/ui-polish/` 候选包复用 0.1.7 清单，BL 2.28.0。核对 52 份 Skill 资源、双语 README、文件摘要、ZIP CRC 和运行时。分别解压后在独立测试工作目录运行 `bootstrap`、`doctor`、开页与取消。从完整包加载演示校对稿，390px 宽度下修改句的重置图标与时间在同一行。没有真实上传或更改个人安装。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| `asr-transcription-lite.zip` | 415841 | `5989245a03b869a9d96d8672d96226735def4488bcf3601039f6a8720602cffd` |
| `asr-transcription.zip` | 70434435 | `2fd57d4ea823e18b6b312b1304338428cfada3b6e41842c8aba60ff24d16c03e` |

## 2026-12-28 原版界面微调

沿用原步骤条、卡片顺序、操作栏和回听播放器。撤回大幅改版后先重建，两个原候选包各 54 个共用文件均与工作树逐字节一致。随后调整字体、图标、灰阶、间距及过渡，未变更接口、认证或交接协议。

- `npm run build:web`（含 Vue 类型检查）、`npm run test:web` 82 项、`npm run test:browser` 5 项通过。Vite 仍报告主包超过 500 kB。测试包含深浅主题、语言切换、窄屏、回听及导出，页面数据均为虚构示例。
- Edge 字体检查使用开发者工具协议的 `CSS.getPlatformFontsForNode`。本机标题、说明和主按钮按中英文分别使用 Noto Sans SC 和 Segoe UI。混合文件名同时使用两种字体。其他机器的字体可用性以及缩放比例会影响最终显示。
- `dist/ui-refinement/` 保持 0.1.7 开发清单与 BL 2.28.0。核对 52 份 Git 跟踪的 Skill 资源、两份 README、包内文件、CRC、运行时摘要及两个解压入口。复用测试工作目录执行 `bootstrap`、`doctor`、开页和取消。未上传录音、调用真实模型或修改个人安装。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| `asr-transcription-lite.zip` | 417109 | `4bc25bf7d659c861300d8eca182285517ebfac6e54027630864c5503db246c36` |
| `asr-transcription.zip` | 70435703 | `350fca9be9a6c468174b1bc723c4f31cdcefa1331564454df61c701b12648bb7` |

## 2026-12-27 转写与回听重构

本地 `dev` 工作树，项目清单 0.1.7，BL 2.28.0。按[开发与验证](DEVELOPMENT.md#开发与验证)执行，`MEMOFLOW_BL_CONTRACT_WORKSPACE` 指向 `.runtime/bl-2.28.0-workspace`。真实 CLI 调用指向本机模拟服务，录音、回调和凭据为合成夹具。

- `python -B -X utf8 -m unittest discover -s tests -t . -q` 初跑暴露 18 处旧测试调用，涉及 npm 安装目标、并发确认参数和监听回执中的选择字段。更新调用后全量 623 项通过。`python -X utf8 -m mypy` 检查 36 个源文件通过。
- `npm run build:web`、`npm run test:web`（82 项）、`npm run test:browser`（5 项 Edge）、`npm run check:uml`、Skill 格式检查及相对链接检查通过。Vite 仍有大于 500 kB 的构建块提示。使用项目共享主题重绘 01、01c、02–07、09–11 共 11 份图，检查生成尺寸、文字节点和缩略图布局。
- 独立演练同一页面先预览 A，再换成 B。错误工作目录取消返回 `not_found`，原页保持预览。裸会话号及 A 的确认码均未创建任务。B 的确认码创建唯一任务，停服后相同确认码恢复原回执，A 的码仍被拒绝。未上传。
- 账号错误解析覆盖热词 `Key`、非精确错误码、指定 Key 及再次 401 停止。普通登录进度经 stderr，最终 JSON 经 stdout。独立模型按 Skill 推演旧页、403、附件、授权及回听分流，属于指令检查，未实际运行独立宿主的完整对话。

### 隔离升级

两个独立工作目录使用 v0.1.7 的受管安装、真实 2.14.0 文件和本机 npm 缓存。分别带和不带 `--cleanup-old-cache`，两个目录最终均切换至 2.28.0，再次准备返回 `already_installed`。合成凭据、任务、结果均保持。模拟下载中断后旧入口可用。一次目录切换遇到 WinError 5，核对原版恢复后再次执行成功。另用占用文件验证切换失败回滚。未复测公网全新安装。

### 性能对照

以下测量仅覆盖对应操作，未测量整体转写耗时。

| 合成场景 | 修复前 | 修复后 |
| --- | --- | --- |
| 120 个历史任务，开页回收三次中位数 | 747 ms，读取 120 份配置与输出目录 | 120.3 ms，读取 0 份历史配置与外部输出目录 |
| 按完整任务号查询 | 读取 120 份配置 | 读取 1 份 |
| Edge 2,000 行词表末格，连续四次输入至两帧刷新 | 1,444–1,672 ms | 26–63 ms。首次渲染约 2.6 秒，清除首个已有错误约 0.9 秒 |
| Vue 内存渲染，1,000 句中同一句 5 次时钟刷新 | 创建 5,000 个行虚拟节点 | 新建 0 个。此项是节点数，非浏览器耗时 |
| 3,000 句各 50 汉字，复用已有回听服务 | 完整 GET 返回 1,296,162 字节 | 元信息探测 63 字节，页面实际读取正文时使用完整 GET |

独立输入探针以预聚焦后的原生输入事件为起点。两轮完整 Edge 测试另计 Excel 导入到渲染完成 5.36 秒和 13.35 秒，末行键入至两帧分别为 140 和 357 毫秒。测量起点和负载不同，不能据此推算用户机器的首次显示速度。

### 本地候选包

`dist/refactor-review/` 内两个包均由 `scripts/build_zip.py` 构建。独立比对 Git 中全部 52 份 Skill 文件与发行清单，核对双语 README、源码、运行时摘要、ZIP CRC 和版本。分别解压，在同一已准备的测试工作目录执行 `bootstrap`、`doctor`、`serve --no-browser --review`，检查网页 HTTP 200、回听初值及取消后原进程退出。未替换用户安装。

| 包 | 文件数 | 字节 | SHA-256 |
| --- | ---: | ---: | --- |
| `asr-transcription-lite.zip` | 55 | 417373 | `9032e0bb377c630d78b6aef626402a6e23bb5931544202b21165f91886772989` |
| `asr-transcription.zip` | 57 | 70435967 | `3bddafe440c48d5af9e42db8a47c827e031178dd3ccf87cdd2c54126e44cbd9a` |

## 2026-12-27 全项目审查与测试退役

以 BL 2.28.0 的本地开发工作树为对象，沿用户操作、工具入口、用例和文件读写核对。审查结论及待修正项见 [全项目审查](REVIEW.md#2026-12-27-全项目审查)。本轮对产品流程只做审查，实施范围为测试退役与开发资料。没有真实上传、创建云端密钥、修改用户安装或发布。

### 复现方法与结果

| 检查 | 复现与观测 |
| --- | --- |
| 会话与交接 | 用 `tests.test_session.WebFixture`、真实 HTTP 服务和两份内容不同的合成 WAV。A 先完成预览登记，返回修改换 B 并再次登记。使用 A 的原会话编号执行 `confirm`，本地配置指向 B。另在第二个空目录用 A 的会话号取消，返回 cancelled 且生成取消文件，原服务仍在 preview。没有调用 transcribe |
| 错误码处理 | 使用合法热词 `Key` 生成真实配置，在 BL 边界返回 HTTP 401、`InvalidApiKey` 的合成 JSON，执行生产解析与转写用例。错误码被脱敏替换，登录调用数为 0 |
| 状态、更新和安装 | 在空合成目录替代 BL 状态回执，`console-status` 生成两个 npmrc，写入合成注释后再查触发 SetupError。Windows PowerShell 5.1 对更新入口的 unmanaged 和模拟 deferred 按 CP936 读取时，退出 0 仍可无法解析 JSON。独立旧 BL 目录配新版锁，bootstrap 在写入前报告安装冲突 |
| 回听与交付 | 将真实 ReviewSession 初始空姓名列表原样保存，版本 0→1，另一页用版本 0 保存触发冲突。3000 句合成稿重开时，复用探测通过本机 HTTP 接收 1,422,047 字节。更改回听开启任务的原稿目录使其失效，整单预览报 document_directory。用户选择校验稿目录仍在导出阶段 |
| 渲染与列表 | 无头 Edge 合成探针在 50、500、2000 行末行分别输入 4 个字符，事件到两帧分别约 30–63、125–188、1218–1389 毫秒。只跳过空错误重算仍需约 1219–1254 毫秒。回听用真实 Vue 编译和内存渲染器、轻量替代组件验证 1000 句列表的遍历与虚拟节点数量，不能据此断言所有 DOM 逐帧重绘 |
| 助手使用路径 | 依据现行 Skill 和 CLI 帮助逐场景推演，模拟两类授权等待、更新失败、回听服务重开、首次就绪回执。失效附件路径的真实开页返回 listening，页面显示选择失败且回听已预选，启动回执未提供这两个字段。未执行独立 ChatGPT 客户端端到端验收 |

### 本地时间开销

同一台 Windows 机器用三次测量的中位数说明数量级。命令计时包含进程启动，未包含 Codex 推理、宿主浏览器打开、用户操作和云端识别。部分采样与其他本地工作重叠，结果不能当作所有用户的等待时间或固定性能阈值。

| 动作 | 三次实测（毫秒） | 中位数（毫秒） |
| --- | --- | ---: |
| 轻量包解压副本，日检缓存命中 | 445.5 / 331.2 / 497.8 | 445.5 |
| 已就绪的独立工作目录再次 bootstrap | 3938.8 / 2965.1 / 3295.8 | 3295.8 |
| serve 到 listening，含无效附件提示与回听预选 | 1366.6 / 1564.1 / 1558.6 | 1558.6 |
| 取消当前配置页 | 1265.7 / 1246.4 / 1574.3 | 1265.7 |
| 无登录凭据的 console-status | 1406.4 / 1520.6 / 1665.1 | 1520.6 |
| 单独调用 recover_workspace，1 个合成任务 | 7.0 / 6.7 / 9.9 | 7.0 |
| 同上，40 个任务 | 2662.2 / 227.6 / 245.3 | 245.3 |
| 同上，120 个任务 | 5427.2 / 673.2 / 747.0 | 747.0 |

历史扫描每次针对 N 个任务调用 N 次 read_config 和 N 次 document_directory，完整编号的 jobs 查询也读取 N 份配置。用 `python -X importtime` 对照入口，cancel 导入 openpyxl 和 av，job-status 及 review-close 还导入 docx。以上均为本机测量。可按上述步骤复现，本机探针保存在忽略目录的 `project-audit-current.py`、`project-audit-handoff.py` 和 `audit-entry-benchmark.py`。

### 测试调整和验证

仅清理已失去独立作用的检查。以前的内容可通过 `git show 6a9c8c2:tests/<文件名>` 查阅。

| 合并或退役 | 仍覆盖当前行为的用例 |
| --- | --- |
| 空 Key 重复读取、Key 不进入配置、旧相对路径拦截 | `test_web.py` 的双语凭据测试与 `test_web_options.py` 的凭据隔离、目录登记及用途绑定 |
| BL quiet 参数单测 | `test_bailian.py` 的完整启动参数和无 shell 检查 |
| 旧交接授权选项、内存工作簿目录检查 | `test_transcription.py` 的同任务单次执行及词典快照复用。交接授权来源和原录音保留断言已并入。Excel 不落盘由会话测试验证 |

实际执行 `python -B -X utf8 -m unittest discover -s tests -t . -q`，指定 `MEMOFLOW_BL_CONTRACT_WORKSPACE=.runtime/bl-2.28.0-workspace` 的绝对路径。611 项通过，无跳过，用时 254.912 秒。前端 78 项通过，Edge 5 项通过，用时 74.075 秒。浏览器回归实测 2000 行导入 2336 毫秒，末行编辑 1376 毫秒。日志见 `.runtime/project-audit-suite.log`、`.runtime/project-audit-frontend.log` 和 `.runtime/project-audit-edge.log`。下方 615 项属于此前批次，后续新增了两项登录测试，本轮退役六项。测试通过不代表 R11–R25 已修复。

## 2026-12-27 百炼 CLI 2.28.0 集成与边界复核

基线为本地 dev 的 `6a9c8c2`，项目版本保持 0.1.7。按 [开发与验证](DEVELOPMENT.md#开发与验证) 在 `.runtime/bl-2.28.0-workspace` 隔离安装。复用已校验的 Python、Node 原始归档和 wheel 缓存，创建独立虚拟环境，联网安装官方 BL 2.28.0。未读取已安装用户 Skill 的真实凭据，未发起真实账号授权或云端转写。

| 检查 | 实测结果 |
| --- | --- |
| 上游来源 | GitHub 最新正式页和 npm 指向 2.28.0。Git 标签与源码归档提交均为 `69a899146aa3089bcf399953cc527ef7f6772957`。Windows 解压时根目录 CLAUDE.md 符号链接未创建，已逐字核对归档中的 packages 普通文件及日志。33 个当前上游引用路径均存在。19 版 107 条记录见 [BL 兼容审查](BL_COMPATIBILITY.md) |
| 本机合约 | 真实 BL 二进制和模拟请求覆盖上传、提交、轮询、保存、代理、失败、额度提示及登录。设置 `MEMOFLOW_BL_CONTRACT_WORKSPACE` 后运行 `python -X utf8 -m unittest discover -s tests -t . -q`，615 项通过，250.998 秒，无跳过。日志 `.runtime/bl-2.28.0-full.log` |
| 手动修复收敛后的回归 | `test_bailian`、`test_console_login`、`test_transcription`、`test_cli_receipt_encoding` 共 81 项通过。打包、启动、附件及会话控制 48 项通过。普通登录、用户要求修复、原进程恢复分别验证，损坏配置在清 Key 和开浏览器前停止。该次修改后运行定向回归，未重跑全量 |
| 同目录凭据切换 | 扩充 `tests.test_console_login` 后 4 项通过。仅回传控制台令牌，旧地址改为北京，实际 BL 将合成请求按建 Key、账号识别、指定 Key 识别、账号识别的顺序发给测试替身。只建一次，账号 Key 保留。该合约使用合成 URL 和异步提交，上传与轮询由独立合约覆盖 |
| 页面和静态检查 | 78 项前端测试、5 项 Edge 检查、Vue 类型与构建、mypy 36 个源文件、Skill 格式与文档链接通过。图 04、05、07 由共享主题渲染，SVG 边界检查通过。安装流程保持不变 |
| 双包 | `scripts/build_zip.py` 生成候选，逐项检查文件集、源码及 README 字节、CRC、官方运行时归档 SHA。分别解压后复用测试环境并运行 bootstrap、doctor、serve、取消，HTTP 200，版本与回听预选正确，服务正常退出。轻量包额外核对 `login --help` |

最终测试包在 `dist/bl-2.28.0-review/`，本地核对结果在 `.runtime/bl-2.28.0-package-check.json`。以下摘要对应本地候选。

| 文件 | 字节 | 文件数 | SHA-256 |
| --- | ---: | ---: | --- |
| asr-transcription.zip | 70439340 | 57 | `68b796413e40445b4cdff4b8da97d51786894b0ff9363327c4dc0527af34c914` |
| asr-transcription-lite.zip | 420746 | 55 | `7b9d0c5787a50744f1cb8f4df71d8beb012a3ffb4421eca5f929ef8f4c79a070` |

## 2026-12-01 v0.1.7合并与发布准备

版本通过npm version统一为0.1.7（根package/lock与BL运行包package/lock），BL固定2.14.0。准备阶段按用户授权合并master并上传GitHub草稿；后续正式发布记录见本节末尾。

| 检查 | 实际结果 |
| --- | --- |
| 完整Python，显式MEMOFLOW_BL_CONTRACT_WORKSPACE指向BL2.14.0独立工作目录 | 最终613项通过277.994秒、无跳过；`.runtime/v0.1.7-final-python-recheck.log` |
| 首轮失败与修正 | 613项中1项失败：一秒轮询期限内只有1次GET而测试要求至少2次。官方polling按剩余期限结束、不保证次数，故两种非终态超时用例改为至少读取1次，保留退出5、POST恰好1次、无结果文件断言；18项合约44.484秒通过后再跑最终全量。未改生产时间限制或增加重试 |
| 前端 | Vue类型检查/构建、78项前端测试通过；`.runtime/v0.1.7-final-web.log` |
| Edge | 整套5项中4项通过、配置页1项触发120秒总时限；原参数独立复跑该项55.261秒通过。保留两次日志，不将首次取消写成整套一次通过；本轮没有改浏览器测试时限或页面代码 |
| 静态检查 | mypy36源文件、UML工具TypeScript、Skill格式、文档25份195个本地链接、Git差异检查通过 |
| 双包 | 固定清单/源码/README字节/CRC/附带运行时SHA通过；分别解压后bootstrap复用、doctor、serve --review、版本0.1.7/HTTP200、取消及退出0通过；`.runtime/v0.1.7-package-check.json` |

源码、格式与包检查均使用现有项目入口。本轮无真实云端ASR；此前11月30日的账号恢复实测继续保留其独立证据。UML图片沿用本轮各次改动后共享主题渲染与查看结果，没有因版本号变化重新绘制。

`dist/release-v0.1.7/`：

| 文件 | 字节 | 文件数 | SHA-256 |
| --- | ---: | ---: | --- |
| asr-transcription.zip | 70437753 | 57 | `102a1226c86cd8763f1bb646b129321b6ee7a999e9d80d844a9c3dbf74d12ea3` |
| asr-transcription-lite.zip | 419159 | 55 | `72eb88a486379117f62d7c7dcd8c8d482694615c2346e47d3400ecf113c9142a` |

合并检出将构建产物app.js恢复仓库换行约定，因此按最终工作树重建双包并重新完成源码字节/CRC/运行时SHA及包内bootstrap、doctor、网页、取消检查，上表为最终摘要。9094dd6已合并并推送dev/master；GitHub草稿ID464555506双包上传成功，远端size/digest与上表一致。既有v0.1.0—v0.1.6的Release ID和附件digest保持；latest仍为v0.1.6。草稿回执`.runtime/v0.1.7-draft-receipt.json`，正式发布待后续授权。

2026-12-01用户随后明确授权“发布吧”。北京时间18:40:38正式发布同一Release并设为latest；通过tag入口及latest API回读确认draft=false、prerelease=false，正文与两附件size/digest均保持。Git fetch取得v0.1.7标签，提交为593e17b88553fc315229bb2116003cd3d175dfa9，与已验收草稿目标一致。正式回执`.runtime/v0.1.7-publish-receipt.json`，未重新上传附件或执行云端识别。

## 2026-12-01 已结束编辑会话的取消与ZIP更新

先运行新增的`test_cancel_finishes_an_already_closed_editor`，修复前确实在正常服务关闭后报“此编辑会话已结束或连接信息不可用”，日志`.runtime/cancel-update-20261201-before.log`。截图没有命令原始输出，不能断定现场退出原因；源码可复现路径与旧Skill的停止条件足以解释这一阻塞。

取消连接失败且无原结果时，复用进程查询、交接读取和清理，为确定已结束的编辑服务完成本次取消；不扩展confirm。手动ZIP先核对新包，再用新入口及原工作目录环境收尾旧服务，成功后按现有方式替换安装。

| 检查 | 实际结果 |
| --- | --- |
| 会话控制、回收、附件：`python -m unittest tests.test_session_control tests.test_recovery tests.test_initial_audio` | 38项通过，9.722秒；包含正常退出、到期后重开、死亡进程残留、活进程/未知状态、坏交接记录与重复取消 |
| 直接相关回归：`tests.test_session_concurrency tests.test_session_handoff tests.test_web_startup tests.test_package` | 46项通过，21.275秒 |
| `python -m mypy skills/asr-transcription/scripts/asr_runtime` | 31源文件通过 |
| 包内入口 | 新包暂存入口用现有Python取消已结束会话两次；随后新serve --review页面HTTP200、初值开启、编号不同，取消后进程退出0；无job与云调用 |
| 双包 | 固定文件集、源码/README逐字、CRC与官方运行时SHA通过；前端无改动，沿用上一批实际Edge回听预选检查 |
| 文档与UML | Skill格式通过，25份文档194个本地链接通过；图03/09用共享主题渲染并查看，SVG文字边界检查通过，源码diff检查通过 |

命令日志在`.runtime/cancel-update-20261201-*`，包内检查脚本`.runtime/check_cancel_update_package.py`；候选位于`dist/cancel-update-20261201/`，版本保持0.1.6、BL2.14.0。首次运行包检查脚本时缺少仓库导入路径，修正测试脚本后完成上述检查；未因此改动生产代码。未推送发布或替换用户安装。

| 文件 | 字节 | 文件数 | SHA-256 |
| --- | ---: | ---: | --- |
| asr-transcription.zip | 70437734 | 57 | `3c8278adc663d89f3cefafcf62642aa7169e4e0c1c4bdb88cbac83380408f071` |
| asr-transcription-lite.zip | 419140 | 55 | `c1dad4ca349e154c94784a01b446a689063ee68bf70a497c7549ae8088b93802` |

## 2026-12-01 对话校验要求预选回听

用户截图只证明对话提出“需要校验”而页面开关关闭，没有启动命令或发行清单，不能断定现场原因。本轮读CLI、Session和前端初值处理，复用既有serve --review，将该用户表达及准备期间保留要求明确写入Skill与usage。未新增偏好存储、语义解析器或前后端协议；现有图03的开页前要求→参数→初值→用户最终设置关系仍适用。

- `.venv/Scripts/python.exe -X utf8 -m unittest tests.test_initial_audio`：9项通过，3.760秒；日志`.runtime/review-intent-20261201-python.log`。
- 私有Node运行`node_modules/tsx/dist/cli.mjs --test --test-name-pattern='附件 recording.wav' tests/test_browser.ts`：1项Edge测试通过，6.134秒；覆盖回听初值开启、预览刷新、返回关闭、最终任务关闭，日志`.runtime/review-intent-20261201-browser.log`。
- Skill quick_validate通过；文档检查25份193个本地链接通过。
- 独立Agent只读推演4种用户请求：有附件并要求校验→serve带audio/review；无可读路径但要求校验→serve带review；明确不要校验→省略review；已有JSON_READY任务→review原job。均选择预期入口；这是指令路由推演，不等于真实Codex用户对话验收。
- 两包固定文件集、源码/README字节一致、CRC与附带运行时SHA核对通过，未触发安装或云端转写。版本保持0.1.6，BL2.14.0；本轮未推送发布、未替换用户已安装副本。

候选位于`dist/review-intent-20261201/`：

| 文件 | 字节 | 文件数 | SHA-256 |
| --- | ---: | ---: | --- |
| asr-transcription.zip | 70436985 | 57 | `1ff12c0376b29c9e6fdb7cc252c0607a3ba173f76e366549a81c677f1596e070` |
| asr-transcription-lite.zip | 418391 | 55 | `29695fc9b610886139ec787c360652789595404c5be8ece456f19ea5a8f9848e` |

## 2026-11-30 自动账号授权恢复与同工单续转

用户明确要求自动修复后自动再次提交，覆盖此前失败一律停止的规则，但只对当前账号模式首次HTTP401/InvalidApiKey开放一次例外。执行占用、job_id、已确认配置和结果位置保持；首次错误在清Key前保存到auth_recovery_error，随后复用BL config set、auth login和auth status，成功后原进程自动再次识别。第二次失败直接停止，没有通用重试器或新状态文件。

| 检查 | 实际结果 |
| --- | --- |
| 单元及原生命令 | 新增7个转写、5个登录用例，覆盖成功续转、上限、其他错误/模式不恢复、记录失败、权限/清Key失败、未保存模型Key、原文件变动、mono复用、stdout单JSON/stderr进度。实际BL2.14.0清空合成Profile的api_key，其余合成配置和.env保持；在官方登录前由替身停止 |
| 定向回归 | 转写/bailian/中文CLI回执73项通过16.739秒；追加console_login共77项通过18.828秒，均本机合成数据 |
| 完整Python | MEMOFLOW_BL_CONTRACT_WORKSPACE=.runtime/bl-2.14.0-workspace；unittest discover -s tests -t . -q共609项通过187.562秒，无跳过。日志.runtime/auth-recovery-20261130-python-full.log；mypy36源文件通过 |
| 最后错误文字 | BL等待中断与结果解析器仅说明各自结果，不再笼统声称整条任务未重试。全量之后仅结果解析尾句精简，转写/交付63项通过19.193秒（.runtime/auth-recovery-20261130-result-check.log），没有改变解析逻辑 |
| 真实自动恢复 | .runtime/auth_recovery_live_20261130.py在全新隔离Profile放入无效合成Key，使用此前已下载的阿里云公开6.228秒样例；复用已安装2.14.0 Node/BL入口，其余准备、清Key、登录、上传、识别、解析和三格式生成走生产函数。首次真实401触发官方系统浏览器；用户完成授权后，没有新聊天消息或新命令，原进程自动继续，最终JSON_READY、documents_ready=true、COMPLETE，job_count=1，auth_recovery_error保留401/InvalidApiKey |
| 真实测试范围 | 二进制定位通过测试替身复用现有安装，未在此专用目录重新下载安装环境；不改正常测试工作区的有效凭据，不使用客户录音。用户在真实浏览器完成官方授权，没有模拟授权回调。恢复记录/结果/凭据仅在忽略的.runtime，未写入Git或ZIP |
| 文档与图 | Skill、usage/errors/model、开发说明及双语AGENTS/README同步新规则，正常首次login与执行中的自动恢复分开。01c/04/05/07/08按既有主题重新渲染，字段、方法及phase对照代码；Skill校验、25文档链接检查、diff检查通过 |
| 双包 | 源码、README、CRC、固定清单与官方运行时SHA一致；包内bootstrap/doctor、--review初值、首页200、取消和退出0通过。最后结果提示文字修订后重新打包/核对字节。截图与前端代码未因本功能改变，沿用此前实际前端/Edge验证 |

最终本地候选（MemoFlow仍0.1.6，BL2.14.0，未发布）：

| 文件（dist/bl-2.14.0-review-20261129/） | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| asr-transcription.zip | 57 | 70436815 | `6c7a07371bc1399c44d4b0c47d30aefd7da1de55cb95c94041442c26af122cf1` |
| asr-transcription-lite.zip | 55 | 418221 | `90647baef0cd3944fd1fa048c5b64946ee7b24b95dda354c5c5a456586dcf2a5` |

来源：.runtime/auth-recovery-20261130-packages-final.json；包内运行证据auth-recovery-20261130-packages.json记录前一份仅提示文字不同的候选。历史批次的不重传说明保留当时事实，本节为用户后续明确选择的唯一例外。没有推送、合并或替换公开Release。

## 2026-11-30 流程复核、回听预选与真实账号模式对照

全文对照现行Skill、usage/errors、DEVELOPMENT、UML索引与13份图稿及相应实现。修正模型不匹配时指回已结束页面、部分导出额外询问来源、图02无条件锁、图06缺少旧页关闭后重开、图09环境失败仍继续/重复准备、README回听前先生成稿件等表述；不新增运行防御层。图05重复回读图注删除，UML索引回听段缩短。用户确认新增功能仅覆盖开页前已要求回听，serve --review及initial_review_enabled落地；实际用户选择优先于初值。

| 检查 | 实际结果 |
| --- | --- |
| 回听预选 | Python定向56项通过10.993秒；新增用例先失败，修复后真实CLI默认false/指定true、用户关闭、预览刷新及交接正确。前端78项、Vue类型/构建、mypy36源文件通过 |
| 最终Python全量 | MEMOFLOW_BL_CONTRACT_WORKSPACE=.runtime/bl-2.14.0-workspace；unittest discover -s tests -t . -q共597项通过1005.643秒，无跳过，日志.runtime/workflow-audit-20261130-python-full.log。此耗时是本次测试运行记录，不作为产品性能结论 |
| Edge | 5项通过70.5306614秒；已有附件场景增加开页回听预选、预览恢复、用户关闭及最终任务false断言，其他工单/回听流程保持；.runtime/initial-review-20261130-browser.log |
| 文档与图 | Skill格式、文档链接及diff检查通过；01A/01B/02/03/05/06/07/09按受管主题重渲染，README双语默认/深色共四图10节点11边、无越界，已查看中文图。历史日志保留 |
| 截图 | 当前前端配置/预览两图用明确的虚构演示数据，回听预选打开、预览已开启、2小时加粗；无Key输入、无水平溢出，服务取消退出0。直接覆盖transcription-page.png和transcription-preview.png，回听图此前也已更新，双语README继续共用 |
| 账号模式真实对照 | 本机原测试区无真实凭据，用户完成BL官方登录后configured/console_configured为true。使用官方HTTP文档公开wav（6.228125秒、199378字节、单声道16kHz），同一BL Profile、console环境不注入.env Key；BL2.10.1显式DashScope、2.14.0显式DashScope、2.14.0保留Profile三次均退出0并产生可解析的一句JSON。三份正文非逐字相同，本轮验证鉴权和结构，不评判识别准确率或宣称版本等效 |
| MemoFlow真实调用 | 使用同一有效账号模式凭据及公开样例，当前asr.py transcribe执行一次，返回auth_mode=console、JSON_READY、documents_ready=true、delivery=COMPLETE；未重传该成功任务 |
| 无效凭据对照 | 独立配置仅写合成无效Key，本地auth status仍提供api_key对象，按生产解析显示已配置；真实调用返回HTTP401/InvalidApiKey，无结果文件。初次诊断脚本因尚未创建工作目录停在无效凭据分支之前，随后只执行该分支，未重复成功转写 |
| 凭据解释与限制 | 账号模式不读.env的两项直接回归通过；用户随后说明云端旧Key被删除、旧机未重新授权，与本地旧Key仍存在但服务拒绝相符。尚未读取或操作旧机配置，不能将新旧CLI都成功推断为所有账号均无问题。保留原鉴权路径，仅补按认证来源恢复指引，无每次更新强制登录、自动清凭据或自动重传 |
| 双包 | 包内代码/README逐字、CRC、固定清单与运行时SHA通过；解压后bootstrap复用、doctor、serve --review初值、首页200、取消正常退出均通过。最后仅两处控件位置文案修订后重建并复核字节，代码与启动验证版本相同 |

真实调用来源为[官方HTTP API公开样例](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-http-api)。未使用客户录音，未将Key、登录链接、Profile内容、识别正文或请求编号写入Git；原始证据和凭据保存在忽略的.runtime。固定DashScope与Profile端点均成功，端点差异不是本次已证实故障，未据此增加端点迁移补丁。

本地最终包（仍为MemoFlow0.1.6待验收构建，BL2.14.0，未发布）：

| 文件（dist/bl-2.14.0-review-20261129/） | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| asr-transcription.zip | 57 | 70433915 | `d666050f28876fd7fade7f45f9e0830b781503f4d994898950a88fae9f5c50e3` |
| asr-transcription-lite.zip | 55 | 415321 | `62fcd00e0b8e9a948aa6bbaa28a8ecc0702bc6bd283b8087dfb0fbac9f6f7292` |

证据：.runtime/workflow-audit-20261130-packages.json及package-smoke.json；截图报告来自capture-readme-pages-20261130.cjs。没有新的提交、推送或Release替换。

## 2026-11-30 预览文案确认

按用户指定文案，将回听说明改为“已开启，转写完成后将打开回听校对页”，有效期文字保持原句，仅“2 小时”使用原生strong加粗，英文同步。没有新增CSS、状态或业务步骤。Vue类型/构建、77项前端通过；实际Edge确认两种语言的文字、strong内容及字重，更新当前合成演示页截图。两包重新构建，源码逐字一致及CRC通过，运行时归档仍由构建器验证SHA。

当前交付目录仍为dist/bl-2.14.0-review-20261129：完整包70433307字节、57文件、SHA-256 `9c14082376eb8fadc8ee7af608966241cb100ef7e930c8d892b7cd33b03ee644`；轻量包414713字节、55文件、SHA-256 `17e221832cdb83c649e8673354c04b17e3a16b4569ff23a42fd9e238ef41d7cb`。证据.runtime/preview-copy-20261130-packages.json。后端及Skill流程保持，本次不重复之前全量Python及完整浏览器回归。

## 2026-11-30 客户分享证据与中文结尾路径

客户提供的分享中可提取195条消息，其中63条工具结果为平台隐藏占位。首次可见命令已经是普通serve，没有no-browser；随后给出的本机URL端口为9235。手工PowerShell启动后用户完成预览；在自行执行的确认脚本中，ConvertFrom-Json明确报无法识别的转义序列，回执中文路径乱码、反斜杠结构被破坏。后续同一任务的用户粘贴回执为JSON_READY、result_received、documents_ready=true，三格式均READY且delivery=COMPLETE。浏览器连接检查的原始工具输出不可见，不能据此确定具体沙箱/网络策略；也不能称现场使用了Python父进程的UnicodeDecodeError。

用纯合成目录名验证旧ensure_ascii=False字节在CP936错误解码后可出现Invalid \\escape；将既有真实入口测试目录改为含中文结尾、空格和括号的样本。执行`python -X utf8 -m unittest tests.test_cli_receipt_encoding -v`，2项通过2.578秒；覆盖CP936读取、Windows PowerShell5.1解析、持久回执一致及重复确认仅一个未执行任务。日志.runtime/customer-encoding-regression-20261130.log。生产代码未变，已交付双包无需重建；没有重新云端转写，也没有补造工具错误码。分享原文及解析数据只存.runtime，开发记录不包含客户录音名称、私人路径、任务编号或分享链接。

## 2026-11-29 BL2.14.0、中文回执与现行流程收敛

用户要求修复bad port测试、同步最新官方BL、全量测试后交付本地双包，后续追加现行旧逻辑审查、预览回听说明及中文路径修复。开发基线21fd7ce，项目版本保持0.1.6；没有本轮推送/发布操作。

| 检查 | 实际结果 |
| --- | --- |
| 上游与独立安装 | GitHub/npm最新正式2.14.0，固定5ef7a89adc4437aac7c8cf122428f0148c59973b；六版29条及44个消费路径见BL_COMPATIBILITY。独立.runtime/bl-2.14.0-workspace解压已校验官方Python3.12.10/Node24.21.0归档、创建新venv、联网npm安装；bootstrap installed/doctor issues=[] |
| 测试端口 | 两项回归在旧选择方式失败，修复后连同BL2.10.5识别/上传共22项通过（42.773秒）；最终全量使用2.14.0。识别/上传共用系统分配端口并跳过Fetch禁止列表，实际绑定错误直接返回；另以合成失败验证报告包含实际端口 |
| 最新错误格式 | 真实BL2.14.0对HTTP200+success:false的snake/camel错误字段均返回退出1、保留http_status200/免费额度错误码/消息/requestId，只一次POST；原Python错误解析保持 |
| 登录时序 | 首次全量592项有1错误：callback_status未写。3次隔离复现均CLI退出0且两凭据完整，证据.runtime/bl-2.14.0-login-order-before.log。官方允许opener pending时完成登录；测试改为记录回调发起、保留opener仅响应结束才完成，继续核对完整URL一次、凭据及独立status。4项定向通过；不再声称模拟浏览器在CLI退出前收到HTTP200 |
| 中文回执 | 真实confirm在中文/空格/括号工作区先完成交接，默认CP936父进程解码UTF8失败；PowerShell5.1 CP936路径乱码。ASCII转义修正后两项真实回归通过，重复confirm同一job且无execution。6模块定向77项通过30.905秒，证据.runtime/receipt-encoding-audit/。无现场原始异常，不断言这是用户现场唯一根因 |
| 最终Python | 使用MEMOFLOW_BL_CONTRACT_WORKSPACE=.runtime/bl-2.14.0-workspace，unittest discover -s tests -t . -q：595项通过175.005秒、无跳过；.runtime/bl-2.14.0-all-final.log。包含2项编码、1项恢复、2项端口与新增错误格式回归 |
| 类型与前端 | mypy36源文件通过；npm run check:web/build:web通过；77项前端通过。预览说明复用既有Descriptions行和配置快照，新增双语文案无新CSS或状态 |
| 最终Edge | npm run test:browser：5项通过64.844155秒，.runtime/bl-2.14.0-browser-final.log。覆盖回听启用的中英文预览、刷新及原有编辑/交接/回听/导出；ASCII回执加入后曾有2项测试按原始JSON字符串匹配中文，现统一JSON.parse成功/错误回执并在close后读完整管道，最终通过 |
| 现行遗留审查 | 运行链、Skill、说明与13份UML全文对照。移除旧delivery扫描/候选判断（2用例先失败，整套恢复13项通过）；泛称重导统一review，坏稿复用_load_draft现有校验，不另设检查层。更新等待/草稿版本/开页/转码条件说明及postinstall注释，R08/R09保持 |
| 图与文档 | 03/04/05/06/10通过受管脚本及原theme渲染；预览实际Edge截图已查看。Skill quick_validate、check_docs与git diff --check通过，未改历史日志为新事实 |
| 最终双包 | 当前源码/README逐字比对、固定文件集、CRC、manifest及官方运行时SHA通过；分别解压到.runtime/bl-2.14.0-package-smoke-final/{lite,full}，以各自入口bootstrap复用独立环境、doctor、serve首页HTTP200/版本显示、cancel回执及进程退出0均通过；.runtime/bl-2.14.0-package-final-evidence.json |

最终本地包：

| 文件（dist/bl-2.14.0-review-20261129/） | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| asr-transcription.zip | 57 | 70433272 | `58d8a11e0ef122454cc21dda6a18c2ff190e6c8b14488f273d0cab08190c5143` |
| asr-transcription-lite.zip | 55 | 414678 | `7f300480a6b1cd98d48342e8edaf024ca76c493f5bd14a24c0e58a1cf4498075` |

两包MemoFlow清单版本为0.1.6、BL固定2.14.0，属于本地待验收构建；公开Release及用户安装未替换。旧候选已在同一交付目录替换，开发文档/AGENTS/UML/测试/运行数据不入包。测试使用本机合成数据及模拟回调，没有真实云端识别、用户授权或Office逐页视觉验收。

## 2026-11-24 bad port官方依据与本机对照

按用户要求搜索[WHATWG Fetch端口规则](https://fetch.spec.whatwg.org/#port-blocking)，确认HTTP(S)目的端口命中bad port列表时返回网络错误。当前私有Node为24.21.0、内置Undici为7.29.1；直接读取其内置实现确认requestBadPort检查badPortsSet，命中后makeNetworkError("bad port")。

使用现有合约夹具和真实BL2.10.5，仅临时指定本机端口：6000返回`Network request failed: bad port`，模拟服务收到0次请求；系统分配的46218收到提交及查询共2次请求，正常返回预设的免费额度耗尽消息。两次均为合成数据/凭据，没有云端识别；测试服务正常关闭。脚本与输出在.runtime/probe_bad_port.py和.runtime/bad-port-evidence.log，不进入发行包。

该对照确认错误机制与BL可见文案，不能补回此前失败用例的实际端口；“那次随机端口恰好被拦截”仍为推断。保持原134项失败记录，不改写为全部通过，也不为此修改生产网络或增加重试。

## 2026-11-24 R06／R07／R10实施验证

用户接受R08统一准备，R09暂缓；本批只处理音频复用、重导分派和回听优先。基线54b7ba5，版本保持0.1.6。R08对应更新/准备代码和R09的review_web生产代码没有改动。

| 范围 | 实际结果 |
| --- | --- |
| R06定向Python | tests.test_review、tests.test_review_web：56项通过，22.985秒；原问题用例在旧实现先FAIL/ERROR，再验证原路径恢复、候选优先级、同路径单次核对、MP3解码和HTTP Range |
| R10定向Python | 新的CLI回听优先用例、默认交付用例及test_review：34项通过，7.124秒；旧实现先失败，修正后JSON_READY退出0、无预先文档、目录取消无导出、重复执行不调用BL |
| 六模块相关回归 | review、review_web、review_lifecycle、transcription、delivery、bl_contract共134项，72.969秒，133通过；计费合约一项返回bad port，同项独立复跑通过（1.098秒）。夹具随机端口且失败端口未留存，疑似禁用端口碰撞但根因未确认。日志.runtime/r06-r07-r10-python.log |
| 前端与静态 | npm run build:web通过（含Vue类型）；test:web 77项通过；mypy36源文件与官方Skill quick_validate通过 |
| 发行边界 | tests.test_package 15项通过，20.241秒；验证当前受管运行文件、README与manifest。初次命令误写为不存在的test_packaging，修正模块名后执行本项 |
| 真实缓存复用 | .runtime/audit-review-followup-20261124/repro_audio_reuse.py：MP3完整解码48000样本，原录音缺失后重开preview可用、草稿不变；重选位置失效但原位置恢复时成功绑定original；原稿与校对稿实际导出内容分别核对 |
| Edge播放 | .runtime/r06-cached-audio-browser.mjs使用真实生产服务及构建页面；audio.available=true、kind=preview、1秒音频播放到0.110822秒，无prepare-audio请求、无pageerror、draft字节不变。浏览器关闭后连接记录消失，测试PID退出；证据.runtime/r06-cached-audio-browser.log |
| Skill分派 | 独立只读推演覆盖原始稿、最新稿、泛称重导、活动页未保存内容、不可读草稿及未知执行状态；补清review缺失含义后通过。未声称已重放真实用户Codex对话 |
| UML | 05/06/07/10通过scripts/render_uml.ts与原theme.json渲染，07视觉核对通过；其余图未改变样式或生命周期 |

分组存在重叠，不相加当作唯一用例总数。本批未重复此前585项全量或5项完整Edge；没有真实云端调用、私人音频或Office视觉验收。测试文件在.runtime，用户安装、master与公开Release未改变。

## 2026-11-24 回听追加只读审查

用户要求继续找出类似的回听业务缺口，未授权实施新增建议。R06：真实MP3转码/48000样本解码后移动原录音，重开未复用有效播放副本；重选B后恢复原A路径也未回退，原稿和草稿保持。R07：同一合成稿的原稿export只含原文，ReviewSession.export含保存修改；Skill误分派属于静态风险，不声称真实对话必然误选。R08：实际bootstrap在模拟旧BL时于Runtime.prepare前拒绝，回听本地入口不消费BL；这是分支推演而非新环境安装验收。

R09使用合成任务和真实Windows共享文件锁，测试page_close_grace=0.1秒：系统开页失败/宿主未连接时，等待0.5秒服务仍在且计时器为空，更新deferred；显式review-close后释放。对照已连页面再断开会自动退出。所有合成服务正常关闭。R10原稿先导出的两轮本地写入来自当前代码路径，符合早期交付约定，列为产品取舍而非新bug。

复现脚本位于.runtime/audit-review-followup-20261124，未调用云端、操作真实浏览器或修改生产代码。新增发现及决策点见REVIEW R06—R10；与本轮已经实现的一次性导出重构分开记录。

## 2026-11-24 一次性导出生命周期

用户明确原稿和校验稿均为一次性导出产物。移除delivery/status.json和review/status.json的生产读写、export_revision、EXPORTING及持久交付查询；导出返回当次COMPLETE/PARTIAL/FAILED和已知文件结果，任务保留ASR、原JSON及持久校对稿。

完整Python585项通过，184.497秒（.runtime/ephemeral-export-python.log），使用BL2.10.5本机合约环境，无跳过。前端77项、Vue类型/构建、mypy36源文件通过；最终Edge5项通过，76.695秒（.runtime/ephemeral-export-browser.log）。新增及修订检查覆盖：成品被改名/编辑/删除后继续校对，旧导出记录不读不覆盖，目录取消保留稿件，重复导出不改变文字版本，中断汇总已知成功文件，ASR成功与本次导出失败分别报告；GET与刷新不返回历史导出状态，成功短提示一次，部分/全部失败仅显示当次告示。

01C/05/06/07/08/10/11使用原共享主题重新渲染；文档/Skill检查通过。未执行真实云端识别、用户音频或Office逐页视觉验收；未迁移或清理用户既有文件。旧版的导出记录验证结论属于前述历史批次，不代表当前实现仍维护该状态。

## 2026-11-24 回听业务收敛与R01—R05修正

用户授权修复与推送dev；确认校验稿按录音名＋原任务编号区分，进一步明确一任务一持久稿、后置打开、按描述查找及关页重开。实际最终实现与中间方案分别核对：重选不再推进文字revision；导出不再更新页面文字revision；连接恢复使用原生SSE，无手动重连/额外GET/断线禁用策略。

| 检查 | 实际结果 |
| --- | --- |
| `unittest discover -s tests -t . -q` | 575项，210.175秒，OK无跳过；使用BL2.10.5独立合约工作区，日志.runtime/fix-r01-r05-python.log |
| 新增 `tests.test_job_listing` | 6项通过，0.470秒；在上述全量后新增，验证名称/编号/时间排序、局部坏记录及只读无正文/凭据输出 |
| 前端与类型 | 76项通过；Vue类型/构建与mypy36源文件通过，产物通过构建更新 |
| 最终Edge完整回归 | 5项通过，76.921秒；日志.runtime/review-final-browser.log，包含断线期间输入和HTTP操作、原生恢复、交接、回听保存/故障/导出/关页恢复、说话人滚动 |
| R01双页实证 | .runtime/reselection-audit-qmv8bpay/evidence.json：A重选200不携带revision，A旧稿save409，B姓名保持；A刷新后正常保存。export-reselection-evidence.json证明重选前后两版本及三格式SHA不变，页面保持已导出。探针/服务退出0 |
| R02/R03 | 新增用例在旧实现先失败；修正后跨job六份文件独立、同job重导原路径、长录音名实际发布、姓名/时间标签字面保真通过 |

前端全套早期两次失败来自旧测试仍要求正常或导出过期时常驻Alert；产品改为小字后更新这两处断言，最终全套通过。中间的手动重连及重选前后检查revision方案已撤掉，其检查不代替最终结果。真实Edge使用正常Windows执行权限；合成录音与目录选择替身不等于真实云端识别或Office视觉验收。未替换用户安装、公开Release或标签。

## 2026-11-23 BL2.10.5适配与只读项目审查

基线342e68d，项目版本保持0.1.6，四个官方BL包及运行常量更新2.10.5。官方源固定84e54dc3497c1576bce51a6977c61847e0d5450f；完整逐版变化及依赖差异见BL_COMPATIBILITY。独立工作目录.runtime/bl-2.10.5-workspace复用已核对的官方ZIP/wheel缓存，重新解压Python/Node、创建venv、联网npm安装；bootstrap返回installed/2.10.5，doctor issues=[]，Python3.12.10/Node24.21.0。

| 本轮检查 | 实际结果与范围 |
| --- | --- |
| BL/上传/环境/安装/包边界9模块 | 158项，240.037秒，OK无跳过；环境变量MEMOFLOW_BL_CONTRACT_WORKSPACE指向新工作目录。包含真实新版BL＋本机模拟HTTP的提交/轮询/out、热词/上下文、登录状态、网络/错误合约；日志.runtime/bl-2.10.5-checks.log |
| 回听/HTTP/生命周期/文档4模块 | 66项，105.945秒，OK无跳过 |
| 会话/交接/执行/交付/回收/认证/媒体/窗口13模块 | 217项，214.856秒，216通过、1跳过；当时新BL尚未就绪，跳过的真实BL状态合约在158项中已补执行通过。不同分组存在重叠，不相加作为唯一测试总数 |
| 前端与双语 | npm run test:web 68项通过，1093.6103ms；日志.runtime/audit-20261123-web.log |
| 静态与文档 | mypy 36源文件、Vue类型检查通过；04/05共享主题渲染成功；25份文档链接检查通过 |
| 问题实证 | R01真实Edge双页＋production服务/草稿；R02/R03真实三格式writer、查询与Markdown渲染；R04静态对照；R05真实前端用例注入结束通知断连。详情、行号和复现路径见REVIEW |

本轮审查仅读生产业务实现；复现脚本/合成数据在.runtime，服务已收尾。发现的问题未修复，未执行真实云端识别、真实浏览器授权或Office逐页视觉验收，也未替换用户已装Skill。公开Release/标签/master保持原状，2.10.5适配尚未提交或发布。

## 2026-11-16 v0.1.6新录音衔接重发完成

按用户明确授权，master/dev快进至修正代码9aa88befb45f615be9ad3005f71d8d0ca3e77901；仅对v0.1.6使用原标签对象fadd18e77439a99d8e81066eb87091bca570b216的精确租约更新。沿用Release446669327先转草稿后替换两个附件，再恢复正式公开及latest。Release正文保持已确认版本，远端两附件大小和SHA-256匹配下方重发准备记录；其他六个历史Release的ID和附件摘要逐项回读保持。

实际发布回执保存在.runtime/release-0.1.6-reissue-publish.json。此次仅重发已验证的Skill指引与说明修正，Python业务和更新器保持；未替换用户安装或重新执行云端识别。标签固定在9aa88be，后续文档提交只补充发布记录。

## 2026-11-16 v0.1.6新录音衔接重发准备

用户明确授权同步master与重发同一v0.1.6，Release正文保持原确认版本。`unittest tests.test_package -q` 15项通过，19.810秒，包含旧服务占用释放、更新检查与新附件开页回归。双包dist/release-v0.1.6-reissue按固定清单逐文件核对源码、README、manifest及官方运行时，CRC通过；轻量包55文件/411046字节、SHA-256为8764c3f5ca96da8032242a64dfefc3f3cb5736a1096d6c3daf4ae9ee78896096；完整版57文件/70429640字节、SHA-256为8ecddfaafc25d5aa4ec4d5fd14aa86f550846f699e1d0c2be62690b24151dfb2。

预检确认目标Release446669327及原标签对象fadd18e77439a99d8e81066eb87091bca570b216，保存七个公开Release的ID、正文与附件摘要供重发后比对。公开API预检遇到限流后使用既有GitHub登录完成，只影响发布工具，不修改Skill更新器。实际标签、附件替换与远端核对结果随后记录。

## 2026-11-16 新附件与旧配置页的更新衔接

修正范围为Skill及相关说明，不修改Python业务或更新锁。扩展现有`tests.test_package.PackageTests.test_cancelled_page_releases_packaged_skill_for_update`，真实启动已打包serve后验证deferred未联网且未写日检；取消并等待进程退出，更新检查成功后用中文空格路径带入新录音，再读取HTTP页面状态确认editing、正确audio、preview为空且没有job。用例通过，6.331秒，未请求云端。

独立评估者仅读修改后的SKILL.md，对三个场景作命令顺序推演：旧配置页后新附件、原预览只回复继续、其他目录占用导致deferred。新附件两种情形均进入开页，原预览确认等待用户编号；这是行为推演，不替代真实Codex会话执行。Skill格式有效，25份文档177个链接与差异检查通过；03/07/09经共享入口渲染。正式v0.1.6、远端及用户安装未改变。

## 2026-11-16 v0.1.6正式发布与公开升级

用户明确授权合并master并发布新版本。master/dev已快进到137ab3f9cdacde695d636b047a203f922a956b40，新增标签v0.1.6指向该提交。GitHub Release446669327公开且latest为v0.1.6，正文与本地release/NOTES.md一致；两附件大小及SHA-256均与下方发布准备记录一致。六个历史Release的ID和附件摘要回读保持，未删除或重发旧版本。

以本地保留、摘要匹配官方v0.1.5的轻量包解压到.runtime/release-016-upgrade/skill，执行其中原版update.py --check-now，通过公开GitHub入口下载并升级到v0.1.6。受管资源逐字节匹配本次正式轻量包，manifest解析结构一致，成功回执返回对应release_url与正文；使用新入口再次自动调用得到checked_today、last_status=updated，未重复返回更新说明。验证时按更新器实际的清单序列化及正文strip规则比较，运行实现未作改动。

实际回执保存在.runtime/release-0.1.6-publish.json与.runtime/release-016-upgrade/verification.json。没有替换用户安装、调用云端识别或重新下载完整版；此次公开升级验证覆盖Skill资源与日检衔接，不代表重新完成冷安装或真实音频验收。

## 2026-11-16 v0.1.6发布准备

用户授权正式发布与master合并。版本通过npm同步为0.1.6，依赖项未改变；README包含最后确认的回听节点、持续反馈及可复制请求，Release采用已审阅的双语正文。

`unittest tests.test_package tests.test_skill_update -q` 51项通过，24.637秒（.runtime/release-016-checks.log）；25份文档177个链接和差异检查通过。正式双包dist/release-v0.1.6逐文件比对源码、最新README、manifest与官方运行时，固定清单及ZIP CRC通过。轻量包55文件/410527字节，SHA-256为1e13118816f610c30a1e60d1080f6507010c61cd094d45bf8d8ae07d70279118；完整版57文件/70429121字节，SHA-256为0ec31cebb6dda91c7d3cb45bba7bc24be027c44fa0927cbf1b053b2b53b774ee。

本次元数据/文档调整后的针对性验证不替代前文完整运行测试。没有重新调用云端ASR或替换用户安装。GitHub登录有效，六个历史Release和附件摘要已记录，目标v0.1.6尚未使用；发布及升级实测结果另行追加。

## 2026-11-16 README回听入口与图稿表达修正

仅调整文档：双语README新增可选回听节点及转写后提出回听的说明；07/11按现有参与者时序风格重画，保留唯一共享主题与渲染入口。对照ReviewSession、useReview和delivery核对保存／导出关系，明确OUTCOME_UNKNOWN可能只存在于当次回执。

07和11经受管Edge渲染成功，分别1773×3684、2336×3903；整图已查看，空白锚点、交叉状态连线和狭长说明块已移除。双语README在Edge中使用锁定Mermaid渲染并查看，25份文档177个本地链接及git diff --check通过。初次直接在Node中解析README因Mermaid需要浏览器DOM失败，随后使用现有Edge环境完成验证。运行代码未修改，未重跑业务测试，未提交或推送。

## 2026-11-16 本版更新重试、说话人滚动与发布预览

用户授权实现本版计划并更新GitHub README，Release先预览。源码仍0.1.5，文案拟v0.1.6；本轮不发布标签、资产或替换用户安装。

| 检查 | 实际结果 |
| --- | --- |
| `unittest discover -s tests -t . -q` | 567项通过、193.142秒，日志.runtime/pre-release-20261116-python.log |
| `npm run test:web`对应两测试文件 | 68项通过，日志.runtime/pre-release-20261116-web.log |
| `npm run test:browser` | 5项通过，65.698秒，含原工单、附件、完整回听及说话人滚动；日志.runtime/pre-release-20261116-browser.log |
| `mypy`、Vue类型、构建、Skill格式、文档链接 | 36源文件及相应检查通过，09图按原主题渲染通过 |
| 更新重试专项 | 36项通过、无跳过；检查/下载共享预算、已有成功步骤复用、日检缓存、主动检查、HTTP/断流与非网络失败边界均覆盖 |
| 说话人列表 | 21/22条目溢出、900→500px窗口、底部按钮保留、新增滚动焦点及刷新恢复通过 |
| 草稿持久化专项 | 保存后重开、主动关闭、最后网页断开3项通过，0.794秒；确认draft保留且原JSON与原稿不变 |
| 最终候选包 | dist/review-final-20261116双包55/57文件，版本0.1.5；逐项比对源码及最新双语README，完整清单和ZIP CRC通过 |
| 最终图稿和链接 | 05/07/09/10/11按共享主题渲染；25份文档177个本地链接通过，git diff --check通过 |

图片assets/screenshots/transcription-review.png为1440×1080实际网页截图，使用独立虚构周会数据、角色名及本机静音录音；展示绿色改动与蓝色播放位置。图片已视觉检查，不含密钥、签名URL、私人路径或真实录音内容。截图库正常页面状态通过production review服务提供，未调用ASR。

首次截图期间，实际出现Windows ConnectionAbortedError/10053：浏览器跳转取消旧媒体请求，现有流式读取仅捕获BrokenPipe/Reset。将该既有处理扩大到ConnectionError家族，未引入重试或新状态。随后22项HTTP测试通过（新增三个连接关闭子例），相同截图操作复测后服务日志仅有启动回执，正常退出。此修正发生在567项全量之后，未重复全量。

双语README新增折叠“回听校对页（示意图）”及简短说明，保留原图片与介绍。Release按用户六项内容准备预览，最后一项仅保留“修复问题并优化使用体验。”。旧正式Release、master及版本号保持；正式发布等待后续指示。

## 2026-11-16 紧凑内层卡片与编辑稳定性

逐句展示改用Element Plus ElCard的公开body-class与shadow参数。卡片8px间距，正文14px/1.7行距；阅读与编辑共用padding、字体、行高和换行规则。进入编辑使用暴露的原生textarea.focus({preventScroll:true})，并保留点击位置。顶部标题与右侧操作按垂直中心对齐。

类型与构建通过。Edge完整回归1项通过、42.878秒（.runtime/review-cards-compact-browser.log），新增实际对比阅读/编辑文字区域x/y/宽高偏差在1～1.5px以内，以及标题/操作中心一致；原回听、修改、导出和恢复路径继续通过。正常示例46614在保存后刷新，已通过CUA查看卡片和紧凑布局。最后用户将卡片上下边距改为8px，重新构建；未为此尺寸微调重复完整浏览器测试。外层上下24px保持。

## 2026-11-16 回听体验收尾与旧逻辑清理

- 清理回听picker状态/取消方法/等待文案及对应HTTP接口；原转写配置页取消能力保留。Python test_review/test_review_web/test_review_lifecycle/test_path_picker共80项通过，完整mypy36文件通过。
- 前端68项与Vue类型/构建通过。Edge回归1项通过、42.456秒，验证桌面基线/按钮等尺寸、点击文字光标、保存进度优先、导出期间暂停、系统取消结果、重选失败保留入口，以及原播放/修改导航/恢复流程。日志.runtime/review-ux-final-browser.log，合成截图run-zpLJg8。
- 最后的圆角和32px留白仅重新构建并通过CUA读取真实页面核对：borderRadius=8px，上下padding=32px，两顶部按钮均约128×32px。留白放在滚动容器外。测试页面未改正文，原编辑页保持。
- 用户确认原生目录窗口后，读取production演示任务的review/status.json为COMPLETE，xlsx/docx/md均READY且文件存在；没有输出私人保存路径或正文。此证据不替代Office视觉阅读或真实长录音识别质量。
- 当前文档、Skill格式、旧引用及差异检查通过；01和10图按统一主题重绘。没有新增依赖或兼容实现。最新双候选包在dist/review-reading-20261116（55/57文件），运行文件/README逐字核对及CRC通过；未提交、推送或更换安装。

## 2026-11-16 回听标题、时间标签与修改导航

主标题改为“回听校对”，文件标签在“说话人名称”前；时钟时间标签使用14px文字，当前句字重700、文字色保持。操作按钮统一Element Plus默认32px。“下一处修改”放在跟随开关旁，按原句顺序循环定位，恢复原文的句子退出导航，定位时暂停音频并聚焦正文。

Vue类型检查及构建通过。`tsx --test tests/test_review_browser.ts`最终回归1项通过、41.588秒，新增覆盖无改动禁用、2→4→2循环、重置后跳过、跳转暂停，以及当前时间字号/字重/颜色。原有拖动、保存、目录导出、关闭恢复回归继续通过。标题布局在1280px及390px截图核对；文件标签颜色的最后CSS优先级修正后重新构建，未为该样式重复全套测试。

使用说明、开发说明及10时序图同步，10图按统一主题渲染通过，文档链接检查通过。双候选包按最新源码重建于dist/review-reading-20261116，固定文件和README逐字核对、CRC通过。用户当前仍在编辑，保留页面内容，未强制刷新、提交或发布。

## 2026-11-16 回听阅读体验与播放器修订

按试用反馈修改为完整段落阅读，添加单句重置/修改标记，统一提示区，导出时选择目录。移除六列表格、结束按钮、路径列表及连续播放开关；底部播放普通连续音频，行内回听句子片段。Cookie仍只认证，草稿持久保存在任务JSON。

- `unittest tests.test_review tests.test_review_web tests.test_review_lifecycle tests.test_delivery tests.test_session tests.test_transcription -q`：123项通过，35.948秒。生命周期使用真实本机SSE连接并缩短宽限：覆盖最后关页、刷新、多页、认证和显式关闭；导出窗口替身覆盖选择/取消、原稿保留和版本冲突。
- `mypy`：36源文件通过；前端/双语68项、Vue类型检查和构建通过。
- `tsx --test tests/test_review_browser.ts`：最终完整Edge回归1项通过，38.31秒并正常退出；真实拖动到300/700秒、暂停高亮、跨句连续播放、跟随、保存/重置/语言切换、单提示、模拟目录选择/取消、刷新、最后标签关闭10秒退出和重新打开恢复均通过。末句用真实可见位置断言，等待浏览器content-visibility排版，不把占位文字当已呈现。
- 试验发现第一版长录音夹具只写入1秒PCM，已修正为1000秒并加入duration前置断言；失败试验不计为播放器验收。重新生成演示job独立probe确认1000秒。测试数据为纯合成音频/文字，不含听悟私人正文。
- 回听行重置按钮受相邻按钮margin规则影响，修改标记出现前后位置不同，已提高该布局规则的明确性，保持右对齐；只改样式并重新构建。
- 01/01b/10/11图稿按统一主题渲染通过；25份文档179个本地链接、Skill格式通过。实际导出路径和正文不进入Git/ZIP。

最终截图：`.runtime/review-browser-tests/run-oEfmM9/review-reading-light-1280.png`、`review-reading-dark-1280.png`、`review-reading-390.png`、`review-modified-and-current.png`。截图展示长正文、已修改与当前句两种反馈；按钮对齐的最后样式另以当前页面为准。

候选包：`dist/review-reading-20261116`，轻量55文件/408192字节、完整57文件/70426786字节，版本0.1.5；固定运行文件与README逐字相同，ZIP CRC与运行时归档摘要核对通过。

原生目录窗口：通过正常桌面权限启动production review后点击导出，已确认专属路径选择子进程启动，但CUA未发现窗口，已请用户确认。该项尚不能记为人工通过；已取消诊断选择，页面恢复可操作。旧演示页有用户未保存的输入和409提示，因此保留原页，另开新版。未做真实长语音识别/回听质量或Office逐页验收，未发布或替换用户安装。

同日用户后续确认：“能看到，可以选择文件夹”。据此确认原生目录窗口的可见性和选择交互；此前CUA未列出窗口不足以认定窗口未打开。用户尚未反馈选择后的三格式文件生成结果，未将此回复扩大记为完整原生导出验收。

## 2026-11-16 人工回听与表格校对候选

实现范围：工单review_enabled、review/review-close入口、逐句范围播放、正文与说话人修改、独立草稿和reviewed三格式。界面按用户最新要求为六列表格、顶部文件名与保存/导出、底部播放器。只使用本机合成音频/JSON，未新增云端调用或更改正式版本。

验证环境沿用仓库.venv及 `.runtime/bl-2.10.1-workspace` 的私有Node与固定BL；浏览器为本机Edge，进程合约采用正常Windows权限。

| 检查 | 实际结果 |
| --- | --- |
| `.venv/Scripts/python.exe -X utf8 -m unittest discover -s tests -t . -q` | 547项、266.157秒；546通过，唯一失败是结构测试的模块清单未登记review_web。清单与单向导入检查同步后，2项结构测试通过；未把首轮记为全绿 |
| `unittest tests.test_transcription.TranscriptionTests.test_review_option_reaches_delivery_receipt_without_changing_bl_request tests.test_architecture -q` | 新增工单到成功回执集成用例和2项结构测试共3项通过；回听选项不进入BL参数，原稿完整交付，识别只调用一次 |
| `unittest tests.test_review tests.test_review_web tests.test_delivery -q` | 57项通过，包括草稿恢复、保存冲突、输出版本、音频回退/范围、只读来源及关闭响应失败仍退出并可重开 |
| `mypy`、`npm run check:web`、`npm run test:web`、`npm run build:web` | 36源文件、Vue类型、64前端用例与构建通过；Vite仍提示单包超过500kB，未为本轮增加拆包机制 |
| `tsx --test tests/test_browser.ts` | 原工单3项通过，包含附件失效/刷新/语言切换、预览交接及2000热词；新增选项后摘要测试改按字段名定位 |
| `tsx --test tests/test_review_browser.ts` | 最终1项通过、13.343秒：真实单句播放停止、千句虚拟表格、390px横滚和底栏、双语/主题、保存失败保留、刷新、说话人、导出与结束。测试清理修正了服务自然退出与taskkill竞态，正常退出0，没有force-exit |
| Skill格式、文档链接、受影响UML | 格式与链接通过；10份图按现有渲染器与主题生成，文字边界检查通过 |

回听测试发现单句结束后的timeupdate会将高亮移到下一句，已修复暂停保持原句。页面尺寸确定后才挂载表格，避免首屏使用零宽估算而行高不一致。关闭响应失败仍在finally中shutdown，保存内容可重新打开。

最终截图：`.runtime/review-browser-tests/run-NFnCwg/review-table-1280.png`、`review-table-dark-1280.png`、`review-table-390.png`。演示服务使用 `.runtime/review-visual-20261116`；数据和导出稿均不进入发行包。新候选双包在 `dist/review-20261116`，清单55/57文件，固定运行文件及双语README按源码核对，运行时归档按既有摘要检查。未发布或替换用户安装。

当前限制：未进行真实长录音端到端回听、原生重选窗口人工操作或Office视觉验收；本机模拟结果不能替代这些验收。用户尚需确认交互体验。

## 2026-11-15 固定模型额度与计费失败提示

用户要求仅针对Qwen-Audio-3.1-ASR-Flash-Filetrans补齐免费/付费额度提示，并将本功能和BL2.10.1适配推送dev；版本仍为0.1.5，本轮不发布或更换用户安装。

- 核对官方模型详情/价格表、错误码和预算管理，确认免费额度与按量调用、账号/业务空间/API Key预算的实际边界。复用现有错误字典和解释函数，没有新增状态、网络请求、模糊分类器或计费操作。
- 补齐AllocationQuota.FreeTierOnly、Arrearage、BudgetLimitExceeded的原因与下一步；PrepaidBillOverdue/PostpaidBillOverdue只解释本次实际账单/商品回显。Throttling.AllocationQuota/insufficient_quota保持中性，Skill不因403/429或CLI退出码认定欠费。
- `.venv/Scripts/python.exe -X utf8 -m unittest tests.test_bailian tests.test_bl_contract tests.test_transcription -q`：74项通过，0跳过，43.461秒；随后新增真实BL顶层FAILED仅传额度消息的针对测试通过（1项，1.162秒）。日志`.runtime/bl-latest-20261115/billing-tests.log`。
- 本机HTTP夹具由真实BL2.10.1调用，覆盖五种服务错误、查询阶段预算拒绝、原job_id与error持久保存、cloud_outcome仍未知、无结果文件、重复同任务不新增请求。消息无错误码时仍为空，限流/权限/多义配额均未误报为欠费。并未故意消耗云端额度或修改真实计费设置。
- 严格mypy33文件、Skill格式、文档链接和05图渲染通过；图仅补充现有错误解释边界，未增加生命周期。15项打包测试通过（16.660秒）。新的候选双包在`dist/review-bl2.10.1-billing-20261115`，固定清单、源码/README逐字一致、CRC、额度字典、BL版本及运行时摘要通过。

覆盖限于BL提供的具体错误码或明确服务消息。子项失败被BL转为空结果且没有可见错误时，仍报告记录不足；本轮没有改造stdout捕获链，也不能宣称固定模型会返回通用目录中每一种错误。

## 2026-11-15 官方BL2.10.1兼容

起点14cc7fe，用户要求跟进modelstudioai/cli最新正式版。本次在本地dev修改，MemoFlow版本仍0.1.5，未提交、推送、发布或替换用户安装。官方latest指向2026-11-13发布的v2.10.1，固定提交98ceadc00e00bd5043f266ba3781268e6b83b12f。

- 完整核对2.8.5/2.8.6/2.9.0/2.10.0/2.10.1的官方Release与中英CHANGELOG；21条顶层变更细分为26行影响表。主流程29个消费源码文件与官方tar.gz成员逐字一致；解压时仅CLAUDE.md链接在Windows创建失败，所需源码完整。取舍和源码差异统一在[BL_COMPATIBILITY](BL_COMPATIBILITY.md)。
- npm原生更新四个BL包到2.10.1，连带解析bare-buffer3.7.2、bare-path3.1.3、bare-url2.5.7；Undici仍6.29.1。新工作目录`.runtime/bl-2.10.1-workspace`只复用已核对运行时归档和完整wheel，重新解压Python3.12.10/Node24.21.0、创建venv和安装BL；bootstrap返回installed/version2.10.1，doctor issues为空。
- 运行`.venv/Scripts/python.exe -X utf8 -m unittest tests.test_bailian tests.test_console_login tests.test_bl_contract tests.test_bl_upload tests.test_environment tests.test_bootstrap tests.test_skill_update tests.test_package -q`：152项通过，0跳过，58.930秒。日志在`.runtime/bl-latest-20261115/tests.log`，包括实际官方CLI配合本机服务的参数、结果、JSONL错误、模拟浏览器回调及代理测试。
- 严格mypy33个源文件、官方Skill格式及文档链接检查通过；04-auth和05-transcribe按原主题重新渲染，文字边界检查通过，尺寸分别5685×8721及4910×7052。它们只更新固定CLI版本，没有调用/状态变化。
- 双候选包在`dist/review-bl2.10.1-20261115`：轻量52文件、369184字节；完整54文件、70387778字节。CRC、固定清单、源文件及README逐字一致、四个BL版本和运行时归档摘要通过；摘要保留`.runtime/bl-latest-20261115/package-check.json`。开发资料、UML、测试、凭据和录音均在包外。

运行代码只修改BL版本常量，现有业务契约通过。不新增推测性防御、参数兼容层或网络重试；前端与文档排版未变，不重复相同回归。没有真实用户登录/云端识别，不能把源码相同和本机合约通过称为新版云端验收，现场网络可达性问题仍保持原结论。

## 2026-11-09 v0.1.5发布复核

用户确认版本为v0.1.5，授权审查后正式发布。起点ddb99c9；三路只读审查加主流程核对覆盖安装/更新、会话/转写/回收、前端/交付及11份UML，具体发现与保留理由见[REVIEW](REVIEW.md)。修正图03的输出目录检查归属和DEVELOPMENT的旧版本文字，没有增加运行补丁或删除有业务消费者的步骤。

- 根package/lock及BL安装清单/lock通过npm原生更新为0.1.5，BL依赖仍为2.8.4。双语Release沿既有约定介绍网络设置、短确认消息、官方CLI及成功更新摘要，包含双包和明确升级边界。
- 当前完整Python505项通过，0跳过，214.719秒（`.runtime/release-015-tests.log`）；前端56项和真实Edge3项通过，Edge48.444秒。严格mypy33文件、Vue类型/Vite构建、UML渲染工具类型、Skill格式及文档链接检查通过。
- 图03按原共享主题重绘并查看，尺寸4278×9284、142个文字节点，文字边界检查通过；其他图稿逐段对照实现，保持既有风格。
- `.runtime/release-015-upgrade`从本地保存的正式v0.1.4完整包安装Python/Node、venv和实际BL2.7.2；只复用完整wheel，没有复制用户数据。随后加载原包内更新器，用模拟GitHub元数据及最终0.1.5轻量包完成一次替换。旧回执不含说明字段，符合Skill按安装版本查Release的实际边界；此项不是公开GitHub下载测试。
- 新bootstrap准确报告旧BL不符；按现有说明仅删除该隔离目录内的BL安装，再bootstrap升级为2.8.4并清理6项旧npm缓存。合成凭据、任务、结果及venv配置摘要保持；从升级包实际启动页面返回0.1.5，取消后原服务退出0。证据在`.runtime/release-015-upgrade/evidence.json`。
- 发布前候选包：轻量52文件、369152字节，完整54文件、70387746字节。CRC、固定清单、源文件/README字节、版本、BL锁及运行时归档摘要通过。合并master后Git按换行设置检出文件，规范化内容与已验收候选完全相同，按最终工作树重建双包，见下表。

本轮未执行真实云端识别或人工Office逐页检查；此前11月3日真实录音结果保留历史范围。

### 发布回读

v0.1.5已发布为latest，Release ID438675672，标签对应bf5970eacf1bbea54a2ee5b707a0ada53655c92a。正文与本次双语说明一致，两个附件均为uploaded，大小/SHA-256与本地匹配；旧v0.1.0至v0.1.4的Release ID及附件摘要保持。最终包在`dist/release-v0.1.5`，回执为`.runtime/release-0.1.5-publish.json`。

| 文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| asr-transcription-lite.zip | 52 | 369252 | `333fbcb3e8a8a9bf88ef7b032098e2cadaf81c282d0854f7619e1f61fd0c766f` |
| asr-transcription.zip | 54 | 70387846 | `58c92bd794e0abe6bf87ceff5440453b26a49b8dd2c7bde66056c35592feea17` |

## 2026-11-09 成功更新后的Release说明

用户明确要求仅成功更新后说明，摘要继续原任务，并授权将本功能、已完成BL2.8.4适配及短确认文案一并提交推送dev。

- `update.py`仅在替换和清单发布成功后返回同一次Release响应的body及按tag构造的链接；保持原有一次元数据、一次轻量包下载。当日缓存移除展示字段。缺失body仍成功，下载失败不附更新说明。
- 运行`.venv/Scripts/python.exe -X utf8 -m unittest tests.test_skill_update tests.test_package -q`：45项通过，0跳过，26.190秒。新增成功说明、当日不重复、正文为空和下载失败检查；既有回退、记录警告、实际页面/进程租约和包边界同轮通过。日志`.runtime/update-notes-tests.log`。
- 独立只读复核识别出旧更新进程覆盖后仍返回旧字段的实际边界，Skill已与手动ZIP共用按安装清单版本读取Release的说明。已有说明字段时不再联网；正文为空不补猜内容。已逐分支核对环境准备失败、附带清理警告、新转写和仅更新请求的续行规则。
- 严格mypy33个源文件、Skill格式与文档链接检查通过；09-update按统一主题更新。BL适配的完整502项是11月8日的验证，本轮只重跑受更新功能影响的范围；前端没有新增实现变化。

## 2026-11-08 官方BL2.8.4兼容

本轮从dev的7034dc0及已有未提交短确认文案出发，按用户要求更新固定BL并审查。正式版本仍为0.1.4；本轮未提交、推送、合并或发布。完整官方变化及处理决定在[BL_COMPATIBILITY](BL_COMPATIBILITY.md)，历史11月3日真实录音测试属于2.7.2，不作本次云端验收。

- 对照2.7.2→2.8.4的5个Release、中英CHANGELOG及固定提交cadc301d078f0fd1f2c56f7bf94f32c55bbb055d，逐项记录22条变化。23个消费文件与官方tar.gz成员逐字一致；ZIP下载超时后未使用，tar.gz解压时CLAUDE.md链接在Windows创建失败，所需源码文件均已核对。
- npm原生更新清单和锁：CLI/core/commands/runtime固定2.8.4；Node最低版本仍18.17.0，私有Node24.21.0保持。npm同时解析了ansi-regex6.6.0、bare-url2.5.6及其bare-buffer依赖，未手改锁；Undici仍6.29.1。
- 新目录`.runtime/bl-2.8.4-workspace`从原官方Python/Node归档解压，只复用完整wheel缓存，重新创建venv及安装BL，bootstrap返回installed/version2.8.4；doctor issues为空。没有复制2.7.2目录的真实凭据、录音或任务。
- 首轮89项相关回归发现两处旧断言：stderr整体JSON解析及stdout文本FAILED标记。按官方JSONL/JSON结构更新后，2项针对检查通过；随后`.venv/Scripts/python.exe -X utf8 -m unittest discover -s tests -t . -q`完整502项通过，0跳过，186.353秒。日志保留在`.runtime/bl284-review/full-tests.log`。
- 登录用官方实现和本机回调夹具验证text成功、快速回调、单次开页与超时退出；识别验证热词／上下文特殊字符、原始out格式、JSONL告警后的错误、失败不重试、代理继承和三格式交付。没有执行真实浏览器登录或云端识别，不以dry-run代替登录合约。
- 严格mypy33个源文件、官方Skill格式及25份Markdown本地链接检查通过；04-auth、05-transcribe按统一主题重绘并通过文字边界检查，尺寸分别5685×8721、4910×7052。前端实现保持11月3日已验证内容，本轮未重复前端／Edge表单回归。
- 双候选包在`dist/review-bl2.8.4-20261108`：轻量包52文件、368390字节；完整包54文件、70386984字节。CRC、固定清单、源码/README字节和四个BL版本一致；运行时归档由构建器核对摘要。开发文档、UML、测试、凭据及真实数据均在包外，详细包摘要保留`.runtime/bl284-review/packages.json`。

## 2026-11-03 短确认消息与一次真实转写

按用户指定文案，中文确认消息为“确认将本次预览中的录音发送至阿里云百炼北京地域，使用 {model} 转写，编辑会话编号：{id}”，英文同义。模型和编号均取当前会话，页面使用Element Plus自适应textarea展示；预览原有的增强内容、费用和声道合并说明保持。

- 前端类型和Vite构建、56项前端测试通过；3项真实Edge测试通过（56.983秒），包含中英文剪贴板内容、刷新和预览状态保持、移动端宽度及按原编号交接。首次检查发现测试仍使用旧文案及一处变量引用，修正后通过。
- 15项打包测试通过（17.925秒）；官方Skill格式、25份Markdown的171个本地链接及diff空白检查通过。没有生成或上传新的正式发行包。
- 用户明确授权一次真实调用。使用其提供的约67分钟、102.71 MB双声道录音，默认说话人区分、无热词／上下文，固定北京地域及Qwen-Audio-3.1-ASR-Flash-Filetrans。本机原默认浏览器登录未显示页面，结束该空等会话后使用官方BL `--no-browser` 链接，用户完成授权；并非默认开页路径已修复。
- 从实际构建页面预览并交接一次，生成346417851字节单声道FLAC后调用官方BL2.7.2。09:05:21至09:08:05 UTC取得JSON，约164.17秒（含本地准备）；622个分段，三种文档均为READY，delivery.status=COMPLETE、documents_ready=true，CLI退出0。文件存在性和大小已核对；原始JSON与结果保留在被Git忽略的测试工作目录，正文、凭据及真实录音未进入源码或包。
- 本次没有再次询问上传授权，也没有重传。它验证了当前对话明确授权下的实际调用和文件交付；没有替其他用户的Codex会话验证自动审批判断，也未人工逐页校对转写内容或Office排版。
- 用户随后要求重试原生登录：同一工作目录运行正常 `login` 入口，BL退出0并返回configured=true、console_configured=true；用户确认系统浏览器页面能够打开。本次原生开页与授权成功，前次未显示现象未复现，登录实现保持不变。

## 2026-11-03 子进程环境继承修复

起点 fd0f6d5，版本沿用0.1.4，本轮仅提交并推送dev。旧代码先运行新增环境继承测试，`HTTP_PROXY` 读取为None，确认缺陷；修复后继承代理、证书和普通设置，工作区凭据、运行时加载与依赖安装位置仍独立。

- 4项针对性测试通过。真实官方BL2.7.2由 `bailian_environment()` 启动，本机代理收到一次到虚构 `.invalid:443` 的CONNECT后返回407，CLI失败退出；未上传录音或访问百炼。此项证明代理设置传到官方网络栈，不代表用户现场网络已恢复。
- 在正常Windows权限下运行 `.venv/Scripts/python.exe -X utf8 -m unittest tests.test_environment tests.test_auth tests.test_bailian tests.test_installation tests.test_bootstrap tests.test_bl_upload tests.test_console_login -q`：121项通过，0跳过，28.380秒。安装换源及登录使用测试夹具；不是再次下载完整包或真实授权。首次受限环境执行103项时，目录联接及进程树回收因权限失败，按既有环境前提重跑上述范围，未增加业务补丁。
- `.venv/Scripts/python.exe -X utf8 -m mypy`：33个源文件通过；`scripts/check_docs.py`：25份Markdown、171个本地链接通过；`git diff --check`通过。
- 已核对Skill步骤及安装／认证／转写UML，本次只调整子进程环境内容，调用、参数与状态协议保持，未重绘图稿。前端、正式ZIP、用户安装和历史Release保持；未执行用户失败任务或真实云端识别。

## 2026-11-02 v0.1.4发布准备

用户审核并确认发布说明，要求推送。中英文正文采用确认稿：自动更新说明覆盖v0.1.2及更高版本，移除单独联网提醒，加入国内网络访问GitHub的建议；后续发布约定同步。

根项目及BL安装清单/锁通过npm原生同步为0.1.4。对比确认两个锁文件仅修改根版本元数据，运行代码与依赖保持49fb784的内容，BL固定2.7.2。本轮没有重跑完整499项业务回归，上一轮证据保留在2026-11-01章节。

版本同步后运行test_package与test_skill_update：42项通过，0跳过，20.141秒（.runtime/release-014-tests.log）；25份Markdown本地链接及git diff --check通过。正式包将在合并后的master构建，清单、源码和README字节、版本与原始运行时摘要及发布回读随后登记。既有v0.1.0至v0.1.3标签和附件保留。

### v0.1.4正式发布与公开更新

发布完成：标签v0.1.4对应a1c77bb391287bb15f5fe9e8e7702b650fc03952，Release ID430960523，latest指向v0.1.4。正文与用户确认的release/NOTES.md一致，双语通过该标签链接切换；已移除单独联网提醒，并按确认稿保留国内网络建议。旧v0.1.0至v0.1.3的Release ID和附件摘要与发布前相同。

从合并后的master构建双包，CRC、固定清单、manifest版本、源码和README字节、BL2.7.2及官方运行时摘要通过。GitHub附件均为uploaded，大小和SHA-256与本地一致。

| 文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/release-v0.1.4/asr-transcription.zip | 54 | 70386310 | `8acadd96bb2475f370eb17800333c46dc8909804ee05e64f669a0c77c335c3aa` |
| dist/release-v0.1.4/asr-transcription-lite.zip | 52 | 367716 | `061a214353423a119c1bf926def39d8548925069990cd26b0cc2230bbe3692c1` |

发布后将与旧公开摘要一致的v0.1.3轻量包解压到隔离目录，运行其原更新器访问公开GitHub，实际返回updated/installed_version=0.1.4。受管运行文件与新包逐字一致；发行清单由更新器按键排序重写，JSON结构与新包一致。首次验收脚本将清单也按字节比较而失败，确认仅键顺序差异后改为结构比较；没有修改生产代码、重新下载或忽略内容差异。

同一副本再次运行新更新器返回checked_today；新版入口复用已准备的BL2.7.2测试工作目录，doctor issues为空。这验证公开文件更新与入口，不是旧BL环境的冷迁移或真实云端识别。本次公开验收产生一次轻量包下载，用户已安装Skill未修改。

发布回执为.runtime/release-0.1.4-publish.json，双包核对为release-0.1.4-package-check.json，公开升级回执为release-014-live-update.json。用户补问的2.7.0/2.6.2影响范围已在BL_COMPATIBILITY单列说明，沿用已有累计源码比较与验证结果，没有重复跑业务测试。

## 2026-11-01 官方BL2.7.2兼容

本轮起点4876193，只更新dev，项目版本沿用0.1.3；不发布Release、不合并master、不替换用户安装。官方2.7.2源码固定e66e686fa54ff7dbd948509c41312c638ea8d935，与2.5.1对照当前消费的20个文件并阅读新增transport、auto与ParseX入口；具体能力替代和冲突结论见[BL_COMPATIBILITY](BL_COMPATIBILITY.md)。

- 新建.runtime/bl-2.7.2-workspace，只复用完整运行时ZIP及wheel缓存，基础Python/Node重新解压、venv新建、BL全新npm ci；bootstrap返回installed/version2.7.2，doctor issues为空。没有复制已安装BL、凭据或用户任务。
- npm原生更新Skill依赖锁，CLI/core/commands/runtime均为2.7.2，实际Undici为6.29.1；现有私有Python3.12.10和Node24.21.0满足本轮验证。
- 新版Node改用包内Undici。原globalThis.fetch拦截已按实际入口修正；上传直接使用本机base-url对应policy路径，删除旧北京URL重写。夹具只允许本机服务，登录/状态/探针禁止外网。
- 定向9项合约通过，8.979秒，0跳过；补齐登录后状态查询的网络阻断后，4项登录检查再通过，2.023秒。新增policy403回执的HTTP/API码/request ID、私密值脱敏、无上传/无重试断言，新增130中断说明。
- 完整Python回归499项通过，0跳过，162.538秒（.runtime/bl272-full-tests.log）；严格mypy33个源文件和官方Skill格式校验通过。前端实现未修改，本轮未重复前端/Edge表单回归。
- 图04/05通过受管入口重新渲染及文字边界检查，尺寸分别5685×8721、4910×7052；现行参考资料指向新版固定源码。开发文档本地链接检查通过。

实际调用使用本机服务、合成音频和凭据，没有进行真实云端识别或浏览器授权。上传超时合约实测1秒/0.1秒，不能据此称实际等待了3600/7500秒。全新目录安装复用已下载归档，不是从零重新下载全部依赖。

下载统计只读核对：2026-11-01当前v0.1.3附件lite ID680679231的download_count为0、完整包ID680679387为3。更新器使用同一GitHub Release下载URL，只有更高正式版本触发下载；本次未为统计额外下载附件，也未修改更新器。

## 2026-10-27 全量质量复核

起点为ddb0f14，验证时修改仅在本地，版本沿用0.1.3；完成后用户明确授权同步dev/master并重发此版本。逐文件覆盖31个Skill脚本、18个前端文件、相关开发脚本与41个测试/夹具文件；全部25份Markdown和11份UML已审阅，具体发现与保留理由见[REVIEW](REVIEW.md)。

修复前后证据：

- 录音变化/删除后，原confirm清空预览使edit拒绝；已用真实Session复现。修复后连续确认仍拒绝且没有job，原预览可返回修改，重新校验后只交接一个任务。新增到实际Edge流程的同一场景也通过。
- 开发BL探针原先会发起后台版本查询；固定官方BL加进程内网络拦截，修复前捕获一次请求尝试，修复后没有请求或更新状态文件。未访问外部服务或真实识别。
- 更新/环境定向检查先在受限权限下遇到既有junction/taskkill拒绝，改用正常Windows权限后82项通过；没有为权限问题修改产品逻辑。

| 本轮检查 | 实际结果 |
| --- | --- |
| 完整Python回归 | 497项通过，0跳过，148.770秒；含打包、安装、BL合约、媒体、文档与回收 |
| 前端测试 | 56项通过，0跳过，0.535秒 |
| Edge真实本机页面 | 3项通过，0跳过，51.182秒；新增录音变化后的返回修改/重新预览路径 |
| Python类型 | 严格mypy33个源文件通过 |
| 前端构建与类型 | vue-tsc与Vite构建通过，生成静态资源；额外未使用符号检查通过 |
| Skill | 官方quick_validate通过；6类入口独立推演后修正更新顺序歧义、ZIP通知和隐私边界 |
| UML | 11图由受管入口重建，类型与文字边界通过；全部PNG已查看，01B重叠问题修正后复查 |
| 文档链接 | 受管check_docs检查25份Markdown，本地文件与章节链接通过；不代表外网链接可用性验证 |

本次测试使用仓库.venv、已准备的.runtime/bl-2.5.1-workspace合约环境及本机Edge。DEVELOPMENT补齐全新检出的环境准备与验证命令；本轮没有重新执行完整冷下载安装，不把说明文字当作该场景已通过。PyYAML作为开发依赖安装后，官方Skill校验器可直接在仓库venv运行；第一次安装受临时目录权限阻止，改用正常权限并将临时目录限定在仓库后成功。

独立无历史会话只读AGENTS、文档索引、STATUS与Git，准确恢复当前目标、代码状态、验证前提和当时未发布的授权范围。之后用户才明确要求同步dev/master并重发v0.1.3；发布回读另行登记。

前端改动通过Vite生成app.js；Mermaid与PyYAML仅用于开发，不进入固定发行文件集，运行依赖锁保持原样。UML统一使用doc/uml/theme.json与scripts/render_uml.ts，未依赖被忽略的旧渲染器。重渲染修正顺序、字段与注释，不新增不存在的生产对象。

日志在.runtime/quality-review-python.log、quality-review-web.log、quality-review-browser.log；缺少这些本机文件时，可按DEVELOPMENT命令重现测试，不能仅依据历史数字认定新改动已通过。真实用户授权、云端录音质量与Office逐页视觉不在本轮验证范围。

### 本轮正式交付

用户明确要求并再次确认授权同步dev/master及重新发布v0.1.3。修复提交76cbf755492ef1cc7a5c647ea8d88ba1283b1230已推送两分支；同号标签使用限定旧对象的租约更新到该提交，分支均为快进。沿用Release425011703，先转草稿再替换两附件后公开，latest仍为v0.1.3。

从合并后的master构建正式双包，清单、CRC、源码／README字节、版本及运行时摘要通过。GitHub回读正文与release/NOTES.md一致，两附件状态uploaded、大小与SHA-256匹配；v0.1.0/v0.1.1/v0.1.2的Release ID及附件摘要与发布前相同。

| 正式文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/release-v0.1.3-quality/asr-transcription.zip | 54 | 70385822 | `e4f7c725a06bdc67524c39cac6d346b026d5a888b7c0d304eb8312382f4982c9` |
| dist/release-v0.1.3-quality/asr-transcription-lite.zip | 52 | 367228 | `20729fec1c1273fef624f990110d97f355aa3f370e5d0b0107a80d165c5dcc15` |

发布回执为.runtime/quality-review-release-publish.json，包核对为quality-review-final-package-check.json。已有同号v0.1.3通过新ZIP更新；没有修改更新器的更高版本判断或替换用户已安装副本。之前的审查、取消修复和原v0.1.3发布记录保留为各自当时的事实。

## 2026-10-27 取消编辑与转去更新修复、v0.1.3重发

修改前添加行为用例，实际观察到两项失败：正常取消后服务退出，同一cancel入口因connection.json已清理而报连接不可用；取消已生效但HTTP响应中断时，没有持久结果可恢复。它们验证了代码缺口；用户现场调用顺序仍无工具记录，不能据此断言现场原因。

修复后47项会话控制、附件、交接和回收测试通过，8.787秒；mypy32源文件通过。补充隔离实际发行包入口检查：serve运行时更新器返回deferred且未联网，cancel回执为cancelled并等待原进程正常退出后，同一安装目录的更新检查返回latest；该检查使用合成Release资料，未访问云端。

完整Python回归496项通过、0跳过，144.634秒（.runtime/cancel-review-python.log）；56项前端测试通过。Edge首次执行2通过1失败，证据为更换录音时测试等待旧选中标记、读取了尚未替换的文件名；仅将测试等待条件改为新文件名显示，未修改前端业务代码。随后3项Edge均通过，50.885秒（.runtime/cancel-review-browser-final.log）。官方Skill格式、严格mypy32源文件及11份资料124个本地链接通过。

独立Skill只读推演覆盖取消、明确更新、缺少编号的“继续”，发现deferred分支关于已有页面继续的旧措辞，已限定为其他占用命令，本次已取消页面保持结束。取消状态、旧预览拒绝交接、已交接不伪报取消、缺少记录不推断成功及实际CLI重复取消均有行为验证。

图01C／03／04／07／09重新渲染，文字边界均在画布内。01C恢复原浅蓝灰配色及1.5倍像素密度，主题参数随源稿保存；泳道、状态图沿用原neutral风格。本次重发双包在dist/release-v0.1.3-reissue，固定清单、CRC、manifest版本、源码／最新README逐字内容、BL2.5.1及原始运行时摘要均通过；不含开发资料或用户数据。

| v0.1.3重发文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| asr-transcription.zip | 54 | 70388148 | `2cba668e7bb256dd9022c08cd2d00dedc75b153681170191102bb12570710846` |
| asr-transcription-lite.zip | 52 | 369554 | `1dba20c5fe85cebca207ea2dae3f9c787a973e0409a1d476834c17ea7d888e28` |

用户明确授权以同一v0.1.3重新发布；同版本更新器仍按语义版本比较，已经安装首次v0.1.3的副本需要通过新ZIP重新安装，不能声称会自动获取同号附件。原发布记录保留为历史事实。

重发已完成：dev/master同步修复提交d36920ac175a38aff46a36926ffb26e3f7651b9b；用户明确要求重新发布的v0.1.3标签以限定该标签旧值的租约更新到此提交，没有强推分支。沿用Release425011703，先转草稿再替换两个附件并重新公开；正文与release/NOTES.md、latest、双包大小和GitHub SHA-256均回读匹配。v0.1.0/v0.1.1/v0.1.2的Release ID和附件摘要与重发前一致。证据为.runtime/release-0.1.3-reissue-publish.json。

## 2026-10-27 v0.1.3正式发布与公开自动升级

GitHub Release ID为425011703，draft/prerelease均为false，latest指向v0.1.3；正文与用户审核后的release/NOTES.md一致，完整包标识为“首次安装推荐手动下载该发行包”。两附件uploaded，大小及SHA-256与下表正式包一致。v0.1.0/v0.1.1/v0.1.2的Release ID及附件摘要与发布前一致。

正式标签v0.1.3对应300319e458afd8cba51b5cc0447184d2c4649c75，dev/master已快进同步发布变更；源码、包内README和清单在同一发布构建核对，没有移动既有标签。

发布后用与公开摘要匹配的真实v0.1.2轻量包在隔离目录解压，执行其原scripts/update.py访问公开GitHub，返回updated、installed_version=0.1.3。新受管文件与正式轻量包逐字一致；第二次执行新更新器返回checked_today、last_status=updated。更新后的asr.py复用已安装2.5.1的隔离测试工作目录运行doctor，issues=[]、bailian.version=2.5.1。该验证没有迁移用户环境或在旧2.4工作目录执行安装修复，不作此类迁移的额外结论。

证据为.runtime/release-0.1.3-publish.json与release-0.1.3-live-update.json。本轮实际跨版本下载更新已验证；真实用户桌面授权及云端录音识别仍沿用此前明确的待验范围。
## 2026-10-27 v0.1.3发布准备

用户已审核发布正文并授权推送master及Release，完整包标识最终为“首次安装推荐手动下载该发行包”，中英文和后续模板同义。根及BL安装清单/锁通过npm同步项目版本0.1.3，执行代码、BL2.5.1及其它依赖保持此前491项完整回归所验证的内容。

版本同步后15项打包及403后页面版本响应检查通过，13.356秒，日志.runtime/release-0.1.3-package-tests.log；严格mypy32源文件、官方Skill格式及121个本地链接通过。GitHub发布前回读确认已有v0.1.0/v0.1.1/v0.1.2及其附件，v0.1.3尚不存在。正式包构建与发布后回读结果完成后追加，现有正式标签和附件保留。

从合并后的master工作树构建正式双包，CRC、固定文件集、源码/最新README字节、包内manifest版本、根及BL安装清单的0.1.3，以及四个BL包2.5.1与原始运行时摘要核对通过。正式包位于dist/release-v0.1.3，未包含开发文档、测试、UML、安装环境或用户数据。

| v0.1.3正式文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/release-v0.1.3/asr-transcription.zip | 54 | 70386696 | `20da376cd86a7adfe4f0f3694309c0fc318eef162043a97e7e6b46458e512bfa` |
| dist/release-v0.1.3/asr-transcription-lite.zip | 52 | 368102 | `b5dd03468896ae847cf7b7524b5971ecb0f5e5135892af5ea62d4fa54e55c661` |
## 2026-10-27 官方BL2.5.1兼容与原生能力复用

对照官方v2.4.0与v2.5.1，后者tag固定为3c8031f4d994c30820eb4d145d9404ba4a0acd39，公开npm包及CLI/core/commands/runtime直接依赖均为2.5.1。使用npm原生package-lock-only更新依赖锁，未改Python、Node或npm版本；源码差异及本地消费者见[BL_COMPATIBILITY](BL_COMPATIBILITY.md)。

- 全新.runtime/bl-2.5.1-workspace通过项目PowerShell/Python安装入口创建运行时及venv并安装官方2.5.1。复用已校验的完整运行时归档和wheel下载缓存，BL依赖联网获取；bootstrap返回installed，doctor issues=[]。
- 新环境下完整Python回归491项通过，0跳过，132.215秒，日志.runtime/bl-2.5.1-full-python.log。严格mypy32源文件、官方Skill格式及121个主要文档本地链接通过。本轮没有改前端源码或重跑前端/Edge；上一节面向当前页面的证据仍保留于下方记录。
- 原生Windows登录合约让本机回调先于打开程序结束，仍只请求一次完整URL，保存合成模型Key及控制台token。无回调用夹具仅缩短官方900000毫秒计时器，实际CLI返回TIMEOUT（5），没有保存凭据或访问云端。
- 先复现原解析器在登录进度+错误JSON下丢失官方说明，再读取stderr末尾根JSON；新超时合约通过且回执不含登录URL。原纯JSON错误回归通过；独立只读复核确认消息内转义换行不影响根对象定位，原脱敏继续生效。
- 旧官方2.4.0测试环境被新版bootstrap明确拒绝；前后对照.env、venv配置及原BL安装文件摘要一致。没有更改用户实际安装或凭据。
- 重复功能审查核对上传/轮询/JSON保存、Windows浏览器、凭据状态/刷新、热词/上下文及错误协议。未发现可直接删除且不影响当前消费者的另一套云端实现；本地模型限额、重复行/单元格定位、Windows命令长度、媒体准备和文档交付仍有明确消费者。
- 图02/04/05已按官方2.5.1及登录成功/非零退出分支重渲染，3534×6986、3773×5555、3273×4721，文字边界无溢出。双包CRC、清单、源码/README、版本及原始运行时摘要核对通过。

| 本轮候选文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/bl-2.5.1-review/asr-transcription.zip | 54 | 70386673 | `ea3393c3d36c58ad15ab270cd27b9517b21fb38a68069aaff525d058c80f7e21` |
| dist/bl-2.5.1-review/asr-transcription-lite.zip | 52 | 368079 | `e0eed1e45bad5290d2428b6e4ddced9a74f0f2b27a333f7eb44667cbfede94f4` |

项目版本沿用dev0.1.2，未提交、推送或发布。真实桌面授权、浏览器本地网络权限与云端ASR本轮未重跑；本机合约不作为这些场景的结论。原有等待与失败不自动重试策略保持，加速优化仍按用户要求暂缓。
## 2026-10-27 页面版本与403后开页衔接

用户现场仅提供“更新HTTP403，继续使用v0.1.2，现在打开”的文字，具体工具停止点未知。修改前的隔离验证确认403时更新入口exit0、repair_required=false，当天缓存不联网，业务入口可用，真实首页200；另复现旧状态读取错误被误报exit0，以及首次记录写入失败仍可使用业务入口，两者现已明确区分。

- 完整Python回归490项通过，0跳过，146.902秒，包含27项更新器回归、发行/源码版本字段，以及包内manifest配合源码HTTP服务的403后可用性检查。独立加载候选包的端到端证据见下项；日志.runtime/version-page-full-python.log。
- 严格mypy32个源文件、官方Skill格式、前端类型与Vite构建通过；56项前端测试通过。用户补充版本基线对齐后，重新构建并再次通过3项真实Edge流程，82.262秒，覆盖版本标识、主题与语言、表格错误保留、预览刷新和交接。
- 从最终轻量候选解压后，用实际update.main模拟403与当天缓存，均exit0，只有一次模拟网络调用。通过实际asr.py启动候选包服务，页面返回当前发行版本0.1.2；真实空表单深浅截图完成，版本样式为12px/info灰色，与MemoFlow实测基线差0px。随后验证语言切换保持热词输入和缺少录音提示、刷新与正常CLI取消后版本仍存在；页面脚本错误为0，服务正常退出。
- 截图文件为.runtime/version-page-review/version-page-dark.png、version-page-light.png，均已查看。截图为空表单，未使用真实录音或API Key。既有浏览器回归继续覆盖已校验预览恢复；本次没有新增草稿自动保存。
- 两包CRC、固定清单、源码/README逐字内容、包内版本、四个BL包2.4.0及原始运行时摘要通过。11份主要资料121个本地链接通过；图01/01B/09重新渲染为2256×1095、3422×2009、2721×5187，文字边界均无溢出。
- 独立代码复核未发现新增实质缺陷；四场景Skill前向检查均选择对应后续动作。根AGENTS中文主动检查条件的歧义已同步修正；代码、说明和图之间没有待处理的矛盾项。

| 本轮候选文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/version-page-review/asr-transcription.zip | 54 | 70385775 | `b43a140b9e4e18b770b46f80a0fc14e0ec825608388fa0af61c236f9a0f92e5d` |
| dist/version-page-review/asr-transcription-lite.zip | 52 | 367181 | `be83dec4753656ae10966ab67e564e2cf7050a5ed29ce602ab30a23d1ee8865c` |

本轮仅本机模拟更新与页面验收，无真实GitHub更新或云端识别；用户安装及远端正式版本保持。按用户要求暂缓加速：更新顺序、urlopen timeout30秒、环境准备与工具调用方式未变。当前候选沿用dev的0.1.2，通过新ZIP测试，现有正式版不会自动获取同版本代码修改。
## 2026-10-22 v0.1.2正式发布完成

GitHub Release ID为420494783，draft与prerelease均为false，latest指向v0.1.2。API回读正文与release/NOTES.md一致；两附件均uploaded，大小与SHA-256与下表正式文件一致。v0.1.0/v0.1.1的Release ID及附件摘要保持原样，最终发布列表仅含这三个正式版本。

发布标签v0.1.2指向5e2818d045e9bfcd233d3fa4f92becef134b3edf，master已快进合并dev。标签建立后用户补充的README表述由daba2306f73605c0c0c0717f7d85d2048e62405d交付，双包读取该提交的最新版README，运行资源与标签相同；包内版本和两份安装清单均为0.1.2。

首次通过Python urllib上传完整版时在发送正文阶段出现The write operation timed out；系统curl重试完成上传，旧的中断草稿420482210已清理。发布回执为.runtime/release-0.1.2-publish.json与release-0.1.2-verified.json。自动更新说明本轮仅推理核对，没有新增线上升级或云端识别验收。

## 2026-10-22 v0.1.2正式发布准备

本次变更为版本元数据、双语发布说明与使用资料。与672e46c相比，frontend、scripts/update.py、Python执行包、打包器及UML源稿均无变动；正式版复用此前480项Python及前端/Edge验收证据。按用户要求，对自动更新文案只作代码推理核对：更新器读取包内manifest版本并与正式Release比较，Release正文不参与判断；v0.1.0/v0.1.1通过ZIP获得入口，v0.1.2安装后可获取更高正式版本。指定删除的句子只从Release文案移除，执行期共享保护及日检行为保持原实现。

14项打包回归通过，14.827秒；严格mypy32个源文件、官方Skill格式和11份资料118个本地链接通过。两个正式ZIP的版本、CRC、固定清单、源码/README逐字内容、官方运行时摘要及四个BL包2.4.0版本核对通过。没有重跑自动更新或云端识别测试。

| v0.1.2正式文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/release-v0.1.2/asr-transcription.zip | 54 | 70383122 | `097c8075458a40527df5b7acd69a3d6ba62d070d6f94c9bcbd06462787569d90` |
| dist/release-v0.1.2/asr-transcription-lite.zip | 52 | 364528 | `c7edcb09e5f14410d440a2ef90edc8294889cffc6b0b0fb3914a3baf9cc2b13c` |

准备标签建立后，用户补充要求README明确旧版手动更新方式，并将完整请求链接到“安装”章节。双语README已同步，两个待上传包重新构建；运行资源与v0.1.2标签一致，包内README采用后续文档提交，源码逐字及120个本地链接核对通过。既有标签保持原引用。

发布前官方API确认现有v0.1.0与v0.1.1，v0.1.2尚不存在。后续创建新标签和Release，保持已有版本及附件。

## 2026-10-22 dev推送前复核

21项自动更新测试全部通过，1.243秒，日志为.runtime/skill-update-prepush.log。真实候选双包与当前源码、双语README及运行时摘要再次匹配；本机HTTP下载轻量包后完成覆盖，第二次检查命中当天缓存，更新后入口启动正常。双包摘要与下方2026-10-20最终候选一致。

首次在受限执行环境复核遇到临时目录Access denied，按既定正常Windows权限重跑通过；产品代码未因此修改。本次没有访问新正式Release完成升级，也未替换用户已安装副本。

## 2026-10-20 运行时复用与旧缓存清理终审

本轮最终流程为首次完整版安装、后续自动轻量更新；原工作目录的基础Python、Node及配套npm保持原路径，业务继续使用原venv。bootstrap与doctor共用目标venv的绑定和依赖探针，成功准备后无需追加doctor。缓存清理只在升级指定或实际安装依赖后执行，环境失败保留缓存，清理失败单独返回警告。

- 完整Python回归 **480项通过，0跳过，161.613秒**；日志为.runtime/environment-cache-full-python.log。针对性97项通过，21.704秒。真实venv验证覆盖调用者路径正确但目标venv绑定错误、依赖缺失和解释器无法启动；BL可用性检查不重复读取包元信息。
- 真实npm缓存先复现批量clean在官方/镜像共享旧内容时提前结束；修复后3个旧键全部移除，当前包的两个来源键及元数据共3项保持可读取。此场景已加入tests/test_cache_cleanup.py。另一个不同旧内容的合约同样通过；未知键、当前wheel/pip、运行时及业务数据保护由回归覆盖。
- 使用已有私有基础Python直接运行bootstrap --cleanup-old-cache，返回already_installed、BL2.4.0及原Python/Node路径，没有调用PowerShell运行时准备。实际工作目录只有当前缓存，删除数均为0；独立doctor检查issues为空。本次doctor仅用于开发排障验证，不加入正常Skill步骤。
- 严格mypy32个源文件、官方Skill格式通过。测试合约环境不存在时，缓存测试7项通过、1项按条件跳过，能够正常发现测试。本轮未修改前端业务，前端及Edge证据沿用下方已执行记录。
- 双包重新生成并核对CRC、固定清单、源码及根双语README字节、原始运行时摘要。最终lite通过生产urllib与本机HTTP实际下载、覆盖及当天缓存；更新后入口可运行，后续调用不产生额外HTTP请求。发行元资料和旧版本号使用合成数据，远端未改动。
- UML02/09重新渲染为3534×6986、2038×2868，文字边界均无溢出，图09已查看。11份主要资料118个本地链接通过；未来Release双语下载表位于release/NEXT.md及NEXT.en.md，发布时再填实际新标签。

| 当前最终候选文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/final-review/asr-transcription.zip | 54 | 70382653 | `785b079fd2c046de3569c6c59f2d34f733b41b6cf5ae0fc6f529c4c90ce33966` |
| dist/final-review/asr-transcription-lite.zip | 52 | 364059 | `12ee65ff438ee16104b037fff8c7b18a34b38b49db403318742d52ebb5261bc1` |

候选仍为dev的0.1.1，覆盖了本地同名开发候选；下方早期候选摘要仅记录当时验证。未提交、推送、发布、替换用户Skill或清理系统缓存。尚未执行远端新正式版本的真实自动升级、跨机安装或本轮云端识别。

## 2026-10-20 发布前终审

按实际调用路径逐段审查更新器、业务入口、打包器、官方BL适配、Skill和使用资料，并独立核对UML。修复了更新入口参数与基础Python选择的指令问题、人工ZIP覆盖保留旧实现的问题、最终记录保存失败误报更新失败的问题；删除了没有业务消费者的回执字段。修改详情见[REVIEW](https://github.com/hx101700/memoflow/blob/ddb0f146f265071a632d12006324f4efa2392378/doc/REVIEW.md#发布前复核)。

- 完整Python回归 **466项通过，0跳过，156.484秒**，包含21项更新测试。新增回归证明：新文件与清单已发布后，即使最终日检记录写入失败，仍返回真实已安装版本及updated；下次读取当天缓存可从已发布清单确认更新完成，不再联网。
- 严格mypy检查32个源文件、官方Skill格式验证通过。前端类型检查和Vite构建通过，56项前端测试通过；重建后的静态资源无语义差异。真实Edge与本机服务的3项流程测试通过，54.893秒，包括2000行词表以及录音附件、刷新与语言切换。
- 使用生产urllib只读下载GitHub现有v0.1.1轻量包，468768字节，大小及官方SHA-256均匹配；没有安装该历史包或修改远端。
- 最终双包经CRC、固定文件清单、逐文件源码和README、原始Python/Node归档摘要核对。用最终轻量包与本机HTTP服务实际执行下载、覆盖、当天缓存和更新后的入口：只发生元资料与ZIP两次HTTP请求，第二次调用使用缓存，asr.py帮助入口正常。
- 从真实v0.1.1标签导出旧Skill资源，按新指引在隔离目录重新安装：旧console-browser.cjs与core修订tgz均已清除，独立工作目录的合成凭据、环境标记、任务及成品逐字保留。该检查验证手动重装指引，不是新增安装器。
- 独立行为核对覆盖：仅更新本Skill且venv损坏、登录等待后回复已完成、更新另一Skill。分别选用基础Python更新、继续原任务和不触发本更新器；未引入额外网页、旧依赖安装或重复业务授权。
- 图02/09重新渲染为3523×6377、2023×2749，文字边界无溢出；图09已视觉查看，图01/04/05源稿与当前职责核对。11份主要资料的112个本地链接及Git差异空白检查通过。

| 最终候选文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/final-review/asr-transcription.zip | 54 | 70379553 | `7f573d60e8682a658f8179bc6d2ec9ea1f30e9e66b3391df55751e4442727c27` |
| dist/final-review/asr-transcription-lite.zip | 52 | 360959 | `83b8d5dd6a946b24b04328eba122d3f117aae67c7a6e25c608664bf38d2537b9` |

本机证据为.runtime/final-review-*。候选仍沿用dev版本0.1.1，正式发布时再递增项目版本并重建；本轮未提交、推送、创建标签或发布Release。现有用户安装未改动。真实账号授权、云端付费识别、远端新版本的实际自动升级和跨机器安装未在本轮重跑；本机合约及合成数据不作为这些场景的验收结论。

## 2026-10-20 Skill每日检查与轻量包更新

在dev沿用项目0.1.1，新增标准库更新入口、包内版本与路径清单、业务共享读取保护。最终采用下载整个轻量ZIP覆盖，主动入口只在用户或上下文明确指向语音转写Skill时使用--check-now；自动和主动入口共用代码、状态及下载方法。已同步双语README/AGENTS、Skill、参考资料及图02/09。

- 更新初版的完整Python回归461项通过，0跳过，161.933秒。首次在受限执行环境跑同一套测试出现3失败、3错误，日志为目录联接Access denied及进程树终止失败；正常桌面权限复跑通过，没有为受限测试环境添加产品补丁。
- 用户补充主动入口、通知和失败回退要求后，最终针对性回归36项通过，14.621秒：20项更新测试、14项打包、2项依赖方向检查。包含日内缓存、失败计日、跨日重查、主动越过缓存后自动复用、版本与动作进度、实际Windows共享句柄、两个不同工作目录的真实读取进程及退出释放。
- 预检覆盖下载长度、GitHub SHA-256、ZIP CRC、响应正文中断、包内版本与成员清单。覆盖中途写失败时恢复旧内容并清理新增文件和目录；最后清单写入失败时恢复已删除旧文件；回退后业务仍可读取旧版，状态保留当天失败结果。
- 最终两包逐文件与当前源码核对，README直接取仓库根；包内版本和受管路径一致，CRC通过。完整包的两个原始运行时ZIP摘要匹配；开发文档、测试、UML、凭据与用户数据排除。
- 用最终轻量包、本机HTTP服务和生产urllib代码验证两次真实传输（元资料及ZIP），更新成功后第二次调用命中当天缓存，没有第三次HTTP请求；受管文件完整覆盖、旧清单独有文件删除、用户文件保留，更新后asr.py --help正常。发行元资料与旧版本号为合成数据，没有改动公开Release。
- 严格mypy32个源文件、官方Skill格式通过，11份主要资料的110个本地链接通过。前端业务源码未变，本轮不重复界面视觉验收。
- 图02、09重新渲染为3523×6094、1895×2677，文字边界检查无溢出；图09已视觉查看。源码与图像均在doc/uml。

| 最终候选文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/skill-update-review/asr-transcription.zip | 54 | 70378935 | `e9d97ea8bcb69afe9bf4ffeefd0056360b7a5e887790cf78305431b6c413ddb2` |
| dist/skill-update-review/asr-transcription-lite.zip | 52 | 360341 | `b36c0fffade3d7e6de7dda1197e78df45053142de210d54985d4d0564aaa1e62` |

本机记录为.runtime/skill-update-*。未执行远端新版本的真实自动升级、真实用户授权或云端识别，未安装或替换用户个人Skill。旧安装需先获得包含更新入口的新ZIP；本轮未提交、推送或发版，现有正式标签与附件保留。新入口只判断正式版本号，不将dev的同版本文件改动描述成已发布更新。

## 2026-10-19 官方BL2.4.0适配

本轮对照官方v2.1.0与v2.4.0源码，目标tag由GitHub git/ref API解析为3638180f48b8fb1c7f99d5db91d3882d021710e5；npm官方包版本2.4.0可获取，CLI直接依赖的core、commands、runtime均精确2.4.0。源码差异和当前边界见[BL_COMPATIBILITY](BL_COMPATIBILITY.md)。

生产bootstrap在独立工作目录.runtime/bl-2.4.0-workspace创建私有Python/Node及venv后安装官方依赖；复用已有完整原始运行时ZIP及wheel缓存，BL联网下载，返回installed/version2.4.0。doctor无问题。没有迁移或替换用户已安装副本、真实凭据或录音。

- 完整Python回归445项通过、0跳过、122.121秒；全部官方CLI本机合约都使用2.4.0，旧2.1环境不再作为测试后端。
- 官方上传在timeout1秒时完成300毫秒延迟上传，在0.1秒时中止，记录计时器1000/100毫秒；超时后只有一次上传，没有识别提交或重传。
- Windows登录合约仅在测试中截获官方execFile，断言一次cmd调用、完整引号及needapikey=true，官方原回调保存合成凭据，auth status返回对应本机状态；未打开真实浏览器或进行真实账号授权。
- 固定模型、语言、热词／上下文组合、引号换行等精确参数、API错误与零退出无效JSON、旧版拒绝、历史结果重导等由现有回归覆盖。
- 严格mypy31个源文件、官方Skill格式校验通过。没有修改前端源码，本轮未重复界面功能验收。
- 图02／04／05使用Mermaid和Edge重新渲染，尺寸3523×6022、3773×5108、3273×4721；三图文字边界均无溢出。
- 已查看三份渲染图，11份主要资料的102个本地链接检查通过；旧适配名称只留在明确的历史资料或旧版本拒绝测试中。
- 两个候选包固定清单、CRC、逐文件源码、官方运行时摘要及四个BL包版本检查通过，包中不含旧core归档、override或console-browser。

| 候选文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/bl-2.4.0-review/asr-transcription.zip | 51 | 70368848 | `e9212c34984b442ce45b38a3e684f7a93be7eb2071d9c976a25b90e682a3e689` |
| dist/bl-2.4.0-review/asr-transcription-lite.zip | 49 | 350254 | `f10d7cff18e19db07d7c543b352ad97786db2ad16381c73258e780f60ed779dc` |

本轮仅本机模拟请求和合成凭据验证，未上传录音或调用云端ASR，不将其记为真实识别质量验收。项目正式版本仍0.1.1；代码留在dev工作区，未提交、推送或改动正式Release。历史版本的说明与记录按当时事实保留。

## 2026-10-12 v0.1.1发布准备

用户在本对话报告最新双包跨机测试无问题，并明确授权发布；未提供执行日志、机器环境或具体场景，记录为用户验收反馈。正式包与所测候选包的执行代码及core归档一致，版本同步只改变根项目和私有BL安装清单／锁的元信息，未更换依赖。

版本同步后严格mypy31个源文件、官方Skill格式通过；双包固定清单、CRC、逐文件源码、原始运行时及core归档完整性和许可说明核对通过。15份资料120个本地链接通过。

本次104项针对性回归用时119.835秒，102项通过、2项失败：原版固定上传计时器复现及修订版成功合约均达到测试进程10秒上限，当时calls为空、无fetch证据、无stdout或stderr、没有结果文件。未据此归因产品上传或改动产品代码；用户随后明确要求先发布，再核对本机测试。此前完整回归及本机验证保持其原始事实。

| 正式发布文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/release-v0.1.1/asr-transcription.zip | 53 | 70487362 | `eaa6049c0bc239006121264145b31866148341d7ced292a3e79bfe10e9e90ea1` |
| dist/release-v0.1.1/asr-transcription-lite.zip | 51 | 468768 | `dc1409fe8ea6dd1d07168af9b9d5ef06e5ac8a838e400c90348e47c23a120b0f` |

v0.1.1于2026-10-12正式发布，Release ID为410230484。GitHub API回读确认正文与已确认的release/NOTES.md一致，draft及prerelease均为false，latest指向v0.1.1，两附件状态uploaded、大小及SHA-256与上表一致。v0.1.0的Release ID及原附件摘要保持不变，原标签未移动。修复源码提交及正式标签对应8433fdc00fb9b1eb5f91003b074f2343ad35cbb0，双语发布说明后续提交fcd3312，两个分支同步；开发记录通过后续文档提交维护。

按用户要求发布后单独复核tests.test_bl_upload，3项全部通过、7.852秒：原版固定计时器复现、修订版成功、按短timeout停止且不重传。没有修改测试或产品代码后再测，也未增加云端调用；早先无HTTP证据的测试进程未退出未复现，原因仍未知。

## 2026-10-12 大文件上传超时修复

修订基于官方 BL v2.1.0 源码提交 `fc080016469f33ce6726ae997d0ff6428c19aa49`。核心归档版本为 `2.1.0-memoflow.1`，CLI、commands、runtime 保持官方2.1.0。原版与修订版使用真实 BL 入口、本机 HTTP 服务及合成凭据验证，所有非夹具网络请求被阻止；未调用阿里云识别。

| 范围 | 实际结果 |
| --- | --- |
| 原版故障机制 | `--timeout 1` 时记录到独立120000毫秒上传计时器。测试将该固定计时器缩短为100毫秒，300毫秒延迟上传被中止，只调用一次policy与upload，没有submit或重传 |
| 原生修订 | 同一上传在 `--timeout 1` 下成功，记录计时器1000毫秒；`--timeout 0.1` 下按100毫秒中止，没有识别提交或重传 |
| Python回归 | 修订版安装环境下完整457项通过，155.673秒，无跳过；包含上传合约、旧core拒绝、归档复制及14项现有BL请求合约 |
| 类型与上游回归 | 严格mypy31个源文件通过；官方core的HTTP、图像输入、热词输入三份测试共42项通过 |
| 独立ZIP安装 | 完整候选包解压到新的Skill目录，在独立工作目录解压原始Python/Node、创建venv并安装依赖；复用已完成的wheel缓存，BL依赖实际通过npmmirror下载。bootstrap返回installed及修订core版本，doctor无问题，npm依赖树证明CLI／commands／runtime共用该core |
| 旧环境升级 | 将隔离工作目录的BL替换为实际原版2.1.0安装，确认新版bootstrap明确拒绝旧core。按说明仅删除BL安装目录后重新bootstrap，安装到修订core；合成Key、BL配置／任务／结果标记及venv配置逐字保留，doctor无问题 |
| 用户录音本机上传 | 原M4A为102713451字节，单声道FLAC为346417851字节。使用最终包安装的原生BL分别发给本机夹具，1.407秒与2.734秒完成，均记录3600000毫秒上传计时器，每个阶段一次；文件size/mtime保持不变 |
| UML | 图02、05以Mermaid与Edge重新渲染并查看；尺寸3527×6064及3321×4721，文字边界检查无溢出 |
| Skill与最终包 | 官方quick_validate通过；最后14项打包测试通过。15份文档的119个本地链接、双包CRC、逐文件源码比较、原始运行时摘要、core归档integrity及LICENSE／NOTICE检查通过 |

| 候选文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/upload-timeout-review/asr-transcription.zip | 53 | 70487066 | `164ef13c266642955ac0d1d55a3f5c310b4c9267294b684451053eb065a1a261` |
| dist/upload-timeout-review/asr-transcription-lite.zip | 51 | 468472 | `128a96f67ab13c8f1b12560d2d49e03c2532b93965cceb5ad0ebe8bebc072678` |

原录音本机媒体检查显示约67分21秒、双声道、48kHz；符合当前文件及时长限制。默认说话人区分的单声道处理会增大实际上传量；固定120秒上传该FLAC约需2.9MB/s。此处只解释网络预算，不据此断言历史任务的停止阶段。

初次修订版成功合约曾达到测试进程的10秒上限；独立诊断与连续复测未复现，最终完整回归通过。没有为未知原因加入产品补丁；夹具保留阶段、计时及输出诊断。

用户反馈的两次 `Request timed out` 没有提供原任务日志，其停止阶段和云端最终结果仍未知。本轮未验证真实云端识别或最终识别准确性，未自动重跑历史任务；官方Issue按用户要求暂不提交。项目版本仍为0.1.0，未推送、提交或更改正式Release及用户已安装副本。

随后按用户要求补充拟发布v0.1.1的双语草稿，并将README及使用指南的安装链接改为最新Release。交付跨机测试的两个ZIP保持上表字节和摘要；这些包中的说明对应交付时版本，正式发布前需从最新说明重构建附件。

草稿更新后，11份资料的100个本地链接检查通过；14项打包测试通过，13.054秒。预留的v0.1.1公开链接尚未发布，本轮未将其记为远端可用性验证。

用户随后授权提交官方Bug。本机纯模拟响应最小实验再次确认原版计时器为[15000,120000]、修订版为[15000,1000]，配置timeout为一秒。经GitHub官方API核对当前main相关文件仍与v2.1.0相同，搜索现有报告后，以hx101700发布 [Issue243](https://github.com/modelstudioai/cli/issues/243)，并回读核对标题、正文与作者。仅提交脱敏文字和必要代码片段，未上传录音、截图或业务日志；本仓库未推送。

统一首次安装／更新请求及直接覆盖更新指令后，按用户要求重新生成双包至dist/update-request-review。Skill官方格式及11份资料101个本地链接检查通过；新包核对固定清单、CRC、逐文件源码、原始运行时及core归档完整性和许可说明，15份资料120个本地链接通过。本轮只调整指令与说明，未改变运行代码或core归档，未重复云端验收；旧跨机包保持原字节。

| 最新候选文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/update-request-review/asr-transcription.zip | 53 | 70487359 | `1bce8a4d514bc8433d5b4000819c15e85c371b7f96442dfbf9b22850670786c6` |
| dist/update-request-review/asr-transcription-lite.zip | 51 | 468765 | `cb663dfc1ec5c5347a71d6cdc0122137eb4fe7124aa08ebe70a39091daef5ca9` |

## 2026-10-08 术语与图表复核

逐文件阅读运行层、前端、Skill、现行文档及全部十份 UML 源稿，统一用词与注释；历史开发记录保持事实。代码标识、协议、控制流程和依赖未改变。根 README 保留用户本次“个性化纪要生成”的修改，并同步英文。包内 README 的仓库资料链接改为完整 GitHub 地址，语言切换与 LICENSE 保留相对链接。

实际检查：136 项网页／窗口／转写／交付／打包 Python 测试与 45 项 BL／鉴权／交接测试通过；56 项前端测试通过；严格 mypy 31 个源文件、Vue 类型检查、Vite 构建及官方 Skill quick_validate 通过。Edge 三项回归最终全部通过，用时 58.168 秒。初次失败来自旧文案断言与仓库相对链接，按新文案和包实际结构修正；未添加业务兼容分支或校验。

README 图的中文／英文、浅色／深色共四种本地渲染通过，均九个节点和九条连线，文字未越界。按用户截图删除阴影、改用圆角轻边框，连线使用 `basis` 平滑曲线。Windows 视觉工具不能确认浏览器 URL，已停止用户浏览器操作；本轮不等于已完成 GitHub 在线视觉检查。UML 05、07 的源稿和 PNG 已同步：05 为 3174×4503，07 为 2691×2345，文本均在画布内。十一份文档的 95 个本地链接通过。

两个候选 ZIP 的固定清单、CRC、源码逐字比较与运行时摘要通过。正式 v0.1.0 标签和已发布附件保留，本轮不作为新版本发行。

| 本轮候选文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/terminology-review/asr-transcription.zip | 52 | 70368836 | `6e38d4a30e7c8d1198955e7d6664318ea4709b174e94a6359523514a45e06c1d` |
| dist/terminology-review/asr-transcription-lite.zip | 50 | 350242 | `3ebf5c21dc28011d5af90e3d37debd19a4237061cb04b6f0096c7408df6a65f9` |

未重跑完整 453 项基线、全新联网安装或真实云端转写；本轮验证针对文字、交互与发行边界，不评价真实录音识别质量。

### 上次附件入口与实现审查

更新：2026-10-07。本页记录当前 dev 的录音附件入口、文案优化和审查清理。当前正式入口统一为 [v0.1.0](https://github.com/hx101700/memoflow/blob/v0.1.0/doc/ACCEPTANCE.md)。

### 本轮检查

| 范围 | 实际结果 |
| --- | --- |
| Python | 推送前最终完整回归 453 项通过，0 跳过，175.461 秒；包括真实 CLI 的中文空格／方括号路径、初始错误、替换与现有本机 BL/npm/pip 合约 |
| Python 类型 | 严格 mypy 31 个源文件通过 |
| 前端 | 本次清理后 56 项通过，0 跳过；Vue 类型和 Vite 构建通过 |
| Edge | 本次清理后 3 项通过，0 跳过，44.032 秒；有效附件、无效附件和现有全页面回归 |
| Skill | 官方 quick_validate.py 通过，openai.yaml 解析及展示字段有效 |
| 独立行为检查 | 无本轮开发历史的检查代理实际选择 Skill，带入本次附件启动服务并请求开页一次，在用户填写前停止；原进程取消后退出 0 |
| UML | Mermaid 11.12.0 + Edge 渲染并查看本轮受影响图稿；推送前修正 03 的 HTTP/SSE 与并行关系、07 的文件变化分支，边界均在画布内 |
| 包边界 | 完整包 52、轻量包 50 文件；共同文件与当前源码逐字一致、CRC 正常，运行时归档摘要匹配 |
| 包运行 | 最终完整／轻量包均通过独立环境复用、doctor、Tk、HTTP 启动与取消；资源逐字不变 |

完整回归初次仅有旧 Excel 表头提示断言失败；同步“重新导入 / import again”后重跑上述最终完整检查通过。本次审查删除一个未使用的编辑响应恢复分支和旧界面文案，重新通过前端、类型、Vite 与 Edge 检查。受限令牌下的 Vite 子进程 EPERM 通过正常工具权限解决，未因此加入业务补丁。

### 附件与网页行为

初始带入仅检查路径、普通文件、扩展名和大小，不读取完整音频或生成输入副本。真实 CLI 使用参数数组传递中文、空格、方括号路径；HTTP 连续读取同一 audio_id。预览执行一次现有媒体检测及内容摘要，只有用户交接才创建任务。

无效路径、目录、相对路径和非音频类型返回双语 audio_error，仍处于 editing。原生重新选择后清除错误；预览后返回修改并更换录音会作废旧预览、更新选择编号，原文件保留。Edge 验证初始绿色选中、音频区域的错误位置、中英切换与刷新保持状态，以及预览与正式交接顺序。文件选择窗口使用测试替身。

独立检查使用本机静音夹具和已准备的隔离工作目录。宿主打开请求返回 queued，记录为已请求而非页面已显示；没有运行 confirm、login 或 transcribe。取消后原服务正常退出。页面真实渲染另由 Edge 回归验证。

### 文档与图稿

README 采用 Qwen 3.1 官方说明中的中文方言、热词及上下文能力，说明现有文件化执行方式和后续学习目标。Skill 入口明确对话附件也经网页配置；英文规则链接按官方实际章节锚点核对。当前发布说明与安装入口统一使用 v0.1.0。

图 01A 为 2256×1059、62 个文本节点；01B 为 3422×2009、119 个节点。推送前最终图 03 为 2738×8348、190 个节点，图 07 为 2681×2321、48 个节点；均无边界溢出，整图和关键局部已查看。现行 19 份 Markdown 的 123 个本地文件／章节目标通过。

### 待评审包

| 文件 | 文件数 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| dist/review-20261007/asr-transcription.zip | 52 | 70368040 | `fc65df48426d6317ce57706e3c61507be46a787c90bddf2ca4cc81861b9aa523` |
| dist/review-20261007/asr-transcription-lite.zip | 50 | 349446 | `1bbffa40d2025d10230b0e0ca444034711d4d94c4047f26bbe57e60958e5513a` |

两包共用运行代码、静态页面、依赖锁、参考资料及最新版双语 README；完整包另附两个既定官方运行时归档。开发 doc、AGENTS、UML、测试、已安装依赖、凭据、录音和结果不入包。当前包作为 v0.1.0 的正式包发布。

包运行复核使用原有已准备的中文工作目录：Python 3.12.10、Node 24.21.0、Tcl/Tk 8.6.15、BL 2.1.0，8 个锁定 Python 包均正常。完整包检查 32.672 秒，轻量包 4.843 秒；doctor 无问题、bootstrap 返回 already_installed，页面与会话接口返回 200，取消后退出 0，分别 52／50 个资源文件不变。

另从完整包的实际解压入口执行 `serve --audio`，确认 `/api/session` 已返回本次附件、阶段为 editing、预览为空；取消后退出 0，原录音摘要保持不变。

### 验证边界

本轮验证未调用真实云端识别，未重新完成人工原生选择窗口、全新用户安装或 Office 逐页阅读。程序与媒体合约采用本机测试数据，独立行为检查证明指令选择和流程停止位置；这些证据不代替真实录音的识别质量评价。用户文件与已安装 Skill 保持原样。
