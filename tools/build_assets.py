"""Build the animated, contribution-square SVGs used by README.md.

Run from the repo root:  python tools/build_assets.py
Inputs : tools/calendar.json (GitHub contribution calendar)
Outputs: assets/<name>-dark.svg and assets/<name>-light.svg
Refresh the calendar with:
  gh api graphql -f query='{viewer{contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionLevel contributionCount}}}}}}' > tools/calendar.json
"""
import json
import random
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

THEMES = {
    "dark": dict(bg="#0d1117", e="#161b22", g1="#0e4429", g2="#006d32", g3="#26a641", g4="#39d353",
                 tx="#e6edf3", mu="#8b949e", bd="#30363d"),
    "light": dict(bg="#ffffff", e="#ebedf0", g1="#9be9a8", g2="#40c463", g3="#30a14e", g4="#216e39",
                  tx="#1f2328", mu="#59636e", bd="#d1d9e0"),
}
MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
SANS = "'Segoe UI',system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif"
CYCLE = 14  # seconds for one build-up / tear-down loop, shared by every file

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


def css(t: dict) -> str:
    return f"""<style>
:root{{--bg:{t['bg']};--e:{t['e']};--g1:{t['g1']};--g2:{t['g2']};--g3:{t['g3']};--g4:{t['g4']};--tx:{t['tx']};--mu:{t['mu']};--bd:{t['bd']}}}
.e{{fill:var(--e)}}
.s{{fill:var(--e);animation:lit {CYCLE}s infinite;animation-delay:var(--d)}}
.t{{fill:var(--e);stroke:var(--bd);animation:tile {CYCLE}s infinite;animation-delay:var(--d)}}
.f{{opacity:0;animation:fade {CYCLE}s infinite;animation-delay:var(--d)}}
.a{{opacity:0;animation:pix {CYCLE}s infinite;animation-delay:var(--d)}}
@keyframes lit{{0%{{fill:var(--e)}}3%,84%{{fill:var(--c)}}92%,100%{{fill:var(--e)}}}}
@keyframes tile{{0%{{fill:var(--e);stroke:var(--bd)}}3%,84%{{fill:var(--c);stroke:var(--g3)}}92%,100%{{fill:var(--e);stroke:var(--bd)}}}}
@keyframes fade{{0%{{opacity:0}}4%,84%{{opacity:1}}92%,100%{{opacity:0}}}}
@keyframes pix{{0%{{opacity:0}}2%,86%{{opacity:1}}92%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.s,.t,.f,.a{{animation:none}}.s{{fill:var(--c)}}.t{{fill:var(--c);stroke:var(--g3)}}.f,.a{{opacity:1}}}}
</style>"""


def svg(w: int, h: int, t: dict, label: str, body: str, bg: bool = True) -> str:
    frame = f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="var(--bg)" stroke="var(--bd)"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{escape(label)}">{css(t)}{frame}{body}</svg>\n')


def lit(x, y, size, level, delay, rx=2) -> str:
    return (f'<rect class="s" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="{rx}" '
            f'style="--c:var(--g{level});--d:{delay:.2f}s"/>')


def empty(x, y, size, rx=2) -> str:
    return f'<rect class="e" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="{rx}"/>'


# ---------------------------------------------------------------- hero
def pixel_text(word: str, x0: float, y0: float, pitch: float, size: float, t0: float, rnd: random.Random) -> tuple[str, float]:
    out, col = [], 0
    total = len(word) * 6 - 1
    for ch in word:
        for r, row in enumerate(FONT[ch].split()):
            for c, bit in enumerate(row):
                x, y = x0 + (col + c) * pitch, y0 + r * pitch
                if bit == "1":
                    level = 4 if rnd.random() < 0.8 else 3
                    delay = t0 + (col + c) / total * 3.0 + r * 0.05 + rnd.uniform(0, 0.25)
                    out.append(lit(x, y, size, level, delay))
                elif rnd.random() < 0.55:
                    out.append(empty(x, y, size))
        col += 6
    return "".join(out), total * pitch


def hero(t: dict) -> str:
    w, h = 1200, 400
    rnd = random.Random(11)
    n1, _ = pixel_text("AHMED", (w - (5 * 6 - 1) * 14 + 2) / 2, 44, 14, 12, 0.6, rnd)
    n2, _ = pixel_text("ELGEBALY", (w - (8 * 6 - 1) * 14 + 2) / 2, 160, 14, 12, 1.6, rnd)
    strip = []
    for r in range(4):
        for c in range(100):
            x, y = 12 + c * 11.8, 338 + r * 12
            if rnd.random() < 0.22:
                strip.append(lit(x, y, 9, rnd.choice((1, 1, 2, 3, 4)), rnd.uniform(0.5, 4.5), rx=2))
            else:
                strip.append(empty(x, y, 9))
    text = (f'<g class="f" style="--d:3.4s"><text x="600" y="296" text-anchor="middle" font-family="{SANS}" font-size="22" fill="var(--tx)" font-weight="600">'
            f'AI Engineer · LLM agents, RAG &amp; evaluation</text></g>')
    sub = (f'<g class="f" style="--d:3.9s"><text x="600" y="322" text-anchor="middle" font-family="{MONO}" font-size="14" fill="var(--mu)">'
           f'AI Engineering Intern @ Flyrank AI · Computer Engineering 2026 · Turkey, open to remote</text></g>')
    body = n1 + n2 + text + sub + "".join(strip)
    return svg(w, h, t, "Ahmed Elgebaly, AI Engineer", body)


# ---------------------------------------------------------------- real contribution calendar
def activity(t: dict) -> str:
    cal = json.loads((ROOT / "tools" / "calendar.json").read_text())["data"]["viewer"]["contributionsCollection"]["contributionCalendar"]
    levels = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    pitch, size, x0, y0 = 17, 14, 70, 70
    w, h = 1100, 230
    out = [f'<text x="36" y="42" font-family="{SANS}" font-size="18" font-weight="600" fill="var(--tx)">'
           f'{cal["totalContributions"]} contributions in the last year</text>']
    last_month = -1
    for ci, week in enumerate(cal["weeks"]):
        for day in week["contributionDays"]:
            d = date.fromisoformat(day["date"])
            row = (d.weekday() + 1) % 7  # Sunday first, like GitHub
            x, y = x0 + ci * pitch, y0 + row * pitch
            if row == 0 and d.month != last_month:
                last_month = d.month
                out.append(f'<text x="{x}" y="{y0 - 10}" font-family="{SANS}" font-size="12" fill="var(--mu)">{d.strftime("%b")}</text>')
            lv = levels[day["contributionLevel"]]
            out.append(lit(x, y, size, lv, 0.3 + ci * 0.06) if lv else empty(x, y, size))
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(f'<text x="36" y="{y0 + row * pitch + 12}" font-family="{SANS}" font-size="12" fill="var(--mu)">{name}</text>')
    lx = x0 + 53 * pitch - 5 * pitch - 80
    out.append(f'<text x="{lx - 38}" y="{h - 16}" font-family="{SANS}" font-size="12" fill="var(--mu)">Less</text>')
    for i in range(5):
        out.append(empty(lx + i * pitch, h - 28, size) if i == 0 else f'<rect x="{lx + i * pitch}" y="{h - 28}" width="{size}" height="{size}" rx="2" fill="var(--g{i})"/>')
    out.append(f'<text x="{lx + 5 * pitch + 4}" y="{h - 16}" font-family="{SANS}" font-size="12" fill="var(--mu)">More</text>')
    return svg(w, h, t, f"{cal['totalContributions']} GitHub contributions in the last year", "".join(out))


# ---------------------------------------------------------------- section headers
def header(title: str, t: dict) -> str:
    w, h = 1200, 56
    rnd = random.Random(sum(map(ord, title)))
    out, x = [], 6
    for i in range(7):
        out.append(lit(x + i * 13, 22, 10, 4 if i < 5 else 3, 0.1 + i * 0.12))
    tx = x + 7 * 13 + 14
    width = len(title) * 13.2
    out.append(f'<g class="f" style="--d:0.9s"><text x="{tx}" y="33" font-family="{MONO}" font-size="22" font-weight="700" fill="var(--tx)" letter-spacing="1">{escape(title)}</text></g>')
    cx = tx + width + 14
    n = int((w - cx - 6) // 13)
    for i in range(n):
        lv = max(1, 4 - int(i / n * 4.2))
        if rnd.random() < 0.9:
            out.append(lit(cx + i * 13, 22, 10, lv, 1.2 + i * 0.03))
        else:
            out.append(empty(cx + i * 13, 22, 10))
    return svg(w, h, t, title, "".join(out), bg=False)


# ---------------------------------------------------------------- stack tiles
def stack(t: dict) -> str:
    rows = [
        ("LLM & AGENTS", ["Tool-calling", "RAG", "pgvector", "LLM-as-a-judge", "GPT-4o", "Claude", "Gemini", "Whisper"]),
        ("BACKEND & DATA", ["Python", "FastAPI", "Django", "PostgreSQL", "Redis", "SQLAlchemy", "Docker", "pytest", "GitHub Actions"]),
        ("ML & ERP", ["PyTorch", "TensorFlow", "scikit-learn", "Odoo", "React", "Claude Code"]),
    ]
    w, rh, fs = 1200, 52, 15
    out, delay = [], 0.3
    for ri, (label, items) in enumerate(rows):
        y = 24 + ri * rh
        out.append(f'<text x="24" y="{y + 23}" font-family="{MONO}" font-size="12" fill="var(--mu)" letter-spacing="1">{escape(label)}</text>')
        x = 190
        for k, name in enumerate(items):
            pw = len(name) * fs * 0.58 + 28
            level = (2, 3, 4, 1)[(ri + k) % 4]
            out.append(f'<rect class="t" x="{x:.0f}" y="{y}" width="{pw:.0f}" height="34" rx="7" style="--c:var(--g{min(level, 2)});--d:{delay:.2f}s"/>'
                       f'<text x="{x + pw / 2:.0f}" y="{y + 22}" text-anchor="middle" font-family="{SANS}" font-size="{fs}" fill="var(--tx)">{escape(name)}</text>')
            x += pw + 10
            delay += 0.11
    return svg(w, 24 + len(rows) * rh + 4, t, "Tech stack", "".join(out), bg=False)


# ---------------------------------------------------------------- order flow
def flow(t: dict) -> str:
    w, h = 1100, 300
    nodes = [("Customer", "WhatsApp · Telegram", 120, 150, "mu"), ("Sales agent", "RAG + tool-calling", 380, 150, "g3"),
             ("Payment agent", "verified by code, not LLM", 640, 150, "g4"), ("Shipping agent", "label + tracking", 950, 70, "g3"),
             ("Inventory agent", "stock reserved", 950, 230, "g3")]
    bw, bh = 190, 74
    out = [f'<text x="36" y="42" font-family="{MONO}" font-size="14" fill="var(--mu)" letter-spacing="1">HOW AN ORDER FLOWS</text>']
    paths = [("p1", "M215 150 H285"), ("p2", "M475 150 H545"),
             ("p3", "M735 150 C810 150 790 70 855 70"), ("p4", "M735 150 C810 150 790 230 855 230")]
    for i, line in enumerate(wrap(FLOW_TEXT, 100)):
        out.append(f'<text x="36" y="{64 + i * 18}" font-family="{SANS}" font-size="14" fill="{t["tx"]}">{escape(line)}</text>')
    for pid, d in paths:
        out.append(f'<path id="{pid}" d="{d}" fill="none" stroke="{t["g3"]}" stroke-opacity="0.6" stroke-width="2" stroke-dasharray="6 6">'
                   f'<animate attributeName="stroke-dashoffset" values="24;0" dur="1.2s" repeatCount="indefinite"/></path>')
    for title, sub, x, y, col in nodes:
        out.append(f'<rect x="{x - bw / 2}" y="{y - bh / 2}" width="{bw}" height="{bh}" rx="12" fill="{t["e"]}" stroke="{t[col]}" stroke-width="1.5"/>'
                   f'<text x="{x}" y="{y - 4}" text-anchor="middle" font-family="{SANS}" font-size="18" font-weight="600" fill="{t["tx"]}">{title}</text>'
                   f'<text x="{x}" y="{y + 18}" text-anchor="middle" font-family="{SANS}" font-size="12.5" fill="{t["mu"]}">{escape(sub)}</text>')
    loop = 6.4
    for pid, begin in (("p1", 0.0), ("p2", 1.6), ("p3", 3.2), ("p4", 3.2)):
        k0, k1 = begin / loop, (begin + 1.4) / loop
        out.append(f'<rect width="10" height="10" rx="2" x="-5" y="-5" fill="{t["g4"]}" opacity="0">'
                   f'<animateMotion dur="{loop}s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="0;{k0:.3f};{k1:.3f};1" calcMode="linear"><mpath href="#{pid}"/></animateMotion>'
                   f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{k0:.3f};{k0 + 0.02:.3f};{k1 - 0.02:.3f};{k1:.3f};1" dur="{loop}s" repeatCount="indefinite"/></rect>')
    out.append(f'<text x="{w / 2}" y="{h - 18}" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{t["mu"]}">'
               f'Customers only ever talk to the sales agent. Payment, shipping and inventory run in the back end.</text>')
    return svg(w, h, t, "Order flow: customer, sales agent, payment agent, then shipping and inventory agents", "".join(out))


# ---------------------------------------------------------------- text helpers and cards
def wrap(text: str, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur]


FLOW_TEXT = ("An AI commerce agent platform for Egyptian merchants: a bilingual (English / Egyptian Arabic) sales agent on "
             "WhatsApp and Telegram, backed by payment, shipping and inventory agents. The money path is deterministic "
             "code, never LLM judgement.")

BUILD = [
    ("Tool-using LLM agents", "Answer from live data, not guesses: strict tool-calling, dual RAG on pgvector, multi-LLM orchestration (GPT-4o, Claude, Gemini, Groq Whisper)."),
    ("LLM evaluation and CI", "Golden-dataset regression tests, LLM-as-a-judge scoring, cost and latency diffs on every pull request (PromptGuard CI)."),
    ("Production backends", "Async FastAPI, multi-tenant PostgreSQL (SQLAlchemy, Alembic), Redis and Docker."),
    ("Odoo ERP", "Custom modules built from scratch (hospital management, progress billing) and e-commerce."),
]

PROJECTS = [  # slug, title, description, stack, repo (None = private)
    ("promptguard", "PromptGuard CI", "Regression testing and auto-repair for LLM prompts in CI: golden datasets, LLM-as-a-judge, cost and latency diffs.", "Python · GitHub Actions · LLM-as-a-judge", "Ai-Prompt-Guard"),
    ("commerce", "AI Commerce Agent Platform", "Bilingual WhatsApp and Telegram sales agent with dual RAG and tool-calling over inventory, cart and checkout.", "FastAPI · PostgreSQL/pgvector · React · multi-LLM", None),
    ("shorts", "YouTube Shorts Auto-Publisher", "Whisper transcription, LLM-written metadata, then scheduled YouTube uploads.", "Python · FastAPI · Docker · cron · FFmpeg", None),
    ("taskapi", "Task Manager API", "FastAPI CRUD API with API-key auth, a priority scoring engine, a pytest suite and Docker.", "FastAPI · SQLAlchemy · pytest", "Backend-Crud-API"),
    ("rl", "Reinforcement learning", "DQN solves CartPole (500 peak score) and a tabular Q-learning agent reaches 100% success on a 10x10 grid.", "PyTorch · experience replay · Q-learning", "DQN-Cartpole"),
    ("walmart", "Walmart Sales Prediction", "Weekly sales forecasting with a Random Forest: R2 0.962 and MAPE 5.05%.", "scikit-learn · Random Forest", "Walmart-Sales-Prediction"),
]


def card(w: int, h: int, title: str, desc: str, meta: str, badge: str, order: int, t: dict) -> str:
    base = 0.4 + order * 0.35
    out = [f'<rect class="t" x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" style="--c:var(--e);--d:{base:.2f}s"/>']
    for i in range(5):
        out.append(lit(20 + i * 13, 20, 10, 4 if i < 3 else 3, base + 0.1 + i * 0.1))
    f = f'class="f" style="--d:{base + 0.5:.2f}s"'
    out.append(f'<g {f}><text x="{w - 20}" y="29" text-anchor="end" font-family="{MONO}" font-size="11" fill="var(--mu)" letter-spacing="1">{escape(badge)}</text>'
               f'<text x="20" y="66" font-family="{SANS}" font-size="19" font-weight="700" fill="var(--tx)">{escape(title)}</text>')
    for i, line in enumerate(wrap(desc, 58)):
        out.append(f'<text x="20" y="{92 + i * 21}" font-family="{SANS}" font-size="14.5" fill="var(--mu)">{escape(line)}</text>')
    out.append(f'<text x="20" y="{h - 18}" font-family="{MONO}" font-size="12.5" fill="var(--g3)">{escape(meta)}</text></g>')
    return svg(w, h, t, f"{title}. {desc}", "".join(out), bg=False)


def build_card(i: int):
    return lambda t: card(588, 152, BUILD[i][0], BUILD[i][1], "", "", i, t)


def project_card(i: int):
    slug, title, desc, stack, repo = PROJECTS[i]
    return lambda t: card(588, 168, title, desc, stack, "GITHUB \u2197" if repo else "PRIVATE", i, t)


def link_button(label: str, order: int, t: dict) -> str:
    w, h = 190, 44
    d = 0.3 + order * 0.3
    body = (f'<rect class="t" x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" style="--c:var(--g1);--d:{d:.2f}s"/>'
            f'<text x="{w / 2}" y="28" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="var(--tx)" letter-spacing="1">{escape(label)}</text>')
    return svg(w, h, t, label, body, bg=False)


ASSETS = {
    "hero": hero, "activity": activity, "flow": flow, "stack": stack,
    "h-build": lambda t: header("WHAT I BUILD", t),
    "h-now": lambda t: header("CURRENTLY BUILDING", t),
    "h-projects": lambda t: header("FEATURED PROJECTS", t),
    "h-stack": lambda t: header("STACK", t),
    "h-activity": lambda t: header("ACTIVITY", t),
    "link-portfolio": lambda t: link_button("PORTFOLIO", 0, t),
    "link-linkedin": lambda t: link_button("LINKEDIN", 1, t),
    "link-email": lambda t: link_button("EMAIL", 2, t),
    **{f"build-{i}": build_card(i) for i in range(len(BUILD))},
    **{f"proj-{PROJECTS[i][0]}": project_card(i) for i in range(len(PROJECTS))},
}

if __name__ == "__main__":
    for old in OUT.glob("*.svg"):
        old.unlink()
    for name, fn in ASSETS.items():
        for theme, colors in THEMES.items():
            path = OUT / f"{name}-{theme}.svg"
            path.write_text(fn(colors), encoding="utf-8")
            print(path.name, path.stat().st_size // 1024, "KB")
