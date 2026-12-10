# NeuroEdit

A human-supervised AI workflow for turning boating footage into useful, neuromarketing-informed short videos for **3NOAB**. Developed as a NeuroAI capstone and demonstrated on one episode, S2E13.

Four saved skills guide the assistant through evidence preparation, story development, editing and critique. These are role-specific instructions with supporting tools—not four trained models or an autonomous publishing service.

| Role | What it does | Evidence from this project |
| --- | --- | --- |
| [Footage Intelligence](skills/footage-intelligence/SKILL.md) | Label media, sample visuals, transcribe audio, collect location evidence and ask targeted questions | Processed 16 videos and 13 photographs; user corrections preserved |
| [Neuromarketing Strategist](skills/neuromarketing-strategist/SKILL.md) | Develop the viewer benefit, script and storyboard through incremental discussion | Course-grounded script and decision record accepted by the user |
| [Editor](skills/neuroedit-editor/SKILL.md) | Build and revise an editable desktop CapCut timeline around the user's narration | Captioned 86.38-second project accepted by the user |
| [Persuasion Evaluator](skills/persuasion-evaluator/SKILL.md) | Review promise delivery, GAINS application and evidence; produce timestamped recommendations | Concrete report led to live-well image alignment and a closing place label |

## Workflow

```text
Album ZIP + episode context
  → labeled inventory + transcript evidence + user corrections
  → viewer benefit + approved script + footage-linked storyboard
  → editable CapCut rough cut
  → user records narration
  → Editor aligns narration and picture
  → Evaluator report → user-approved changes
  → editable captions → user review
  → manual thumbnail, export and posting
```

The tools support the user rather than replace their judgment. The same assistant can perform all four roles in one chat; the Evaluator is structured critique, not an independent audience test.

## What is included

- `skills/`: the four instruction sets, review rubric, media helper and dependency records.
- Project-level workflow/design documents and selected course-source summaries with citations.
- `examples/S2E13/`: text-only strategy/storyboard/report examples and the episode-specific desktop editing scripts.
- `paper/`: current LaTeX paper source and bibliography.
- `tests/`: checks for archive extraction, labeling/provenance and inventory integrity.

Raw footage, photographs, voice recordings, Google Docs identifiers, native CapCut drafts, account data, models and virtual environments are **not included**. Course slide decks and private course essays are referenced rather than redistributed. The example report's source media/contact sheets remain private.

## Using the footage tools

Use Python 3.12. The tested environment is recorded in the dependency files; the speech model is downloaded on the first transcription run and stays local.

```sh
python3.12 -m venv skills/footage-intelligence/.venv
skills/footage-intelligence/.venv/bin/python -m pip install -r skills/footage-intelligence/requirements.txt
```

Create a private episode directory such as `S3E1/`, place the footage ZIP inside it, then run:

```sh
skills/footage-intelligence/.venv/bin/python skills/footage-intelligence/scripts/media.py extract S3E1 --zip S3E1/album.zip
skills/footage-intelligence/.venv/bin/python skills/footage-intelligence/scripts/media.py scan S3E1
skills/footage-intelligence/.venv/bin/python skills/footage-intelligence/scripts/media.py audio S3E1
```

Scanning creates raw outputs, not a reviewed inventory. Follow the [Footage Intelligence workflow](Footage_Intelligence_Workflow.md) and inspect the samples, reconcile uncertain speech and add user context before passing the inventory downstream. The helper also supports `label` and `check`; see its [execution reference](skills/footage-intelligence/references/execution.md).

Project instructions in [AGENTS.md](AGENTS.md) route work to the relevant skill. Configure your own episode context and, if wanted, your own Google Docs—the public skills contain `CAPTIONS_DOC_ID` and `SCRIPTS_DOC_ID` placeholders. These connections are optional; local context can be used instead.

## Desktop CapCut implementation

The demonstrated editing route writes local CapCut **9.9 on macOS** project files while CapCut is closed. It does not operate the editor through mouse/keyboard automation, and it is separate from the CapCut cloud/Web connector.

The [S2E13 script examples](examples/S2E13/editor/scripts/) document the actual implementation. They contain episode selections, template names and revision-specific assumptions. They are **not** a portable one-command editor: private media, inventories, saved native projects, transcripts and intermediate manifests are needed before adapting or executing them. Read [the desktop execution reference](skills/neuroedit-editor/references/desktop-execution.md) first.

`CAPCUT_DRAFTS_DIR` can override the native drafts directory in the exported build scripts. The default is the macOS location under `~/Movies/CapCut/User Data/Projects/com.lveditor.draft`. Do not run historical installers against a different or newer saved project. The workflow backs up files, checks that the application is closed and checks staged baselines before applying changes.

Valid paths alone did not grant CapCut access to new media: native import/relink authorization was needed during the trial. Consolidating active videos, JPEG derivatives and narration in one footage folder simplified the handoff; access for arbitrary new files and other CapCut versions is not proven.

The user's editing style is recorded in the skill: 9:16, up to three minutes per part, 1.5-second still photographs, original audio at 25% under narration and 100% for original-only moments. These are personal production preferences, not scientific findings.

## Results and limits

The accepted project contained **27 picture segments, ten editable narration segments, eight 1.5-second photo placements, 54 editable caption blocks and a closing location label**. Runtime was approximately **86.38 seconds**. Final thumbnail creation, caption corrections, export and posting remained manual.

Visual analysis used sampled frames. Speech recognition and level measurements were not direct listening. The first Evaluator review reconstructed the timeline from 62 frames/stills, metadata and projected word timestamps; it did not continuously watch an exported video. The project has no measured audience-persuasion result, controlled editing-time comparison or validation across multiple episodes/CapCut versions. The review labels are project-defined qualitative judgments, not a measured neuroscore.

The six course planning categories are personal, contrastable, tangible, memorable/primacy-recency, visual and emotional. See [course sources and evidence limits](Course_Sources_Weeks_5_and_8.md).

## Checks

The archive/labeling tests use only Python's standard library:

```sh
python3 -m unittest discover -s tests -v
```

Native project file checks are documented in the case study. Actual media playback, final text rendering and perceptual audio balance still require user review.

## Paper and future work

The [paper source](paper/neuroedit.tex) and [bibliography](paper/references.bib) document construction, interaction, findings, ethics and remaining work. Upload those two files to Overleaf and select `neuroedit.tex` as the main document; the source uses IEEEtran.

Future work includes testing two matched edits with/without explicit neuromarketing instructions and an optional user-approved cross-platform posting agent. Neither audience testing nor automated posting is implemented here.
