# Private learning record protocol

Repository: mimi-ai-learning-os. Local starter, not a confirmed remote. The records are ordinary UTF-8 CSV/JSONL/Markdown. They can be edited with guidance; no service account, app or watch-history integration is required.

## Source of truth

- resources/catalog.csv: resource identities, owners, aliases and link verification. Imported links are explicitly unverified unless checked.
- resources/media-items.csv: individual videos, rounded listed durations and blank unverified chapter ranges. Study activity lives in events, not this library table.
- plans/learning-units.csv and milestones.csv: stable unit/milestone IDs and scope version. Reconcile a changed scope explicitly before using old events.
- progress/events.jsonl: append-only learner activity and evidence. The delivered file is empty. No example below is an actual record.
- experiments/runs.csv: one row per real run or clearly marked proposal. A failed or unrun run cannot support a passed code assessment.
- sessions/: five-part human handoffs linked to the records above.
- exports/: dated generated views. Do not edit these as a second progress system.

Use only the unit IDs and milestone IDs in the current tables. New material must first be mapped to a unit. Keep a source's edition, actual page/timestamp and access limitations in the session note. A note or commit is not automatic proof of skill.

## Minimal material example - TEMPLATE ONLY

```json
{"event_id":"choose-a-unique-id","date":"2026-11-02","unit_id":"F001","scope_version":"v1","kind":"material","resource_id":"R012","state":"OPENED","notes":"Replace with the actual section and stopping point."}
```

Allowed material states: OPENED, IN_PROGRESS, READ, WATCHED, PRACTISED, DEFERRED. They cannot contain completed_milestones or skills. Use WATCHED only when the learner reports actually watching, with the item ID and stopping point in notes. A resolved URL does not create a WATCHED event.

## Assessment example - TEMPLATE ONLY

```json
{"event_id":"choose-another-unique-id","date":"2026-11-02","unit_id":"F001","scope_version":"v1","kind":"assessment","result":"PROPOSED","evidence_basis":"LEARNER_REPORTED","evidence_type":"CONCEPTUAL","evidence_path":"","completed_milestones":[],"skills":{},"help_used":"GUIDED","independent_transfer":false,"notes":"Replace only after an actual attempt."}
```

Allowed results: PASSED, FAILED, PROPOSED. Actual assessments need a repository-relative evidence file or an HTTPS evidence link. Record LEARNER_REPORTED or OBSERVED_ATTEMPT honestly; an inaccessible link is not verified execution. evidence_type is CONCEPTUAL, TRACE or CODE_RUN. Code assessments require run_id pointing to a PASSED row in experiments/runs.csv with environment, configuration and evidence_path. Initial run rows are empty.

skills uses explain_predict, solve_trace, implement_debug and transfer. Allowed states: UNASSESSED, WITH_SUPPORT, INDEPENDENT, NEEDS_PRACTICE. INDEPENDENT needs result PASSED, help_used INDEPENDENT and independent_transfer true. Implementation skill needs a CODE_RUN. A conceptual trace cannot certify code execution. A failed assessment has no completed_milestones. A failed reassessment can name retest_milestones belonging to the unit to revoke the earlier completion. Do not change the historical event.

## Explicit update

1. Ask the tutor for the five-part session record and a draft event reflecting actual work.
2. Review the date, IDs, help and evidence. Save the note/code/test log first.
3. Save the reviewed event as a temporary JSON file outside progress/events.jsonl.
4. From the repository run `python tools/learning_records.py add <reviewed-event-file.json>`.
5. Run `python tools/learning_records.py validate`, then `python tools/learning_records.py refresh`.
6. Inspect selected Git changes. Commit only the intended records and artifacts. A suggested command is not a confirmed push.
7. Ask Codex to regenerate the Excel view from exports/dashboard-data.json and refresh the corresponding local project snapshots. Replace the uploaded snapshot explicitly if needed.

The tool does not connect to GitHub, run learner code, grade understanding or rewrite old events. It validates supplied records and generates views. Scope mismatches stop refresh; ask for a reviewed migration rather than deleting history. If a new chat has no accessible current files, paste the short handoff and state the snapshot's revision/date.

## Selected DataCamp practice

plans/datacamp-practice.csv selects exercises by existing unit. plans/learning-route.csv keeps university/author explanations primary. Whole-track hours are reference metadata, not summed commitments. For actual practice use a material event with state PRACTISED, resource ID and notes identifying the actual course/chapter/project, stopping point and help used. This records engagement only. Independent implementation needs a separate assessment and actual run evidence. Do not put proprietary exercise text or solutions in the repository. Exact access expiry is not recorded yet.
