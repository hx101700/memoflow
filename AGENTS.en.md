# MemoFlow development rules

[中文](AGENTS.md) | English

This file governs source maintenance. Runtime guidance lives in [SKILL.md](skills/asr-transcription/SKILL.md); the current development checkpoint is in [doc/STATUS.md](doc/STATUS.md).

## Resume development

1. Read this file, the [documentation index](doc/README.md), and STATUS to establish the current objective, unfinished work, and authorization scope.
2. Check the branch, `git status`, relevant diff, and recent commits. Treat existing working-tree changes as user-owned.
3. Read the implementation, tests, [development guide](doc/DEVELOPMENT.md), and evidence relevant to the task. Historical test counts do not validate current changes.
4. Before interruption or compaction, record the objective, completed changes, unverified work, next step, and necessary non-sensitive paths in STATUS. Include reproducible commands and prerequisites rather than only “tests passed.”

Source, configuration, and observed behavior take precedence over prose. Correct conflicting documentation; do not reconstruct reasons from conversation memory. STATUS contains one current checkpoint; DEVLOG and ACCEPTANCE preserve facts from their recorded dates.

## Product and business boundaries

- Stage one delivers one `asr-transcription` Skill: configure and preview a single recorded audio file locally, let Codex call Bailian CLI (BL), and deliver original JSON plus Word, Excel, and Markdown transcript drafts. Personalized minutes and feedback-based learning are planned for a later stage.
- Support Windows 10/11 x64 with private Python, Node.js, and npm in the workspace. Initial installation uses the full package; normal updates use the lite package and reuse runtimes. Versions and sources come from `scripts/runtimes.json`, dependency locks, and source constants.
- Use `qwen-audio-3.1-asr-flash-filetrans`, Beijing, and temporary OSS. Hotwords and context can be combined; speaker diarization starts enabled. When multichannel audio needs mixing, show the requirement before creating a mono FLAC copy and preserve the original.
- BL owns authentication, browser authorization, upload, submission, polling, and original JSON writing. Python owns local interaction, media preparation, result parsing, and document generation. Check the pinned official implementation before changing this boundary and reuse its capabilities directly.
- Account mode can reuse a saved model key or a China site Console session for Beijing. Only an authorized recognition request may let BL create a missing model key. Pin the Beijing endpoint in the workspace's default BL profile as needed. A user-specified key uses a separate environment variable and an explicit Beijing endpoint. Installation, updates, diagnostics, preview, and review never create cloud keys.
- The transcription form has editing and preview steps. Handoff to an immutable `job_id` requires the user to send the current preview code `session_id.validation_id`. Returning to editing invalidates the previous code. Cancellation uses the known active page ID: cancel, obtain the result, and wait for the original server to exit. Editing cancellation does not cancel a cloud task.
- Each job retains one execution reservation. Only when the first recognition in console mode returns both HTTP 401 and `InvalidApiKey` may the original transcribe process restore official authorization and invoke recognition once more. Reuse the job ID, configuration, and prepared audio, and preserve the first error. The user only completes browser authorization; no extra confirmation or new job is needed. Stop on recovery failure, cancellation, another recognition failure, or a record save failure. Other errors are not retried, and the specified `.env` Key is not changed automatically. Repeated transcribe calls only read existing records.
- Wait for the original login and transcription processes. After authorization succeeds, continue the confirmed job directly and deliver from the current receipt. CLI fields `delivery` and `documents_ready` describe that export only; they are not persistent job state.
- Human review is a local operation on a completed job. Each `job_id` has one persistent local review draft; the page is a temporary editing window. When review is enabled, open it after saving the successful JSON and let the user export the three formats after reviewing. Otherwise, deliver the original documents automatically; users can still find the job later by recording name or time. Exporting, cancelling a selection, making no edits, or closing the page does not delete the draft or invoke ASR again.
- An explicit request for review before opening the page preselects the option. Users can change it; the confirmed form determines the final setting.
- Use `export` only when the user explicitly requests the original, unreviewed transcript. Export reviewed or latest text, and unspecified re-export requests, through the same job's review page; keep an active page in use. Without edits, the original JSON provides the baseline. Let the review entry validate and report damaged drafts; do not route by revision or silently fall back to the original.
- The user selects a directory for each reviewed export. Use the recording name and full `job_id` to distinguish jobs: `recording-name-reviewed-JOB_ID`. Exporting the same job to the same directory replaces its reviewed files; cancelling the selection exports nothing. Remove the recording extension and keep at most 80 characters of its name before adding the suffix and job ID; preserve the complete name in the document title.
- Original and reviewed documents in all three formats belong to the user after export. Users may rename, move, or edit them; MemoFlow no longer tracks the files or their export status. Retain audio references and necessary playback copies, original JSON, the review draft, and necessary ASR job records. Do not automatically delete or migrate existing export records or files.
- Read the original audio and parse Excel in memory. Validate hotwords and context on Confirm and preview. Language changes preserve inputs and diagnostics; disabling an enhancement clears that section, while credentials remain independent.

[DEVELOPMENT](doc/DEVELOPMENT.md) owns protocol details and design reasons; Skill references own operational and recovery procedures. Keep business constraints here without repeating the full workflow.

## Code and comments

- Keep the Skill focused on outcomes, authorization boundaries, necessary tools and how to use their results. Let the model interpret context, resolve references and choose its wording. Rely on tool receipts for verifiable facts and load installation or recovery details as needed.
- Keep the lightweight entry → application → utils structure. Entries dispatch commands, use cases organize order and state, and utilities perform independent I/O. Rules perform no I/O; utilities do not import use cases. Shared contracts live in `models.py` and frontend `types.ts`.
- A new check, state, abstraction, or dependency needs a current requirement and consumer. Reuse existing functions and public third-party capabilities. Avoid compatibility layers, generic frameworks, or retries for theoretical scenarios.
- Give Python explicit types. Use Vue 3, TypeScript, and Element Plus on the frontend, preferring public component props and default interaction. Style customization needs a concrete product requirement.
- Every named function or method gets a concise Chinese responsibility statement describing its action and result: Python docstrings and TypeScript function comments. Additional comments explain constraints, reasons, or non-obvious behavior instead of repeating code or narrating edits.
- Use consistent domain terms: editing session, transcription job, preview, handoff, transcription, transcript draft, and minutes. Distinguish `session_id` from `job_id`, and persistent execution status from the result of an individual export. Optional fields must genuinely allow absence.
- Use argument arrays and `shell=False`. Pass hotword JSON and context as individual values and treat file content as data.
- Keep changes focused. Avoid incidental full-file formatting, architectural rewrites, or component replacements. When removing unused code, check its types, tests, documentation, and distribution list.

## Files and permissions

- Modify only this repository and explicitly approved locations. Preserve existing changes, original recordings, and user outputs. Source maintenance does not automatically replace an installed Skill.
- Separate Skill resources from user workspaces. Business commands read Skill resources; environments, credentials, temporary files, jobs, and outputs belong in the workspace. Managed updater replacement and state files are explicit exceptions.
- The page saves API Keys to the workspace's fixed `.env`; execution reads them there. Keys, tokens, signed URLs, real recordings, transcript text, and runtime logs stay out of Git, release packages, and chat.
- Windows installation, login, and native dialogs require normal network/interactive-desktop permissions. Console-mode transcribe may restore login within its process, so use those permissions from its first invocation too. Use the tool permission mechanism and report actual restrictions. Keep global environments unchanged, avoid enumerating or terminating unrelated processes, and keep cleanup within its defined scope.

## Bailian CLI upgrades

- For every upgrade, record the complete official Release/CHANGELOG changes between the currently pinned version and the target, including intermediate releases and features outside the current ASR workflow. Pin the source versions and commits.
- For each change, explain its effect on MemoFlow, the related functionality, and the decision: direct impact, replacement for an existing implementation, candidate for a later capability, currently no impact, or unresolved. Give reasons for no impact rather than omitting unused features from the record.
- When a change affects current code, dependencies, parameters, authentication, output, or execution, inspect local callers and the relevant upstream source. Prefer new native capabilities, check for redundant implementations or obsolete patches that can be removed, and verify according to the actual impact. Reuse established conclusions without repeating reviews or tests when there is no relevant new change or evidence.
- Keep the complete record in [BL_COMPATIBILITY](doc/BL_COMPATIBILITY.md): upstream changes, impact assessments, decisions and evidence, necessary code adjustments, and verification scope. STATUS, DEVLOG, and Release notes reference the appropriate summaries; historical records retain the facts established at the time.

## Changes and verification

- Read callers and callees; establish the trigger and impact before fixing a problem. Use the smallest reliable verification and relevant regression checks. Search locates code; complete implementation and behavior support conclusions.
- Commands and environment prerequisites live in [Development and verification](doc/DEVELOPMENT.md#开发与验证). Local fixtures do not establish real user authorization or cloud recognition acceptance. Record unverified scope explicitly.
- Update STATUS for current state; append important decisions to DEVLOG and actual checks to ACCEPTANCE; keep unresolved issues in ISSUES. Maintain user operations in `references/usage.md`, recovery in `references/errors.md`, and external specifications/evidence in `references/model.md`.
- Update affected UML sources and images when calls, objects, or states change. Use the tracked renderer and shared theme. Draw function modules as lifelines and real objects as classes; notes should support understanding the relationships.
- Keep Chinese/English README and AGENTS equivalent. Preserve the user's product narrative and existing screenshots; label illustrative images. Current guidance excludes replaced implementations, while historical records retain their original facts.

## Git and releases

- Develop on `dev`; accepted milestones enter `master`. Commits, pushes, merges, releases, and replacement of tags/assets need explicit intent. A completed publication authorization does not authorize new work. Stage exact paths and stop after two network push failures.
- Increment the project version only for an accepted release, using root `package.json` as the authority; synchronize locks, the tag, and Release notes. Preserve prior tags/assets in normal releases. Reissuing the same version needs explicit authorization and a clear manual-update boundary.
- `scripts/build_zip.py` owns the fixed distribution list. Both packages use the same runtime code and latest repository READMEs. The full package includes official runtime archives; the lite package serves updates. Exclude AGENTS, development docs, UML, tests, installed environments, and user data.
- Build frontend source in `frontend/` into the Skill's `scripts/asr_runtime/static/`. Update generated assets through that build. Add new runtime files to the distribution list and maintain dependency locks with their package managers.
- Follow the [Release conventions](release/NEXT.en.md): describe observable user benefits, downloads, and exact installation/update version boundaries. Keep installation tutorials, validation records, and digests in their respective documentation.
