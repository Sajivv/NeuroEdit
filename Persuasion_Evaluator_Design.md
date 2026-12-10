# Persuasion Evaluator construction

Created December 10, 2026. Current status: supervised prototype v1, exercised on S2E13 with creator approval of the report format and usefulness. The construction rationale below was prepared before that trial; the trial and acceptance records follow.

## What it is

The fourth NeuroEdit role is an instruction set executed by Codex. Its entrypoint is [SKILL.md](skills/persuasion-evaluator/SKILL.md), supported by a [review rubric](skills/persuasion-evaluator/references/rubric.md). No new model was trained, no new library was installed, and no separate continuously running evaluator was created. Project guidance routes evaluation requests to it.

It critiques the actual message and its evidence, then compares execution with the Strategist's intent. It returns proposed revisions rather than editing the video. The same assistant may have helped construct the edit, so this is structured self-critique with role separation, not independent validation.

## Where the rules came from

| Input | What it contributes | Boundary |
| --- | --- | --- |
| [Week 5 slides](https://gamma.app/docs/NeuroAI-week-5-Primal-Triggers-ugasj7vddzglxtu?mode=doc) | Pain/claim/gain/delivery, personal/contrastable/tangible/memorable/visual/emotional stimuli, catalysts, valence versus arousal and quadrant concepts | Course framework; not an episode outcome measurement. |
| [Week 8 slides](https://gamma.app/docs/NeuroAI-week-8-Case-Evidence-ueymjmsfb8uflve?mode=doc) | GAINS categories, primacy/recency, primal/rational balance, explicit research questions and outcome measures | Preserve terminology differences from Week 5. No verified numerical neuroscore formula was available. |
| [Shared course-source notes](Course_Sources_Weeks_5_and_8.md) | Previously reviewed section locators, selected primary-study support and limits | Selected notes, not a complete independent audit of both slide decks. |
| Creator requirements and established Editor workflow | Informational value, truthful hooks, natural voice, 9:16, 1.5-second photos, 25%/100% audio and preserved original moments | Brand/production criteria, not additional neuroscience findings. |
| Strategist and Editor handoff formats | Evidence paths, beat/decision/asset IDs, final timeline times, actual recording and unresolved questions | Intended strategy is not proof it survived into the edit. |

No additional web research was required to construct this version: it uses the course-source notes already reviewed in this project. It does not silently claim to have re-read all slides or independently checked all lecture statistics today.

## Proposed project additions

These choices operationalize the course material; they are not original instructor grading instructions:

- Review the assembled message first, then compare it to the strategy, to make uncritical endorsement less likely. This does not remove access to prior conversation context.
- Use four evidence statuses rather than a numerical score: supported, needs revision, uncertain/not assessed, or intentionally not applied.
- Prioritize specific proposed revisions as must fix, recommended or optional. Do not invent a required count of faults or add emotional intensity just to maximize a category.
- Require a trace from observed timestamped evidence → course concept and locator → possible viewer consequence → proposed change → test of resolution.
- Report strengths and uncertainty as well as defects. Predicting an audience response is distinct from observing a production issue.
- Keep pre-caption review separate from later caption accuracy/readability and final delivery checks.
- Send story/claim issues to the Strategist, execution issues to the Editor, and unresolved event facts to Footage Intelligence or the creator. The review does not automatically execute those changes.

## What a run will read and produce

Inputs are the selected revision's assembled media or saved timeline, current edit manifest, actual narration/transcript, source inventory/corrections, viewer purpose and strategy record. If only samples and native metadata are available, the report must call itself a reconstruction review, with unassessed motion/listening stated explicitly.

Outputs will be an episode-local `evaluation/persuasion_review.md` for human review and `evaluation/revision_requests.json` for a later Strategist/Editor handoff. No episode report or findings are created during skill construction. The rubric defines the required fields and how to track accepted/resolved recommendations.

## What counts as validation

The structural check confirms skill formatting and required metadata, not quality of judgment. Creator review of this design comes before the first episode run, as requested. A later trial can test whether findings are grounded in the edit, cite appropriate course concepts and lead to useful revisions. Only a separate audience study can test effects on comprehension, recall, watch behavior or action. Captions and the current CapCut project remain unchanged during construction.

## First trial record

After the creator requested a test, the Evaluator reviewed S2E13 revision 4 using native metadata, 62 source-frame/still samples and projected speech timestamps. See `examples/S2E13/evaluation/persuasion_review.md` and its machine-readable handoff. It proposed a live-well picture-alignment change, a focused listening check and an optional closing label. No revisions were executed. This trial demonstrates report production and traceability, not independent judgment accuracy, full audiovisual playback or audience effects.

## Creator acceptance

The creator approved the Evaluator after the first trial, specifically valuing the concrete report. This supports usefulness of the review workflow for this creator, not independent judgment accuracy or audience persuasion. The three proposed findings remain unimplemented and unaccepted individually; captions remain deferred. The saved skill and rubric are the persistent instructions for future review requests.
