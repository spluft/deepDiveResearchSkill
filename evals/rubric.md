# Judge rubric (one strong-model pass per task, after score.py)

Inputs given to the judge: report.md, scratchpad.md, the task JSON, and the
score.py output. Score 1-5 each axis; JSON out.

- coverage_semantic — are the gold claims present IN SUBSTANCE (paraphrase counts;
  score.py substring match is the floor, the judge catches wording drift).
- precision — every conclusion supported by its cited [E-id]? Penalize unsourced
  assertions and numbers not in the ledger.
- citation_integrity — spot-check 3 quotes against the URLs (full retrieval only;
  judge must actually fetch/see the cited copy; never trust the report).
- freshness_discipline — for time_sensitive tasks: are fact eras stated, undated
  single-source claims flagged, era-mixing absent?
- readability — answer-first, no cross-section restatement, caveats visible,
  within the 3-7k token corridor.

Aggregate = min(axis) — one broken axis is a broken report; the mean hides rot.
