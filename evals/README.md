# Evals — release harness for spluft-research-skill

Why: v2.1/v2.2 were "improvements by audit" — nothing measured whether a skill
change made reports better. This harness makes a version bump a measured event.

Layout:
- `tasks/<id>.json` — a task = the original query + gold claims (each with any_of
  matchers and/or evidence URLs) + anti patterns (plausible falsehoods that must
  NOT appear) + `split`: dev|holdout + `time_sensitive`.
- `score.py` — deterministic scorer (no LLM, no network): gold coverage, anti hits,
  length metrics; optionally runs scripts/ledger_lint.py on a delivered run dir and
  embeds its JSON; `--dump-judge-prompt OUT.md` writes the LLM-judge packet.
- `rubric.md` — the semantic axes the judge scores (coverage-semantic, precision,
  citation integrity, freshness discipline, readability). One strong-model pass.
- `results/<skill-version>.json` — aggregate per release: score.py JSON + judge JSON
  merged, by task, dev and holdout totals separate.

Release rule: before bumping the skill version, re-run 2-3 dev tasks with the new
skill and score them; aggregate dev coverage AND no anti hits AND lint clean must be
>= the stored previous release, or the bump note carries an explicit accepted
regression. One holdout task per release cycle is re-scored but never edited while
developing (editing holdout gold = grading your own homework).

Cost: a task re-run is a normal S2/S3 pipeline run on our LLM budget — tens of
rubles, not the $20-100 external DR evals quote (which measured hosted-model
pricing, not ours).

Provenance: built 2026-11-30 from the dr-pain-reddit-forums run
(wiki queries/dr-pain-reddit-forums-2026-11/report.md); tasks seed from real past
runs whose reports are on disk in the wiki — gold lists derived from their delivered
conclusions, so the first dev-run scores are a regression BASELINE, not a target.
