[中文](https://github.com/hx101700/memoflow/blob/v0.1.7/release/NOTES.md) | English

# MemoFlow v0.1.7

This release improves the transition between transcription, review, and updates. Request review directly in chat. If the model credential used by account mode is rejected as invalid, complete authorization again and the original job will continue automatically.

### What's changed

- **Bailian CLI 2.14.0**: updates the official CLI and its dependencies while continuing to use Qwen-Audio-3.1-ASR-Flash-Filetrans.
- **Enable review in advance**: say “Transcribe this recording and enable review” in chat to have “Listen and review after transcription” selected when the configuration page opens. You can still change it on the page.
- **Persistent review drafts**: each transcription result has one saved review draft that you can reopen and continue editing. Exported filenames include the recording name and job ID, so reviewed documents from different recordings can share a folder.
- **Resume after account authorization**: if the first recognition attempt in account mode is explicitly rejected because its model credential is invalid, the official authorization page opens automatically. After authorization, the same job is submitted once more, without filling in the form or requesting transcription again.
- **Smoother cancellation and updates**: an editing service that has already ended can be closed out so updates can proceed. After a ZIP update, Codex continues with your original recording and review request.
- **Windows Chinese path fix**: resolves garbled tool responses and JSON parsing failures caused by Chinese paths in some command-line encoding environments.
- **Local test port selection fix**: Bailian CLI contract tests avoid Fetch-blocked ports, resolving test failures when a system-assigned port triggers `bad port`.
- Bug fixes and usability improvements.

### Downloads

| Package | Description |
| --- | --- |
| **Full package (recommended manual download for first-time installation) · [asr-transcription.zip](https://github.com/hx101700/memoflow/releases/download/v0.1.7/asr-transcription.zip)** | Includes Python, Node.js, and the accompanying npm to prepare the initial runtime environment. |
| **Lite package (for updates, downloaded automatically by Codex) · [asr-transcription-lite.zip](https://github.com/hx101700/memoflow/releases/download/v0.1.7/asr-transcription-lite.zip)** | Reuses installed Python, Node.js, and npm for subsequent updates. |

### Installation and updates

For a first-time installation or an upgrade from [v0.1.0](https://github.com/hx101700/memoflow/releases/tag/v0.1.0) or [v0.1.1](https://github.com/hx101700/memoflow/releases/tag/v0.1.1), give the new ZIP to Codex and follow the [Install section in the README](https://github.com/hx101700/memoflow/blob/v0.1.7/README.en.md#install).

If you have [v0.1.2](https://github.com/hx101700/memoflow/releases/tag/v0.1.2) or a later version installed, tell Codex “Check for updates to the asr-transcription Skill and update it if needed” to upgrade to v0.1.7 (this release). Future stable releases are available through the same command.

Manual updates are also supported: send the new ZIP to Codex together with the complete request in the [Install section](https://github.com/hx101700/memoflow/blob/v0.1.7/README.en.md#install).

Updates reuse your working folder and preserve its runtimes, credentials, jobs, and transcription results. Codex prepares Bailian CLI 2.14.0 as required by this release.

When updating from a network in mainland China, use a connection that can reliably reach GitHub so version checks and downloads can complete.

If you encounter a problem, please report it through [Issues](https://github.com/hx101700/memoflow/issues). If MemoFlow helps you, consider giving the project a [star](https://github.com/hx101700/memoflow).
