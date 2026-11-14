# Mimi's AI learning record

PRIVATE starter. No GitHub remote, commit, push, learner implementation or completed reading is claimed by this package.

## Start

- [Project directory](projects/README.md) has all nine personal rooms and 28 course rooms, with instructions, prompts and links.
- [GitHub setup and daily tracking](<docs/GitHub Daily Tracking.md>) explains publishing this private workspace and recording each session.

For the 14–30 November sprint, use `plans/november-actions.csv` for a foundation, an office step and a GSoC action each day. Use Learning HQ to select the next topic block and unit. Start with one function, explain its behaviour and run its tests with guidance. Keep employer artifacts in the approved workspace and put only permissible learning notes in this journal.

## Record once

- resources/catalog.csv: full source library and verification status.
- resources/media-items.csv: indexed videos and their available timing metadata. Check chapter times in the player.
- plans/selected-items.csv: exact lessons, labs, expected use and IDs for recording a stopping point.
- plans/google-path.csv: eight required Google DeepMind courses, access notes and matching topic blocks.
- resources/source-review.csv: intake decisions and primary source alternatives.
- plans/learning-units.csv and milestones.csv: topic owners, prerequisites and versioned coverage.
- plans/lecture-checkpoints.csv: twelve provisional class checks awaiting actual LMS topics/sources.
- progress/events.jsonl: empty learner journal. Follow docs/Learning Record Protocol.md for reviewed events.
- experiments/runs.csv: empty actual-run records.
- sessions/: short five-outcome handoffs. notes/: your original explanations and diagrams.
- exports/: explicitly refreshed snapshots, not editable status records.
- context/skill-baseline.csv: all769 historical self-ratings, unchanged and private. They are not current independent mastery.

From this folder run `python tools/learning_records.py validate` or `python tools/learning_records.py refresh`. Add a reviewed event with `python tools/learning_records.py add <event.json>`. The helper uses the standard library and does not connect to GitHub or run/grade learner code. Ask Codex to rebuild the Excel snapshot and project uploads after updating records. All three progress measures stay separate.

## Private GitHub setup

Create or choose a PRIVATE repository named mimi-ai-learning-os in your own account. Add only this folder's reviewed contents. No remote account was selected or accessed by the builder. The browser/GitHub Desktop route is fine; the tutor can guide terminal setup. Do not upload the semester workspace. Review intended paths, secrets and notebook outputs before committing. Do not use a public visibility option by accident. The skills repository and any eventual public portfolio are separate decisions.

Keep raw course PDFs, source books, employer/client material, secrets and large model/data files outside Git. Cite sections read and keep your own notes. For a real flagship/research system, create an independent repository only when useful. Upstream contributions follow the actual community policies and are not automatically submitted by this starter.

Official repository steps: https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository

## Main sources and guided practice

Use `plans/learning-route.csv` to combine one main explanation, the relevant lab and an independent build. `plans/datacamp-practice.csv` lists optional drills. Use `docs/Source Priority and Practice.md` for the selection rules. Record actual course work in material events. For completion of a Google course, use its mapped unit, `PRACTISED`, `provider_completed: true` and a `provider_evidence` note based on the actual provider completion record. Use a separate assessment for demonstrated implementation.
