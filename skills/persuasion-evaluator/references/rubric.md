# Course-grounded review rubric

Read the shared course-source notes for original deck links, exact headings, empirical-study summaries and limitations. This rubric operationalizes those notes; it is not a validated course test or a reconstruction of an unavailable instructor grading sheet.

## Criteria and source mapping

| Criterion | Observable review question | Course grounding | Scope of judgment |
| --- | --- | --- | --- |
| Viewer need and promise delivery | What does the opening promise, to whom, and where is each promise delivered? Does the viewer gain useful area/experience information? | W5 “The Four Core Factors of Persuasion”; W8 “The Importance of Research Questions” | Compare claim and evidence. A creator account can support a personal experience; do not demand independent footage for every autobiographical statement. |
| Personal | Does the content make the benefit relevant to the intended viewer? | W5 “The 6 Primal Stimuli”; W8 “Key Takeaways: Week 8” | Relevance can come from a useful decision or perspective; saying “you” is not mandatory. |
| Contrastable | Is a meaningful difference understandable through the words or pictures? | W5 “The 6 Primal Stimuli” | Do not fabricate a before/after, comparison or conflict merely to use the category. |
| Tangible | Are benefits specific and supported, and can viewers distinguish what was shown from what the creator reports? | W5 “The 6 Primal Stimuli”; W8 “Summary of Stimulus GAINS” | Concrete detail is not a license for unverified numbers, destinations or facility claims. |
| Memorable / primacy and recency | Do the opening and closing carry the intended takeaway, and is the payoff connected to it? | W5 “The 6 Primal Stimuli”; W8 “Key Takeaways: Week 8” | Week 5's memorable category is broader than Week 8's sequencing application. Actual recall needs a viewer test. |
| Visual | Do visible subjects, framing and picture timing clarify the narrated point? | W5 “The 6 Primal Stimuli”; W8 “Summary of Stimulus GAINS” | A beautiful shot can still fail to illustrate a claim. No “60,000 times faster” claim. |
| Emotional | Do authentic reactions or story stakes support the informational purpose? | W5 “Valence and Utility of Emotions”; W5 “Persuasion Catalysts” | Discuss intended intensity and positive/negative direction separately. Do not infer a viewer's emotional state or neural activation from content. |
| Primal/rational balance | Is attention/emotional interest paired with a coherent, evidence-based explanation? | W5 “NeuroMap Quadrants of Persuasion”; W8 “The Theory of NeuroQuadrant of Persuasion” | Strong primal + strong rational: course label Persuaded; weak primal + strong rational: Confused; weak/weak: Neutral (W8) or Indifferent (W5); strong primal + weak rational: Aroused. These are design hypotheses, not measured viewer classifications. |
| Clarity, brevity and pacing | Does delivery allow viewers to follow the sequence, words and important visuals without distracting competition? | W5 “Persuasion Catalysts”; W8 “The Importance of Research Questions” | The 1.5-second photo default is creator style. A workload/comprehension effect needs measurement; a reconstructed timeline cannot establish how a final mix sounds. |
| Credibility, truthful editing and brand fit | Are claims bounded by source evidence, hooks honest, chronology non-misleading and language recognizably the creator's? | W5 “Persuasion Catalysts,” plus creator requirements | Brand/style and factual checks are project criteria, not extra GAINS stimuli. Distinguish misleading content from missing evidence. |

## Finding labels

Use a qualitative status per criterion:

- **Supported in inspected evidence:** explain the concrete support. This does not mean empirically effective.
- **Needs revision:** identify a supported mismatch, defect or factual problem.
- **Uncertain / not assessed:** name the missing evidence and a focused way to obtain it.
- **Not applied intentionally:** explain why the criterion/category would not serve this episode. Do not use this label to excuse an undelivered explicit hook promise.

Prioritize findings as **must fix**, **recommended**, or **optional**. Reserve must fix for supported factual/misleading problems or a clear failure to deliver an explicit promise. An unassessed mix or absent rendering is a coverage limitation, not automatically a must-fix defect in the video. A predicted audience effect alone cannot justify a must-fix finding. No numeric composite is calculated.

## Evidence chain for recommendations

For each actionable finding record:

1. Stable finding ID and priority.
2. Criterion/status; current timeline start/end; beat, decision and asset IDs when available.
3. Observation and evidence type: actual playback, rendered frame, source sample, native timeline metadata, machine transcript, creator statement, or missing evidence.
4. Course concept, source URL and exact section locator; identify a project-only style/factual rule as such.
5. Why it may matter to the viewer, clearly labeled as an inference unless measured.
6. Minimal proposed revision, owner (Strategist, Editor, Footage Intelligence, creator), preservation constraints and alternative if appropriate.
7. Acceptance check and confidence in the observation. Uncertainty about predicted persuasion stays separate from confidence that a clip/word is present.

Do not demand new sources for ordinary technical observations such as a cut range; cite course/empirical sources for the interpretive claim. No finding is required merely to fill a quota.

## Report and machine-readable handoff

`persuasion_review.md` contains the reviewed revision and scope, evidence/coverage limitations, a concise overall assessment, promise-to-payoff mapping, the rubric findings including strengths, qualitative quadrant discussion, prioritized changes, and deferred caption/final-delivery checks. Include questions for later viewer testing separately from current design judgments.

`revision_requests.json` contains:

- `episode_id`, `review_id`, `reviewed_revision`, `scope`, `review_date`, `baseline_paths` and available baseline checksums.
- `coverage`: inspected timeline ranges, evidence types, direct-listening status, rendered-video-reviewed status and gaps.
- `criteria`: criterion ID, qualitative status, evidence summary and finding IDs, including criteria with no requested change.
- `findings`: the evidence-chain fields above, machine-friendly time ranges in seconds, and `state` (`proposed`, `accepted`, `implemented_pending_review`, `resolved` or `deferred`). Use null plus an explanation where a field is unknown; never invent timestamps or IDs.
- `overall_design_assessment`: qualitative conclusion and unresolved limits; no claim of measured persuasion.
- `deferred_checks` and `viewer_test_proposals` as separate arrays.

For a later revision, retain the original finding ID, link the changed revision/evidence and record the acceptance-check result. Do not automatically mutate the Editor or Strategist files from this handoff.

## Empirical boundaries

Chua et al. (2011) motivates a self-relevance hypothesis from tailored smoking-cessation research; it does not validate boating copy or a particular pronoun. Poker et al. (2023) supports a specific first-item advantage in a two-item memory task, not a general recency or conversion claim. Dolcos et al. (2004) concerns emotional-picture encoding, not proof of marina recall. Lang (2000), already cited in the paper, supplies a limited-capacity rationale; do not infer measured workload from an edit. Use the shared notes/paper bibliography for these sources. Obtain primary-source verification before introducing any new empirical claim.
