# B2 synthetic volunteer dataset

A reproducible, fully fictional dataset for building and testing the B2 Volunteer Management Agent: matching volunteers to projects, tracking contributions, reading weekly reports, and handling blockers, drop-offs and sensitive messages.

> **All people in this dataset are synthetic.** No real volunteer, contributor, commit author or email address is used. Only public, project-level facts (stack, themes) come from the nine B2 repositories. Every people table has `is_synthetic = true` and a `provenance` column.

## Quick start

Requires Python 3 (standard library only).

```bash
python3 generate.py      # writes data/*.csv
python3 validate.py      # runs all checks, writes validation_report.md, exits non-zero on failure
```

Options for `generate.py`:

| Flag | Default | Purpose |
|---|---|---|
| `--seed` | `20261217` | Random seed. The same seed reproduces every CSV byte for byte. |
| `--volunteers` | `48` | Cohort size |
| `--out` | `data/` | Output folder |

`validate.py` takes `--data`, `--report` and `--skip-determinism`.

## Tables

| File | Contents |
|---|---|
| `projects.csv` | 9 B2 projects with stack, theme and required skills |
| `skills.csv` | Shared skill taxonomy (22 skills) |
| `tasks.csv` | 111 tasks, derived from READMEs or synthetic |
| `volunteers.csv` | 48 fictional volunteers: skills, interests, capacity, timezone |
| `assignments.csv` | Volunteer-to-task matches with score and reasons, plus no-match and waitlist rows |
| `daily_events.csv` | Day-level activity: commits, PRs, blockers, time off, quiet days |
| `weekly_reports.csv` | Expected weekly reports: on time, late or missing |
| `scenarios.csv` | 10 agent test cases pointing at specific rows |
| `sources.csv` | What was read from each repo, and when |
| `manifest.txt` | Version, seed, window, cohort size |

Columns starting with `sim_` are hidden generator parameters. Hide them from the agent when testing whether it can infer them.


| Choice | Current value | Where to change |
|---|---|---|
| Time window | 2026-06-01 to 2026-11-30 | `WINDOW_START`, `WINDOW_END` in `generate.py` |
| Cohort size | 48 volunteers | `--volunteers` |
| Project owner reviewers | `TBD` | `owner_reviewer` in `projects.csv` |
| Volunteer limit per project | 4 to 8 | `max_active` in `catalog.py` |


## Files

- `catalog.py`: source catalog, skill taxonomy, projects and base tasks
- `generate.py`: seeded generator
- `validate.py`: coverage, consistency, privacy and determinism checks
