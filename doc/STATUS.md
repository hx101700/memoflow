# 当前开发检查点

更新：2026-12-01。v0.1.7代码已由dev快进合并master，两分支已推送；主要实现提交9094dd6，固定BL2.14.0。中英文说明与双包已上传至[GitHub Release草稿](https://github.com/hx101700/memoflow/releases/tag/untagged-12bc76ff20cf0aac3493)，附件大小和摘要已回读核对。用户授权本轮合并与准备发布；正式公开发布留待后续明确指令，当前公开最新版仍为v0.1.6。

## 当前实现与决定

- 取消入口在连接失败且无持久结果时调用cancel_stopped_session：连接已清理，或记录中的PID确定退出，才重新核对交接、保存本次cancelled并复用暂存清理。活进程/未知状态/不可读记录仍报错；confirm不走此分支。正常取消与已交接恢复保持。手动ZIP先解压核对，用新入口+原workspace/Python收尾，等旧命令退出再替换安装；成功后继续更新与用户原转写/回听要求。
- BL固定官方2.14.0，来源5ef7a89adc4437aac7c8cf122428f0148c59973b；六版29条变化见BL_COMPATIBILITY。MemoFlow、根锁和BL运行包元数据统一为0.1.7，release/NOTES双语稿已含中文路径修复和仅属本机合约测试的端口修正。
- 用户开页前明确要求回听时，Skill调用serve --review，包含“需要校验”“转写后校对”等表达；准备环境和关闭旧配置页时保留本次要求，没有可读音频路径也保留该参数。/api/session.initial_review_enabled只初始化无预览的表单；用户可关闭，预览刷新和交接以最终configuration.review_enabled为准。用户明确不要求同步已经打开的页面。
- 回听on先保存JSON后开页，off自动原稿。一job一持久draft，导出是一次性产物。只明确原稿才export，其余重新导出同job当前回听稿；R08统一准备和R09首次未接入服务策略保持。
- 新的鉴权例外：当前transcribe首次识别仅在console模式、HTTP401且InvalidApiKey时，先保存auth_recovery_error，再由BL清空本工作目录失效模型Key、官方登录和本地status确认；授权成功同job自动再识别一次。用户只完成浏览器授权，Codex持续等待原进程。第二次失败、登录/权限/记录/输入复核失败停止；其他错误及指定.env Key不自动恢复。无新任务、状态文件、通用重试循环或并行清Key操作。
- 修正文档的模型不匹配恢复入口、部分导出重复追问，图02受管锁条件、图06重开回听页、图09环境失败停止，以及README先校对后交付的顺序。缩减重复图注，预选字段与调用同步相关图，保持共享主题。
- asr.py公共JSON ASCII转义、HTTP/文件UTF8保持；中文结尾路径两项真实回归已通过。回听说明按用户指定文案，2小时加粗；三张README配置/预览/回听示意图已覆盖旧图，未留下第二套现行图片。
- 账号模式使用BL保存的模型Key，指定Key模式读取.env。用户补充另一台旧机从未重新授权、云端旧Key已全部删除；更新Skill保留凭据，新建云Key不会自动替换旧机配置。已补按auth_mode解释及自动恢复；旧历史STOPPED任务仍保留原占用，不在更新时自动扫描/重启。

## 验证

- v0.1.7最终：Python613项通过277.994秒、无跳过；前端78项、Vue类型/构建、mypy36源文件、UML工具类型、Skill格式、文档链接通过。Edge整套4项通过、配置页1项120秒总时限取消；原时限独立复跑通过55.261秒。首轮Python613项中1项要求一秒内至少两次查询而失败；按官方剩余时限轮询契约改为至少读取一次非终态，保留超时/单次提交/无结果断言，18项合约及上述最终全量通过。未为此修改生产超时或重试。
- 本轮取消回归：先复现正常server_close后cancel报连接不可用；修复后会话控制/回收/附件38项通过9.722秒，并发/交接/网页启动/打包46项通过21.275秒；mypy31源文件通过。包内新入口用既有Python为已结束页面取消两次，随后serve --review返回HTTP200及开启初值，取消退出0，全程无job或云调用。日志位于.runtime/cancel-update-20261201-*。
- 12月1日本轮：test_initial_audio 9项通过3.760秒；定向Edge测试1项通过，验证预选、预览刷新及关闭后的最终任务设置；Skill格式、25份文档193个链接通过。未改Python/前端实现与UML关系，沿用既有serve --review协议。截图没有实际启动命令和包版本，不能据此确定用户机器漏传参数还是使用旧包。
- 本次账号恢复实现后Python完整609项通过187.562秒（.runtime/auth-recovery-20261130-python-full.log），无跳过；后续仅精简结果解析错误文字，转写/交付63项通过19.193秒。mypy36源文件通过。前端未改，沿用此前78项、Vue类型/构建与5项Edge结果。
- Edge5项通过70.531秒，覆盖回听预选、用户关闭、预览刷新及最终关闭任务；日志.runtime/initial-review-20261130-browser.log。相关8张UML及双语README两主题渲染通过，文档链接/Skill格式/差异检查通过。
- 本机真实官方登录后，同一账号模式凭据、公开6.228秒样例：BL2.10.1强制北京DashScope、2.14.0相同端点、2.14.0使用保存Profile端点三次均成功；另经MemoFlow完整转写返回JSON_READY/COMPLETE、三格式READY。
- 诊断阶段，隔离的合成无效Key在本地被识别为已配置，但真实请求返回401/InvalidApiKey，未生成结果。该证据定位到凭据失效；随后按用户要求实现上文的单次自动恢复，端点和预检保持。证据.runtime/auth-endpoint-20261130/；真实凭据只在忽略的测试工作区，不入Git/ZIP。
- 真实自动恢复在独立测试Profile使用无效合成Key触发401，随后用户在系统浏览器完成官方授权；原transcribe自动续转为JSON_READY/COMPLETE，只有一个job，首次401记录保持，无需聊天回复或再次命令。复用已安装Node/BL二进制，正常测试工作区凭据未改；证据.runtime/auth-recovery-live-20261130/.asr-transcription/diagnostic-summary.json。
- 两包源码/README逐字、CRC、固定文件集与运行时SHA通过；包内bootstrap复用、doctor、serve --review描述、HTTP200、取消/退出0通过。最后只删去结果解析器中误导性的“未重新转写”尾句，重打包并核对；当前摘要见ACCEPTANCE与.runtime/auth-recovery-20261130-packages-final.json。

## 交付及未闭环

待发布包为dist/release-v0.1.7/asr-transcription.zip与asr-transcription-lite.zip，已作为草稿附件上传。两包源码/README字节、CRC、固定清单与运行时摘要已核对；包内bootstrap复用、doctor、网页版本0.1.7/HTTP200、回听预选及取消退出通过。草稿ID464555506，发布回执.runtime/v0.1.7-draft-receipt.json，包摘要见.runtime/v0.1.7-package-check.json与ACCEPTANCE。此前候选目录为先前批次。开发文档/图/测试/数据均排除；用户已安装副本保持，既有v0.1.0至v0.1.6和附件均保留。后续若获正式发布授权，复用此草稿及附件；本轮不发布标签或切换latest。

新版本当前转写流程会自动恢复上述401；旧机仍需安装本候选并验证，当前实测不等于已在该机执行。此前浏览器打不开的分享隐藏了工具结果，具体权限/网络根因未定。真实测试仅用官方公开短音频，不构成长录音准确率或Office逐页视觉验收。现行问题见ISSUES，历史证据保留ACCEPTANCE/DEVLOG。
