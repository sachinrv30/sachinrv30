#!/usr/bin/env python3
"""Generate every SVG in assets/ from one place.

Standard library only. Output is deterministic, so CI can run this script and
fail if the committed assets are out of date (see .github/workflows/readme-check.yml).

Usage:
    python scripts/build_assets.py

To change the technology list, the focus areas, or the social buttons, edit the
CONFIG section below and run the script again. See docs/MAINTENANCE.md.
"""
from __future__ import annotations

import math
import random
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# --------------------------------------------------------------------------
# DESIGN TOKENS (mirrors docs/DESIGN_SYSTEM.md)
# --------------------------------------------------------------------------
OBSIDIAN = "#080B12"
NAVY = "#0D1422"
CYAN = "#22D3EE"
ICE = "#60A5FA"
VIOLET = "#A78BFA"
MAGENTA = "#F472B6"
CORAL = "#FB923C"
LIME = "#A3E635"
WHITE = "#F8FAFC"
MUTED = "#94A3B8"
LINE = "#1E293B"  # hairline borders on navy
DIM = "#475569"   # dashed outlines for "in progress" chips
FONT = "'SF Pro Display','Inter','Segoe UI','Helvetica Neue',Arial,sans-serif"

# --------------------------------------------------------------------------
# CONFIG: edit these, then run the script
# --------------------------------------------------------------------------
# (label, used_in_public_projects)
#   True  -> filled chip: verified in a public repository
#   False -> outlined chip: studied or in progress. Promote to True once a
#            public repo demonstrates it.
STACK: list[tuple[str, list[tuple[str, bool]]]] = [
    ("Languages", [("Python", True), ("JavaScript", True), ("HTML", True),
                   ("CSS", False), ("Java", False), ("C++", False)]),
    ("Frontend", [("React", True), ("Vite", True), ("HTML", True),
                  ("CSS", False), ("JavaScript", True)]),
    ("Backend", [("FastAPI", True), ("Flask", True), ("Node.js", True),
                 ("Express", True), ("Django", False)]),
    ("Databases", [("MongoDB", True), ("SQLite", True), ("MySQL", False),
                   ("SQL", False)]),
    ("AI and data", [("Machine learning", True), ("AI agents", True),
                     ("NLP", False), ("Data analysis", False),
                     ("PyTorch", False), ("Scikit-learn", False)]),
    ("Tools", [("Git", True), ("GitHub", True),
                                  ("GitHub Actions", True), ("Docker", True),
                                  ("Linux", False)]),
]

# (glyph, title, description). Descriptions wrap automatically.
FOCUS: list[tuple[str, str, str]] = [
    ("spark", "AI-powered applications",
     "Agents and dashboards that turn raw information into something usable."),
    ("nodes", "Machine learning",
     "Classification and early-warning models, built as deployable pipelines."),
    ("layers", "Full-stack engineering",
     "React and Node interfaces backed by real data models and clear APIs."),
    ("server", "Backend systems",
     "Containerized FastAPI and Flask services with well-defined boundaries."),
    ("loop", "Intelligent automation",
     "Systems that recommend the next action instead of only raising alerts."),
    ("atom", "Research experimentation",
     "Exploring where quantum and classical computing meet."),
]

# (file, label, accent, width, accessible title). Only GitHub is verified.
# Add the others to README.md once you have confirmed URLs.
BUTTONS = [
    ("connect-github.svg", "GitHub", CYAN, 124, "GitHub profile of sachinrv30"),
    ("connect-linkedin.svg", "LinkedIn", ICE, 136, "LinkedIn profile"),
    ("connect-email.svg", "Email", VIOLET, 112, "Send an email"),
    ("connect-portfolio.svg", "Portfolio", CYAN, 136, "Portfolio website"),
]

# --------------------------------------------------------------------------
# HELPERS
# --------------------------------------------------------------------------
REDUCED = "@media (prefers-reduced-motion: reduce){.a{animation:none!important}.hide-rm{display:none}}"


def write(rel: str, content: str) -> None:
    path = ASSETS / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"wrote assets/{rel} ({len(content.encode())/1024:.1f} KB)")


def svg(w: int, h: int, title: str, desc: str, body: str, *, style: str = "",
        fixed: bool = True) -> str:
    size = f' width="{w}" height="{h}"' if fixed else ""
    st = f"<style>{style}</style>" if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"{size} '
        f'role="img" aria-labelledby="t d" font-family="{FONT}">\n'
        f'<title id="t">{escape(title)}</title>\n<desc id="d">{escape(desc)}</desc>\n'
        f"{st}\n{body}\n</svg>"
    )


def stop(offset: float, color: str, opacity: float = 1) -> str:
    return f'<stop offset="{offset}" stop-color="{color}" stop-opacity="{opacity}"/>'


# --------------------------------------------------------------------------
# HERO (desktop 1200x440 and mobile 600x720, each animated and static)
# --------------------------------------------------------------------------
HERO_CSS = """
.pt{animation:float 9s ease-in-out infinite}
.d1{animation:d1 18s ease-in-out infinite alternate}
.d2{animation:d2 22s ease-in-out infinite alternate}
.orbit{transform-box:fill-box;transform-origin:center;animation:spin 80s linear infinite}
.node{transform-box:fill-box;transform-origin:center;animation:beat 5s ease-in-out infinite}
.pulse{stroke-dasharray:10 400;animation:travel 5.5s linear infinite}
.sweep{stroke-dasharray:90 478;animation:sweep 8s linear infinite}
@keyframes float{0%,100%{transform:translateY(0);opacity:.35}50%{transform:translateY(-12px);opacity:.9}}
@keyframes d1{from{transform:translate(0,0)}to{transform:translate(-50px,26px)}}
@keyframes d2{from{transform:translate(0,0)}to{transform:translate(36px,-30px)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes beat{0%,100%{opacity:.7;transform:scale(1)}50%{opacity:1;transform:scale(1.18)}}
@keyframes travel{from{stroke-dashoffset:0}to{stroke-dashoffset:-410}}
@keyframes sweep{from{stroke-dashoffset:0}to{stroke-dashoffset:-568}}
""" + REDUCED


def lattice(animated: bool) -> str:
    """Classical 3x3 grid entangled with a quantum ring. Local coordinates:
    x 680..1140, y 80..370. Reused by the desktop and mobile heroes."""
    a = " a" if animated else ""
    rnd = random.Random(30)
    gx, gy = [690, 738, 786], [167, 215, 263]
    cx, cy, R = 1010, 215, 100
    offsets = [(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
    links, pulses, gnodes, rnodes = [], [], [], []
    for i, (dx, dy) in enumerate(offsets):
        x1, y1 = gx[dx + 1], gy[dy + 1]
        if (dx, dy) == (0, 0):
            x2, y2 = cx, cy
        else:
            ang = math.atan2(dy, dx)
            x2, y2 = round(cx + R * math.cos(ang), 1), round(cy + R * math.sin(ang), 1)
        d = f"M{x1} {y1}C{x1 + 110} {y1} {x2 - 110} {y2} {x2} {y2}"
        links.append(f'<path d="{d}" fill="none" stroke="url(#link)" stroke-opacity=".30" stroke-width="1.2"/>')
        if animated and i % 2 == 0:
            pulses.append(
                f'<path class="pulse a hide-rm" style="animation-delay:{-(i * 0.62):.2f}s" d="{d}" fill="none" '
                f'stroke="#A5F3FC" stroke-width="2.4" stroke-linecap="round"/>')
        if (dx, dy) == (0, 0):
            gnodes.append(f'<rect x="{x1 - 7}" y="{y1 - 7}" width="14" height="14" rx="2" fill="{CYAN}"/>')
            rnodes.append(f'<circle class="node{a}" style="animation-delay:-1s" cx="{x2}" cy="{y2}" r="8" fill="{VIOLET}"/>')
        else:
            gnodes.append(f'<rect x="{x1 - 6}" y="{y1 - 6}" width="12" height="12" rx="2" fill="{NAVY}" stroke="{CYAN}" stroke-width="1.6"/>')
            rnodes.append(
                f'<circle class="node{a}" style="animation-delay:{-(i * 0.55):.2f}s" cx="{x2}" cy="{y2}" r="6.5" '
                f'fill="{NAVY}" stroke="{VIOLET}" stroke-width="1.6"/>')
    particles = []
    for _ in range(24):
        px, py = rnd.randint(640, 1150), rnd.randint(90, 360)
        col = CYAN if rnd.random() < 0.6 else VIOLET
        particles.append(
            f'<circle class="pt{a}" style="animation-duration:{rnd.randint(7, 13)}s;animation-delay:{-rnd.randint(0, 12)}s" '
            f'cx="{px}" cy="{py}" r="{round(rnd.uniform(1.0, 2.2), 1)}" fill="{col}" opacity=".55"/>')
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{VIOLET}" stroke-opacity=".28"/>'
        f'<circle cx="{cx}" cy="{cy}" r="52" fill="none" stroke="{VIOLET}" stroke-opacity=".18"/>'
        f'<circle class="orbit{a}" cx="{cx}" cy="{cy}" r="{R + 30}" fill="none" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="2 9"/>'
        + "".join(links) + "".join(pulses) + "".join(gnodes) + "".join(rnodes)
        + f'<text x="738" y="318" text-anchor="middle" font-size="14" fill="{MUTED}">Classical</text>'
        + f'<text x="{cx}" y="362" text-anchor="middle" font-size="14" fill="{MUTED}">Quantum</text>'
        + "".join(particles))


def hero(animated: bool, mobile: bool = False) -> str:
    a = " a" if animated else ""
    if mobile:
        W, H, L, RT = 600, 720, 36, 564     # canvas, left edge, rule end
        fade = (0, 0, 0, 1)
    else:
        W, H, L, RT = 1200, 440, 56, 624
        fade = (0, 0, 1, 0)
    word_len = RT - L

    if mobile:
        text = f"""
  <path d="M{L} 84h24" stroke="{CYAN}" stroke-width="2"/>
  <text x="{L + 36}" y="90" font-size="18" letter-spacing=".5" fill="{CYAN}">Digital engineering identity</text>
  <text x="{L}" y="190" font-size="90" font-weight="800" fill="url(#word)" textLength="{word_len}" lengthAdjust="spacing">SACHIN RV</text>
  <path d="M{L} 222H{RT}" stroke="url(#rule)" stroke-width="2" fill="none"/>
  {'<path class="sweep a hide-rm" d="M%d 222H%d" stroke="#E0F7FF" stroke-width="2" stroke-linecap="round" fill="none"/>' % (L, RT) if animated else ""}
  <text x="{L}" y="276" font-size="34" font-weight="600" fill="{WHITE}">AI &amp; Software Developer</text>
  <text x="{L}" y="318" font-size="21" fill="{MUTED}">Python, full-stack engineering,</text>
  <text x="{L}" y="346" font-size="21" fill="{MUTED}">and machine learning.</text>
  <text x="{L}" y="386" font-size="17" fill="{MUTED}">Bengaluru, India</text>
  <g transform="translate(-610 330)">{lattice(animated)}</g>"""
        glows = (f'<circle cx="120" cy="40" r="300" fill="url(#gc)" opacity=".35"/>'
                 f'<circle class="d1{a}" cx="420" cy="560" r="380" fill="url(#gc)"/>'
                 f'<circle class="d2{a}" cx="560" cy="700" r="330" fill="url(#gv)"/>')
        corners = "M24 44V24h20 M556 24h20v20 M24 676v20h20 M576 676v20h-20"
    else:
        text = f"""
  <g aria-hidden="true">{lattice(animated)}</g>
  <path d="M{L} 124h24" stroke="{CYAN}" stroke-width="2"/>
  <text x="{L + 36}" y="129" font-size="15" letter-spacing=".6" fill="{CYAN}">Digital engineering identity</text>
  <text x="{L}" y="228" font-size="96" font-weight="800" fill="url(#word)" textLength="{word_len}" lengthAdjust="spacing">SACHIN RV</text>
  <path d="M{L} 256H{RT}" stroke="url(#rule)" stroke-width="2" fill="none"/>
  {'<path class="sweep a hide-rm" d="M%d 256H%d" stroke="#E0F7FF" stroke-width="2" stroke-linecap="round" fill="none"/>' % (L, RT) if animated else ""}
  <text x="{L}" y="306" font-size="34" font-weight="600" fill="{WHITE}">AI &amp; Software Developer</text>
  <text x="{L}" y="344" font-size="20" fill="{MUTED}">Python, full-stack engineering, and machine learning.</text>
  <text x="{L}" y="404" font-size="15" fill="{MUTED}">Bengaluru, India</text>
  <text x="1144" y="404" font-size="15" text-anchor="end" fill="{MUTED}">github.com/sachinrv30</text>"""
        glows = (f'<circle cx="150" cy="40" r="320" fill="url(#gc)" opacity=".35"/>'
                 f'<circle class="d1{a}" cx="930" cy="150" r="430" fill="url(#gc)"/>'
                 f'<circle class="d2{a}" cx="1090" cy="410" r="380" fill="url(#gv)"/>')
        corners = "M24 44V24h20 M1156 24h20v20 M24 396v20h20 M1176 396v20h-20"
    marks = "".join(f'<path d="M{c.strip()}"/>' for c in corners.split("M") if c.strip())

    fx1, fy1, fx2, fy2 = fade
    body = f"""
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">{stop(0, OBSIDIAN)}{stop(1, NAVY)}</linearGradient>
  <radialGradient id="gc">{stop(0, CYAN, .26)}{stop(1, CYAN, 0)}</radialGradient>
  <radialGradient id="gv">{stop(0, VIOLET, .22)}{stop(1, VIOLET, 0)}</radialGradient>
  <linearGradient id="link" gradientUnits="userSpaceOnUse" x1="690" y1="0" x2="1110" y2="0">{stop(0, CYAN)}{stop(1, VIOLET)}</linearGradient>
  <linearGradient id="rule" gradientUnits="userSpaceOnUse" x1="{L}" y1="0" x2="{RT}" y2="0">{stop(0, CYAN)}{stop(.55, ICE, .8)}{stop(1, VIOLET, 0)}</linearGradient>
  <linearGradient id="word" gradientUnits="userSpaceOnUse" x1="{L}" y1="0" x2="{RT}" y2="0">{stop(0, WHITE)}{stop(.6, WHITE)}{stop(1, "#BAE6FD")}</linearGradient>
  <linearGradient id="fade" x1="{fx1}" y1="{fy1}" x2="{fx2}" y2="{fy2}">{stop(0, "#fff", .15)}{stop(.55, "#fff", .7)}{stop(1, "#fff", 1)}</linearGradient>
  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{MUTED}" stroke-opacity=".11"/></pattern>
  <mask id="gm"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
  <clipPath id="clip"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" fill="url(#grid)" mask="url(#gm)"/>
  {glows}
  {text}
  <g fill="none" stroke="{CYAN}" stroke-opacity=".5" stroke-width="1.5" aria-hidden="true">{marks}</g>
</g>
"""
    return svg(W, H, "Sachin RV, AI and software developer",
               "Banner with the name Sachin RV in large type beside a lattice of square classical nodes "
               "linked by curved lines to a ring of circular quantum nodes.",
               body, style=HERO_CSS if animated else "")


# --------------------------------------------------------------------------
# TECHNOLOGY STACK (560 wide, two columns, so text stays legible on phones)
# --------------------------------------------------------------------------
CHAR_W = 8.4   # conservative average glyph width at 15px, so chips never clip
CHIP_PAD = 14
CHIP_H = 32
CHIP_GAP = 8


def chip_width(label: str) -> float:
    return round(len(label) * CHAR_W + CHIP_PAD * 2, 1)


def flow(items, inner_w):
    x = y = 0.0
    placed = []
    for label, solid in items:
        w = chip_width(label)
        if x + w > inner_w and x > 0:
            x, y = 0.0, y + CHIP_H + CHIP_GAP
        placed.append((x, y, w, label, solid))
        x += w + CHIP_GAP
    rows = int(y // (CHIP_H + CHIP_GAP)) + 1
    return placed, rows


def chip(x: float, y: float, w: float, label: str, solid: bool, accent: str) -> str:
    if solid:
        box = (f'<rect x="{x}" y="{y}" width="{w}" height="{CHIP_H}" rx="8" fill="{accent}" fill-opacity=".13" '
               f'stroke="{accent}" stroke-opacity=".72"/>')
        fill = WHITE
    else:
        box = (f'<rect x="{x}" y="{y}" width="{w}" height="{CHIP_H}" rx="8" fill="none" '
               f'stroke="{DIM}" stroke-dasharray="3 3"/>')
        fill = MUTED
    return f'{box}<text x="{x + CHIP_PAD}" y="{y + 21}" font-size="15" fill="{fill}">{escape(label)}</text>'


def stack() -> str:
    """Render a compact, premium technology landscape with clearer hierarchy."""
    W, PAD, GAP, COLS = 560, 20, 16, 2
    card_w = (W - 2 * PAD - (COLS - 1) * GAP) / COLS
    inner = card_w - 36
    accents = [CYAN, ICE, VIOLET, MAGENTA, CORAL, LIME]
    laid = [flow(items, inner) for _, items in STACK]
    parts = [
        f'<defs>'
        f'<linearGradient id="stack-bg" x1="0" y1="0" x2="1" y2="1">{stop(0, "#0B1220")}{stop(1, OBSIDIAN)}</linearGradient>'
        f'<linearGradient id="stack-border" x1="0" y1="0" x2="1" y2="0">{stop(0, CYAN, .48)}{stop(.5, VIOLET, .5)}{stop(1, ICE, .48)}</linearGradient>'
        f'</defs>',
        f'<rect width="{W}" height="20" fill="{OBSIDIAN}"/>'
    ]
    y = PAD
    for r in range(0, len(STACK), COLS):
        group = laid[r:r + COLS]
        card_h = 66 + max(g[1] for g in group) * (CHIP_H + CHIP_GAP) - CHIP_GAP + 18
        for c, (placed, _) in enumerate(group):
            idx = r + c
            name = STACK[idx][0]
            accent = accents[idx]
            x0 = PAD + c * (card_w + GAP)
            # Distinctive category marker and fine accent rule.
            parts.append(
                f'<rect x="{x0}" y="{y}" width="{card_w}" height="{card_h}" rx="15" fill="url(#stack-bg)" stroke="{LINE}"/>'
                f'<path d="M{x0+15} {y+1}h{card_w-30}" stroke="{accent}" stroke-opacity=".65" stroke-width="1.5"/>'
                f'<circle cx="{x0+25}" cy="{y+31}" r="10" fill="{accent}" fill-opacity=".12" stroke="{accent}" stroke-opacity=".65"/>'
                f'<circle cx="{x0+25}" cy="{y+31}" r="3" fill="{accent}"/>'
                f'<text x="{x0+44}" y="{y+37}" font-size="17" font-weight="650" fill="{WHITE}">{escape(name)}</text>'
            )
            chips = "".join(
                chip(round(x0 + 18 + px, 1), y + 62 + py, w, lab, solid, accent)
                for px, py, w, lab, solid in placed
            )
            parts.append(chips)
        y += card_h + GAP
    legend_y = y + 2
    parts.append(
        f'<rect x="{PAD}" y="{legend_y}" width="30" height="16" rx="5" fill="{CYAN}" fill-opacity=".10" stroke="{CYAN}" stroke-opacity=".65"/>'
        f'<text x="{PAD+40}" y="{legend_y+12}" font-size="12.5" fill="{MUTED}">Used in public projects</text>'
        f'<rect x="{PAD+274}" y="{legend_y}" width="30" height="16" rx="5" fill="none" stroke="{DIM}" stroke-dasharray="3 3"/>'
        f'<text x="{PAD+314}" y="{legend_y+12}" font-size="12.5" fill="{MUTED}">Learning / exploring</text>'
    )
    H = int(legend_y + 34)
    body = f'<rect width="{W}" height="{H}" rx="16" fill="{OBSIDIAN}"/>' + "".join(parts)
    style = """
    .cardline{animation:cardline 12s ease-in-out infinite alternate}
    @keyframes cardline{from{opacity:.25}to{opacity:.8}}
    """ + REDUCED
    return svg(W, H, "Technology landscape",
               "Six technology categories with filled chips for technologies represented in public projects and outlined chips for learning or exploration.",
               body, style=style)


# --------------------------------------------------------------------------
# ENGINEERING FOCUS
# --------------------------------------------------------------------------
def glyph(kind: str, ox: float, oy: float, accent: str = CYAN, secondary: str = VIOLET) -> str:
    st = f'stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
    s = f'fill="none" {st}'
    g = {
        "spark": f'<path d="M16 3l3 10 10 3-10 3-3 10-3-10-10-3 10-3z" {s}/>',
        "nodes": (f'<path d="M6 24L16 8l10 14zM6 24h20" {s}/>'
                  f'<circle cx="6" cy="24" r="3" fill="{NAVY}" {st}/>'
                  f'<circle cx="16" cy="8" r="3" fill="{NAVY}" {st}/>'
                  f'<circle cx="26" cy="22" r="3" fill="{NAVY}" {st}/>'),
        "layers": f'<path d="M16 4l13 6-13 6L3 10zM3 16l13 6 13-6M3 22l13 6 13-6" {s}/>',
        "server": (f'<rect x="4" y="5" width="24" height="9" rx="2" {s}/><rect x="4" y="18" width="24" height="9" rx="2" {s}/>'
                   f'<circle cx="9" cy="9.5" r="1.2" fill="{CYAN}"/><circle cx="9" cy="22.5" r="1.2" fill="{CYAN}"/>'),
        "loop": f'<path d="M26 16a10 10 0 1 1-4-8M22 3v5h5" {s}/>',
        "atom": (f'<circle cx="12" cy="16" r="9" {s}/>'
                 f'<circle cx="20" cy="16" r="9" fill="none" stroke="{secondary}" stroke-width="1.8"/>'),
    }[kind]
    return f'<g transform="translate({ox} {oy})" aria-hidden="true">{g}</g>'


def focus() -> str:
    W, PAD, GAP, COLS, TH = 560, 20, 20, 2, 166
    tw = (W - 2 * PAD - (COLS - 1) * GAP) / COLS
    rows = math.ceil(len(FOCUS) / COLS)
    H = PAD * 2 + rows * TH + (rows - 1) * GAP
    parts = [f'<rect width="{W}" height="{H}" rx="16" fill="{OBSIDIAN}"/>']
    focus_accents = [CYAN, ICE, VIOLET, MAGENTA, CORAL, LIME]
    for i, (kind, title, desc) in enumerate(FOCUS):
        accent = focus_accents[i]
        secondary = [ICE, VIOLET, MAGENTA, CORAL, LIME, CYAN][i]
        x = PAD + (i % COLS) * (tw + GAP)
        y = PAD + (i // COLS) * (TH + GAP)
        lines = textwrap.wrap(desc, 27)
        assert len(lines) <= 3, f"focus description too long: {title}"
        text = "".join(
            f'<text x="{x + 20}" y="{y + 106 + n * 22}" font-size="15" fill="{MUTED}">{escape(ln)}</text>'
            for n, ln in enumerate(lines))
        parts.append(
            f'<rect x="{x}" y="{y}" width="{tw}" height="{TH}" rx="14" fill="{NAVY}" stroke="{accent}" stroke-opacity=".30"/>'
            f'<path d="M{x+15} {y+1}h{tw-30}" stroke="{accent}" stroke-opacity=".68" stroke-width="1.5"/>'
            f"{glyph(kind, x + 20, y + 22, accent, secondary)}"
            f'<text x="{x + 20}" y="{y + 80}" font-size="17" font-weight="600" fill="{WHITE}">{escape(title)}</text>'
            f"{text}")
    return svg(W, H, "Current engineering focus",
               "Six focus areas: AI-powered applications, machine learning, full-stack engineering, "
               "backend systems, intelligent automation, and research experimentation.", "".join(parts))



# --------------------------------------------------------------------------
# KINETIC TICKER (animated scrolling identity strip + static fallback)
# --------------------------------------------------------------------------
TICKER_CSS = """
.marquee{animation:marquee 34s linear infinite}
.dot{animation:dotpulse 2.8s ease-in-out infinite}
@keyframes marquee{to{transform:translateX(-1200px)}}
@keyframes dotpulse{0%,100%{opacity:.45}50%{opacity:1}}
""" + REDUCED

def ticker(animated: bool = True) -> str:
    W, H = 1200, 76
    labels = ["AI ENGINEERING", "FULL-STACK", "MACHINE LEARNING",
              "INTELLIGENT AUTOMATION", "AI RESEARCH"]
    positions = [34, 250, 430, 675, 970]
    segment = []
    for i, (x, label) in enumerate(zip(positions, labels)):
        dot_class = "dot a" if animated else "dot"
        segment.append(f'<circle class="{dot_class}" cx="{x}" cy="38" r="3.5" fill="{CYAN if i % 2 == 0 else VIOLET}" style="animation-delay:{-i * .35:.2f}s"/>')
        segment.append(f'<text x="{x + 18}" y="43" font-size="15" font-weight="650" letter-spacing="1.2" fill="{WHITE}">{escape(label)}</text>')
    one = ''.join(segment)
    # Two identical tracks make the loop seamless at the wrap point.
    moving = (f'<g class="marquee a" aria-hidden="true">{one}'
              f'<g transform="translate(1200 0)">{one}</g></g>') if animated else one
    body = f"""
<defs>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">
    {stop(0, OBSIDIAN)}{stop(.16, NAVY)}{stop(.84, NAVY)}{stop(1, OBSIDIAN)}
  </linearGradient>
  <linearGradient id="line" x1="0" y1="0" x2="1" y2="0">
    {stop(0, CYAN, .08)}{stop(.30, ICE, .45)}{stop(.58, VIOLET, .55)}{stop(.82, MAGENTA, .48)}{stop(1, CYAN, .08)}
  </linearGradient>
  <clipPath id="ticker-clip"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#ticker-clip)">
  <rect width="{W}" height="{H}" rx="14" fill="{OBSIDIAN}"/>
  <rect x="0" y="1" width="{W}" height="74" rx="14" fill="url(#edge)" stroke="{LINE}"/>
  <path d="M0 8H1200 M0 68H1200" stroke="url(#line)" stroke-width="1"/>
  {moving}
</g>
"""
    return svg(W, H, "Scrolling engineering focus",
               "A dark cyan and violet animated ticker showing AI engineering, full-stack systems, machine learning, intelligent automation, and research.",
               body, style=TICKER_CSS if animated else "")


# --------------------------------------------------------------------------
# FEATURED PROJECT CARDS (linked visual cards for the profile README)
# --------------------------------------------------------------------------
def project_card(category: str, title: str, description: str, stack_labels: list[str], accent: str, animated: bool = True) -> str:
    """Create a polished project tile with a quiet technical motif."""
    W, H = 580, 250
    css = """
.edge{stroke-dasharray:170 1180;animation:edge 10s linear infinite}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 6s ease-in-out infinite alternate}
@keyframes edge{from{stroke-dashoffset:0}to{stroke-dashoffset:-1350}}
@keyframes pulse{from{opacity:.25;transform:scale(.96)}to{opacity:.68;transform:scale(1.04)}}
""" + REDUCED
    lines = textwrap.wrap(description, width=48)[:2]
    desc_svg = ''.join(f'<text x="30" y="128" font-size="14" fill="{MUTED}">{escape(line)}</text>' if i == 0 else f'<text x="30" y="149" font-size="14" fill="{MUTED}">{escape(line)}</text>' for i, line in enumerate(lines))
    chips=[]
    cx=30
    for label in stack_labels:
        width=min(132, max(62, len(label)*7 + 24))
        if cx + width > 410:
            break
        chips.append(f'<rect x="{cx}" y="185" width="{width}" height="27" rx="13.5" fill="{NAVY}" stroke="{accent}" stroke-opacity=".58"/>')
        chips.append(f'<circle cx="{cx+12}" cy="198.5" r="2.5" fill="{accent}"/>')
        chips.append(f'<text x="{cx+22}" y="202.5" font-size="11.5" font-weight="600" fill="{WHITE}">{escape(label)}</text>')
        cx += width + 8
    # Abstract system diagram: no fabricated product screenshot or metrics.
    motif = f"""
    <g opacity=".92">
      <circle class="pulse a" cx="492" cy="116" r="72" fill="none" stroke="{accent}" stroke-opacity=".16" stroke-width="1"/>
      <circle cx="492" cy="116" r="53" fill="none" stroke="{accent}" stroke-opacity=".38" stroke-dasharray="2 7"/>
      <circle cx="492" cy="116" r="31" fill="{accent}" fill-opacity=".07" stroke="{accent}" stroke-opacity=".48"/>
      <path d="M430 116H554 M492 54V178 M448 72L536 160 M536 72L448 160" stroke="{accent}" stroke-opacity=".24" stroke-width="1"/>
      <path d="M444 102L474 116L444 130 M540 102L510 116L540 130" fill="none" stroke="{accent}" stroke-width="1.5" stroke-opacity=".7"/>
      <circle cx="492" cy="116" r="6" fill="{accent}"/>
      <circle cx="448" cy="72" r="3" fill="{VIOLET}"/><circle cx="536" cy="72" r="3" fill="{ICE}"/>
      <circle cx="448" cy="160" r="3" fill="{ICE}"/><circle cx="536" cy="160" r="3" fill="{VIOLET}"/>
    </g>
    """
    body=f"""
<defs>
  <linearGradient id="cardbg" x1="0" y1="0" x2="1" y2="1">{stop(0, "#111D30")}{stop(1, OBSIDIAN)}</linearGradient>
  <radialGradient id="cardglow">{stop(0, accent, .24)}{stop(1, accent, 0)}</radialGradient>
  <linearGradient id="border" x1="0" y1="0" x2="1" y2="0">{stop(0, accent, .82)}{stop(.38, MAGENTA, .74)}{stop(.68, VIOLET, .76)}{stop(1, ICE, .68)}</linearGradient>
  <clipPath id="cardclip"><rect x="1" y="1" width="578" height="248" rx="17"/></clipPath>
</defs>
<g clip-path="url(#cardclip)">
  <rect width="580" height="250" rx="18" fill="url(#cardbg)"/>
  <circle cx="510" cy="118" r="150" fill="url(#cardglow)"/>
  {motif}
  <path d="M30 28h26" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>
  <text x="68" y="33" font-size="11.5" font-weight="700" letter-spacing="1.6" fill="{accent}">{escape(category.upper())}</text>
  <text x="30" y="88" font-size="25" font-weight="750" fill="{WHITE}">{escape(title)}</text>
  {desc_svg}
  {''.join(chips)}
  <text x="548" y="226" text-anchor="end" font-size="10.5" font-weight="700" letter-spacing=".8" fill="{accent}">OPEN REPOSITORY</text>
</g>
<rect x="1" y="1" width="578" height="248" rx="17" fill="none" stroke="{LINE}" stroke-width="1.2"/>
<rect class="edge a hide-rm" x="1" y="1" width="578" height="248" rx="17" fill="none" stroke="url(#border)" stroke-width="1.4"/>
"""
    return svg(W, H, f"{title} project card", description, body, style=css if animated else "")



# --------------------------------------------------------------------------
# PROFILE IDENTITY EMBLEM (mockup-inspired geometric mark)
# --------------------------------------------------------------------------
IDENTITY_CSS = """
.orbit{transform-origin:90px 90px;animation:orbit 24s linear infinite}
.core{transform-origin:90px 90px;animation:core 5s ease-in-out infinite}
@keyframes orbit{to{transform:rotate(360deg)}}
@keyframes core{0%,100%{opacity:.78;transform:scale(.96)}50%{opacity:1;transform:scale(1.04)}}
""" + REDUCED


def identity_mark(animated: bool = True) -> str:
    a = " a" if animated else ""
    body = f"""
<defs>
  <linearGradient id="mark-gradient" x1="18" y1="18" x2="162" y2="162" gradientUnits="userSpaceOnUse">
    {stop(0, CYAN)}{stop(.48, VIOLET)}{stop(1, LIME)}
  </linearGradient>
  <radialGradient id="mark-glow">
    {stop(0, CYAN, .24)}{stop(.62, VIOLET, .10)}{stop(1, OBSIDIAN, 0)}
  </radialGradient>
  <filter id="mark-blur" x="-80%" y="-80%" width="260%" height="260%">
    <feGaussianBlur stdDeviation="7"/>
  </filter>
</defs>
<circle cx="90" cy="90" r="86" fill="url(#mark-glow)"/>
<circle cx="90" cy="90" r="72" fill="none" stroke="url(#mark-gradient)" stroke-opacity=".22" stroke-dasharray="2 7"/>
<g class="orbit{a}">
  <circle cx="90" cy="90" r="61" fill="none" stroke="url(#mark-gradient)" stroke-width="1.5" stroke-opacity=".62" stroke-dasharray="34 12 8 12"/>
  <circle cx="90" cy="29" r="5" fill="{CYAN}"/>
  <circle cx="151" cy="90" r="4.5" fill="{VIOLET}"/>
  <circle cx="90" cy="151" r="4.5" fill="{LIME}"/>
</g>
<path d="M90 28L144 59V121L90 152L36 121V59Z" fill="none" stroke="url(#mark-gradient)" stroke-width="1.8" stroke-opacity=".72"/>
<path d="M90 28L90 152M36 59L144 121M144 59L36 121M36 90H144" stroke="url(#mark-gradient)" stroke-opacity=".28" stroke-width="1"/>
<circle class="core{a}" cx="90" cy="90" r="25" fill="{CYAN}" opacity=".18" filter="url(#mark-blur)"/>
<circle cx="90" cy="90" r="21" fill="{NAVY}" stroke="url(#mark-gradient)" stroke-width="1.6"/>
<text x="90" y="97" text-anchor="middle" font-size="20" font-weight="800" letter-spacing="-1" fill="{WHITE}">SR</text>
<circle cx="144" cy="59" r="5" fill="{LIME}"/>
"""
    return svg(180, 180, "Sachin RV geometric identity emblem",
               "A geometric hexagonal emblem with SR initials, cyan, violet and lime gradients, and a subtle orbital ring.",
               body, style=IDENTITY_CSS if animated else "")


# --------------------------------------------------------------------------
# FOOTER, DIVIDER, BUTTONS
# --------------------------------------------------------------------------
FOOTER_CSS = """
.glide{animation:glide 7s ease-in-out infinite}
@keyframes glide{from{transform:translateX(-210px)}to{transform:translateX(640px)}}
""" + REDUCED


def footer(animated: bool = True) -> str:
    W, H = 720, 170
    a = " a" if animated else ""
    body = f"""
<defs>
  <linearGradient id="base" gradientUnits="userSpaceOnUse" x1="60" y1="0" x2="660" y2="0">{stop(0, CYAN, 0)}{stop(.25, CYAN, .72)}{stop(.48, ICE, .78)}{stop(.68, VIOLET, .78)}{stop(.84, MAGENTA, .72)}{stop(1, MAGENTA, 0)}</linearGradient>
  <linearGradient id="hl">{stop(0, WHITE, 0)}{stop(.5, WHITE, .95)}{stop(1, WHITE, 0)}</linearGradient>
  <radialGradient id="glow">{stop(0, CYAN, .14)}{stop(1, CYAN, 0)}</radialGradient>
  <clipPath id="line"><rect x="60" y="40" width="600" height="8"/></clipPath>
  <clipPath id="clip"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="{OBSIDIAN}"/>
  <ellipse cx="360" cy="44" rx="330" ry="52" fill="url(#glow)"/>
  <rect x="60" y="43" width="600" height="2" fill="url(#base)"/>
  <g clip-path="url(#line)"><rect class="glide{a}" x="60" y="42" width="170" height="4" fill="url(#hl)" opacity=".8"/></g>
  <text x="360" y="100" text-anchor="middle" font-size="26" font-weight="600" fill="{WHITE}">Built to be read, run, and maintained.</text>
  <text x="360" y="134" text-anchor="middle" font-size="16" fill="{MUTED}">Sachin RV, AI and software developer, Bengaluru, India</text>
</g>
"""
    return svg(W, H, "Sachin RV, closing banner",
               "The closing line, Built to be read, run, and maintained, beneath a thin cyan-to-violet rule with a slow moving highlight.",
               body, style=FOOTER_CSS if animated else "")


DIVIDER_CSS = """
.run{stroke-dasharray:60 1160;animation:run 9s linear infinite}
@keyframes run{from{stroke-dashoffset:0}to{stroke-dashoffset:-1220}}
""" + REDUCED


def divider() -> str:
    body = f"""
<defs>
  <linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1200" y2="0">{stop(0, CYAN, 0)}{stop(.22, CYAN)}{stop(.46, ICE)}{stop(.68, VIOLET)}{stop(.86, MAGENTA)}{stop(1, MAGENTA, 0)}</linearGradient>
</defs>
<path d="M0 10H1200" stroke="url(#g)" stroke-width="1.5" stroke-opacity=".75" fill="none"/>
<path class="run a hide-rm" d="M0 10H1200" stroke="#E0F7FF" stroke-width="2" stroke-linecap="round" fill="none"/>
<path d="M600 4l6 6-6 6-6-6z" fill="{CYAN}" fill-opacity=".9"/>
"""
    return svg(1200, 20, "Section divider", "A thin gradient line from cyan to violet with a small diamond at the center.",
               body, style=DIVIDER_CSS, fixed=False).replace('role="img"', 'role="separator"')


def button(label: str, accent: str, w: int, title: str) -> str:
    h = 44
    body = (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="22" fill="{NAVY}" stroke="{accent}" stroke-opacity=".65"/>'
            f'<circle cx="24" cy="22" r="4" fill="{accent}"/>'
            f'<text x="40" y="27.5" font-size="15" font-weight="600" fill="{WHITE}">{escape(label)}</text>')
    return svg(w, h, title, f"Button labeled {label}.", body)


# --------------------------------------------------------------------------
def main() -> None:
    write("identity/identity-mark.svg", identity_mark(True))
    write("identity/identity-mark-static.svg", identity_mark(False))
    write("hero/hero.svg", hero(True))
    write("hero/hero-static.svg", hero(False))
    write("hero/hero-mobile.svg", hero(True, mobile=True))
    write("hero/hero-mobile-static.svg", hero(False, mobile=True))
    write("stack/stack.svg", stack())
    write("stack/focus.svg", focus())
    write("hero/kinetic-strip.svg", ticker(True))
    write("hero/kinetic-strip-static.svg", ticker(False))
    write("projects/aiops-incident-predictor.svg", project_card(
        "AI / OPERATIONS", "AIOps Incident Predictor",
        "Classifies incidents, predicts failures 30 minutes ahead, and recommends SRE runbooks.",
        ["Python", "FastAPI", "Docker"], CYAN))
    write("projects/aether-second-brain.svg", project_card(
        "AI / KNOWLEDGE SYSTEMS", "Aether Second Brain",
        "An autonomous AI second brain backed by a relational knowledge graph and dashboard.",
        ["SQLite", "HTML"], MAGENTA))
    write("projects/inventory-management-system.svg", project_card(
        "FULL-STACK APPLICATION", "Inventory Management",
        "Inventory platform with stock valuation metrics and category-level breakdowns.",
        ["React", "Node.js", "MongoDB"], VIOLET))
    write("projects/mackart.svg", project_card(
        "E-COMMERCE", "MacKart",
        "An e-commerce experience for Apple and Mac products with authentication and catalog browsing.",
        ["Flask", "HTML"], CORAL))
    write("footer/footer.svg", footer(True))
    write("dividers/gradient-divider.svg", divider())
    for fname, label, accent, w, title in BUTTONS:
        write(f"icons/{fname}", button(label, accent, w, title))


if __name__ == "__main__":
    main()
