---
name: footage-intelligence
description: Prepare and analyze a 3NOAB episode from an album ZIP or local footage folder, label media for editing, review speech and location evidence, and hand off an inventory with targeted creator questions.
---

# Footage Intelligence

Use this skill for episode intake, footage analysis, and corrections. Keep all project data under this repository or a private project checkout. This is a supervised analysis workflow, not a continuously running service.

Read [the operating workflow](../../Footage_Intelligence_Workflow.md) before starting or resuming an episode. It contains the user's intake, naming, audio, location and uncertainty requirements. Read [execution and handoff](references/execution.md) when processing files. The script automates extraction and media processing; the agent must inspect its outputs, interpret footage, and ask questions. Never treat generated contact sheets as reviewed until actually inspected.

## Episode intake and context

- On “let's work on a new episode,” ask season and episode numbers unless given; create or reuse `S{season}E{episode}` under the project root, then request the album ZIP there. Preserve the ZIP and existing work.
- Use the exact episode label, such as `S2:E13`, to locate creator context in the connected Google Doc. Captions: `CAPTIONS_DOC_ID`. Scripts: `SCRIPTS_DOC_ID`. Re-read relevant sections each episode. Use prior episodes only as style examples; do not import their events. If unavailable, ask for episode context locally.
- Writing the new script belongs to the Neuromarketing Strategist. This skill reads context and prepares evidence; it does not overwrite those Docs.

## Processing and judgment

- Preserve stable asset IDs and original-name mapping. Label extracted media `S2E13-A001 - Short description.ext` before timeline import. Existing timeline media must not be renamed again without checking relinking consequences.
- Inspect visual samples for every video and every still. Inspect denser samples around action or uncertainty. Record sampling coverage honestly; never describe sampled frames as continuous audiovisual viewing.
- Process the complete audio track for each video with audio. Transcription is provisional; distinguish uncertain words from confirmed creator explanations. Non-speech classification and direct listening are separate capabilities. Do not declare them complete merely because transcription finished.
- Extract GPS, accuracy and timestamps per asset, including photos and supplied sidecars when supported. Record unsupported metadata explicitly. Build a chronological location timeline separating boat, road and home contexts; verify named geography against maps before adopting it as independently established. Single-point clip metadata does not establish the route between clips, speed, anchored state or motion within a clip.
- Ask focused questions with clip IDs, current filenames, links and approximate time windows. Resolve answers in the inventory while preserving raw evidence. Do not ask the user to rewatch everything. Do not repeat already resolved questions.

## Handoff

Save readable and structured inventories in the episode folder, with paths relative to that folder. Include labels, original names, source-relative times, observed events, creator context, transcript evidence, location provenance, possible duplicates, analysis coverage and unresolved questions. Consult [execution and handoff](references/execution.md) for required fields and tools.

The next agent must be able to distinguish observations, machine hypotheses and creator answers. Unresolved facts are omitted or held for review, never guessed. Describe readiness as supervised when visual sampling, direct listening or sound classification gaps remain. Saving this skill does not imply a new model, an installed external app, or automatic invocation in unrelated chats.
