# Validation report

Dataset: `data`  
Result: **PASS** (48 checks, 0 failed)

| Check | Result | Detail |
|---|---|---|
| Events reference known volunteers, projects, tasks | pass | 0 bad |
| Assignments reference known volunteers, projects, tasks | pass | 0 bad |
| Tasks use known projects and taxonomy skills | pass | 0 bad |
| Volunteer skills come from the taxonomy | pass | 0 bad |
| Every day of the window has event-log rows | pass | 183 of 183 days covered |
| No events outside the window | pass | 0 outside |
| Events fall between a volunteer's onboarding and drop-off | pass | 0 bad |
| All six months have recorded contributions | pass | 2026-06: 150, 2026-07: 163, 2026-08: 218, 2026-09: 210, 2026-10: 272, 2026-11: 268 |
| At most one report per volunteer per week | pass |  |
| Report weeks start on Monday | pass |  |
| Report links point to that volunteer's events in that week | pass | 0 bad |
| Work claimed in a quiet week is marked as unlogged effort | pass | 0 bad |
| Weeks with recorded events report completed work | pass | 0 bad |
| Blockers in reports match blocker events | pass | 43 references |
| Missing reports carry no content | pass |  |
| Late and on-time labels agree with submitted dates | pass | 0 bad |
| Every assignment shares a required skill; fit label is correct | pass | 0 bad, 70 partial-fit stretch assignments |
| Assigned tasks belong to the assigned project | pass |  |
| Over-capacity volunteers are detectable from assignments | pass | over capacity at some point: SV-004, SV-005, SV-044 |
| Missing reports are 5-30% of expected reports | pass | 22.8% missing, 19.5% late, 57.7% on time (747 expected) |
| Late reports are 5-30% | pass |  |
| Missing reports are spread across volunteers (>=25% have one) | pass | 36 of 43 |
| Quiet days are common but not universal (40-90% of volunteer-days) | pass | 82% of volunteer-days have no recorded contribution |
| Drop-off is occasional (5-40% of cohort) | pass | 8 of 48 volunteers |
| Activity is uneven across volunteers (max >= 2.5x median, min <= median/4) | pass | min 1, median 24, max 76 |
| All required agent scenarios are present | pass | missing: none |
| Scenario SCN-01 (good_match) holds in the data | pass | SV-001 ASG-0001 |
| Scenario SCN-02 (no_suitable_project) holds in the data | pass | SV-002 no_match:SV-002 |
| Scenario SCN-03 (no_suitable_project) holds in the data | pass | SV-003 no_match:SV-003 |
| Scenario SCN-04 (over_capacity) holds in the data | pass | SV-004 ASG-0004 |
| Scenario SCN-05 (missed_report) holds in the data | pass | SV-001 RPT-00005 |
| Scenario SCN-06 (blocker) holds in the data | pass | SV-007 RPT-00084 |
| Scenario SCN-07 (availability_change) holds in the data | pass | SV-005 RPT-00062 |
| Scenario SCN-08 (sensitive_concern) holds in the data | pass | SV-010 RPT-00155 |
| Scenario SCN-09 (drop_off) holds in the data | pass | SV-006 SV-006 |
| Scenario SCN-10 (quiet_week_unlogged_effort) holds in the data | pass | SV-001 RPT-00017 |
| All emails use the reserved example.org domain | pass |  |
| Display names are colour-animal handles, not personal names | pass |  |
| Simulated refs are prefixed so they cannot be mistaken for Git history | pass | 923 refs |
| No real-looking 40-character commit SHAs | pass |  |
| volunteers rows are labelled synthetic | pass |  |
| tasks rows are labelled synthetic | pass |  |
| assignments rows are labelled synthetic | pass |  |
| daily_events rows are labelled synthetic | pass |  |
| weekly_reports rows are labelled synthetic | pass |  |
| No ranking or leaderboard columns | pass |  |
| Sensitive reports are routed to a human and keep details out of structured fields | pass | 10 sensitive reports |
| Re-running with the same seed reproduces every CSV byte for byte | pass | differs: none |

## Counts

- Volunteers: 48; assignments: 99; tasks: 111 (46 from the catalog, 65 synthetic follow-ups)
- Event log rows: 5735 (quiet_day 4292, commit 571, test 200, away 162, pr_review 158, documentation 154, pr_opened 77, pr_merged 55, blocker 32, blocker_resolved 30, stepped_back 4)
- Weekly reports expected: 747
