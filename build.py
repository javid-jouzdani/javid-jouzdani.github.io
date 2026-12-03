"""Generate projects/<slug>.html and the home-page cards from projects.toml.

Usage: python build.py   (standard library only, Python 3.11+)
"""

from __future__ import annotations

import re
import tomllib
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://javid-jouzdani.github.io"
DEFAULT_CAPTION = "Illustrative workflow. Not the original proprietary architecture."

LINKEDIN = "https://www.linkedin.com/in/javid-jouzdani/"
GITHUB = "https://github.com/javid-jouzdani/"
SCHOLAR = "https://scholar.google.com.au/citations?user=zjTf6N8AAAAJ&amp;hl=en"


def inline(text: str) -> str:
    """Escape text, then turn **x** into <strong>x</strong>."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escape(text))


def paragraphs(text: str) -> str:
    parts = [p.strip() for p in text.strip().split("\n\n") if p.strip()]
    return "\n".join(f"<p>{inline(' '.join(p.split()))}</p>" for p in parts)


# ---------------------------------------------------------------- diagram

W, BOX_H, ROW_GAP = 560, 72, 52


def _row_boxes(n: int) -> list[tuple[float, float]]:
    """(x, width) for n boxes spread across the canvas."""
    if n == 1:
        w = 300.0
        return [((W - w) / 2, w)]
    gap = 40.0 if n == 2 else 20.0
    w = (W - (n - 1) * gap) / n
    return [(i * (w + gap), w) for i in range(n)]


def diagram_svg(rows: list[list[str]], label: str) -> str:
    height = len(rows) * BOX_H + (len(rows) - 1) * ROW_GAP + 4
    out: list[str] = []
    layout = []
    for r, row in enumerate(rows):
        y = 2 + r * (BOX_H + ROW_GAP)
        boxes = _row_boxes(len(row))
        layout.append((y, [x + w / 2 for x, w in boxes]))
        size = 15 if len(row) >= 3 else 17
        for (x, w), raw in zip(boxes, row):
            accent = raw.startswith("*")
            lines = raw.lstrip("*").split("\n")
            cls = "dg-box accent" if accent else "dg-box"
            out.append(
                f'<rect class="{cls}" x="{x + 1:.1f}" y="{y}" width="{w - 2:.1f}" '
                f'height="{BOX_H}" rx="12"/>'
            )
            cx, cy = x + w / 2, y + BOX_H / 2
            first = cy - (len(lines) - 1) * (size * 0.62) + size * 0.35
            spans = "".join(
                f'<tspan x="{cx:.1f}" y="{first + i * size * 1.24:.1f}">{escape(t)}</tspan>'
                for i, t in enumerate(lines)
            )
            out.append(f'<text class="dg-text" font-size="{size}">{spans}</text>')

    for (y1, top), (y2, bottom) in zip(layout, layout[1:]):
        start, end = y1 + BOX_H, y2
        if len(top) == 1 and len(bottom) == 1:
            paths = [f"M{top[0]:.1f} {start}V{end - 2}"]
        else:
            mid = (start + end) / 2
            xs = top + bottom
            paths = [f"M{x:.1f} {start}V{mid}" for x in top]
            paths.append(f"M{min(xs):.1f} {mid}H{max(xs):.1f}")
            paths += [f"M{x:.1f} {mid}V{end - 2}" for x in bottom]
        paths += [f"M{x - 6:.1f} {end - 10}L{x:.1f} {end - 2}L{x + 6:.1f} {end - 10}" for x in bottom]
        out.append(f'<path class="dg-line" d="{" ".join(paths)}"/>')

    return (
        f'<svg class="diagram" viewBox="0 0 {W} {height}" role="img" '
        f'aria-label="{escape(label)}">' + "".join(out) + "</svg>"
    )


def diagram_label(rows: list[list[str]]) -> str:
    steps = [", ".join(b.lstrip("*").replace("\n", " ") for b in row) for row in rows]
    return "Diagram: " + " → ".join(steps)


# ---------------------------------------------------------------- page parts

def icon_links() -> str:
    return f"""<ul class="links small" aria-label="Profiles">
        <li><a href="{LINKEDIN}" rel="noopener">LinkedIn</a></li>
        <li><a href="{GITHUB}" rel="noopener">GitHub</a></li>
        <li><a href="{SCHOLAR}" rel="noopener">Google Scholar</a></li>
      </ul>"""


def section(heading: str, body: str) -> str:
    return f'<section class="block">\n<h2>{escape(heading)}</h2>\n{paragraphs(body)}\n</section>'


def project_page(p: dict, prev: dict, nxt: dict) -> str:
    title = escape(p["title"])
    desc = escape(" ".join(p["summary"].split()))
    url = f"{SITE}/projects/{p['slug']}.html"
    tags = "".join(f"<li>{escape(t)}</li>" for t in p["tags"])
    tools = "".join(f"<li>{escape(t)}</li>" for t in p.get("tools", []))
    outcomes = "\n".join(
        f'<div class="outcome"><p class="outcome-value">{escape(o["value"])}</p>'
        f'<p>{inline(o["label"])}</p></div>'
        for o in p["outcomes"]
    )
    blocks = [section("The problem", p["problem"]), section("What I built", p["built"])]
    blocks.append(
        f'<figure class="figure">{diagram_svg(p["diagram"], diagram_label(p["diagram"]))}'
        f'<figcaption>{escape(p.get("diagram_caption", DEFAULT_CAPTION))}</figcaption></figure>'
    )
    blocks.append(section("My personal contribution", p["contribution"]))
    if p.get("adoption"):
        blocks.append(section("How we supported adoption", p["adoption"]))
    if p.get("extra"):
        blocks.append(section(p["extra_heading"], p["extra"]))
    blocks.append(f'<section class="outcomes" aria-label="Outcome">\n<p class="eyebrow">Outcome</p>\n{outcomes}\n</section>')
    blocks.append(section("Where this applies", p["applies"]))
    if tools:
        blocks.append(f'<section class="block"><h2>Tools &amp; methods</h2><ul class="chips">{tools}</ul></section>')
    body = "\n\n".join(blocks)

    return f"""<!doctype html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | Javid Jouzdani</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{title} | Javid Jouzdani">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta name="twitter:card" content="summary">
  <meta name="color-scheme" content="light dark">
  <link rel="icon" href="../favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="../styles.css">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <!-- Generated by build.py from projects.toml. Edit those files, not this one. -->

  <header class="site-header">
    <nav class="nav wrap" aria-label="Sections">
      <a class="brand" href="../" aria-label="Javid Jouzdani, home">JJ</a>
      <ul>
        <li><a href="../#about">About</a></li>
        <li><a href="../#work">Work</a></li>
        <li><a href="../#experience">Experience</a></li>
        <li><a href="../#research">Research</a></li>
      </ul>
    </nav>
  </header>

  <main id="main" class="wrap project">
    <p class="crumbs"><a href="../#work">← All work</a></p>
    <header class="project-head">
      <p class="eyebrow">{escape(p["meta"])}</p>
      <h1>{title}</h1>
      <ul class="tags">{tags}</ul>
    </header>

{body}

    <nav class="pager" aria-label="More case studies">
      <a href="{prev['slug']}.html"><span>Previous</span>{escape(prev['title'])}</a>
      <a href="{nxt['slug']}.html" class="next"><span>Next</span>{escape(nxt['title'])}</a>
    </nav>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <p>© 2026 Javid Jouzdani</p>
      {icon_links()}
    </div>
  </footer>
</body>
</html>
"""


def card(p: dict) -> str:
    return f"""        <article class="card">
          <p class="card-meta">{escape(p["meta"])}</p>
          <h3><a class="stretched" href="projects/{p["slug"]}.html">{escape(p["title"])}</a></h3>
          <p class="metric">{inline(p["card_metric"])}</p>
          <p>{inline(" ".join(p["summary"].split()))}</p>
          <p class="more" aria-hidden="true">Read the case study →</p>
        </article>"""


def main() -> None:
    projects = tomllib.loads((ROOT / "projects.toml").read_text(encoding="utf-8"))["project"]
    out_dir = ROOT / "projects"
    out_dir.mkdir(exist_ok=True)
    keep = set()
    for i, p in enumerate(projects):
        prev, nxt = projects[i - 1], projects[(i + 1) % len(projects)]
        path = out_dir / f"{p['slug']}.html"
        path.write_text(project_page(p, prev, nxt), encoding="utf-8", newline="\n")
        keep.add(path.name)
    for stale in out_dir.glob("*.html"):
        if stale.name not in keep:
            stale.unlink()

    index = ROOT / "index.html"
    html = index.read_text(encoding="utf-8")
    cards = '      <div class="cards">\n' + "\n".join(card(p) for p in projects) + "\n      </div>"
    html, n = re.subn(
        r"(<!-- cards:start[^>]*-->\n).*?(\s*<!-- cards:end -->)",
        lambda m: m.group(1) + cards + m.group(2),
        html,
        flags=re.S,
    )
    if n != 1:
        raise SystemExit("cards markers not found in index.html")
    index.write_text(html, encoding="utf-8", newline="\n")
    print(f"built {len(projects)} project pages")


if __name__ == "__main__":
    main()
