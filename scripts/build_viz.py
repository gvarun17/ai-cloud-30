#!/usr/bin/env python3
"""Generate the interactive 3D pages in viz/ from scripts/viz_design.py (design scenes)
and viz/assets/dsa-tracers.js (DSA tracers). Re-run after editing either file."""
import html
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from daily_extras import CONCEPTS, DSA, PAGES_BASE, REPO  # noqa: E402
from viz_design import SCENES  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
VIZ = ROOT / "viz"
NOTES = f"https://github.com/{REPO}/blob/main/notes/"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:48]


def design_path(day, i):
    return f"design/d{day:02d}-{i}-{slug(CONCEPTS[day][i - 1][0])}.html"


def dsa_path(day):
    return f"dsa/d{day:02d}-{slug(DSA[day][0])}.html"


HEAD = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title><link rel="stylesheet" href="../assets/viz.css"></head><body><div class="wrap">
<header class="top"><a class="btn" href="{notes}" title="Day notes">‹</a><div class="logo">3D</div>
<h1>{title}<small>{kicker}</small></h1><a class="btn" href="../index.html">All</a></header>"""

CONTROLS = """<div class="controls"><div class="row"><button class="btn" id="spd">1×</button>
<button class="btn" id="prev">‹</button><button class="btn primary" id="play">PLAY</button>
<button class="btn" id="next">STEP</button><button class="btn" id="reset">↺</button></div></div>"""


def design_page(day, i, sc):
    name, what, trade, line = CONCEPTS[day][i - 1]
    data = dict(nodes=sc["nodes"], links=sc.get("links", []), zones=sc.get("zones", []), steps=sc["steps"],
                concept=dict(what=what, trade=trade, line=line))
    return (HEAD.format(title=html.escape(name), kicker=f"Day {day:02d} · System design concept {i}", notes=f"{NOTES}system-design-architecture/day-{day:02d}.md#{i}-{slug(name)}")
            + """<div class="grid2"><div><div class="stage"><div class="views"><button class="btn on" data-view="3d">3D</button>
<button class="btn" data-view="seq">Sequence</button></div><canvas id="cv"></canvas><div id="seq" class="seq"></div>
<div class="hint">drag · pinch · double-tap</div></div>
<div class="legend"><span><i style="background:#38d39f"></i>ok</span><span><i style="background:#ffb347"></i>under load</span><span><i style="background:#ff5d6c"></i>failed</span><span><i style="background:#5cc8ff"></i>new / in flight</span></div></div>
<div><div class="panel"><div class="ph"><h2>Step details</h2><button class="btn" id="pbtn">‹ Overview</button></div><div class="pb" id="pb"></div></div></div></div></div>"""
            + CONTROLS + f"""<script src="../assets/engine.js"></script><script>Viz.design({json.dumps(data, ensure_ascii=False)});</script></body></html>""")


def dsa_page(day):
    title, ideas, probs = DSA[day]
    key = f"d{day:02d}"
    lis = "".join(f"<li>{html.escape(x)}</li>" for x in ideas)
    return (HEAD.format(title=html.escape(title), kicker=f"Day {day:02d} · DSA", notes=f"{NOTES}DSA/day-{day:02d}.md")
            + f"""<div class="grid2"><div><div class="stage"><canvas id="cv"></canvas>
<div class="hint">drag · pinch · double-tap</div></div>
<div class="panel"><div class="ph"><h2>Step details</h2></div><div class="pb" id="pb"></div></div></div>
<div><div class="panel"><div class="ph"><h2 id="ptitle">Problem</h2><a class="btn" id="lc" target="_blank" rel="noopener">LeetCode ↗</a></div>
<div class="pb"><div class="sub" id="prob"></div><ul class="body" style="margin:8px 0 0;padding-left:18px">{lis}</ul>
<div class="code" id="code"></div></div></div></div></div></div>"""
            + CONTROLS + f"""<script src="../assets/engine.js"></script><script src="../assets/dsa-tracers.js"></script>
<script>const D=Viz.DSA.{key};document.getElementById('ptitle').textContent=D.title;document.getElementById('prob').textContent=D.problem;
const lc=document.getElementById('lc');if(D.slug)lc.href='https://leetcode.com/problems/'+D.slug+'/';else lc.style.display='none';
Viz.dsa(D,D.run.bind(D));</script></body></html>""")


def index_page(entries):
    body = []
    for week, items in entries:
        body.append(f"<h2>{week}</h2>")
        body += [f'<a href="{p}">{html.escape(t)}<br><small>{html.escape(k)}</small></a>' for p, t, k in items]
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>3D study lab</title><link rel="stylesheet" href="assets/viz.css"></head><body><div class="wrap idx">
<header class="top"><div class="logo">3D</div><h1>30-day interactive study lab<small>System design concepts and DSA patterns</small></h1></header>
{''.join(body)}</div></body></html>"""


def main():
    missing = [(d, i) for d in range(1, 31) for i in (1, 2) if (d, i) not in SCENES]
    if missing:
        sys.exit(f"missing scenes: {missing}")
    js = (VIZ / "assets" / "dsa-tracers.js").read_text()
    weeks = {1: range(1, 8), 2: range(8, 15), 3: range(15, 22), 4: range(22, 31)}
    entries = []
    for w, days in weeks.items():
        items = []
        for d in days:
            for i in (1, 2):
                p = design_path(d, i)
                (VIZ / p).parent.mkdir(parents=True, exist_ok=True)
                (VIZ / p).write_text(design_page(d, i, SCENES[(d, i)]))
                items.append((p, CONCEPTS[d][i - 1][0], f"Day {d:02d} · design"))
            if f"T.d{d:02d} = " in js:
                p = dsa_path(d)
                (VIZ / p).parent.mkdir(parents=True, exist_ok=True)
                (VIZ / p).write_text(dsa_page(d))
                items.append((p, DSA[d][0], f"Day {d:02d} · DSA"))
        entries.append((f"Week {w}", items))
    (VIZ / "index.html").write_text(index_page(entries))
    print(sum(len(i) for _, i in entries), "pages")


def links_for(day):
    """Used by update_issues.py: (design links [2], dsa link or None)."""
    js = (VIZ / "assets" / "dsa-tracers.js").read_text()
    d = [PAGES_BASE + design_path(day, i) for i in (1, 2)]
    return d, (PAGES_BASE + dsa_path(day) if f"T.d{day:02d} = " in js else None)


if __name__ == "__main__":
    main()
