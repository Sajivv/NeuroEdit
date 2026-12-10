# Desktop execution reference

Validated scope: CapCut 9.9 native JSON on this Mac, S2E13, creator review through narration placement. Read the installed format and latest saved draft for each revision; no universal API compatibility is claimed.

## Native revisions

- Discover the actual drafts location. Stage files and full backups under the episode's `editor/revisions/` and `editor/backups/`. Preserve original media, stable source IDs, unknown fields and manual edits.
- CapCut writes both root `draft_info.json` and a nested `Timelines/<id>/draft_info.json`, plus `draft_meta_info.json` and the root project list. Inspect these and preserve project/timeline identity. Update matching live copies and relevant duration metadata together; don't replace the saved project with an older generated document.
- Save baseline checksums when staging. Before installation check the main CapCut process is closed, then compare every modified file to its baseline. Stop and rebase if it changed. A shutdown-only timestamp can be merged after confirming the diff is limited to that timestamp; substantive changes require rebuilding from the latest saved project.
- Validate materials and every source/target range, continuous picture coverage, track identity and still lengths. Reconcile CapCut's frame rounding from the saved native ranges; don't assume a 0.013-second adjustment is a creative edit. Refresh all guide times from the actual ranges.
- Paths alone do not establish media access. Preserve imported-media identities and bins, but never manufacture macOS file-access bookmarks. Consolidate active media under the footage folder and flag new items that may need creator authorization through the native picker. Keep original HEIC and JPEG files; on this case-insensitive filesystem, `.JPG` and `.jpg` may be the same filename.

## Recorded narration

- Reuse `footage-intelligence/.venv` and its cached small.en model; no new transcription package/model is required. In the tested environment faster-whisper's filename decoder passed an unsupported `metadata_errors` argument to PyAV. Decode/resample through PyAV to a 16 kHz mono float array first, then pass the array to faster-whisper with word timestamps.
- Save raw transcription, source checksum, section selections and breathing margins. Never replace creator audio with inferred corrections. Detect repeated takes from actual evidence and flag ambiguity. Keep the original recording untouched.
- Add editable audio-track segments referencing a master in the footage folder. Store source range, target range, transcript and beat mapping. Physical audio slicing/export is unnecessary for editable timeline cuts. Preserve natural speed and within-section delivery.
- S2E13 audio JSON was written using the public pyCapCut `AudioMaterial` and `AudioSegment` serializers as format references; that library was not installed. Reference: https://github.com/GuanYixuan/pyCapCut/blob/main/pycapcut/local_materials.py and `audio_segment.py`. Inspect the observed native format when extending this approach; unsupported schema changes remain a compatibility risk.
- Fit video coverage around actual voice duration, with all photos at 1.5 seconds. Add appropriate source coverage or revise picture timing instead of silently looping actions, rushing narration or holding stills longer. Keep original-only moments free of narration and retain requested action endings.
- Measure source levels and a provisional sum to choose gain. S2E13's 180% gain is an episode-specific adjustment. Mono resampling and summed-source peaks do not validate stereo, final export, perceived balance or lack of distortion. Reserve those claims for appropriate evidence and creator playback.

## Evidence and handoff

Maintain the edit manifest, transcript, mix-check results, placement guide and targeted review list. Mark file checks, creator acceptance, captions, export and audience validation separately. A compliment about the current narrated timeline supports creator acceptance of that stage; it does not validate every possible caption/export operation or viewer persuasion.

The S2E13 scripts in `../../../examples/S2E13/editor/scripts/` are episode-specific working examples. Inspect them before adapting; their absolute paths, selected windows, beat groups, revision names and assertions are not a reusable default for a different episode. Do not rerun an old installer against a newer saved draft.
