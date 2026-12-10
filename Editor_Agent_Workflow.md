# NeuroEdit Editor workflow

## Purpose and current status

Agent 3 converts reviewed footage and the approved story into a desktop CapCut rough cut, leaving the creator to review it and add their own voiceovers. Its instructions are in `skills/neuroedit-editor/SKILL.md`; Codex executes those instructions using local file access. The Markdown file does not run an independent service.

Status as of December 10, 2026: supervised prototype v1, creator-reviewed through the narrated S2E13 timeline in desktop CapCut 9.9. Revision 4 contains 26 picture segments, eight 1.5-second still placements and ten editable narration clips; runtime is 86.383332 seconds. The creator said the result looks good and asked to finalize this stage before captions. Final captioning, cover/export automation, another episode/version, mobile transfer and audience testing are not validated. The connected cloud plugin is available but was not the execution route used for this local timeline.

The first test required relinking. Adding media-bin metadata did not eliminate the full-project prompt. Saved file-access bookmarks matched the initially accepted media, strongly suggesting an authorization issue rather than wrong names. Active JPEGs, videos and narration were consolidated in the footage folder, but clean initial access for arbitrary new files is not proven. Treat native import/relink as a possible required creator step.

## Requirements supplied by the creator

Sources: `3NOAB_NeuroEdit_Notes.md`, especially “Previous 3NOAB videos” and “full manual process,” plus the current chat's desktop/background editing request.

| Requirement | Editor behavior |
| --- | --- |
| Editable desktop timeline | Write the local project in the background while CapCut is closed; creator opens it to review. |
| Agent 1 and 2 handoff | Use stable media IDs, reviewed facts, approved script and storyboard. |
| 9:16, short form | Fill the portrait frame thoughtfully; keep each part at most three minutes by creator preference. |
| Still-photo pacing | Default to 1.5 seconds per photo in future assemblies. Longer holds require a specific reason or creator choice. |
| Mixed narration and original sound | Preserve selected original moments, lower sound beneath narration, mute identified unwanted words/noises. |
| Creator voiceover after picture assembly | Provide room and guidance for multiple short recordings and improvisation. |
| Captions after narration | Use actual speech for caption timing; review words and placement. |
| Thumbnail branding | Season, episode and title in Bebas Neue with the creator's bold treatment; allow platform crop variants. |
| Export preferences | 2K, 60 FPS, bitrate setting 75; no AI Ultra HD, optical flow or Smart HDR. Exact units and desktop controls need verification. |
| Five posting platforms | Instagram, Facebook, YouTube, TikTok and Snapchat; do not assume one catalog track is cleared everywhere. |

The old iPhone workflow supplies creative preferences; the selected implementation now targets desktop CapCut. The three-minute limit is the creator's consistency rule here, not a claim about current platform limits.

## Proposed implementation additions

These are engineering choices proposed to make the creator's requirements practical, rather than original course requirements:

- First validate a disposable desktop project with a few labeled clips, a still, portrait framing and original-audio controls.
- Inspect the real installed project format and back up projects before writes. Keep unknown fields and creator changes intact.
- Store working files and backups in `S{season}E{episode}/editor/`; native CapCut registration may need access outside this folder.
- Maintain `edit_manifest.json` with project/version, validation state, canvas, duration, source paths/IDs, beat and strategy mappings, source and timeline ranges, framing, audio modes and unresolved issues.
- Provide `voiceover_guide.md` with beat IDs, provisional timeline ranges, approved text, original-sound pauses and recording instructions. Markers are optional if supported by the installed format.
- Provide `editor_review.md` with exact uncertain shots/audio windows and separate file checks from actual desktop review.

## Two passes

**Pass 1 — before narration:** Assemble approved pictures, selected original audio and provisional pacing. Deliver an editable rough cut and recording guide. Script timing remains an estimate. Final captions are deferred.

**Pass 2 — after narration:** Resume from the creator's saved project, split/align real recordings and picture, and balance audio. This pass is now demonstrated with a continuous Mac Voice Memos recording. Captions are a separately requested follow-up after creator acceptance of timing. The creator can perform this pass manually in CapCut or ask the Editor to help. Thumbnail and export preparation follow review; publishing is not automatic.

## S2E13 starting point

Read `examples/S2E13/footage_inventory.json`, `audio_review.md`, `script.md`, `storyboard.json`, `strategy.md` and `strategy_decisions.json`. The script wording was creator-approved; the original 118.4-second estimate is historical. For current timing use `examples/S2E13/editor/edit_manifest.json` and `voiceover_guide.md`, which reflect the actual recording and subsequent creator edits. Retain the marina focus, nature motivation, fishing-pontoon details and family prank. Respect the excluded preparation footage. Original chair explanation, “let’s go” reaction and family reaction need precise audio-boundary review. Never reintroduce the conflicting “first cast” claim.

## Evidence for the chosen approach

The creator supplied [Matt Loui's desktop demonstration](https://www.youtube.com/watch?v=3vcuIfG5o0E). Its auto-generated transcript describes creating a named CapCut project, closing the app, writing project files through Codex's local file access (approximately 0:36–2:21), and reopening to review. This establishes the demonstrated workflow, not compatibility with this Mac's installed version. No external tutorial plugin or package has been installed for the Editor.

## First acceptance test

The creator opens the disposable project and confirms that media loads, clips remain separately editable, order/trims and 9:16 framing are correct, and original-audio settings persist. Record any failure and fix the writer before assembling the full episode. Successful file creation alone does not pass this test.

## Optional phone handoff

The creator can upload the editable desktop project and its media to their CapCut Space, then open/download the project in CapCut on the phone using the same account and continue editing, including recording voiceovers. This is a project transfer, not an exported-video transfer. CapCut documents cross-device project support: https://www.capcut.com/resource/capcut-desktop-tutorial and https://www.capcut.com/help/link-capcut-mobile-and-pc-account (checked December 9, 2026).

This particular NeuroEdit project has not yet been tested on mobile. Confirm media, fonts/effects and timeline load correctly before relying on the handoff. If asking Codex to revise after mobile edits, sync/download the latest edited project back to desktop and close CapCut; do not overwrite it with an earlier local revision. Uploading to Space is an optional creator action, not something the Editor does automatically.

## Completed S2E13 implementation

Codex inspected native project JSON and wrote the timeline without launching CapCut or using computer use. It backed up the project list and native draft, checked closed-app state and baseline checksums, and kept the main and nested timeline copies consistent. One stale metadata timestamp from app shutdown was rebased after confirming no substantive changes.

The creator's 96.69-second Mac Voice Memos recording was transcribed with the cached small.en model using the existing Python/PyAV/faster-whisper tools. Ten story sections became non-destructive audio clips referencing one master copy. Long section pauses were removed while delivery and improvised wording stayed intact. Picture coverage was adjusted rather than speeding up the voice or extending stills. Full original chair, catch-reaction and included prank moments were protected from narration overlap.

The quiet recording received 180% gain for this episode. A 16 kHz mono decoded-source sum peaked at approximately -0.76 dBFS with zero full-scale samples. This is limited signal analysis, not listening to a final stereo export or evidence of perceptual loudness. Creator playback supplied the qualitative acceptance.

The working implementation scripts and revision records are in `examples/S2E13/editor/scripts/` and `examples/S2E13/editor/revisions/`. They are episode-specific implementation evidence, not a generic one-command editor for all episodes. Read the skill's execution reference before adapting them. The initial recording guide is now a placement guide for the recorded timeline.
