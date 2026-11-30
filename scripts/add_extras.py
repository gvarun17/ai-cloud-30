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


def load(kind):
    """lessons/<kind>/*.md hold blocks that start with a line '=== key ==='."""
    out = {}
    for f in sorted((ROOT / "lessons" / kind).glob("*.md")):
        key = None
        for line in f.read_text().splitlines():
            m = re.match(r"^=== (.+) ===$", line)
            if m:
                key = m.group(1).strip(); out[key] = []
            elif key:
                out[key].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


DESIGN, DSAL, DEEP = load("design"), load("dsa"), load("deep")


def link(url):
    return f"[open the interactive 3D view]({url}) · [mirror]({url.replace(PAGES_BASE, MIRROR_BASE)})"


def concepts_md(day):
    dl, _ = links_for(day)
    out = ["## 4. System design and architecture — 2 concepts", "",
           "Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.", ""]
    for i, (name, what, trade, line) in enumerate(CONCEPTS[day], 1):
        key = f"d{day:02d}-{i}"
        if key in DESIGN:
            out += [f"### 4.{i} {name}", "", f"**Interactive:** {link(dl[i - 1])}", "", DESIGN[key], ""]
            continue
        out += [f"### 4.{i} {name}", "", f"- **What:** {what}", f"- **When / trade-off:** {trade}",
                f"- **Say it in an interview:** {line}", f"- **Interactive:** {link(dl[i - 1])}", ""]
    return out


def dsa_md(day):
    title, ideas, probs = DSA[day]
    _, xl = links_for(day)
    out = [f"## 5. DSA — {title}", ""] + ([f"**Interactive:** {link(xl)} — watch the algorithm run step by step, with the code line.", ""] if xl else []) + [
           "Do this in the DSA block (16:30 on normal days; any free 45 minutes on other days). Say the approach and its time/space complexity before you code.", "",
           "**Key ideas**", ""] + [f"- {x}" for x in ideas] + [""]
    key = f"d{day:02d}"
    if key in DSAL:
        return out[:4] + [DSAL[key], ""] if not xl else out[:6] + [DSAL[key], ""]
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


DSTART, DEND = "<!-- deep:{k}:start -->", "<!-- deep:{k}:end -->"


def insert_deep(s, day, kind, section_prefix, before):
    key = f"d{day:02d} {kind}"
    st, en = DSTART.format(k=kind), DEND.format(k=kind)
    s = re.sub(rf"{re.escape(st)}\n.*?{re.escape(en)}\n\n", "", s, flags=re.S)
    if key not in DEEP:
        return s
    block = f"{st}\n{DEEP[key]}\n{en}\n\n"
    m = re.search(rf"^## {re.escape(section_prefix)}.*$", s, flags=re.M)
    if not m:
        return s
    nxt = re.search(r"^(## |---$)", s[m.end():], flags=re.M)
    sec_end = m.end() + (nxt.start() if nxt else len(s) - m.end())
    sec = s[m.end():sec_end]
    pos = None
    for h in before:
        k = re.search(rf"^### {re.escape(h)}", sec, flags=re.M)
        if k:
            pos = m.end() + k.start(); break
    if pos is None:
        pos = sec_end
    return s[:pos] + block + s[pos:]


def main():
    for f in sorted((ROOT / "days").glob("day-*.md")):
        day = int(f.stem.split("-")[1])
        s = f.read_text()
        s = re.sub(rf"\n{re.escape(START)}.*?{re.escape(END)}\n", "\n", s, flags=re.S)
        s = re.sub(rf"{re.escape(TSTART)}\n.*?{re.escape(TEND)}\n", "", s, flags=re.S)
        s = re.sub(r"^- \[ \] Python:.*\n", "", s, flags=re.M)
        s = re.sub(r"\n---\n(?:\s*\n---\n)+", "\n---\n", s)
        s = s.replace("Python practice + questions aloud", "DSA practice + questions aloud")
        block = "\n".join([START, ""] + concepts_md(day) + ["---", ""] + dsa_md(day) + [END]) + "\n"
        marker = "\n---\n\n## Tasks"
        if marker not in s:
            sys.exit(f"no Tasks marker in {f}")
        s = s.replace(marker, "\n---\n\n" + block + "\n---\n\n## Tasks", 1)
        # add tasks right after the "## Tasks" heading block's first blank line
        s = re.sub(r"(## Tasks\n\n)", r"\1" + TSTART + "\n" + "\n".join(tasks_md(day)) + "\n" + TEND + "\n",
                   s, count=1)
        s = insert_deep(s, day, "interview", "1. Interview prep", ["Questions to answer aloud", "Mock", "Practice", "Steps", "A 3-minute", "Questions"])
        s = insert_deep(s, day, "cert", "2. Certification", ["Self-check", "Steps", "Last-day", "Exam-day", "Review", "Map"])
        f.write_text(s)
        print("updated", f.name)


if __name__ == "__main__":
    main()
