[中文](https://github.com/hx101700/memoflow/blob/v0.1.8/release/NOTES.md) | English

# MemoFlow v0.1.8

### What's new

#### Transcription and updates

- **Updated to Bailian CLI v2.28.0** with support for the new sign-in and credential management flow.
- **Transcription continues after first-time sign-in.** Once you authorize Model Studio in your browser, Codex continues processing the recording you confirmed without waiting for a reply in chat.
- **Each confirmation message is tied to one preview.** Changing the recording or settings invalidates the previous message to prevent submitting the wrong recording or settings.
- **Smoother upgrades for existing workspaces.** MemoFlow installs and verifies the new version of Bailian CLI before replacing the old one.

#### Design and usability improvements for transcription and review

- **Easier hotword editing.** The hotword column is wider, and typing is more responsive in large lists. Invalid cells are highlighted in red with an explanation on the same row.
- **Easier navigation during review.** The seek bar spans the full player. If a document fails to export, the page shows which format was affected and why.
- **Easier speaker identification.** The current speaker’s name appears in bold during playback. Long names expand automatically when you play or edit a sentence.

#### Performance improvements

- **Faster startup.** The transcription page skips unnecessary reads of past jobs, reducing wait times in workspaces with a long history.
- **Faster job lookup.** Give Codex a full job ID to go straight to the matching job.
- **Smoother review of long transcripts.** Playback requires fewer updates to the displayed text. Autosaving edits and reopening a review page are also faster.
- **Less setup before transcription.** Account checks, sign-in, and transcription reuse the local environment already in place.

#### Fixes and diagnostics

- Fixed an issue where certain hotwords could interfere with authentication error detection and prevent automatic reauthorization.
- Fixed garbled or unreadable Chinese update messages in some Windows environments.
- Fixed incorrect sentence highlighting when timestamps from different audio channels overlap or appear out of order.
- Fixed an issue where a brief connection interruption could prevent further edits after you selected Back to editing.
- Fixed an issue where the installer incorrectly identified an older version of Bailian CLI as an incomplete installation.
- Fixed incorrect cancellation confirmations and stale connection records that could prevent closing a session after the review service stopped.
- Improved job diagnostics so Codex can check the selected recording, review settings, and authentication method when troubleshooting.
- Bug fixes and usability improvements.

### Downloads

| Package | Description |
| --- | --- |
| **Full package (recommended manual download for first-time installation) · [asr-transcription.zip](https://github.com/hx101700/memoflow/releases/download/v0.1.8/asr-transcription.zip)** | Includes Python, Node.js, and the accompanying npm to prepare the initial runtime environment. |
| **Lite package (for updates, downloaded automatically by Codex) · [asr-transcription-lite.zip](https://github.com/hx101700/memoflow/releases/download/v0.1.8/asr-transcription-lite.zip)** | Reuses installed Python, Node.js, and npm for subsequent updates. |

### Installation and updates

For a first-time installation or an upgrade from [v0.1.0](https://github.com/hx101700/memoflow/releases/tag/v0.1.0) or [v0.1.1](https://github.com/hx101700/memoflow/releases/tag/v0.1.1), give the new ZIP to Codex and follow the [Install section in the README](https://github.com/hx101700/memoflow/blob/v0.1.8/README.en.md#install).

If you have [v0.1.2](https://github.com/hx101700/memoflow/releases/tag/v0.1.2) or a later version installed, tell Codex “Check for updates to the asr-transcription Skill and update it if needed” to upgrade to v0.1.8 (this release). Future stable releases are available through the same command.

To update manually, send the new ZIP to Codex together with the complete request in the [Install section](https://github.com/hx101700/memoflow/blob/v0.1.8/README.en.md#install).

Updates reuse your working folder and preserve its runtimes, credentials, jobs, and transcription results.

When updating from a network in mainland China, use a connection that can reliably reach GitHub so version checks and downloads can complete.

If you encounter a problem, please report it through [Issues](https://github.com/hx101700/memoflow/issues). If MemoFlow helps you, consider giving the project a [star](https://github.com/hx101700/memoflow).
