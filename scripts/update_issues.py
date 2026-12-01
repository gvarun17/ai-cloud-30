#!/usr/bin/env python3
"""Rewrite each day's issue body from its day guide (REST API only).
Keeps the ticks: a task that is checked in the issue stays checked if its text is unchanged.

Usage: python3 scripts/update_issues.py --repo OWNER/REPO [--branch main]
"""
import argparse, json, pathlib, re, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from create_issues import DAYS, section  # noqa: E402
from build_viz import links_for  # noqa: E402
from daily_extras import CONCEPTS, DSA  # noqa: E402


def gh_json(*args, payload=None):
    r = subprocess.run(["gh", "api", *args], input=payload, text=True, capture_output=True)
    if r.returncode != 0:
        sys.exit(r.stderr)
    return json.loads(r.stdout or "null")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--branch", default="main")
    a = ap.parse_args()
    issues = gh_json("--paginate", f"repos/{a.repo}/issues?state=all&per_page=100")
    by_title = {i["title"]: i for i in issues if "pull_request" not in i}
    for f in sorted(DAYS.glob("day-*.md")):
        text = f.read_text()
        title = text.splitlines()[0].lstrip("# ").strip()
        issue = by_title.get(title) or next(
            (i for t2, i in by_title.items() if t2.startswith(title.split(" — ")[0] + " — ")), None)
        if not issue:
            print("no issue for", title); continue
        checked = set(re.findall(r"^- \[x\] (.+)$", issue.get("body") or "", flags=re.M | re.I))
        tasks = section(text, "Tasks")
        tasks = "\n".join(
            l.replace("- [ ] ", "- [x] ", 1) if l.startswith("- [ ] ") and l[6:] in checked else l
            for l in tasks.splitlines() if not l.startswith("<!--"))
        url = f"https://github.com/{a.repo}/blob/{a.branch}/notes/daily-plan/{f.name}"
        day = int(f.stem.split("-")[1]); dl, xl = links_for(day)
        viz = "\n".join([f"- [{CONCEPTS[day][k][0]}]({dl[k]})" for k in (0, 1)] + ([f"- [DSA: {DSA[day][0]}]({xl})"] if xl else []))
        body = (f"📘 **Day guide:** [{f.name}]({url})\n\n"
                f"### Interactive 3D views\n\n{viz}\n\n"
                f"### Time blocks\n\n{section(text, 'Time blocks')}\n\n"
                f"### Tasks\n\n{tasks}\n\n"
                "---\nTick the tasks as you go. Close this issue when the day is done. "
                "Add weak answers to `weak-answers.md`.")
        gh_json("-X", "PATCH", f"repos/{a.repo}/issues/{issue['number']}", "--input", "-",
                payload=json.dumps({"title": title, "body": body}))
        print(f"updated #{issue['number']} ({len(checked)} ticks kept)")


if __name__ == "__main__":
    main()
