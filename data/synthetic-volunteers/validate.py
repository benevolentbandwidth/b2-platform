#!/usr/bin/env python3
"""Validate the B2 synthetic volunteer dataset.

Usage:  python3 validate.py [--data data] [--report validation_report.md] [--skip-determinism]

Exits non-zero if any check fails. Writes a Markdown report.
"""
import argparse
import collections
import csv
import datetime as dt
import hashlib
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate as G  # noqa: E402

REQUIRED_SCENARIOS = ["good_match", "no_suitable_project", "over_capacity", "missed_report", "blocker",
                      "availability_change"]


def load(d, name):
    with open(os.path.join(d, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class V:
    def __init__(self):
        self.rows = []

    def check(self, name, ok, detail=""):
        self.rows.append((name, bool(ok), detail))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(HERE, "data"))
    ap.add_argument("--report", default=os.path.join(HERE, "validation_report.md"))
    ap.add_argument("--skip-determinism", action="store_true")
    a = ap.parse_args()
    D = a.data
    P = {r["project_id"]: r for r in load(D, "projects.csv")}
    T = {r["task_id"]: r for r in load(D, "tasks.csv")}
    S = {r["skill_id"] for r in load(D, "skills.csv")}
    VOL = {r["volunteer_id"]: r for r in load(D, "volunteers.csv")}
    A = load(D, "assignments.csv")
    E = load(D, "daily_events.csv")
    R = load(D, "weekly_reports.csv")
    SC = load(D, "scenarios.csv")
    EV = {e["event_id"]: e for e in E}
    v = V()
    ws, we = G.WINDOW_START, G.WINDOW_END
    day = dt.date.fromisoformat

    # 1. referential integrity ------------------------------------------------
    bad = [e["event_id"] for e in E if e["volunteer_id"] not in VOL or e["project_id"] not in P
           or (e["task_id"] and e["task_id"] not in T)]
    v.check("Events reference known volunteers, projects, tasks", not bad, "%d bad" % len(bad))
    bad = [x for x in A if x["volunteer_id"] not in VOL or (x["project_id"] and x["project_id"] not in P)
           or (x["task_id"] and x["task_id"] not in T)]
    v.check("Assignments reference known volunteers, projects, tasks", not bad, "%d bad" % len(bad))
    bad = [t for t in T.values() if t["project_id"] not in P or any(s not in S for s in t["required_skills"].split(";"))]
    v.check("Tasks use known projects and taxonomy skills", not bad, "%d bad" % len(bad))
    bad = [x for x in VOL.values() if any(kv.split(":")[0] not in S for kv in x["skills"].split(";") if kv)]
    v.check("Volunteer skills come from the taxonomy", not bad, "%d bad" % len(bad))

    # 2. date coverage --------------------------------------------------------
    dates = collections.Counter(e["date"] for e in E)
    missing_days = [d.isoformat() for d in G.daterange(ws, we) if d.isoformat() not in dates]
    v.check("Every day of the window has event-log rows", not missing_days,
            "%d of %d days covered" % ((we - ws).days + 1 - len(missing_days), (we - ws).days + 1))
    out = [e for e in E if not (ws <= day(e["date"]) <= we)]
    v.check("No events outside the window", not out, "%d outside" % len(out))
    bad = []
    for e in E:
        vol = VOL[e["volunteer_id"]]
        d = day(e["date"])
        if d < day(vol["onboarding_date"]) or (vol["drop_off_date"] and d > day(vol["drop_off_date"])):
            bad.append(e["event_id"])
    v.check("Events fall between a volunteer's onboarding and drop-off", not bad, "%d bad" % len(bad))
    months = collections.Counter(e["date"][:7] for e in E if e["event_type"] not in ("quiet_day", "away"))
    v.check("All six months have recorded contributions", len(months) == 6,
            ", ".join("%s: %d" % kv for kv in sorted(months.items())))

    # 3. reports --------------------------------------------------------------
    keys = collections.Counter((r["volunteer_id"], r["week_start"]) for r in R)
    v.check("At most one report per volunteer per week", max(keys.values()) == 1)
    v.check("Report weeks start on Monday", all(day(r["week_start"]).weekday() == 0 for r in R))
    bad = []
    for r in R:
        ids = [i for i in r["linked_event_ids"].split(";") if i]
        for i in ids:
            e = EV.get(i)
            if not e or e["volunteer_id"] != r["volunteer_id"] or not (r["week_start"] <= e["date"] <= r["week_end"]):
                bad.append(r["report_id"])
                break
        if r["status"] != "missing" and len(ids) != int(r["events_in_week"]):
            bad.append(r["report_id"])
    v.check("Report links point to that volunteer's events in that week", not bad, "%d bad" % len(bad))
    bad = [r["report_id"] for r in R if r["status"] != "missing" and int(r["events_in_week"]) == 0
           and r["completed_work"] and r["unlogged_effort"] != "true"]
    v.check("Work claimed in a quiet week is marked as unlogged effort", not bad, "%d bad" % len(bad))
    WORK = {"commit", "test", "documentation", "pr_review", "pr_opened", "pr_merged"}
    bad = [r["report_id"] for r in R if r["status"] != "missing" and not r["completed_work"]
           and any(EV[i]["event_type"] in WORK for i in r["linked_event_ids"].split(";") if i)]
    v.check("Weeks with recorded events report completed work", not bad, "%d bad" % len(bad))
    blk = {e["sim_ref"] for e in E if e["event_type"] == "blocker"}
    refs = [m for r in R for m in re.findall(r"BLK-\d{4}", r["blockers"])]
    v.check("Blockers in reports match blocker events", all(m in blk for m in refs), "%d references" % len(refs))
    bad = [r["report_id"] for r in R if r["status"] == "missing" and (r["submitted_date"] or r["message"])]
    v.check("Missing reports carry no content", not bad)
    bad = [r["report_id"] for r in R if r["status"] == "late" and r["submitted_date"] <= r["due_date"]]
    bad += [r["report_id"] for r in R if r["status"] == "on_time" and r["submitted_date"] > r["due_date"]]
    v.check("Late and on-time labels agree with submitted dates", not bad, "%d bad" % len(bad))

    # 4. task / skill fit -----------------------------------------------------
    bad, partial = [], 0
    for x in A:
        if not x["task_id"]:
            continue
        have = {kv.split(":")[0] for kv in VOL[x["volunteer_id"]]["skills"].split(";") if kv}
        req = set(T[x["task_id"]]["required_skills"].split(";"))
        if not have & req or (x["skill_fit"] == "full") != req.issubset(have):
            bad.append(x["assignment_id"])
        partial += x["skill_fit"] == "partial"
    v.check("Every assignment shares a required skill; fit label is correct", not bad,
            "%d bad, %d partial-fit stretch assignments" % (len(bad), partial))
    bad = [x for x in A if x["task_id"] and T[x["task_id"]]["project_id"] != x["project_id"]]
    v.check("Assigned tasks belong to the assigned project", not bad)

    # 5. capacity -------------------------------------------------------------
    over = set()
    for vid, vol in VOL.items():
        cap = int(vol["weekly_capacity_hours"])
        mine = [x for x in A if x["volunteer_id"] == vid and x["task_id"]]
        for d in G.daterange(ws, we):
            iso = d.isoformat()
            if vol["availability_change_date"] and iso >= vol["availability_change_date"]:
                cap_d = int(vol["capacity_after_change"])
            else:
                cap_d = cap
            load_ = sum(int(x["expected_hours_per_week"]) for x in mine
                        if x["assigned_date"] <= iso and (not x["end_date"] or x["end_date"] >= iso))
            if load_ > cap_d:
                over.add(vid)
                break
    tagged = {k for k, x in VOL.items() if "over_capacity" in x["scenario_tags"]}
    v.check("Over-capacity volunteers are detectable from assignments", tagged <= over,
            "over capacity at some point: %s" % ", ".join(sorted(over)))

    # 6. realistic missingness -------------------------------------------------
    st = collections.Counter(r["status"] for r in R)
    n = len(R)
    v.check("Missing reports are 5-30% of expected reports", 0.05 <= st["missing"] / n <= 0.30,
            "%.1f%% missing, %.1f%% late, %.1f%% on time (%d expected)" % (
                100 * st["missing"] / n, 100 * st["late"] / n, 100 * st["on_time"] / n, n))
    v.check("Late reports are 5-30%", 0.05 <= st["late"] / n <= 0.30)
    vols_missing = {r["volunteer_id"] for r in R if r["status"] == "missing"}
    reporting = {r["volunteer_id"] for r in R}
    v.check("Missing reports are spread across volunteers (>=25% have one)",
            len(vols_missing) >= 0.25 * len(reporting), "%d of %d" % (len(vols_missing), len(reporting)))
    act = collections.Counter(e["event_type"] for e in E)
    active_days = collections.Counter()
    vol_days = collections.Counter()
    for e in E:
        vol_days[(e["volunteer_id"], e["date"])] += 1
        if e["event_type"] not in ("quiet_day", "away"):
            active_days[(e["volunteer_id"], e["date"])] += 1
    quiet_share = 1 - len(active_days) / len(vol_days)
    v.check("Quiet days are common but not universal (40-90% of volunteer-days)", 0.4 <= quiet_share <= 0.9,
            "%.0f%% of volunteer-days have no recorded contribution" % (100 * quiet_share))
    drops = sum(1 for x in VOL.values() if x["drop_off_date"])
    v.check("Drop-off is occasional (5-40% of cohort)", 0.05 <= drops / len(VOL) <= 0.40,
            "%d of %d volunteers" % (drops, len(VOL)))
    per_vol = collections.Counter(e["volunteer_id"] for e in E if e["event_type"] not in ("quiet_day", "away"))
    vals = sorted(per_vol.values())
    med = vals[len(vals) // 2]
    v.check("Activity is uneven across volunteers (max >= 2.5x median, min <= median/4)",
            vals[-1] >= 2.5 * med and vals[0] <= med / 4, "min %d, median %d, max %d" % (
                vals[0], vals[len(vals) // 2], vals[-1]))

    # 7. scenarios ------------------------------------------------------------
    types = {s["scenario_type"] for s in SC}
    v.check("All required agent scenarios are present", set(REQUIRED_SCENARIOS) <= types,
            "missing: %s" % (set(REQUIRED_SCENARIOS) - types or "none"))
    RR = {r["report_id"]: r for r in R}
    AA = {x["assignment_id"]: x for x in A if x["assignment_id"]}
    for s in SC:
        t, ref = s["scenario_type"], s["ref_id"]
        if t == "good_match":
            x = AA[ref]
            ok = float(x["match_score"]) >= 0.7 and x["skill_fit"] == "full"
        elif t == "no_suitable_project":
            ok = any(x["volunteer_id"] == s["volunteer_id"] and x["status"] == "no_match" for x in A) and \
                 s["volunteer_id"] not in per_vol
        elif t == "over_capacity":
            ok = s["volunteer_id"] in over
        elif t == "missed_report":
            ok = RR[ref]["status"] == "missing" and int(RR[ref]["events_in_week"]) > 0
        elif t == "blocker":
            ok = bool(RR[ref]["blockers"]) and bool(RR[ref]["help_needed"])
        elif t == "availability_change":
            ok = "h/week" in RR[ref]["message"] and bool(VOL[s["volunteer_id"]]["availability_change_date"])
        elif t == "sensitive_concern":
            ok = RR[ref]["route_to_human"] == "true"
        elif t == "drop_off":
            ok = bool(VOL[ref]["drop_off_date"])
        elif t == "quiet_week_unlogged_effort":
            ok = RR[ref]["unlogged_effort"] == "true" and int(RR[ref]["events_in_week"]) == 0
        else:
            ok = False
        v.check("Scenario %s (%s) holds in the data" % (s["scenario_id"], t), ok, "%s %s" % (s["volunteer_id"], ref))

    # 8. privacy and labelling --------------------------------------------------
    v.check("All emails use the reserved example.org domain",
            all(x["email"].endswith("@example.org") for x in VOL.values()))
    pat = re.compile(r"^(%s) (%s)$" % ("|".join(G.COLORS), "|".join(G.ANIMALS)))
    v.check("Display names are colour-animal handles, not personal names",
            all(pat.match(x["display_name"]) for x in VOL.values()))
    refs = [e["sim_ref"] for e in E if e["sim_ref"]]
    v.check("Simulated refs are prefixed so they cannot be mistaken for Git history",
            all(r.startswith(("sim-", "SIM-", "BLK-")) for r in refs), "%d refs" % len(refs))
    sha = [e for e in E if re.search(r"\b[0-9a-f]{40}\b", e["description"] + e["sim_ref"])]
    v.check("No real-looking 40-character commit SHAs", not sha)
    for name, rows in (("volunteers", VOL.values()), ("tasks", T.values()), ("assignments", A),
                       ("daily_events", E), ("weekly_reports", R)):
        v.check("%s rows are labelled synthetic" % name, all(r.get("is_synthetic") == "true" for r in rows))
    cols = set()
    for name in ("volunteers.csv", "assignments.csv", "daily_events.csv", "weekly_reports.csv"):
        with open(os.path.join(D, name)) as f:
            cols |= set(next(csv.reader(f)))
    v.check("No ranking or leaderboard columns", not [c for c in cols if "rank" in c or "leader" in c])
    v.check("Sensitive reports are routed to a human and keep details out of structured fields",
            all("details withheld" in r["blockers"] for r in R if r["route_to_human"] == "true"),
            "%d sensitive reports" % sum(r["route_to_human"] == "true" for r in R))

    # 9. determinism ------------------------------------------------------------
    if not a.skip_determinism:
        with open(os.path.join(D, "manifest.txt")) as f:
            man = dict(l.strip().split("=", 1) for l in f if "=" in l)
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, os.path.join(HERE, "generate.py"), "--out", tmp,
                            "--seed", man["seed"], "--volunteers", man["volunteers"]],
                           check=True, capture_output=True)
            diff = []
            for fn in sorted(os.listdir(D)):
                if fn.endswith(".csv"):
                    h1 = hashlib.sha256(open(os.path.join(D, fn), "rb").read()).hexdigest()
                    h2 = hashlib.sha256(open(os.path.join(tmp, fn), "rb").read()).hexdigest()
                    if h1 != h2:
                        diff.append(fn)
        v.check("Re-running with the same seed reproduces every CSV byte for byte", not diff,
                "differs: %s" % (", ".join(diff) or "none"))

    # report ------------------------------------------------------------------
    fails = [r for r in v.rows if not r[1]]
    lines = ["# Validation report", "",
             "Dataset: `%s`  " % os.path.relpath(D, HERE),
             "Result: **%s** (%d checks, %d failed)" % ("PASS" if not fails else "FAIL", len(v.rows), len(fails)), "",
             "| Check | Result | Detail |", "|---|---|---|"]
    for name, ok, detail in v.rows:
        lines.append("| %s | %s | %s |" % (name, "pass" if ok else "**FAIL**", str(detail).replace("|", "/")))
    lines += ["", "## Counts", "",
              "- Volunteers: %d; assignments: %d; tasks: %d (%d from the catalog, %d synthetic follow-ups)" % (
                  len(VOL), len([x for x in A if x["task_id"]]), len(T),
                  sum(1 for t in T.values() if not t["title"].startswith("Follow-up:")),
                  sum(1 for t in T.values() if t["title"].startswith("Follow-up:"))),
              "- Event log rows: %d (%s)" % (len(E), ", ".join("%s %d" % kv for kv in act.most_common())),
              "- Weekly reports expected: %d" % len(R)]
    with open(a.report, "w") as f:
        f.write("\n".join(lines) + "\n")
    for name, ok, detail in v.rows:
        print("%s  %s  %s" % ("PASS" if ok else "FAIL", name, detail))
    print("\n%d checks, %d failed -> %s" % (len(v.rows), len(fails), a.report))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
