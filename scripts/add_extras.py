#!/usr/bin/env python3
"""Write sections 4 (system design concepts) and 5 (DSA) into each day guide,
and add matching tasks. Safe to run again: it replaces the sections it wrote before."""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from daily_extras import CONCEPTS, DSA, LC, PAGES_BASE, MIRROR_BASE  # noqa: E402
from build_viz import links_for  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
START, END = "<!-- extras:start -->", "<!-- extras:end -->"
TSTART, TEND = "<!-- extras-tasks:start -->", "<!-- extras-tasks:end -->"


def link(url):
    return f"[open the interactive 3D view]({url}) · [mirror]({url.replace(PAGES_BASE, MIRROR_BASE)})"


def concepts_md(day):
    dl, _ = links_for(day)
    out = ["## 4. System design and architecture — 2 concepts", "",
           "Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.", ""]
    for i, (name, what, trade, line) in enumerate(CONCEPTS[day], 1):
        out += [f"### 4.{i} {name}", "", f"- **What:** {what}", f"- **When / trade-off:** {trade}",
                f"- **Say it in an interview:** {line}", f"- **Interactive:** {link(dl[i - 1])}", ""]
    return out


def dsa_md(day):
    title, ideas, probs = DSA[day]
    _, xl = links_for(day)
    out = [f"## 5. DSA — {title}", ""] + ([f"**Interactive:** {link(xl)} — watch the algorithm run step by step, with the code line.", ""] if xl else []) + [
           "Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.", "",
           "**Key ideas**", ""] + [f"- {x}" for x in ideas] + [""]
    if probs:
        out += ["**Practice**", "", "| Problem | Level |", "| --- | --- |"]
        for name, level, slug in probs:
            cell = f"[{name}]({LC}{slug}/)" if slug else name
            out.append(f"| {cell} | {level} |")
        out.append("")
    return out


def tasks_md(day):
    a, b = (c[0] for c in CONCEPTS[day])
    title, _, probs = DSA[day]
    lines = [f"- [ ] Design concepts: {a}; {b} (explain each aloud in 1 minute)"]
    if probs:
        names = ", ".join(p[0] for p in probs)
        lines.append(f"- [ ] DSA ({title}): {names}")
    return lines


def main():
    for f in sorted((ROOT / "days").glob("day-*.md")):
        day = int(f.stem.split("-")[1])
        s = f.read_text()
        s = re.sub(rf"\n{re.escape(START)}.*?{re.escape(END)}\n", "\n", s, flags=re.S)
        s = re.sub(rf"{re.escape(TSTART)}\n.*?{re.escape(TEND)}\n", "", s, flags=re.S)
        s = re.sub(r"^- \[ \] Python:.*\n", "", s, flags=re.M)
        s = s.replace("Python practice + questions aloud", "DSA practice + questions aloud")
        block = "\n".join([START, ""] + concepts_md(day) + ["---", ""] + dsa_md(day) + [END]) + "\n"
        marker = "\n---\n\n## Tasks"
        if marker not in s:
            sys.exit(f"no Tasks marker in {f}")
        s = s.replace(marker, "\n---\n\n" + block + "\n---\n\n## Tasks", 1)
        # add tasks right after the "## Tasks" heading block's first blank line
        s = re.sub(r"(## Tasks\n\n)", r"\1" + TSTART + "\n" + "\n".join(tasks_md(day)) + "\n" + TEND + "\n",
                   s, count=1)
        f.write_text(s)
        print("updated", f.name)


if __name__ == "__main__":
    main()
