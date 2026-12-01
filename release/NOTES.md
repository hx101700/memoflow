中文 | [English](https://github.com/hx101700/memoflow/blob/v0.1.7/release/NOTES.en.md)

# MemoFlow v0.1.7

本次更新让转写、回听校对和版本更新衔接得更顺畅。你可以在对话中直接提出校验要求；账号模式的模型凭据失效时，完成重新授权后，原任务会自动继续。

### 更新内容

- **同步百炼 CLI 2.14.0**：更新官方 CLI 及依赖，继续使用 Qwen-Audio-3.1-ASR-Flash-Filetrans 转写录音。
- **提前开启回听校对**：在对话中说“转写并且需要校验”，打开配置页时就会预先开启“转写后回听校对”，也可以在页面中调整。
- **完善回听稿管理**：每份转写结果对应一份持续保存的校对稿，再次打开即可接着修改。导出文件按录音名和任务编号区分，方便将不同录音的校验稿保存到同一文件夹。
- **账号授权恢复后自动续转**：账号模式首次识别被明确判定为模型凭据无效时，自动打开官方授权页面。完成授权后，同一任务自动再次提交一次，无需重新填写或再次发送转写请求。
- **理顺取消与更新流程**：旧配置页服务已经结束时，可正常完成收尾并继续更新；使用新 ZIP 更新后，继续处理原先的录音和回听要求。
- **修复 Windows 中文路径问题**：解决部分命令行编码环境下，中文路径导致工具回执乱码或 JSON 解析失败的问题。
- **修正本机测试端口选择**：百炼 CLI 合约测试避开 Fetch 限制的端口，解决系统分配端口触发 `bad port`、导致测试失败的问题。
- 修复 bug 并优化使用体验。

### 下载

| 安装包 | 说明 |
| --- | --- |
| **完整包（首次安装推荐手动下载该发行包） · [asr-transcription.zip](https://github.com/hx101700/memoflow/releases/download/v0.1.7/asr-transcription.zip)** | 附带 Python、Node.js 和配套 npm，用于首次安装时准备基础运行环境。 |
| **轻量包（更新时使用，由 Codex 自动下载） · [asr-transcription-lite.zip](https://github.com/hx101700/memoflow/releases/download/v0.1.7/asr-transcription-lite.zip)** | 复用已安装的 Python、Node.js 和 npm，适合后续更新。 |

### 安装与更新

首次安装，或从 [v0.1.0](https://github.com/hx101700/memoflow/releases/tag/v0.1.0)、[v0.1.1](https://github.com/hx101700/memoflow/releases/tag/v0.1.1) 升级，请将新版 ZIP 交给 Codex，按 [README「安装」一节](https://github.com/hx101700/memoflow/blob/v0.1.7/README.md#安装)完成安装或更新。

已安装 [v0.1.2](https://github.com/hx101700/memoflow/releases/tag/v0.1.2) 以及高于此版本的用户，可告诉 Codex“检查并更新语音转写 Skill”，通过自动更新升级到 v0.1.7（即当前版本），后续的正式版本也可通过该方式获取。

也支持旧版手动更新：将新版本的 ZIP 和[「安装」一节](https://github.com/hx101700/memoflow/blob/v0.1.7/README.md#安装)中的完整请求一起发给 Codex，即可完成更新。

升级沿用原工作目录，保留已有运行时、凭据、任务和转写结果。Codex 会将百炼 CLI 依赖准备为本版要求的 2.14.0。

在国内网络环境下使用时，建议为更新操作配置可稳定访问 GitHub 的网络连接，以便顺利检查和下载更新。

遇到问题，欢迎通过 [Issues](https://github.com/hx101700/memoflow/issues) 反馈。如果 MemoFlow 对你有帮助，欢迎给项目点个 [Star](https://github.com/hx101700/memoflow)。
