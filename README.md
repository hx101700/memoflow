# MemoFlow

中文 | [English](README.en.md)

> MemoFlow 是一套面向 Codex 的交互式语音转写与自学习纪要生成 Skill。

[![Latest release](https://img.shields.io/github/v/release/hx101700/memoflow?display_name=tag&sort=semver)](https://github.com/hx101700/memoflow/releases/latest) [![License](https://img.shields.io/github/license/hx101700/memoflow)](LICENSE) [![Windows](https://img.shields.io/badge/Windows-10%2F11%20x64-0078D4)](https://github.com/hx101700/memoflow/releases/latest)

> **平台说明：当前版本仅支持 Windows 10/11 x64。**

MemoFlow 是一套面向会议转写、内容生产与通话分析等场景的交互式语音转写与自学习纪要生成 Skill。用户提供录制好的音频，按需开启功能并确认设置后，即可交由 Codex 调用阿里云百炼的 ASR 模型，生成 Word、Excel、Markdown 三种格式的校对稿。后续，MemoFlow 将借助 LLM，从用户的校对稿、反馈和已有的带格式纪要文档中持续学习，生成符合用户习惯、排版规整、可直接交付的新纪要。

![在 Codex 中提交录音并要求回听校对，MemoFlow 配置页已带入录音并开启回听（示意图）](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/codex-workflow.png)

## 具体介绍

很多录音工具只能给出一段未经整理的文字。用户还要反复回听，修正人名和专业术语，区分说话人，再把内容复制到自己的文档模板中。录音越长、参与者越多、格式要求越明确，这个过程越耗时，也越容易丢失上下文。

MemoFlow 先把“听清、识准、交付校对稿”做好，再逐步学习用户的重点、表达方式和文档格式。用户在交互式网页中确认设置，Codex 负责组织环境、认证、调用和文件交付，阿里云百炼负责语音识别。这样不需要手动拼接命令，也不需要把完整转写内容反复放进对话中，可以节省上下文并提高工作效率。

Codex 擅长理解上下文、组织多步任务和继续处理文件，但语音识别不是它的核心能力。在常见的语音工作流中，Codex 可以调用 [Whisper](https://github.com/openai/whisper) 等通用多语种识别模型；Whisper 在不同语言上的表现存在差异，中文方言、人名、产品术语、说话人区分和上下文理解仍可能需要较多人工校对。

MemoFlow 选择阿里云百炼的 [Qwen-Audio-3.1-ASR-Flash-Filetrans](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-filetrans) 作为语音识别引擎。根据阿里云官方模型说明，它面向会议转写、内容生产和通话分析等场景，支持多语种与多地区中文方言，并提供高精度转写、热词与上下文增强、说话人分离、标点预测和文本规范化能力，适合长音频非实时转写。Qwen 负责识别语音，Codex 负责把网页交互、认证、任务执行和结果交付串起来。两者结合，集中处理语音听不清、术语识别不准、多人内容难整理和结果难继续加工的问题。

后续的个性化纪要生成也会依托 Codex 的上下文理解和任务编排能力：它读取转写稿、格式范例、重点要求和用户反馈，逐步学习用户的表达与排版方式，再生成指定格式的纪要。

当前项目主要由以下两个 Skill 组成：

| Skill | 能力 | 状态 |
| --- | --- | --- |
| `asr-transcription` | 用户在交互式网页中选择录音，设置识别语言、说话人区分、热词、上下文和保存位置；Codex 接收用户确认后调用阿里云百炼完成长音频非实时转写，保留原始 JSON，并生成带时间戳、可区分说话人的 Word、Excel、Markdown 校对稿。 | **已完成** |
| 个性化纪要生成 | 以用户校对后的转写稿为基础，结合重点要求和已有的带格式纪要文档，学习内容结构、信息取舍、表达方式与排版习惯，生成符合指定格式的新纪要；将用户确认的修改和反馈用于后续生成，持续完善个性化输出。 | **开发中** |

```mermaid
---
config:
  flowchart:
    curve: basis
    nodeSpacing: 28
    rankSpacing: 26
---
flowchart TD
    A("用户提供录音") --> B("Codex 启动<br/>asr-transcription Skill")
    B --> C("网页配置与预览")
    C --> D("用户确认并反馈给 Codex")
    D -->|未开启回听| E("获得原始结果与校对稿")
    E --> F("用户提出重点<br/>和格式要求")
    D -. "开启回听" .-> R("回听校对")
    R --> E
    G("已有带格式的<br/>参考文档") --> H("个性化纪要生成 Skill<br/>【开发中】")
    F --> H
    H --> I("获得符合用户习惯的<br/>指定格式纪要")
    I -. "持续反馈" .-> H

    classDef default fill:transparent,stroke:#8b949e,stroke-width:1px,filter:none;
    classDef active fill:#0969da,stroke:#0969da,color:#ffffff;
    classDef planned stroke:#0969da,stroke-dasharray:5 4;
    class B active;
    class H planned;
```

## 安装

使用前请准备[阿里云账号](https://help.aliyun.com/zh/account/step-1-register-an-alibaba-cloud-account)，并按[百炼官方指引](https://help.aliyun.com/zh/model-studio/first-api-call-to-qwen)完成服务准备。

1. 首次安装请下载[完整版 asr-transcription.zip](https://github.com/hx101700/memoflow/releases/latest)，已附带 Python、Node.js 和配套 npm。
2. 把 ZIP 和下面这句话一起发给 Codex：

   ```text
   请将这个新的ZIP 安装为 asr-transcription Skill，阅读其中的SKILL.md，并按说明在当前任务文件夹准备运行环境，已安装则更新。
   ```

![Codex 完成 Skill 安装和运行环境准备](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/codex-installation.png)

## 更新

使用 [v0.1.0](https://github.com/hx101700/memoflow/releases/tag/v0.1.0) 或 [v0.1.1](https://github.com/hx101700/memoflow/releases/tag/v0.1.1) 时，先将新版 ZIP 交给 Codex，按上面的安装请求更新。从 v0.1.2 起提供自动更新入口；安装后可通过 Codex 获取后续更高的正式版本。

Codex 使用语音转写 Skill 前会检查正式版本，每天最多自动检查一次。有新版时，Codex 会自动下载轻量包（lite），复用已有的 Python、Node.js 和 npm，更新 Skill 及所需依赖。需要额外检查时，告诉 Codex：

   ```text
   检查并更新语音转写 Skill。
   ```

更新会保留工作目录中的凭据、任务和结果。升级百炼 CLI 时，先安装并核验新版，再替换可识别的完整旧版。若提示安装需要修复，请按[错误说明](https://github.com/hx101700/memoflow/blob/master/skills/asr-transcription/references/errors.md)处理。

成功更新后，Codex 会简述该版本的变化并继续原任务。工具会清理旧版依赖下载缓存，保留当前版本可复用的缓存。手动更新时，将新 ZIP 和[安装请求](#安装)一起发给 Codex。

## 使用

安装完成后，告诉 Codex：

   ```text
   帮我转写这段录音。
   ```

Codex 会打开本机配置网页。选好录音和识别设置，点击“确认并预览”。核对后点击“复制给 Codex”，将完整确认消息发回原对话。确认码只对应当前预览，返回修改后请重新复制。

使用百炼账号时，如果出现官方授权页，在浏览器完成授权后原任务会继续，无需再回复“已完成”。百炼 CLI 会复用当前工作目录已保存的模型 API Key。若尚未配置，CLI 会在你确认转写后自动创建并保存一个普通 API Key。你也可以选择“使用指定 API Key”，填写自己的北京地域密钥。

账号模式下，若首次识别返回 `401 InvalidApiKey`，MemoFlow 会打开官方授权页。完成授权后，同一任务会自动再提交一次。网页指定的 API Key 由你自行管理。

如果在打开页面前已告诉 Codex 需要回听校对，页面会预先勾选对应选项。

在配置页开启“转写后回听校对”，转写完成后先打开回听页，逐句修改文字和说话人，再选择目录生成三格式校验稿；未开启时自动生成三格式原稿。也可以在转写完成后告诉 Codex：

```text
我需要回听校对。
```

<details>
<summary>转写配置页（示意图）</summary>

![MemoFlow 完整配置页：录音、转写设置、热词、上下文、保存位置和认证方式](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/transcription-page.png)

</details>

<details>
<summary>预览确认页（示意图）</summary>

![核对录音和设置，复制确认消息给 Codex](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/transcription-preview.png)

</details>

<details>
<summary>交接结束页（示意图）</summary>

![交接结束页面显示转写任务编号和保存位置](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/transcription-handoff.png)

</details>

<details>
<summary>回听校对页（示意图）</summary>

![MemoFlow 回听校对：逐句回听、修改正文、区分改动与播放位置，并导出校验稿](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/transcription-review.png)

播放时，当前句以蓝色高亮，说话人姓名加粗。改过的句子以绿色标出，修改自动保存。你可以重置单句或跳到下一处修改。校对后选择目录导出 Word、Excel 和 Markdown 校验稿。若部分格式失败，页面会列出对应格式和原因。

</details>

示意图使用演示数据。

## 帮助与参与

- [使用指南](https://github.com/hx101700/memoflow/blob/master/skills/asr-transcription/references/usage.md)：安装、认证、网页操作和升级。
- [错误说明](https://github.com/hx101700/memoflow/blob/master/skills/asr-transcription/references/errors.md)：登录、安装、会话和转写问题。
- [提交问题](https://github.com/hx101700/memoflow/issues)：请附操作系统、安装包、复现步骤和脱敏错误。
- [功能讨论](https://github.com/hx101700/memoflow/discussions)：分享使用场景、输出格式和第二阶段需求。
- [支持说明](https://github.com/hx101700/memoflow/blob/master/SUPPORT.md)：选择 Issue、Discussion 或文档入口。
- [贡献指南](https://github.com/hx101700/memoflow/blob/master/CONTRIBUTING.md)：提交代码、文档和示例前请先阅读。

提交反馈或截图前，请隐去 API Key、登录链接、录音原文和私人路径。

## 相关链接

| 资源 | 链接 |
| --- | --- |
| 阿里云百炼 | [控制台](https://bailian.console.aliyun.com/) · [官方文档](https://help.aliyun.com/zh/model-studio/) |
| 百炼 CLI | [官方主页](https://bailian.console.aliyun.com/cli) · [GitHub](https://github.com/modelstudioai/cli) |
| Qwen-Audio 3.1 | [模型说明](https://help.aliyun.com/zh/model-studio/asr-model) |
| 识别精度增强 | [热词与上下文说明](https://help.aliyun.com/zh/model-studio/improve-asr-accuracy) |
| MemoFlow | [Release](https://github.com/hx101700/memoflow/releases/latest) · [开发文档](https://github.com/hx101700/memoflow/blob/master/doc/README.md) |

本项目采用 [Apache-2.0](LICENSE) 许可证。
