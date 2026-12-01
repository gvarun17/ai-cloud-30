#!/usr/bin/env python3
"""Create one GitHub issue per day from notes/daily-plan/day-XX.md (REST API only).

Each issue gets:
  - title: the H1 line of the day file
  - body: link to the day guide, the time blocks, and the Tasks checklist
  - labels: week-N, plus cert/project/exam labels
  - milestone: Week N (due on the last day of that week)

Usage:
  gh auth login               # once
  python3 scripts/create_issues.py --repo OWNER/REPO [--dry-run]

The script is idempotent: it skips a day whose issue title already exists.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DAYS = ROOT / "notes" / "daily-plan"

WEEKS = {
    1: ("Week 1: Cloud core + platform", "2026-12-06", range(1, 8)),
    2: ("Week 2: LLMs + RAG", "2026-12-13", range(8, 15)),
    3: ("Week 3: Agents + evals", "2026-12-20", range(15, 22)),
    4: ("Week 4: Interview mode", "2026-12-29", range(22, 31)),
}

LABELS = {
    "week-1": "1d76db", "week-2": "0e8a16", "week-3": "fbca04", "week-4": "d93f0b",
    "exam-day": "b60205", "cert:AIF-C01": "5319e7", "cert:AI-300": "0052cc",
    "cert:AIP-C01": "c5def5", "project:P1": "bfdadc", "project:P2": "fef2c0",
    "project:P3": "d4c5f9", "interview": "ededed",
}


def gh(*args, check=True, capture=True):
    res = subprocess.run(["gh", *args], text=True, capture_output=capture)
    if check and res.returncode != 0:
        sys.exit(f"gh {' '.join(args)} failed:\n{res.stderr}")
    return res.stdout


def week_of(day):
    for n, (_, _, r) in WEEKS.items():
        if day in r:
            return n
    raise ValueError(day)


def section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else ""


def labels_for(day, text):
    labels = [f"week-{week_of(day)}", "interview"]
    if "EXAM" in text.splitlines()[0]:
        labels.append("exam-day")
    if day <= 11:
        labels.append("cert:AIF-C01")
    elif day <= 18:
        labels.append("cert:AI-300")
    else:
        labels.append("cert:AIP-C01")
    for p in ("P1", "P2", "P3"):
        if re.search(rf"\b{p}\b", text):
            labels.append(f"project:{p}")
    return labels


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="OWNER/REPO")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    if not a.dry_run:
        for name, color in LABELS.items():
            r = subprocess.run(["gh", "api", f"repos/{a.repo}/labels", "-f", f"name={name}",
                                "-f", f"color={color}"], text=True, capture_output=True)
            if r.returncode != 0 and "already_exists" not in r.stdout + r.stderr:
                sys.exit(f"label {name} failed:\n{r.stderr}")
        existing_ms = json.loads(gh("api", f"repos/{a.repo}/milestones?state=all&per_page=100"))
        ms_titles = {m["title"] for m in existing_ms}
        for title, due, _ in WEEKS.values():
            if title not in ms_titles:
                gh("api", f"repos/{a.repo}/milestones", "-f", f"title={title}",
                   "-f", f"due_on={due}T23:59:59Z")
        existing = json.loads(gh("api", "--paginate", f"repos/{a.repo}/issues?state=all&per_page=100"))
        existing_titles = {i["title"] for i in existing}
        ms_by_title = {m["title"]: m["number"] for m in
                       json.loads(gh("api", f"repos/{a.repo}/milestones?state=all&per_page=100"))}
    else:
        existing_titles = set()

    for f in sorted(DAYS.glob("day-*.md")):
        day = int(f.stem.split("-")[1])
        text = f.read_text()
        title = text.splitlines()[0].lstrip("# ").strip()
        if title in existing_titles:
            print(f"skip (exists): {title}")
            continue
        url = f"https://github.com/{a.repo}/blob/{a.branch}/notes/daily-plan/{f.name}"
        body = (
            f"📘 **Day guide:** [{f.name}]({url})\n\n"
            f"### Time blocks\n\n{section(text, 'Time blocks')}\n\n"
            f"### Tasks\n\n{chr(10).join(l for l in section(text, 'Tasks').splitlines() if not l.startswith('<!--'))}\n\n"
            "---\nTick the tasks as you go. Close this issue when the day is done. "
            "Add weak answers to `weak-answers.md`."
        )
        milestone = WEEKS[week_of(day)][0]
        labels = labels_for(day, text)
        if a.dry_run:
            print(f"--- {title}\nlabels={labels} milestone={milestone}\n{body[:300]}...\n")
            continue
        payload = json.dumps({"title": title, "body": body, "labels": labels,
                              "milestone": ms_by_title[milestone]})
        res = subprocess.run(["gh", "api", f"repos/{a.repo}/issues", "--input", "-"],
                             input=payload, text=True, capture_output=True)
        if res.returncode != 0:
            sys.exit(f"issue create failed for {title}:\n{res.stderr}")
        print(f"created: {title}")


if __name__ == "__main__":
    main()
