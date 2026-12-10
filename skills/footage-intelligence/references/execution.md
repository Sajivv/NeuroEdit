# Execution and handoff

Run commands from the Neuro folder. The persistent environment is `skills/footage-intelligence/.venv`. The helper takes an explicit episode path; it has no S2E13-specific content.

```sh
skills/footage-intelligence/.venv/bin/python skills/footage-intelligence/scripts/media.py check examples/S2E13
```

Commands:

- `extract EPISODE --zip ARCHIVE`: validate archive paths and extract without overwriting files. Refuse symlinks, path escapes and destination collisions; leave archive unchanged.
- `scan EPISODE`: preserve existing IDs, append IDs for new media, read metadata, generate sampled previews and photo previews under `analysis/skill`. Write `analysis/skill/scan.json`; do not replace the reviewed inventory. Creation timestamps are metadata, not guaranteed capture dates. Inspect generated sheets before writing descriptions.
- `audio EPISODE`: process all video audio using local small.en speech recognition, with a persistent model cache under this skill. Save resumable results under `analysis/skill/audio`; do not overwrite reviewed transcripts. Reuse a result only when source checksum and method match. Initial model download needs network access. No audio is sent to a remote service.
- `label EPISODE --id ASSET_ID --description TEXT`: rename media based on a reviewed inventory and update known source references. Refuse destination collisions; preserve original-name metadata and checksums. Do not use after timeline import without considering relinking.
- `check EPISODE`: read-only validation of inventory paths, IDs, checksums, segment bounds and question links. Returns nonzero on broken references. This is not a check of scene understanding.

Setup, if the existing environment needs recreation: Python 3.12, create `.venv` inside this skill and install `requirements.txt`. Save the exact installed environment in `environment-lock.txt` after successful setup. Use normal permission requests for downloads. Do not store credentials in this package.

## Reviewed outputs

Use the current episode's `footage_inventory.json` as the handoff. On new episodes initialize it from scan results, then add agent observations after inspecting images. Re-runs must merge changes, preserving creator corrections, original names and fixed IDs. Never regenerate the reviewed inventory from a raw scan wholesale.

Required top-level fields: `schema_version`, `episode_id`, `summary`, `creator_context`, `handoff_rules`, `assets`. Each asset needs `asset_id`, `filename`, `source_path`, `original_filename`, `sha256`, `type`, dimensions when available, and duration for video. Add `observed_description`, `story_tags`, `visual_review`, sampling times, `audio_review`, transcript segments and review flags. Segment times are source-relative seconds; approximate boundaries must be labeled. Creator corrections belong in separate context fields, not rewritten raw transcripts.

Save `footage_inventory.md` and `.csv` for the creator; `footage_filename_map.json` retains original-name provenance. Save `review_questions.json`/`.md` with stable question IDs, status, asset references, review windows, uncertainty category, focused question, answer and handling if unanswered. Update all of these when a creator correction or rename changes references.

Save `location_timeline.json`/`.md` with per-asset coordinates, timestamp provenance, accuracy, activity context and gaps. Straight-line separations are not traveled distances. Embedded GPS from a home scene must not be interpreted as boat movement. Never silently copy a location into an untagged clip.

For S2E13, existing reviewed files are the current evidence source; `analysis/skill` is a separate processing workspace. Previously generated contact sheets show historical filenames and are not canonical source links. Before using a claim, read the current inventory and resolved review questions.
