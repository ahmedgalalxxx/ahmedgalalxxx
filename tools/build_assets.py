"""Build the animated, contribution-square SVGs used by README.md.

Run from the repo root:
  python tools/fetch_data.py     # refresh real GitHub numbers into tools/data.json
  python tools/build_assets.py   # write assets/<name>-dark.svg and assets/<name>-light.svg

Every section is a card that builds itself, holds for about a minute, clears and builds again.
"""
import hashlib
import json
import math
import random
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)
DATA = json.loads((ROOT / "tools" / "data.json").read_text(encoding="utf-8"))

# g1..g4 are the accent ramp (dim to bright), e is an empty square, bg is the page.
THEMES = {
    "dark": dict(bg="#0b0d0c", e="#161b18", g1="#0e4429", g2="#006d32", g3="#26a641", g4="#39d353",
                 tx="#f0f6f2", mu="#8b9a90", bd="#243029", card="#0f1311"),
    "light": dict(bg="#ffffff", e="#ebedf0", g1="#9be9a8", g2="#40c463", g3="#30a14e", g4="#216e39",
                  tx="#1a1f1c", mu="#59636e", bd="#d1d9e0", card="#f6f8fa"),
}
MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
SANS = "'Segoe UI',system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif"
CYCLE = 60.0  # seconds for one build / hold / clear loop, shared by every file
HOLD_END = 57.5  # when things start clearing (everything is built in the first ~7 s)
CLEAR = 1.5  # seconds the clear-out takes

FONT = {  # 5x7 pixel font, only the letters we need
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
}


def pc(seconds: float) -> str:
    return f"{seconds / CYCLE * 100:.3f}%"


def css(t: dict) -> str:
    c = CYCLE
    return f"""<style>
:root{{--bg:{t['bg']};--e:{t['e']};--g1:{t['g1']};--g2:{t['g2']};--g3:{t['g3']};--g4:{t['g4']};--tx:{t['tx']};--mu:{t['mu']};--bd:{t['bd']};--card:{t['card']}}}
.e{{fill:var(--e)}}
.s{{fill:var(--e);animation:lit {c}s infinite;animation-delay:var(--d)}}
.t{{fill:var(--card);stroke:var(--bd);animation:tile {c}s infinite;animation-delay:var(--d)}}
.f{{opacity:0;animation:fade {c}s infinite;animation-delay:var(--d)}}
.p{{opacity:0;fill:var(--c);transform-box:fill-box;transform-origin:center;animation:fly {c}s infinite;animation-delay:var(--d)}}
.n{{transform:scale(0);transform-box:fill-box;transform-origin:center;animation:pop {c}s infinite;animation-delay:var(--d)}}
.g{{transform:scaleY(0);transform-box:fill-box;transform-origin:top;animation:grow {c}s infinite;animation-delay:var(--d)}}
@keyframes lit{{0%{{fill:var(--e)}}{pc(.5)},{pc(HOLD_END)}{{fill:var(--c)}}{pc(HOLD_END + CLEAR)},100%{{fill:var(--e)}}}}
@keyframes tile{{0%{{stroke:var(--bd)}}{pc(.5)},{pc(HOLD_END)}{{stroke:var(--g3)}}{pc(HOLD_END + CLEAR)},100%{{stroke:var(--bd)}}}}
@keyframes fade{{0%{{opacity:0}}{pc(.6)},{pc(HOLD_END)}{{opacity:1}}{pc(HOLD_END + CLEAR)},100%{{opacity:0}}}}
@keyframes fly{{0%{{opacity:0;transform:translate(var(--x),var(--y)) scale(.3)}}{pc(.9)},{pc(HOLD_END)}{{opacity:1;transform:translate(0,0) scale(1)}}{pc(HOLD_END + CLEAR)},100%{{opacity:0;transform:translate(0,-12px) scale(.5)}}}}
@keyframes pop{{0%{{transform:scale(0)}}{pc(.3)}{{transform:scale(1.2)}}{pc(.5)},{pc(HOLD_END)}{{transform:scale(1)}}{pc(HOLD_END + CLEAR)},100%{{transform:scale(0)}}}}
@keyframes grow{{0%{{transform:scaleY(0)}}{pc(1.2)},{pc(HOLD_END)}{{transform:scaleY(1)}}{pc(HOLD_END + CLEAR)},100%{{transform:scaleY(0)}}}}
@media (prefers-reduced-motion:reduce){{.s,.t,.f,.p,.n,.g{{animation:none}}.s{{fill:var(--c)}}.t{{stroke:var(--g3)}}.f,.p{{opacity:1;transform:none}}.n,.g{{transform:none}}}}
</style>"""


def svg(w: int, h: int, t: dict, label: str, body: str, frame: bool = False) -> str:
    box = f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="var(--bg)" stroke="var(--bd)"/>' if frame else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{escape(label)}">{css(t)}{box}{body}</svg>\n')


def lit(x, y, size, level, delay, rx=2) -> str:
    return (f'<rect class="s" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="{rx}" '
            f'style="--c:var(--g{level});--d:{delay:.2f}s"/>')


def empty(x, y, size, rx=2) -> str:
    return f'<rect class="e" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="{rx}"/>'


def fade(inner: str, delay: float) -> str:
    return f'<g class="f" style="--d:{delay:.2f}s">{inner}</g>'


def pop(inner: str, delay: float) -> str:
    return f'<g class="n" style="--d:{delay:.2f}s">{inner}</g>'


def wrap(text: str, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur]


def typed(uid: str, text: str, x: float, y: float, fs: float, start: float, fill: str, family: str = MONO) -> str:
    """Typewriter text: a clip rect whose width steps one character at a time (SMIL, loops with CYCLE)."""
    n, cw = len(text), fs * 0.6
    td = min(n * 0.045, 1.6)
    pts = [(0.0, 0.0)]
    if start > 0:
        pts.append((start / CYCLE, 0.0))
    pts += [((start + td * k / n) / CYCLE, k * cw) for k in range(1, n + 1)]
    pts += [(HOLD_END / CYCLE, n * cw), ((HOLD_END + CLEAR) / CYCLE, 0.0), (1.0, 0.0)]
    clean = [pts[0]]
    for tm, wd in pts[1:]:
        if tm > clean[-1][0]:
            clean.append((min(tm, 1.0), wd))
    kt = ";".join(f"{a:.4f}" for a, _ in clean)
    vals = ";".join(f"{b:.1f}" for _, b in clean)
    return (f'<clipPath id="{uid}"><rect x="{x}" y="{y - fs}" height="{fs * 1.5:.1f}" width="0">'
            f'<animate attributeName="width" calcMode="discrete" keyTimes="{kt}" values="{vals}" dur="{CYCLE}s" repeatCount="indefinite"/></rect></clipPath>'
            f'<text x="{x}" y="{y}" font-family="{family}" font-size="{fs}" fill="{fill}" textLength="{n * cw:.1f}" '
            f'lengthAdjust="spacing" clip-path="url(#{uid})">{escape(text)}</text>') if n else ""


def sec_head(uid: str, name: str, cmd: str, y: float = 30, delay: float = 0.2) -> str:
    """Green bullet, bold section name, typed shell command: the reel's section header."""
    out = [lit(4, y - 13, 13, 4, delay, rx=2),
           fade(f'<text x="28" y="{y}" font-family="{MONO}" font-size="19" font-weight="700" fill="var(--tx)">{escape(name)}</text>', delay)]
    x = 28 + (len(name) + 2) * 19 * 0.6
    out.append(typed(uid, cmd, x, y - 1, 14, delay + 0.4, "var(--mu)"))
    return "".join(out)


# ---------------------------------------------------------------- hero
def pixel_text(word: str, x0: float, y0: float, pitch: float, size: float, t0: float, rnd: random.Random) -> str:
    out, col = [], 0
    total = len(word) * 6 - 1
    for ch in word:
        for r, row in enumerate(FONT[ch].split()):
            for c, bit in enumerate(row):
                x, y = x0 + (col + c) * pitch, y0 + r * pitch
                if bit == "1":
                    level = 4 if rnd.random() < 0.8 else 3
                    delay = t0 + (col + c) / total * 2.6 + rnd.uniform(0, 0.5)
                    dx, dy = rnd.choice((-1, 1)) * rnd.randint(40, 260), rnd.choice((-1, 1)) * rnd.randint(30, 140)
                    out.append(f'<rect class="p" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="2" '
                               f'style="--c:var(--g{level});--d:{delay:.2f}s;--x:{dx}px;--y:{dy}px"/>')
                elif rnd.random() < 0.5:
                    out.append(empty(x, y, size))
        col += 6
    return "".join(out)


def hero(t: dict) -> str:
    w, h = 1200, 372
    rnd = random.Random(11)
    n1 = pixel_text("AHMED", (w - (5 * 6 - 1) * 14 + 2) / 2, 30, 14, 12, 0.4, rnd)
    n2 = pixel_text("ELGEBALY", (w - (8 * 6 - 1) * 14 + 2) / 2, 146, 14, 12, 1.4, rnd)
    tag = fade(f'<text x="600" y="282" text-anchor="middle" font-family="{SANS}" font-size="23" font-weight="700" fill="var(--tx)">'
               f'AI engineer who builds LLM agents, RAG and evaluation pipelines</text>', 3.4)
    line = "Sivas, Turkey (Remote) · AI Engineering Intern @ Flyrank AI · open to remote roles"
    lw = len(line) * 14 * 0.6
    lx = 600 - (lw + 18) / 2
    loc = fade(f'<rect x="{lx:.0f}" y="311" width="9" height="9" rx="2" fill="var(--g4)"/>'
               f'<text x="{lx + 18:.0f}" y="320" font-family="{MONO}" font-size="14" fill="var(--mu)" textLength="{lw:.0f}" lengthAdjust="spacing">{escape(line)}</text>', 3.9)
    return svg(w, h, t, "Ahmed Elgebaly, AI engineer. LLM agents, RAG and evaluation. AI Engineering Intern at Flyrank AI, Sivas, Turkey, open to remote roles.",
               n1 + n2 + tag + loc)


# ---------------------------------------------------------------- about: git log --graph
LOG = [  # message, right-hand tag
    ("(HEAD -> main) shipping an AI commerce agent platform: WhatsApp and Telegram sales for Egyptian merchants", "now"),
    ("built PromptGuard CI: regression tests and auto-repair for LLM prompts, in GitHub Actions", "Aug 2026"),
    ("joined Flyrank AI as an AI Engineering Intern: tool-using agents, dual RAG on pgvector", "intern"),
    ("wrote Odoo modules from scratch: hospital management and progress billing", "Odoo"),
    ("trained a DQN agent to a 500 peak score on CartPole", "Jul 2026"),
    ("init: Computer Engineering, class of 2026, based in Turkey", "2026"),
]


def about(t: dict) -> str:
    w, top, step = 1200, 78, 46
    h = top + len(LOG) * step - 20
    out = [sec_head("c-about", "about", "git log --graph")]
    out.append(f'<rect class="g" x="35.2" y="{top}" width="1.6" height="{(len(LOG) - 1) * step}" fill="var(--g3)" style="--d:0.6s"/>')
    for i, (msg, tag) in enumerate(LOG):
        y, d = top + i * step, 0.7 + i * 0.35
        sha = hashlib.sha1(msg.encode()).hexdigest()[:7]
        node = (f'<circle cx="36" cy="{y}" r="7" fill="var(--bg)" stroke="var(--g4)" stroke-width="2.5"/>' if i == 0
                else f'<circle cx="36" cy="{y}" r="6" fill="var(--g3)"/>')
        out.append(pop(node, d))
        head, rest = (msg.split(") ", 1) if msg.startswith("(") else ("", msg))
        decor = f'<tspan fill="var(--g4)" font-weight="700">{escape(head)}) </tspan>' if head else ""
        out.append(fade(
            f'<text x="64" y="{y + 5}" font-family="{MONO}" font-size="13" fill="var(--mu)">{sha}</text>'
            f'<text x="140" y="{y + 5}" font-family="{SANS}" font-size="16" font-weight="600" fill="var(--tx)">{decor}{escape(rest)}</text>'
            f'<text x="{w - 6}" y="{y + 5}" text-anchor="end" font-family="{MONO}" font-size="12" fill="var(--mu)">{escape(tag)}</text>', d + 0.2))
    return svg(w, h, t, "git log: " + "; ".join(m for m, _ in LOG), "".join(out))


# ---------------------------------------------------------------- order flow
def flow(t: dict) -> str:
    w, h = 1100, 316
    text = ("An AI commerce agent platform for Egyptian merchants: a bilingual (English / Egyptian Arabic) sales agent on "
            "WhatsApp and Telegram, backed by payment, shipping and inventory agents. The money path is deterministic "
            "code, never LLM judgement.")
    nodes = [("Customer", "WhatsApp · Telegram", 120, 166, "mu"), ("Sales agent", "RAG + tool-calling", 380, 166, "g3"),
             ("Payment agent", "verified by code, not LLM", 640, 166, "g4"), ("Shipping agent", "label + tracking", 950, 90, "g3"),
             ("Inventory agent", "stock reserved", 950, 246, "g3")]
    bw, bh = 190, 74
    out = [sec_head("c-now", "now", "docker compose up commerce-agent")]
    for i, line in enumerate(wrap(text, 100)):
        out.append(f'<text x="6" y="{66 + i * 18}" font-family="{SANS}" font-size="14" fill="{t["tx"]}">{escape(line)}</text>')
    paths = [("p1", "M215 166 H285"), ("p2", "M475 166 H545"),
             ("p3", "M735 166 C810 166 790 90 855 90"), ("p4", "M735 166 C810 166 790 246 855 246")]
    for pid, d in paths:
        out.append(f'<path id="{pid}" d="{d}" fill="none" stroke="{t["g3"]}" stroke-opacity="0.6" stroke-width="2" stroke-dasharray="6 6">'
                   f'<animate attributeName="stroke-dashoffset" values="24;0" dur="1.2s" repeatCount="indefinite"/></path>')
    for title, sub, x, y, col in nodes:
        out.append(f'<rect x="{x - bw / 2}" y="{y - bh / 2}" width="{bw}" height="{bh}" rx="12" fill="{t["card"]}" stroke="{t[col]}" stroke-width="1.5"/>'
                   f'<text x="{x}" y="{y - 4}" text-anchor="middle" font-family="{SANS}" font-size="18" font-weight="600" fill="{t["tx"]}">{title}</text>'
                   f'<text x="{x}" y="{y + 18}" text-anchor="middle" font-family="{SANS}" font-size="12.5" fill="{t["mu"]}">{escape(sub)}</text>')
    loop = 6.4
    for pid, begin in (("p1", 0.0), ("p2", 1.6), ("p3", 3.2), ("p4", 3.2)):
        k0, k1 = begin / loop, (begin + 1.4) / loop
        out.append(f'<rect width="10" height="10" rx="2" x="-5" y="-5" fill="{t["g4"]}" opacity="0">'
                   f'<animateMotion dur="{loop}s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="0;{k0:.3f};{k1:.3f};1" calcMode="linear"><mpath href="#{pid}"/></animateMotion>'
                   f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{k0:.3f};{k0 + 0.02:.3f};{k1 - 0.02:.3f};{k1:.3f};1" dur="{loop}s" repeatCount="indefinite"/></rect>')
    out.append(f'<text x="{w / 2}" y="{h - 12}" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{t["mu"]}">'
               f'Customers only ever talk to the sales agent. Payment, shipping and inventory run in the back end.</text>')
    return svg(w, h, t, "Order flow: customer, sales agent, payment agent, then shipping and inventory agents. " + text, "".join(out))


# ---------------------------------------------------------------- stack tiles
# Icons are Simple Icons (CC0) paths on a 24x24 grid; pgvector is a hand-drawn vector plot. See tools/icons.json.
ICONS = json.loads((ROOT / "tools" / "icons.json").read_text(encoding="utf-8"))
STACK = ["Python", "FastAPI", "Django", "PostgreSQL", "pgvector", "Redis", "Docker", "SQLAlchemy",
         "PyTorch", "TensorFlow", "scikit-learn", "Odoo", "React", "GitHub Actions", "pytest", "Claude Code"]


def stack(t: dict) -> str:
    w, tw, th, gap = 1200, 140, 92, 11
    h = 56 + 2 * (th + gap)
    out = [sec_head("c-stack", "stack", "ls ~/stack | wc -l")]
    out.append(fade(f'<text x="{28 + 22 * 19 * 0.6 + 4:.0f}" y="29" font-family="{MONO}" font-size="14" font-weight="700" fill="var(--g4)">{len(STACK)}</text>', 1.4))
    for i, name in enumerate(STACK):
        col, row = i % 8, i // 8
        x, y = 4 + col * (tw + gap), 54 + row * (th + gap)
        out.append(pop(
            f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="12" fill="var(--card)" stroke="var(--bd)"/>'
            f'<path transform="translate({x + tw / 2 - 18},{y + 14}) scale(1.5)" d="{ICONS[name]}" fill="var(--g4)"/>'
            f'<text x="{x + tw / 2}" y="{y + 78}" text-anchor="middle" font-family="{MONO}" font-size="12.5" font-weight="700" fill="var(--tx)">{escape(name)}</text>', 0.8 + i * 0.12))
    return svg(w, h, t, "Stack: " + ", ".join(STACK), "".join(out))


# ---------------------------------------------------------------- stats: bars of squares + languages
def stats(t: dict) -> str:
    w, h = 1200, 330
    cols = [("commits", DATA["commits"]), ("PRs", DATA["prs"]), ("issues", DATA["issues"]), ("stars", DATA["stars"]), ("repos", DATA["repos"])]
    mx = max(v for _, v in cols)
    out = [sec_head("c-stats", "stats", "gh api user --jq '.contributions'")]
    size, pitch, base = 14, 18, 270
    for i, (label, value) in enumerate(cols):
        x = 40 + i * 92
        n = 0 if value == 0 else max(1, round(10 * math.log1p(value) / math.log1p(mx)))
        for k in range(10):
            y = base - k * pitch
            out.append(lit(x, y - size, size, min(4, 1 + k // 3), 0.9 + i * 0.25 + k * 0.07) if k < n else empty(x, y - size, size))
        out.append(fade(f'<text x="{x + size / 2}" y="{base - 10 * pitch - 8}" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="700" fill="var(--tx)">{value}</text>'
                        f'<text x="{x + size / 2}" y="{base + 20}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="var(--mu)">{label}</text>', 1.0 + i * 0.25))
    out.append(lit(560, 64, 11, 4, 0.8))
    out.append(fade(f'<text x="580" y="74" font-family="{MONO}" font-size="15" font-weight="700" fill="var(--tx)">languages</text>'
                    f'<text x="672" y="74" font-family="{MONO}" font-size="12" fill="var(--mu)">repos by main language</text>', 0.8))
    langs = DATA["languages"]
    for i, (name, count) in enumerate(langs):
        y = 108 + i * 32
        out.append(fade(f'<text x="560" y="{y + 11}" font-family="{MONO}" font-size="13" fill="var(--tx)">{escape(name)}</text>', 1.0 + i * 0.2))
        for k in range(count):
            out.append(lit(730 + k * 19, y, 14, 4 if k < count * 0.6 else 3, 1.0 + i * 0.2 + k * 0.06))
        out.append(fade(f'<text x="{730 + count * 19 + 6}" y="{y + 11}" font-family="{MONO}" font-size="12" fill="var(--mu)">{count}</text>', 1.4 + i * 0.2))
    return svg(w, h, t, f"Stats: {DATA['commits']} commits, {DATA['prs']} pull requests, {DATA['issues']} issues, {DATA['stars']} stars, {DATA['repos']} repos. "
               + ", ".join(f"{n} {c}" for n, c in langs), "".join(out))


# ---------------------------------------------------------------- streak: the real contribution calendar
def streaks(days: list[tuple[date, int]]) -> tuple[int, int]:
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    trimmed = days[:-1] if days and days[-1][1] == 0 else days  # today may not have happened yet
    cur = 0
    for _, c in reversed(trimmed):
        if not c:
            break
        cur += 1
    return cur, longest


def streak(t: dict) -> str:
    cal = DATA["calendar"]
    levels = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    pitch, size, x0, y0, w, h = 16, 13, 60, 84, 1200, 214
    out = [sec_head("c-streak", "streak", "git shortlog --since='1 year ago'")]
    days, last_month = [], -1
    for ci, week in enumerate(cal["weeks"]):
        for day in week["contributionDays"]:
            d = date.fromisoformat(day["date"])
            days.append((d, day["contributionCount"]))
            row = (d.weekday() + 1) % 7
            x, y = x0 + ci * pitch, y0 + row * pitch
            if row == 0 and d.month != last_month:
                last_month = d.month
                out.append(fade(f'<text x="{x}" y="{y0 - 10}" font-family="{MONO}" font-size="11" fill="var(--mu)">{d.strftime("%b")}</text>', 0.8))
            lv = levels[day["contributionLevel"]]
            out.append(lit(x, y, size, lv, 0.8 + ci * 0.05) if lv else empty(x, y, size))
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(fade(f'<text x="4" y="{y0 + row * pitch + 11}" font-family="{MONO}" font-size="11" fill="var(--mu)">{name}</text>', 0.8))
    cur, longest = streaks(days)
    bx = 960
    out.append(fade(f'<text x="{bx}" y="{y0 + 30}" font-family="{SANS}" font-size="46" font-weight="800" fill="var(--g4)">{cal["totalContributions"]}</text>'
                    f'<text x="{bx}" y="{y0 + 52}" font-family="{MONO}" font-size="12" fill="var(--mu)">contributions this year</text>'
                    f'<text x="{bx}" y="{y0 + 88}" font-family="{SANS}" font-size="22" font-weight="700" fill="var(--tx)">{cur} days</text>'
                    f'<text x="{bx}" y="{y0 + 106}" font-family="{MONO}" font-size="12" fill="var(--mu)">current streak</text>'
                    f'<text x="{bx + 120}" y="{y0 + 88}" font-family="{SANS}" font-size="22" font-weight="700" fill="var(--tx)">{longest} days</text>'
                    f'<text x="{bx + 120}" y="{y0 + 106}" font-family="{MONO}" font-size="12" fill="var(--mu)">longest streak</text>', 1.6))
    return svg(w, h, t, f"{cal['totalContributions']} contributions in the last year. Current streak {cur} days, longest {longest} days.", "".join(out))


# ---------------------------------------------------------------- projects: gh repo list --pinned
PROJECTS = [  # slug, name, description, stack, repo (None = private)
    ("promptguard", "Ai-Prompt-Guard", "Regression testing and auto-repair for LLM prompts in CI: golden datasets, LLM-as-a-judge, cost and latency diffs.", "Python · GitHub Actions · LLM-as-a-judge", "Ai-Prompt-Guard"),
    ("commerce", "ai-commerce", "Bilingual WhatsApp and Telegram sales agent with dual RAG and tool-calling over inventory, cart and checkout.", "FastAPI · PostgreSQL · pgvector · React", None),
    ("shorts", "shorts-auto-publisher", "Whisper transcription, LLM-written metadata, then scheduled YouTube uploads.", "Python · FastAPI · Docker · FFmpeg", None),
    ("taskapi", "Backend-Crud-API", "FastAPI CRUD API with API-key auth, a priority scoring engine, a pytest suite and Docker.", "FastAPI · SQLAlchemy · pytest", "Backend-Crud-API"),
    ("rl", "DQN-Cartpole", "A Deep Q-Network with experience replay solves CartPole (500 peak score). A tabular Q-learning agent hits 100% on a 10x10 grid.", "PyTorch · Q-learning", "DQN-Cartpole"),
    ("walmart", "Walmart-Sales-Prediction", "Weekly sales forecasting with a Random Forest: R2 0.962 and MAPE 5.05%.", "scikit-learn · Random Forest", "Walmart-Sales-Prediction"),
]


def project_card(i: int):
    _, name, desc, stack_line, repo = PROJECTS[i]

    def build(t: dict) -> str:
        w, h = 588, 158
        d = 0.4 + i * 0.35
        out = [f'<rect class="t" x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" style="--d:{d:.2f}s"/>']
        out.append(fade(f'<text x="20" y="34" font-family="{MONO}" font-size="16" font-weight="700" fill="var(--g4)">{escape(name)}</text>', d + 0.3))
        badge = "Public" if repo else "Private"
        bw = len(badge) * 7 + 18
        out.append(fade(f'<rect x="{w - 20 - bw}" y="17" width="{bw}" height="22" rx="11" fill="none" stroke="var(--bd)"/>'
                        f'<text x="{w - 20 - bw / 2}" y="32" text-anchor="middle" font-family="{MONO}" font-size="11" fill="var(--mu)">{badge}</text>', d + 0.4))
        for k, line in enumerate(wrap(desc, 62)):
            out.append(fade(f'<text x="20" y="{64 + k * 21}" font-family="{SANS}" font-size="14.5" fill="var(--mu)">{escape(line)}</text>', d + 0.5 + k * 0.1))
        x = 20
        for chip in stack_line.split(" · "):
            out.append(fade(f'<circle cx="{x + 4}" cy="{h - 22}" r="4" fill="var(--g3)"/>'
                            f'<text x="{x + 14}" y="{h - 17}" font-family="{MONO}" font-size="12.5" fill="var(--tx)">{escape(chip)}</text>', d + 0.8))
            x += 14 + len(chip) * 7.6 + 14
        return svg(w, h, t, f"{name}. {desc}", "".join(out))
    return build


def projects_head(t: dict) -> str:
    return svg(1200, 44, t, "projects: gh repo list --pinned", sec_head("c-proj", "projects", "gh repo list --pinned"))


# ---------------------------------------------------------------- links and the git push footer
def link_button(label: str, order: int, t: dict) -> str:
    w, h = 190, 44
    d = 0.3 + order * 0.3
    body = (f'<rect class="t" x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" style="--d:{d:.2f}s"/>'
            f'<rect x="16" y="17" width="10" height="10" rx="2" fill="var(--g4)"/>'
            f'<text x="38" y="28" font-family="{MONO}" font-size="14" font-weight="700" fill="var(--tx)">{escape(label)}</text>')
    return svg(w, h, t, label, body)


def push(t: dict) -> str:
    w, h = 1200, 118
    total = DATA["calendar"]["totalContributions"]
    out = [sec_head("c-push", "git", "push origin main")]
    n = 60
    for i in range(n):
        out.append(lit(4 + i * 19.2, 58, 15, 4 if i < n * 0.8 else 3, 1.6 + i * 0.06))
    steps = [0, 25, 50, 75, 100]
    for k, pct in enumerate(steps):
        a = (1.4 + 4.0 * k / len(steps)) / CYCLE
        b = (1.4 + 4.0 * (k + 1) / len(steps)) / CYCLE if k < len(steps) - 1 else HOLD_END / CYCLE
        done = ", done." if pct == 100 else ""
        label = f"Writing objects: {pct}% ({round(total * pct / 100)}/{total}){done}"
        out.append(f'<text x="4" y="104" font-family="{MONO}" font-size="13" fill="var(--mu)" opacity="0">{label}'
                   f'<animate attributeName="opacity" calcMode="discrete" keyTimes="0;{a:.4f};{b:.4f};1" values="0;1;0;0" dur="{CYCLE}s" repeatCount="indefinite"/></text>')
    out.append(fade(f'<text x="{w - 6}" y="104" text-anchor="end" font-family="{MONO}" font-size="13" font-weight="700" fill="var(--g4)">everything up-to-date</text>', 6.2))
    return svg(w, h, t, f"git push origin main: writing objects 100% ({total}/{total}), everything up-to-date", "".join(out))


ASSETS = {
    "hero": hero, "about": about, "flow": flow, "stack": stack, "stats": stats, "streak": streak,
    "h-projects": projects_head, "push": push,
    "link-portfolio": lambda t: link_button("PORTFOLIO", 0, t),
    "link-linkedin": lambda t: link_button("LINKEDIN", 1, t),
    "link-email": lambda t: link_button("EMAIL", 2, t),
    **{f"proj-{p[0]}": project_card(i) for i, p in enumerate(PROJECTS)},
}

if __name__ == "__main__":
    for old in OUT.glob("*.svg"):
        old.unlink()
    for name, fn in ASSETS.items():
        for theme, colors in THEMES.items():
            (OUT / f"{name}-{theme}.svg").write_text(fn(colors), encoding="utf-8")
    print(len(list(OUT.glob("*.svg"))), "files,", sum(p.stat().st_size for p in OUT.glob("*.svg")) // 1024, "KB")
