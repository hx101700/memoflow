# MemoFlow

[中文](README.md) | English

> MemoFlow is a set of Codex Skills for interactive recording transcription and self-learning minutes generation.

[![Latest release](https://img.shields.io/github/v/release/hx101700/memoflow?display_name=tag&sort=semver)](https://github.com/hx101700/memoflow/releases/latest) [![License](https://img.shields.io/github/license/hx101700/memoflow)](LICENSE) [![Windows](https://img.shields.io/badge/Windows-10%2F11%20x64-0078D4)](https://github.com/hx101700/memoflow/releases/latest)

> **Platform: the current version supports Windows 10/11 x64 only.**

MemoFlow is a set of Skills for interactive recording transcription and self-learning minutes generation, designed for meeting transcription, content production, and call analysis. You provide a recording, choose the options you need, and hand the confirmed settings to Codex. The Skill calls Alibaba Cloud Model Studio's ASR service and produces transcript drafts in Word, Excel, and Markdown. Later, MemoFlow will learn from reviewed transcripts, feedback, and formatted reference minutes to generate polished minutes that follow your working style.

![Example of a request in Codex to transcribe and review a recording, with the recording selected and review enabled in MemoFlow](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/codex-workflow.en.png)

## About MemoFlow

Many recording tools provide unstructured text, leaving users to replay the audio, correct names and technical terms, identify speakers, and copy the result into their own document templates. Longer recordings, more speakers, and specific formatting requirements make this work slower and increase the chance of losing context.

MemoFlow first focuses on clear recognition and the delivery of transcript drafts, then aims to learn users' priorities, wording, and document formats. Users review settings in an interactive page; Codex prepares the environment, manages authentication, runs the task, and delivers the files, while Alibaba Cloud Model Studio handles speech recognition. Users can avoid assembling commands by hand and repeatedly adding full transcripts to the conversation, saving context and time.

Codex can understand context, organize multi-step tasks, and continue working with files. A transcription workflow can call a general multilingual model such as [Whisper](https://github.com/openai/whisper), whose performance varies across languages. Chinese dialects, names, product terminology, speaker identification, and context can still require substantial manual review.

MemoFlow uses [Qwen-Audio-3.1-ASR-Flash-Filetrans](https://help.aliyun.com/en/model-studio/qwen-audio-3-1-asr-flash-filetrans) for speech recognition. Alibaba Cloud describes it as a model for meeting transcription, content production, and call analysis, with multilingual and Chinese dialect recognition, hotwords, context enhancement, speaker diarization, punctuation prediction, and text normalization. Qwen recognizes the recording; Codex connects the configuration page, authentication, task execution, and file delivery, making long recordings easier to review and process further.

Personalized minutes generation will also use Codex's context understanding and task orchestration. It will read reviewed transcripts, format examples, priorities, and feedback to learn the user's wording and layout, then generate minutes in the requested format.

The project is organized around two Skills:

| Skill | Capability | Status |
| --- | --- | --- |
| `asr-transcription` | Choose a recording in the interactive page, configure the language, speaker diarization, hotwords, context, and save locations, then let Codex call Model Studio for non-real-time file transcription. The workflow keeps the original JSON and creates timestamped Word, Excel, and Markdown transcript drafts with speaker labels when enabled. | **Available** |
| Personalized minutes generation | Learn structure, information priorities, wording, and layout from reviewed transcripts, focus requirements, formatted reference minutes, and user feedback, then generate minutes in the requested format. Confirmed edits and feedback will improve future output. | **In development** |

```mermaid
---
config:
  flowchart:
    curve: basis
    nodeSpacing: 28
    rankSpacing: 26
---
flowchart TD
    A("User provides a recording") --> B("Codex starts<br/>asr-transcription Skill")
    B --> C("Configure and preview<br/>in the web page")
    C --> D("User confirms and sends<br/>the message to Codex")
    D -->|Review off| E("Receive the original result<br/>and transcript drafts")
    E --> F("User adds priorities<br/>and format requirements")
    D -. "Review on" .-> R("Listen and review")
    R --> E
    G("Existing formatted<br/>reference documents") --> H("Personalized minutes Skill<br/>In development")
    F --> H
    H --> I("Minutes in the user's<br/>requested format")
    I -. "Ongoing feedback" .-> H

    classDef default fill:transparent,stroke:#8b949e,stroke-width:1px,filter:none;
    classDef active fill:#0969da,stroke:#0969da,color:#ffffff;
    classDef planned stroke:#0969da,stroke-dasharray:5 4;
    class B active;
    class H planned;
```

## Install

Before using MemoFlow, [create an Alibaba Cloud account](https://help.aliyun.com/zh/account/step-1-register-an-alibaba-cloud-account) and follow the [Model Studio setup guide](https://help.aliyun.com/en/model-studio/first-api-call-to-qwen).

1. For your first installation, download the [full package, asr-transcription.zip](https://github.com/hx101700/memoflow/releases/latest). It includes Python, Node.js, and the bundled npm.
2. Send the ZIP to Codex with:

   ```text
   Install this new ZIP as the asr-transcription Skill. Read its SKILL.md and follow the instructions to prepare the runtime environment in the current task folder. If it is already installed, update it.
   ```

![Codex completes the Skill installation and runtime setup](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/codex-installation.png)

## Update

If you use [v0.1.0](https://github.com/hx101700/memoflow/releases/tag/v0.1.0) or [v0.1.1](https://github.com/hx101700/memoflow/releases/tag/v0.1.1), first give the new ZIP to Codex with the installation request above. The automatic update entry point is available starting with v0.1.2; after installing it, Codex can obtain subsequent higher formal versions.

Before using the transcription Skill, Codex checks for the latest release, with at most one automatic check per day. When a newer version is available, Codex automatically downloads the lite package and reuses the installed Python, Node.js, and npm to update the Skill and its required dependencies. To request another check, tell Codex:

   ```text
   Check for updates to the asr-transcription Skill and update it if needed.
   ```

Updates preserve your workspace credentials, jobs, and results. When upgrading the Model Studio CLI, MemoFlow installs and verifies the new version before replacing a complete older installation it recognizes. If the tool reports that repairs are needed, follow the [troubleshooting guide](https://github.com/hx101700/memoflow/blob/master/skills/asr-transcription/references/errors.md).

After a successful update, Codex summarizes the changes and continues your original task. The tool removes obsolete dependency downloads and keeps reusable caches for the current versions. To update manually, send the new ZIP to Codex with the [installation request](#install).

## Use

After installation, tell Codex:

  ```text
  Please transcribe this recording.
  ```

Codex opens the local configuration page. Choose the recording and recognition settings, then select “Confirm and preview”. Check the preview, select “Copy for Codex”, and send the full message back to the original conversation. The confirmation code applies only to that preview. If you go back to edit, copy the new message.

If the official authorization page opens when you sign in with your Model Studio account, complete authorization in the browser. The same task continues without a follow-up message. The CLI reuses the model API key saved in your working folder. If there is no key, the CLI creates and saves a standard API key after you confirm transcription. You can also select **Use API Key** and enter your own Beijing region key.

If the first recognition attempt in account mode returns `401 InvalidApiKey`, MemoFlow opens the official authorization page. Once you authorize access, it submits the same job one more time. You manage any key you enter on the page yourself.

If you ask Codex for transcript review before it opens the page, the option is preselected.

Enable “Listen and review after transcription” to open the review page first, edit the text and speaker labels, then choose a folder to generate the three reviewed formats. With this option off, the three original formats are generated automatically. You can also tell Codex after transcription:

```text
I'd like to listen to the recording and review the transcript.
```

<details>
<summary>Transcription configuration (illustration)</summary>

![The full MemoFlow configuration page: recording, transcription settings, hotwords, context, save locations, and authentication](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/transcription-page.en.png)

</details>

<details>
<summary>Review and confirm (illustration)</summary>

![Reviewing the recording and settings before copying the confirmation message to Codex](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/transcription-preview.en.png)

</details>

<details>
<summary>After handing the task to Codex (illustration)</summary>

![The handoff page shows the transcription task ID and save locations](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/transcription-handoff.en.png)

</details>

<details>
<summary>Listen and review (illustration)</summary>

![MemoFlow transcript review: replay sentences, edit text, distinguish edits from the playback position, and export reviewed documents](https://raw.githubusercontent.com/hx101700/memoflow/master/assets/screenshots/transcription-review.en.png)

During playback the current sentence is highlighted in blue and its speaker appears in bold. Edited sentences are highlighted in green. Changes are saved automatically. You can reset a sentence or jump to the next change. After review, choose where to export your Word, Excel, and Markdown files. If a format fails, the page shows which format failed and why.

</details>

The illustrations use demo data and show the Chinese interface. The page also supports English.

## Help and contribute

- [Usage guide](https://github.com/hx101700/memoflow/blob/master/skills/asr-transcription/references/usage.md): installation, authentication, page workflow, and upgrades.
- [Troubleshooting](https://github.com/hx101700/memoflow/blob/master/skills/asr-transcription/references/errors.md): installation, login, session, and transcription issues.
- [Report a problem](https://github.com/hx101700/memoflow/issues): include your OS, package, steps, and a redacted error.
- [Discuss a use case](https://github.com/hx101700/memoflow/discussions): share workflows, formats, and stage-two needs.
- [Support](https://github.com/hx101700/memoflow/blob/master/SUPPORT.md): choose the right Issue, Discussion, or documentation entry point.
- [Contributing](https://github.com/hx101700/memoflow/blob/master/CONTRIBUTING.md): read this before changing code, docs, or examples.

Redact API keys, login URLs, transcript content, and private local paths before sharing feedback or screenshots.

## Related links

| Resource | Links |
| --- | --- |
| Alibaba Cloud Model Studio | [Console](https://bailian.console.aliyun.com/) · [Documentation](https://help.aliyun.com/en/model-studio/) |
| BL CLI | [Official site](https://bailian.console.aliyun.com/cli) · [GitHub](https://github.com/modelstudioai/cli) |
| Qwen-Audio 3.1 | [Model overview](https://help.aliyun.com/en/model-studio/asr-model) |
| Recognition accuracy | [Hotwords and context](https://help.aliyun.com/en/model-studio/improve-asr-accuracy) |
| MemoFlow | [Releases](https://github.com/hx101700/memoflow/releases/latest) · [Development docs](https://github.com/hx101700/memoflow/blob/master/doc/README.md) |

Licensed under [Apache-2.0](LICENSE).
