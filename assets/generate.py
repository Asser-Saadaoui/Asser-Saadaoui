"""Profile assets: Law and Spider-Man themes, plus a version that switches between them.

usage: python3 generate.py assets "trafalgar law header.jpg"
writes <assets>/law/*.svg, <assets>/spider/*.svg and <assets>/*.svg (switching)
"""
import base64, math, os, sys

OUT, PHOTO = sys.argv[1], sys.argv[2]

INK, PAPER, NAVY = "#0b0b0d", "#f4f1ea", "#0a1230"
RED, BLUE, GOLD, ROOMB = "#d7263d", "#1d4ed8", "#e3b341", "#9fd3ff"
BARCA_B, BARCA_G = "#004d98", "#a50044"
TITLE = "Bangers, Impact, 'Arial Black', 'Helvetica Neue', sans-serif"
BODY = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, 'Courier New', monospace"
PERIOD = 12  # seconds for one Law -> Spider -> Law cycle

THEMES = {
    "law": dict(panel=INK, ink=INK, acc=GOLD, acc2=ROOMB, tag=RED, side=PAPER, side_dots="dots",
                panel_dots="wdots", motif="room", kit="SURGICAL KIT", kit_sub="room · scan · shambles",
                sign="OPERATIONS LOG", pfx="OP-0{n}", tagline="ROOM · OPERATION ENSI", stroke=GOLD),
    "spider": dict(panel=RED, ink=NAVY, acc=RED, acc2=BLUE, tag=BLUE, side=NAVY, side_dots="wdots",
                   panel_dots="dots", motif="web", kit="WEB-SHOOTERS", kit_sub="spider-sense: on",
                   sign="MISSIONS LOG", pfx="CASE #{n}", tagline="SPIDER-SENSE · ENSI", stroke=NAVY),
}

DEFS = f'''<defs>
  <pattern id="dots" width="7" height="7" patternUnits="userSpaceOnUse">
    <circle cx="3.5" cy="3.5" r="1.4" fill="{INK}" opacity=".28"/></pattern>
  <pattern id="wdots" width="7" height="7" patternUnits="userSpaceOnUse">
    <circle cx="3.5" cy="3.5" r="1.2" fill="{PAPER}" opacity=".18"/></pattern>
</defs>'''


def doc(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(label)}">{DEFS}{body}</svg>\n')


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")


def switching(law, spider):
    fade = lambda v: (f'<animate attributeName="opacity" values="{v}" keyTimes="0;.46;.5;.96;1" '
                      f'dur="{PERIOD}s" repeatCount="indefinite"/>')
    return f'<g>{law}{fade("1;1;0;0;1")}</g><g opacity="0">{spider}{fade("0;0;1;1;0")}</g>'


# ---------- motifs ----------
def web(cx, cy, R, spokes=10, rings=5, a0=0, a1=360, color=PAPER, sw=1.2, op=.7):
    full = a1 - a0 >= 360
    angs = [math.radians(a0 + (a1 - a0) * i / (spokes if full else spokes - 1)) for i in range(spokes)]
    out = [f'<line x1="{cx}" y1="{cy}" x2="{cx+R*math.cos(a):.1f}" y2="{cy+R*math.sin(a):.1f}"/>' for a in angs]
    for k in range(1, rings + 1):
        r = R * k / rings
        pts = [(cx + r*math.cos(a), cy + r*math.sin(a)) for a in angs] + ([] if not full else [None])
        if full:
            pts[-1] = pts[0]
        d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            mx, my = (x0+x1)/2, (y0+y1)/2
            d += f" Q{mx+(cx-mx)*.12:.1f},{my+(cy-my)*.12:.1f} {x1:.1f},{y1:.1f}"
        out.append(f'<path d="{d}" fill="none"/>')
    return f'<g stroke="{color}" stroke-width="{sw}" opacity="{op}">' + "".join(out) + "</g>"


def room(cx, cy, R, dur=4):
    return f'''<g><circle cx="{cx}" cy="{cy}" r="{R}" fill="{ROOMB}" fill-opacity=".10" stroke="{ROOMB}" stroke-width="2" stroke-dasharray="6 5">
<animate attributeName="r" values="{R};{R};0;{R}" keyTimes="0;.7;.78;1" dur="{dur}s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="1;1;0;1" keyTimes="0;.7;.78;1" dur="{dur}s" repeatCount="indefinite"/></circle>
<line x1="{cx}" y1="{cy}" x2="{cx+R}" y2="{cy}" stroke="{ROOMB}" stroke-width="1.5" opacity=".8">
<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{dur/2}s" repeatCount="indefinite"/></line></g>'''


def pulse(cx, cy, R, color=RED, n=3, dur=2.4):
    return "".join(f'''<circle cx="{cx}" cy="{cy}" r="0" fill="none" stroke="{color}" stroke-width="2.5">
<animate attributeName="r" values="0;{R}" dur="{dur}s" begin="{i*dur/n:.2f}s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="1;0" dur="{dur}s" begin="{i*dur/n:.2f}s" repeatCount="indefinite"/></circle>''' for i in range(n))


def spider(x, y, s=1.0, color=INK):
    legs = []
    for side in (-1, 1):
        for k, (dx, dy) in enumerate([(14, -12), (16, -3), (16, 6), (13, 15)]):
            legs.append(f'<path d="M{x},{y+2*k-2} q{side*dx*.6*s:.1f},{-6*s:.1f} {side*dx*s:.1f},{dy*s:.1f}" '
                        f'fill="none" stroke="{color}" stroke-width="{2.2*s:.1f}" stroke-linecap="round"/>')
    return ("".join(legs) + f'<ellipse cx="{x}" cy="{y-4*s:.1f}" rx="{4.5*s:.1f}" ry="{4*s:.1f}" fill="{color}"/>'
            f'<ellipse cx="{x}" cy="{y+7*s:.1f}" rx="{6.5*s:.1f}" ry="{9*s:.1f}" fill="{color}"/>')


def speed_lines(cx, cy, r0, r1, n, color=INK, op=.25):
    out = []
    for i in range(n):
        a, ra = 2 * math.pi * i / n, r0 + (i * 37 % 23)
        out.append(f'<line x1="{cx+ra*math.cos(a):.1f}" y1="{cy+ra*math.sin(a):.1f}" x2="{cx+r1*math.cos(a):.1f}" y2="{cy+r1*math.sin(a):.1f}"/>')
    return f'<g stroke="{color}" stroke-width="1.4" opacity="{op}">' + "".join(out) + "</g>"


def hexagon(cx, cy, r):
    return " ".join(f"{cx+r*math.cos(math.radians(60*i-30)):.1f},{cy+r*math.sin(math.radians(60*i-30)):.1f}" for i in range(6))


# ---------- assets ----------
PHOTO_B64 = base64.b64encode(open(PHOTO, "rb").read()).decode()


def header(t, k):
    W, H = 1000, 333
    if t["motif"] == "room":
        b = (f'<image href="data:image/jpeg;base64,{PHOTO_B64}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>'
             f'<g><rect x="40" y="{H-92}" width="200" height="56" fill="{INK}" stroke="{GOLD}" stroke-width="2.5"/>'
             f'<text x="140" y="{H-53}" text-anchor="middle" font-family="{TITLE}" font-size="32" font-weight="900" fill="{GOLD}" letter-spacing="5">ROOM.</text></g>'
             f'<text x="42" y="{H-108}" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{INK}">OPERATION · ENSI</text>')
    else:
        b = f'<rect width="{W}" height="{H}" fill="{RED}"/><rect width="{W}" height="{H}" fill="url(#dots)"/>'
        b += web(0, 0, 320, spokes=8, rings=7, a0=0, a1=90, color=INK, sw=1.5, op=.5)
        b += web(W, 0, 320, spokes=8, rings=7, a0=90, a1=180, color=INK, sw=1.5, op=.5)
        # skyline
        x, seed, sky = 0, 7, []
        while x < W:
            seed = (seed * 1103515245 + 12345) % 2**31
            bw, bh = 46 + seed % 48, 70 + (seed >> 8) % 120
            sky.append(f'<rect x="{x}" y="{H-bh}" width="{bw}" height="{bh}" fill="{NAVY}"/>')
            for wy in range(H - bh + 12, H - 8, 16):
                for wx in range(x + 8, x + bw - 8, 12):
                    seed = (seed * 1103515245 + 12345) % 2**31
                    if seed % 5 == 0:
                        blink = (f'<animate attributeName="opacity" values="1;.15;1" dur="{3+seed%4}s" begin="{seed%3}s" repeatCount="indefinite"/>'
                                 if seed % 3 == 0 else "")
                        sky.append(f'<rect x="{wx}" y="{wy}" width="5" height="7" fill="{GOLD}">{blink}</rect>')
            x += bw + 3
        b += "".join(sky)
        # spider on a thread, swinging
        b += (f'<g><line x1="780" y1="0" x2="780" y2="112" stroke="{INK}" stroke-width="1.5"/>{spider(780, 120, 1.6)}'
              f'<animateTransform attributeName="transform" type="rotate" values="-7 780 0;7 780 0;-7 780 0" dur="3.2s" repeatCount="indefinite"/></g>')
        b += (f'<g><rect x="30" y="26" width="336" height="46" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'
              f'<text x="46" y="57" font-family="{TITLE}" font-size="22" font-weight="900" fill="{INK}" letter-spacing="1">MEANWHILE, IN TUNIS...</text></g>')
    b += f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" fill="none" stroke="{INK}" stroke-width="3"/>'
    return W, H, b


INTRO = "Trafalgar, tech aficionado, Barça fan, anime & series nerd, CS engineer to be, cuz why not?"


def intro(t, k):
    W, H = 1000, 250
    on_panel = PAPER
    b = f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'
    lp = f"M6,6 H580 L520,{H-6} H6 Z"
    rp = f"M592,6 H{W-6} V{H-6} H532 Z"
    b += f'<path d="{lp}" fill="{t["panel"]}" stroke="{INK}" stroke-width="4"/><path d="{lp}" fill="url(#{t["panel_dots"]})"/>'
    b += f'<clipPath id="{k}lp"><path d="{lp}"/></clipPath><g clip-path="url(#{k}lp)">'
    if t["motif"] == "room":
        b += room(430, 125, 92, dur=5)
    else:
        b += web(6, H - 6, 300, spokes=8, rings=7, a0=270, a1=360, color=INK, sw=1.5, op=.4) + pulse(440, 120, 110, color=PAPER)
    b += "</g>"
    b += f'<path d="{rp}" fill="{t["side"]}" stroke="{INK}" stroke-width="4"/><path d="{rp}" fill="url(#{t["side_dots"]})"/>'
    if t["motif"] == "web":
        b += f'<clipPath id="{k}rp"><path d="{rp}"/></clipPath><g clip-path="url(#{k}rp)">{web(W-6, 6, 260, spokes=7, rings=6, a0=90, a1=180, color=PAPER, sw=1.2, op=.35)}</g>'
    b += f'<text x="34" y="50" font-family="{MONO}" font-size="13" letter-spacing="4" fill="{t["acc"] if t["motif"]=="room" else INK}">{t["tagline"]}</text>'
    b += f'<text x="30" y="130" font-family="{TITLE}" font-size="76" font-weight="900" fill="{on_panel}" letter-spacing="2">ASSER</text>'
    b += f'<text x="32" y="168" font-family="{TITLE}" font-size="30" font-weight="900" fill="{on_panel}" opacity=".88" letter-spacing="6">SAADAOUI</text>'
    b += f'<path d="M34,184 L300,176" stroke="{t["acc"] if t["motif"]=="room" else INK}" stroke-width="5" stroke-linecap="round"/>'
    b += f'<text x="34" y="214" font-family="{MONO}" font-size="13" fill="{on_panel}" opacity=".85">a.k.a. Trafalgar · ENSI · Tunis</text>'
    # speech bubble with the intro
    bub = "M624,24 H946 Q970,24 970,48 V152 Q970,176 946,176 H700 L560,224 L650,176 H624 Q600,176 600,152 V48 Q600,24 624,24 Z"
    b += f'<path d="{bub}" fill="{PAPER}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
    ln = [f'<tspan font-weight="700">Trafalgar</tspan>, tech aficionado,',
          f'<tspan fill="{BARCA_B}" font-weight="700">Bar</tspan><tspan fill="{BARCA_G}" font-weight="700">ça</tspan> fan, anime &amp; series nerd,',
          'CS engineer to be,']
    for i, l in enumerate(ln):
        b += f'<text x="624" y="{60+i*28}" font-family="{BODY}" font-size="18" fill="{INK}">{l}</text>'
    b += f'<text x="624" y="{60+3*28+2}" font-family="{TITLE}" font-size="24" font-weight="900" fill="{t["acc"] if t["motif"]=="web" else RED}" letter-spacing="1">CUZ WHY NOT?</text>'
    b += (f'<text x="{W-30}" y="{H-22}" text-anchor="end" font-family="{MONO}" font-size="12" '
          f'fill="{INK if t["motif"]=="room" else PAPER}">OSSEC · CPS · IEEE · team supernova</text>')
    b += f'<rect x="2" y="2" width="{W-4}" height="{H-4}" fill="none" stroke="{INK}" stroke-width="4"/>'
    return W, H, b


CREW = [("CHAIRMAN", "OSSEC · open source club"),
        ("TREASURER", "CPS"),
        ("EXPERT MEMBER", "IEEE"),
        ("COMPETITOR", "team supernova")]
HONOURS = [("2ND", "Go Data Science 5.0", "2nd / 350"),
           ("3RD", "ORBYX ML 2.0", "CVE triage"),
           ("3RD", "TSYP 14 · Track 2", "HawkEye")]


def record(t, k):
    W, H = 1000, 290
    room_t = t["motif"] == "room"
    b = ""
    for x0, title in ((4, "CREW" if room_t else "TEAM-UPS"), (506, "HONOURS" if room_t else "HEADLINES")):
        b += f'<rect x="{x0}" y="4" width="490" height="{H-8}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
        b += f'<rect x="{x0}" y="4" width="200" height="46" fill="{t["panel"]}"/>'
        b += f'<text x="{x0+18}" y="37" font-family="{TITLE}" font-size="24" font-weight="900" fill="{PAPER}" letter-spacing="2">{title}</text>'
    b += f'<rect x="{W-140}" y="4" width="136" height="{H-8}" fill="url(#dots)" opacity=".5"/>'
    for i, (role, org) in enumerate(CREW):
        y = 98 + i * 52
        if room_t:
            b += f'<polygon points="{hexagon(40, y-7, 11)}" fill="{GOLD}" stroke="{INK}" stroke-width="2"/>'
        else:
            b += spider(40, y - 9, .8, color=RED)
        b += f'<text x="64" y="{y}" font-family="{TITLE}" font-size="19" font-weight="900" fill="{INK}" letter-spacing="1">{role}</text>'
        b += f'<text x="268" y="{y-1}" font-family="{BODY}" font-size="14.5" fill="{INK}">{esc(org)}</text>'
        if i < len(CREW) - 1:
            b += f'<line x1="30" y1="{y+20}" x2="470" y2="{y+20}" stroke="{INK}" stroke-width="1" opacity=".25"/>'
    for i, (rank, event, note) in enumerate(HONOURS):
        cx, cy, r = 591 + i * 160, 138, 50
        ring = GOLD if room_t else RED
        b += f'<clipPath id="{k}m{i}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
        b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["ink"]}"/>'
        b += f'<g clip-path="url(#{k}m{i})">'
        b += (web(cx, cy, r, spokes=8, rings=4, color=PAPER, sw=1, op=.35) if not room_t
              else f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#wdots)"/>')
        b += (f'<rect x="{cx-r-30}" y="{cy-r}" width="24" height="{2*r}" fill="{PAPER}" opacity=".35" transform="skewX(-20)">'
              f'<animate attributeName="x" values="{cx-r-60};{cx+r+40};{cx+r+40}" keyTimes="0;.3;1" dur="4s" begin="{i*.5}s" repeatCount="indefinite"/></rect></g>')
        b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ring}" stroke-width="5"/>'
        b += (f'<circle cx="{cx}" cy="{cy}" r="{r+9}" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="4 5">'
              f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="18s" repeatCount="indefinite"/></circle>')
        b += f'<text x="{cx}" y="{cy+12}" text-anchor="middle" font-family="{TITLE}" font-size="34" font-weight="900" fill="{ring if room_t else PAPER}">{rank}</text>'
        b += f'<text x="{cx}" y="{cy+r+40}" text-anchor="middle" font-family="{BODY}" font-size="14" font-weight="700" fill="{INK}">{esc(event)}</text>'
        b += f'<text x="{cx}" y="{cy+r+60}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{t["tag"]}">{esc(note)}</text>'
    return W, H, b


ROWS = [("ML", [("Py", "Python"), ("PT", "PyTorch"), ("HF", "Hugging Face"), ("SK", "scikit-learn"), ("PD", "pandas"), ("NP", "NumPy")]),
        ("BUILD", [("C", "C / C++"), ("JS", "JavaScript"), ("Re", "React"), ("No", "Node.js"), ("Fl", "Flask"), ("Lx", "Linux")])]


def kit(t, k):
    W, H = 1000, 340
    b = f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
    b += f'<rect x="4" y="4" width="260" height="46" fill="{t["panel"]}"/>'
    b += f'<text x="22" y="37" font-family="{TITLE}" font-size="24" font-weight="900" fill="{PAPER}" letter-spacing="2">{t["kit"]}</text>'
    b += f'<text x="{W-26}" y="34" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t["tag"]}">{t["kit_sub"]}</text>'
    n = 0
    for ri, (label, items) in enumerate(ROWS):
        y = 120 + ri * 120
        col = t["acc"] if ri == 0 else t["acc2"]
        b += f'<text x="30" y="{y+4}" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{INK}">{label}</text>'
        b += f'<line x1="30" y1="{y+12}" x2="130" y2="{y+12}" stroke="{INK}" stroke-width="1.5"/>'
        b += f'<line x1="190" y1="{y}" x2="{190+5*150}" y2="{y}" stroke="{INK}" stroke-width="2"/>'
        for i, (ab, name) in enumerate(items):
            cx = 190 + i * 150
            b += f'<polygon points="{hexagon(cx, y, 38)}" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'
            b += (f'<polygon points="{hexagon(cx, y, 38)}" fill="{col}" opacity="0"><animate attributeName="opacity" '
                  f'values="0;.9;0;0" keyTimes="0;.06;.14;1" dur="7.2s" begin="{n*0.6:.1f}s" repeatCount="indefinite"/></polygon>')
            b += f'<text x="{cx}" y="{y+9}" text-anchor="middle" font-family="{TITLE}" font-size="26" font-weight="900" fill="{INK}">{ab}</text>'
            b += f'<text x="{cx}" y="{y+60}" text-anchor="middle" font-family="{BODY}" font-size="14" font-weight="600" fill="{INK}">{esc(name)}</text>'
            n += 1
    return W, H, b


def sign(t, k):
    W, H = 640, 76
    b = speed_lines(320, 38, 60, 400, 70, op=.3)
    b += f'<path d="M40,12 H620 L600,64 H20 Z" fill="{t["panel"]}" stroke="{INK}" stroke-width="2"/>'
    b += f'<path d="M48,18 H612 L596,58 H28 Z" fill="none" stroke="{t["stroke"]}" stroke-width="2"/>'
    b += f'<text x="320" y="49" text-anchor="middle" font-family="{TITLE}" font-size="28" font-weight="900" fill="{PAPER}" letter-spacing="3">{t["sign"]}</text>'
    return W, H, b


CARDS = [  # pinned repos, in profile order of importance
    ("GROUND-TRUTH-UNDER-ATTACK-", "TSYP 14 · TRACK 2 · 3RD", "HawkEye", ["Four-layer defence against forged", "readings in weather sensors."]),
    ("Go-Data-Science-2nd-Place-Solution", "GO DATA SCIENCE 5.0 · 2ND/350", "ESG Classifier", ["Sorts corporate text into E / S / G", "with a stacked ensemble."]),
    ("ORBYX-ML-Challenge-3rd-Place-Solution", "ORBYX ML 2.0 · 3RD", "CVE Triage", ["Labels security advisories with", "DistilBERT + TF-IDF. LB 0.752."]),
    ("ossec-website", "OSSEC · CLUB SITE", "OSSEC", ["The open source club at ENSI.", "React, Vite, TypeScript, Tailwind."]),
    ("Tunihack-website", "OSSEC · HACKATHON SITE", "TuniHack", ["Site for TuniHack, the hackathon", "run by OSSEC at ENSI."]),
]


def card(t, k, i):
    repo, tag, title, desc = CARDS[i]
    W, H = 570, 150
    tag = t["pfx"].format(n=i + 1) + " · " + tag
    b = f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
    b += f'<clipPath id="{k}ic{i}"><rect x="4" y="4" width="150" height="{H-8}"/></clipPath><g clip-path="url(#{k}ic{i})">'
    b += f'<rect x="4" y="4" width="150" height="{H-8}" fill="{t["ink"]}"/><rect x="4" y="4" width="150" height="{H-8}" fill="url(#wdots)"/>'
    if t["motif"] == "room":
        b += room(79, 75, 52, dur=4 + i % 3)
        b += f'<path d="M50,108 L104,46 L110,52 L58,112 Z" fill="{PAPER}"/><path d="M104,46 L116,36 L118,44 L110,52 Z" fill="{GOLD}"/>'
    else:
        b += web(79, 75, 72, spokes=8, rings=5, color=PAPER, sw=1.3, op=.7) + pulse(79, 75, 64, color=RED, n=2, dur=2)
        b += spider(79, 72, 1.1, color=RED)
    b += "</g>"
    b += f'<rect x="{W-110}" y="4" width="106" height="{H-8}" fill="url(#dots)" opacity=".6"/>'
    b += f'<text x="176" y="38" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{t["tag"]}">{esc(tag)}</text>'
    b += f'<text x="174" y="78" font-family="{TITLE}" font-size="34" font-weight="900" fill="{INK}">{esc(title)}</text>'
    for j, line in enumerate(desc):
        b += f'<text x="176" y="{106+j*20}" font-family="{BODY}" font-size="14.5" fill="{INK}">{esc(line)}</text>'
    bar = GOLD if t["motif"] == "room" else RED
    b += (f'<rect x="4" y="{H-12}" width="0" height="8" fill="{bar}"><animate attributeName="width" values="0;{W-8};{W-8}" '
          f'keyTimes="0;.4;1" dur="4s" repeatCount="indefinite"/></rect>')
    return W, H, b, f"{title}: {' '.join(desc)}"


NAVS = [("REPOS", "https://github.com/Asser-Saadaoui?tab=repositories"),
        ("WRITE-UPS", "https://github.com/Asser-Saadaoui/Write-ups_capture_the_cup")]


def nav(t, k, i):
    lab = NAVS[i][0]
    W, H = 150, 46
    fill, fg = (INK, GOLD) if t["motif"] == "room" else (RED, PAPER)
    b = f'<path d="M10,4 H{W-4} L{W-10},{H-4} H4 Z" fill="{fill}" stroke="{t["stroke"]}" stroke-width="3"/>'
    b += (f'<text x="{W/2}" y="31" text-anchor="middle" font-family="{TITLE}" font-size="{20 if len(lab) < 7 else 16}" '
          f'font-weight="900" fill="{fg}" letter-spacing="2">{lab}</text>')
    return W, H, b


ASSETS = [("header", header, "Header: Trafalgar Law manga panel, switching with a Spider-Man web over a city at night."),
          ("intro", intro, "Asser Saadaoui. " + INTRO),
          ("record", record, "Crew: OSSEC chairman, CPS treasurer, IEEE expert member, team supernova. Honours: Go Data Science 5.0 2nd of 350, ORBYX ML Challenge 2.0 3rd, TSYP 14 Track 2 3rd."),
          ("kit", kit, "Tools: Python, PyTorch, Hugging Face, scikit-learn, pandas, NumPy, C/C++, JavaScript, React, Node.js, Flask, Linux."),
          ("sign", sign, "Missions log")]

for d in ("law", "spider"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)


def emit(name, fn, label):
    parts = {key: fn(t, key) for key, t in THEMES.items()}
    W, H = parts["law"][0], parts["law"][1]
    if len(parts["law"]) == 4:
        label = parts["law"][3]
    for key in THEMES:
        open(f"{OUT}/{key}/{name}.svg", "w").write(doc(W, H, parts[key][2], label))
    open(f"{OUT}/{name}.svg", "w").write(doc(W, H, switching(parts["law"][2], parts["spider"][2]), label))


for name, fn, label in ASSETS:
    emit(name, fn, label)
for i in range(len(CARDS)):
    emit(f"card-{i}", lambda t, k, i=i: card(t, k, i), "")
for i in range(len(NAVS)):
    emit(f"nav-{i}", lambda t, k, i=i: nav(t, k, i), NAVS[i][0].title())
print("ok")
