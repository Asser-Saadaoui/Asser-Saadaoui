import math, os, sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

INK, PAPER, RED, BLUE, ROOM = "#0b0b0d", "#f4f1ea", "#d7263d", "#1d4ed8", "#9fd3ff"
TITLE = "Bangers, Impact, 'Arial Black', 'Helvetica Neue', sans-serif"
BODY = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, 'Courier New', monospace"

DEFS = f'''<defs>
  <pattern id="dots" width="7" height="7" patternUnits="userSpaceOnUse">
    <circle cx="3.5" cy="3.5" r="1.4" fill="{INK}" opacity=".28"/></pattern>
  <pattern id="wdots" width="7" height="7" patternUnits="userSpaceOnUse">
    <circle cx="3.5" cy="3.5" r="1.2" fill="{PAPER}" opacity=".18"/></pattern>
</defs>'''


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{DEFS}{body}</svg>\n')


def web(cx, cy, R, spokes=10, rings=5, a0=0, a1=360, color=PAPER, sw=1.2, op=.7):
    out = []
    angs = [math.radians(a0 + (a1 - a0) * i / (spokes - 1 if a1 - a0 < 360 else spokes))
            for i in range(spokes)]
    for a in angs:
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+R*math.cos(a):.1f}" y2="{cy+R*math.sin(a):.1f}"/>')
    for k in range(1, rings + 1):
        r = R * k / rings
        pts = [(cx + r*math.cos(a), cy + r*math.sin(a)) for a in angs]
        if a1 - a0 >= 360:
            pts.append(pts[0])
        d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            mx, my = (x0+x1)/2, (y0+y1)/2
            # sag toward centre
            qx, qy = mx + (cx-mx)*.12, my + (cy-my)*.12
            d += f" Q{qx:.1f},{qy:.1f} {x1:.1f},{y1:.1f}"
        out.append(f'<path d="{d}" fill="none"/>')
    return f'<g stroke="{color}" stroke-width="{sw}" opacity="{op}">' + "".join(out) + '</g>'


def room(cx, cy, R, dur=4):
    """Law's ROOM: translucent dome that expands, holds, with a sweeping scan line."""
    return f'''<g>
  <circle cx="{cx}" cy="{cy}" r="{R}" fill="{ROOM}" fill-opacity=".10" stroke="{ROOM}" stroke-width="2" stroke-dasharray="6 5">
    <animate attributeName="r" values="{R};{R};0;{R}" keyTimes="0;.7;.78;1" dur="{dur}s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="1;1;0;1" keyTimes="0;.7;.78;1" dur="{dur}s" repeatCount="indefinite"/>
  </circle>
  <line x1="{cx}" y1="{cy}" x2="{cx+R}" y2="{cy}" stroke="{ROOM}" stroke-width="1.5" opacity=".8">
    <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{dur/2}s" repeatCount="indefinite"/>
  </line>
</g>'''


def pulse(cx, cy, R, color=RED, n=3, dur=2.4):
    g = []
    for i in range(n):
        g.append(f'''<circle cx="{cx}" cy="{cy}" r="0" fill="none" stroke="{color}" stroke-width="2.5">
  <animate attributeName="r" values="0;{R}" dur="{dur}s" begin="{i*dur/n:.2f}s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="1;0" dur="{dur}s" begin="{i*dur/n:.2f}s" repeatCount="indefinite"/></circle>''')
    return "".join(g)


def speed_lines(cx, cy, r0, r1, n, color=INK, op=.25, seed=3):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n + (i * seed % 7) * .01
        ra = r0 + (i * 37 % 23)
        out.append(f'<line x1="{cx+ra*math.cos(a):.1f}" y1="{cy+ra*math.sin(a):.1f}" '
                   f'x2="{cx+r1*math.cos(a):.1f}" y2="{cy+r1*math.sin(a):.1f}"/>')
    return f'<g stroke="{color}" stroke-width="1.4" opacity="{op}">' + "".join(out) + "</g>"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


# ---------- 1. intro banner: two manga panels, ROOM | WEB ----------
W, H = 1000, 230
b = f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'
# left panel (Law): ink, slanted edge
b += f'<path d="M6,6 H600 L540,{H-6} H6 Z" fill="{INK}" stroke="{INK}" stroke-width="4"/>'
b += f'<path d="M6,6 H600 L540,{H-6} H6 Z" fill="url(#wdots)"/>'
b += room(430, 115, 95, dur=5)
b += f'<text x="34" y="52" font-family="{MONO}" font-size="13" letter-spacing="4" fill="{RED}">ROOM · OPERATION ENSI</text>'
b += (f'<text x="30" y="132" font-family="{TITLE}" font-size="76" font-weight="900" fill="{PAPER}" '
      f'letter-spacing="2">ASSER</text>')
b += (f'<text x="32" y="170" font-family="{TITLE}" font-size="30" font-weight="900" fill="{PAPER}" '
      f'opacity=".85" letter-spacing="6">SAADAOUI</text>')
b += f'<path d="M34,186 L300,178" stroke="{RED}" stroke-width="5" stroke-linecap="round"/>'
b += f'<text x="34" y="210" font-family="{MONO}" font-size="12" fill="{PAPER}" opacity=".7">cs engineering student · tunis</text>'
# right panel (Spider): red, web from corner
b += f'<path d="M612,6 H{W-6} V{H-6} H552 Z" fill="{RED}" stroke="{INK}" stroke-width="4"/>'
b += f'<clipPath id="rp"><path d="M612,6 H{W-6} V{H-6} H552 Z"/></clipPath>'
b += f'<g clip-path="url(#rp)">{web(W-6, 6, 330, spokes=9, rings=7, a0=90, a1=180, color=INK, sw=1.6, op=.55)}'
b += f'<rect x="540" y="0" width="460" height="{H}" fill="url(#dots)"/>{pulse(810, 120, 120, color=PAPER)}</g>'
# caption boxes
b += (f'<g><rect x="660" y="30" width="300" height="64" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'
      f'<text x="676" y="56" font-family="{TITLE}" font-size="20" font-weight="900" fill="{INK}">SPIDER-SENSE: ON</text>'
      f'<text x="676" y="80" font-family="{BODY}" font-size="13" fill="{INK}">ML · LLM systems · cybersecurity</text></g>')
b += (f'<g><rect x="690" y="140" width="270" height="56" fill="{INK}" stroke="{INK}" stroke-width="3"/>'
      f'<text x="706" y="164" font-family="{MONO}" font-size="12" fill="{PAPER}">chairman · OSSEC</text>'
      f'<text x="706" y="184" font-family="{MONO}" font-size="12" fill="{PAPER}">team supernova · 3 podiums</text></g>')
b += f'<rect x="2" y="2" width="{W-4}" height="{H-4}" fill="none" stroke="{INK}" stroke-width="4"/>'
open(f"{OUT}/intro.svg", "w").write(svg(W, H, b, "Asser Saadaoui. ML, LLM systems and cybersecurity."))

# ---------- 2. kit: hex grid of tools ----------
rows = [("SURGICAL KIT · ML", [("Py", "Python"), ("PT", "PyTorch"), ("HF", "Hugging Face"), ("SK", "scikit-learn"), ("PD", "pandas"), ("NP", "NumPy")]),
        ("WEB-SHOOTERS · BUILD", [("C", "C / C++"), ("JS", "JavaScript"), ("Re", "React"), ("No", "Node.js"), ("Fl", "Flask"), ("Lx", "Linux")])]
W, H = 1000, 380
b = f'<rect x="20" y="20" width="{W-40}" height="{H-40}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
b += f'<rect x="20" y="20" width="250" height="44" fill="{INK}"/>'
b += f'<text x="36" y="50" font-family="{TITLE}" font-size="24" font-weight="900" fill="{PAPER}" letter-spacing="2">EQUIPPED</text>'
b += f'<text x="{W-40}" y="48" text-anchor="end" font-family="{MONO}" font-size="12" fill="{RED}">room · scan · shambles</text>'
def hexagon(cx, cy, r):
    return " ".join(f"{cx+r*math.cos(math.radians(60*i-30)):.1f},{cy+r*math.sin(math.radians(60*i-30)):.1f}" for i in range(6))
k = 0
for ri, (label, items) in enumerate(rows):
    y = 140 + ri * 130
    col = RED if ri == 0 else BLUE
    b += f'<text x="48" y="{y+4}" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{INK}">{label.split(" · ")[1]}</text>'
    b += f'<line x1="48" y1="{y+12}" x2="150" y2="{y+12}" stroke="{INK}" stroke-width="1.5"/>'
    b += f'<line x1="200" y1="{y}" x2="{200+5*140}" y2="{y}" stroke="{INK}" stroke-width="2"/>'
    for i, (ab, name) in enumerate(items):
        cx = 200 + i * 140
        b += f'<polygon points="{hexagon(cx, y, 38)}" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'
        b += (f'<polygon points="{hexagon(cx, y, 38)}" fill="{col}" opacity="0">'
              f'<animate attributeName="opacity" values="0;.9;0;0" keyTimes="0;.06;.14;1" dur="7.2s" begin="{k*0.6:.1f}s" repeatCount="indefinite"/></polygon>')
        b += f'<text x="{cx}" y="{y+9}" text-anchor="middle" font-family="{TITLE}" font-size="26" font-weight="900" fill="{INK}">{ab}</text>'
        b += f'<text x="{cx}" y="{y+62}" text-anchor="middle" font-family="{BODY}" font-size="14" font-weight="600" fill="{INK}">{esc(name)}</text>'
        k += 1
open(f"{OUT}/kit.svg", "w").write(svg(W, H, b, "Tools: Python, PyTorch, Hugging Face, scikit-learn, pandas, NumPy, C/C++, JavaScript, React, Node.js, Flask, Linux."))

# ---------- 3. sign ----------
W, H = 640, 76
b = f'{speed_lines(320, 38, 60, 400, 70, op=.3)}'
b += f'<path d="M40,12 H620 L600,64 H20 Z" fill="{INK}"/>'
b += f'<path d="M48,18 H612 L596,58 H28 Z" fill="none" stroke="{RED}" stroke-width="2"/>'
b += f'<text x="320" y="49" text-anchor="middle" font-family="{TITLE}" font-size="28" font-weight="900" fill="{PAPER}" letter-spacing="3">MISSIONS LOG</text>'
open(f"{OUT}/sign.svg", "w").write(svg(W, H, b, "Missions log"))

# ---------- 4. project cards ----------
cards = [
    ("OPERATION · TSYP 14 · 3RD", "HawkEye", ["Four-layer defence against forged", "readings in weather sensors."], "room"),
    ("SCAN · ORBYX ML 2.0 · 3RD", "CVE Triage", ["Labels security advisories with", "DistilBERT + TF-IDF. LB 0.752."], "room"),
    ("SPIDER-SENSE · GDS 5.0 · 2ND/350", "ESG Classifier", ["Sorts corporate text into E / S / G", "with a stacked ensemble."], "web"),
    ("WEB · C PROJECT", "Algo Arena", ["Competitive programming platform:", "submissions, tests, ranking."], "web"),
]
W, H = 570, 150
for i, (tag, title, desc, kind) in enumerate(cards):
    acc = ROOM if kind == "room" else RED
    b = f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
    b += f'<rect x="4" y="4" width="150" height="{H-8}" fill="{INK}"/>'
    b += f'<clipPath id="ic{i}"><rect x="4" y="4" width="150" height="{H-8}"/></clipPath><g clip-path="url(#ic{i})">'
    b += f'<rect x="4" y="4" width="150" height="{H-8}" fill="url(#wdots)"/>'
    if kind == "room":
        b += room(79, 75, 52, dur=4 + i)
        # scalpel
        b += f'<path d="M50,108 L104,46 L110,52 L58,112 Z" fill="{PAPER}"/><path d="M104,46 L116,36 L118,44 L110,52 Z" fill="{RED}"/>'
    else:
        b += web(79, 75, 70, spokes=8, rings=5, color=PAPER, sw=1.3, op=.75)
        b += pulse(79, 75, 64, color=RED, n=2, dur=2)
        b += f'<circle cx="79" cy="75" r="6" fill="{RED}"/>'
    b += '</g>'
    b += f'<rect x="{W-110}" y="4" width="106" height="{H-8}" fill="url(#dots)" opacity=".6"/>'
    b += f'<text x="176" y="38" font-family="{MONO}" font-size="11.5" letter-spacing="1.5" fill="{RED}">{esc(tag)}</text>'
    b += f'<text x="174" y="78" font-family="{TITLE}" font-size="34" font-weight="900" fill="{INK}">{esc(title)}</text>'
    for j, line in enumerate(desc):
        b += f'<text x="176" y="{106+j*20}" font-family="{BODY}" font-size="14.5" fill="{INK}">{esc(line)}</text>'
    b += f'<rect x="4" y="{H-12}" width="0" height="8" fill="{acc if kind=="web" else RED}"><animate attributeName="width" values="0;{W-8};{W-8}" keyTimes="0;.4;1" dur="4s" repeatCount="indefinite"/></rect>'
    open(f"{OUT}/card-{i}.svg", "w").write(svg(W, H, b, f"{title}: {' '.join(desc)}"))

# ---------- 5. nav buttons ----------
W, H = 150, 46
for i, (lab, col) in enumerate([("REPOS", RED), ("OSSEC", INK), ("WRITE-UPS", BLUE)]):
    b = f'<path d="M10,4 H{W-4} L{W-10},{H-4} H4 Z" fill="{col}" stroke="{INK}" stroke-width="3"/>'
    b += f'<text x="{W/2}" y="31" text-anchor="middle" font-family="{TITLE}" font-size="{20 if len(lab)<7 else 16}" font-weight="900" fill="{PAPER}" letter-spacing="2">{lab}</text>'
    open(f"{OUT}/nav-{i}.svg", "w").write(svg(W, H, b, lab.title()))
print("done")
