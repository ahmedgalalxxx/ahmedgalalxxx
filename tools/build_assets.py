"""Generate the animated SVGs used by README.md. Run: python tools/build_assets.py"""
import math
import random
from xml.sax.saxutils import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

BG, BG2 = "#0d1117", "#111827"
TEAL, VIOLET, TEXT, MUTED = "#2dd4bf", "#a78bfa", "#e6edf3", "#8b949e"
MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
SANS = "'Segoe UI',system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif"


def header() -> str:
    w, h = 1200, 320
    rnd = random.Random(7)
    pts = [(rnd.randint(30, w - 30), rnd.randint(25, h - 25)) for _ in range(34)]
    lines, nodes = [], []
    for i, (x, y) in enumerate(pts):
        for j in range(i + 1, len(pts)):
            x2, y2 = pts[j]
            if math.hypot(x - x2, y - y2) < 150:
                d = round(rnd.uniform(3, 7), 1)
                lines.append(
                    f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{TEAL}" stroke-width="1">'
                    f'<animate attributeName="opacity" values="0.05;0.35;0.05" dur="{d}s" begin="-{rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/></line>'
                )
    for x, y in pts:
        d = round(rnd.uniform(3, 6), 1)
        c = TEAL if rnd.random() > 0.35 else VIOLET
        nodes.append(
            f'<circle cx="{x}" cy="{y}" r="2.6" fill="{c}">'
            f'<animate attributeName="r" values="1.8;3.6;1.8" dur="{d}s" begin="-{rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{y};{y + rnd.choice([-8, 8])};{y}" dur="{d * 2:.1f}s" repeatCount="indefinite"/></circle>'
        )

    phrases = [
        "LLM agents that use tools, not guesses",
        "RAG on pgvector + strict tool-calling",
        "LLM evaluation & regression tests in CI",
        "FastAPI · PostgreSQL · Redis · Docker",
    ]
    fs, cw = 26, 26 * 0.6
    cycle, per = 16.0, 4.0
    tx, ty0 = 80, 262
    typed = []
    for i, text in enumerate(phrases):
        n = len(text)
        # typing 0..1.6s, hold, erase at the end of the slot (steps)
        t0, type_t, hold_end = i * per, 1.8, per - 0.5
        times, widths = [0.0], [0]
        if t0 > 0:
            times.append(t0 / cycle)
            widths.append(0)
        for k in range(1, n + 1):
            times.append((t0 + type_t * k / n) / cycle)
            widths.append(k)
        times.append((t0 + hold_end) / cycle)
        widths.append(n)
        times.append((t0 + hold_end + 0.25) / cycle)
        widths.append(0)
        if times[-1] < 1:
            times.append(1.0)
            widths.append(0)
        kt = ";".join(f"{t:.4f}" for t in times)
        wv = ";".join(f"{v * cw:.1f}" for v in widths)
        xv = ";".join(f"{tx + v * cw:.1f}" for v in widths)
        vis_kt = f"0;{t0 / cycle:.4f};{(t0 + hold_end + 0.25) / cycle:.4f};1" if t0 > 0 else f"0;{(t0 + hold_end + 0.25) / cycle:.4f};1"
        vis_v = "0;1;0;0" if t0 > 0 else "1;0;0"
        typed.append(
            f'<clipPath id="c{i}"><rect x="{tx}" y="{ty0 - fs}" height="{fs * 1.5}" width="0">'
            f'<animate attributeName="width" calcMode="discrete" keyTimes="{kt}" values="{wv}" dur="{cycle}s" repeatCount="indefinite"/></rect></clipPath>'
            f'<text x="{tx}" y="{ty0}" font-family="{MONO}" font-size="{fs}" fill="{TEXT}" textLength="{n * cw:.1f}" lengthAdjust="spacing" clip-path="url(#c{i})">{escape(text)}</text>'
            f'<rect y="{ty0 - fs + 4}" width="3" height="{fs}" fill="{TEAL}" opacity="0">'
            f'<animate attributeName="x" calcMode="discrete" keyTimes="{kt}" values="{xv}" dur="{cycle}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" calcMode="discrete" keyTimes="{vis_kt}" values="{vis_v}" dur="{cycle}s" repeatCount="indefinite"/></rect>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Ahmed Elgebaly, AI Engineer">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
<linearGradient id="name" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="620" y2="0">
<stop offset="0" stop-color="{TEAL}"/><stop offset="0.5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{TEAL}"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-620 0;620 0" dur="7s" repeatCount="indefinite"/></linearGradient>
<radialGradient id="glow" cx="0.2" cy="0.3" r="0.7"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0.22"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<clipPath id="card"><rect width="{w}" height="{h}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{w}" height="{h}" fill="url(#bg)"/>
<rect width="{w}" height="{h}" fill="url(#glow)"><animate attributeName="opacity" values="0.6;1;0.6" dur="8s" repeatCount="indefinite"/></rect>
{"".join(lines)}
{"".join(nodes)}
<text x="{tx}" y="112" font-family="{SANS}" font-size="64" font-weight="700" fill="url(#name)">Ahmed Elgebaly
<animate attributeName="opacity" values="0;1" dur="1.2s" fill="freeze"/></text>
<text x="{tx}" y="152" font-family="{SANS}" font-size="22" fill="{MUTED}">AI Engineer · Computer Engineering 2026 · Remote
<animate attributeName="opacity" values="0;1" begin="0.5s" dur="1.2s" fill="freeze"/></text>
<text x="{tx}" y="{ty0 - 46}" font-family="{MONO}" font-size="16" fill="{TEAL}">$ whoami</text>
{"".join(typed)}
</g>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="#30363d"/>
</svg>
'''


def flow() -> str:
    w, h = 1100, 300
    nodes = [  # id, x, y, title, subtitle, color
        ("cust", 120, 150, "Customer", "WhatsApp · Telegram", MUTED),
        ("sales", 380, 150, "Sales agent", "RAG + tool-calling", TEAL),
        ("pay", 640, 150, "Payment agent", "verified by code, not LLM", VIOLET),
        ("ship", 950, 70, "Shipping agent", "label + tracking", TEAL),
        ("inv", 950, 230, "Inventory agent", "stock reserved", TEAL),
    ]
    bw, bh = 190, 74
    out = []
    for _id, x, y, t, s, c in nodes:
        out.append(
            f'<g><rect x="{x - bw / 2}" y="{y - bh / 2}" width="{bw}" height="{bh}" rx="14" fill="#161b22" stroke="{c}" stroke-opacity="0.7"/>'
            f'<text x="{x}" y="{y - 4}" text-anchor="middle" font-family="{SANS}" font-size="18" font-weight="600" fill="{TEXT}">{t}</text>'
            f'<text x="{x}" y="{y + 18}" text-anchor="middle" font-family="{SANS}" font-size="12.5" fill="{MUTED}">{s}</text>'
            f'<animate attributeName="opacity" values="0.88;1;0.88" dur="4s" begin="-{len(out) * 0.7:.1f}s" repeatCount="indefinite"/></g>'
        )
    paths = [
        ("p1", "M215 150 H285", TEAL),
        ("p2", "M475 150 H545", TEAL),
        ("p3", "M735 150 C810 150 790 70 855 70", VIOLET),
        ("p4", "M735 150 C810 150 790 230 855 230", VIOLET),
    ]
    edge, dots = [], []
    for pid, d, c in paths:
        edge.append(f'<path id="{pid}" d="{d}" fill="none" stroke="{c}" stroke-opacity="0.45" stroke-width="2" stroke-dasharray="6 6"><animate attributeName="stroke-dashoffset" values="24;0" dur="1.2s" repeatCount="indefinite"/></path>')
    order = [("p1", 0.0), ("p2", 1.6), ("p3", 3.2), ("p4", 3.2)]
    dots = []
    for pid, begin in order:
        dots.append(
            f'<circle r="5" fill="{TEXT}" opacity="0"><animateMotion dur="6.4s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="0;{begin / 6.4:.3f};{(begin + 1.4) / 6.4:.3f};1" calcMode="linear"><mpath href="#{pid}"/></animateMotion>'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{begin / 6.4:.3f};{(begin + 0.15) / 6.4:.3f};{(begin + 1.25) / 6.4:.3f};{(begin + 1.4) / 6.4:.3f};1" dur="6.4s" repeatCount="indefinite"/></circle>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Order flow: customer talks to the sales agent, payment is verified by code, then shipping and inventory run in the back end">
<rect width="{w}" height="{h}" rx="18" fill="{BG}" stroke="#30363d"/>
<text x="36" y="42" font-family="{SANS}" font-size="16" font-weight="600" fill="{MUTED}">HOW AN ORDER FLOWS · AI COMMERCE AGENT PLATFORM</text>
{"".join(edge)}
{"".join(out)}
{"".join(dots)}
<text x="{w / 2}" y="{h - 18}" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{MUTED}">Customers only ever talk to the sales agent. Payment, shipping and inventory run in the back end.</text>
</svg>
'''


def marquee() -> str:
    rows = [
        ["Python", "FastAPI", "Django", "PostgreSQL", "pgvector", "Redis", "Docker", "SQLAlchemy", "Alembic", "pytest"],
        ["LLM agents", "RAG", "Tool-calling", "LLM-as-a-judge", "GitHub Actions", "PyTorch", "scikit-learn", "Odoo", "React", "Claude Code"],
    ]
    w, h, ph, gap, fs = 1200, 120, 38, 14, 16

    def pills(items, y, color, x0):
        x, out = x0, []
        for t in items:
            pw = len(t) * fs * 0.58 + 36
            out.append(
                f'<rect x="{x:.0f}" y="{y}" width="{pw:.0f}" height="{ph}" rx="{ph / 2}" fill="#161b22" stroke="{color}" stroke-opacity="0.55"/>'
                f'<text x="{x + pw / 2:.0f}" y="{y + 24}" text-anchor="middle" font-family="{SANS}" font-size="{fs}" fill="{TEXT}">{escape(t)}</text>'
            )
            x += pw + gap
        return "".join(out), x - x0

    def row(items, y, direction, dur, color):
        first, total = pills(items, y, color, 0)
        copies = first + "".join(pills(items, y, color, total * k)[0] for k in (1, 2))
        a, b = (0, -total) if direction < 0 else (-total, 0)
        return (
            f'<g><animateTransform attributeName="transform" type="translate" values="{a} 0;{b} 0" dur="{dur}s" repeatCount="indefinite"/>'
            f'{copies}</g>'
        )

    body = row(rows[0], 12, -1, 38, TEAL) + row(rows[1], 66, 1, 44, VIOLET)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech stack">
<defs><linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.06" stop-color="#fff"/><stop offset="0.94" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="m"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask></defs>
<g mask="url(#m)">{body}</g>
</svg>
'''


def footer() -> str:
    w, h = 1200, 110
    def wave(color, amp, dur, op, y, shift):
        d1 = "M0 {y} " + " ".join(f"Q {x + 150} {y - amp} {x + 300} {y} T {x + 600} {y}" for x in range(0, 2400, 600))
        d2 = "M0 {y} " + " ".join(f"Q {x + 150} {y + amp} {x + 300} {y} T {x + 600} {y}" for x in range(0, 2400, 600))
        return (
            f'<path fill="none" stroke="{color}" stroke-opacity="{op}" stroke-width="2">'
            f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" values="{d1.format(y=y)};{d2.format(y=y)};{d1.format(y=y)}"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;-1200 0" dur="{dur * 2}s" repeatCount="indefinite"/></path>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="presentation">
<rect width="{w}" height="{h}" fill="none"/>
{wave(TEAL, 22, 6, 0.8, 60, 0)}{wave(VIOLET, 16, 8, 0.6, 66, 0)}{wave(TEAL, 10, 5, 0.35, 72, 0)}
</svg>
'''


for name, fn in [("header.svg", header), ("flow.svg", flow), ("stack.svg", marquee), ("footer.svg", footer)]:
    (OUT / name).write_text(fn(), encoding="utf-8")
    print(name, (OUT / name).stat().st_size, "bytes")
