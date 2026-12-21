"""Profile assets: Law and Spider-Man themes, plus a version that switches between them.

usage: python3 generate.py assets "trafalgar law header.jpg"   (run from the repo root)
writes <assets>/law, <assets>/spider (editions), <assets>/cross (README cards), <assets>/profile.svg (switching) and all README files
"""
import base64, math, os, re, sys

OUT, PHOTO = sys.argv[1], sys.argv[2]

INK, PAPER, NAVY = "#0b0b0d", "#f4f1ea", "#0a1230"
RED, BLUE, GOLD, ROOMB = "#d7263d", "#1d4ed8", "#e3b341", "#9fd3ff"
LYEL, AGED, SPOT = "#f5c518", "#efe3c6", "#2a1d16"  # Heart Pirates yellow, wanted-poster paper, hat spots
TITLE = "Bangers, Impact, 'Arial Black', 'Helvetica Neue', sans-serif"
BODY = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, 'Courier New', monospace"
PERIOD = 20  # seconds for one Law -> Spider -> Law cycle (slow on purpose: easier to read)

SPIDER = dict(panel=RED, ink=NAVY, acc=RED, acc2=BLUE, tag=BLUE, side=NAVY, side_dots="wdots",
              panel_dots="dots", kit="WEB-SHOOTERS", kit_sub="spider-sense: on",
              sign="MISSIONS LOG", pfx="CASE #{n}", tagline="SPIDER-SENSE · ENSI", stroke=NAVY)

DEFS = f'''<defs>
  <pattern id="dots" width="7" height="7" patternUnits="userSpaceOnUse">
    <circle cx="3.5" cy="3.5" r="1.4" fill="{INK}" opacity=".16"/></pattern>
  <pattern id="wdots" width="7" height="7" patternUnits="userSpaceOnUse">
    <circle cx="3.5" cy="3.5" r="1.2" fill="{PAPER}" opacity=".12"/></pattern>
</defs>'''

# Law's spotted hat and the crosses on his coat, as textures
LAW_DEFS = f'''<pattern id="spots" width="64" height="64" patternUnits="userSpaceOnUse"><g fill="{SPOT}" opacity=".12">
    <ellipse cx="10" cy="12" rx="7" ry="5.5" transform="rotate(20 10 12)"/><ellipse cx="34" cy="8" rx="4" ry="3.5"/>
    <ellipse cx="52" cy="22" rx="6" ry="7.5" transform="rotate(-15 52 22)"/><ellipse cx="22" cy="34" rx="5" ry="4"/>
    <ellipse cx="44" cy="46" rx="8" ry="6" transform="rotate(30 44 46)"/><ellipse cx="8" cy="52" rx="4.5" ry="5"/>
    <ellipse cx="60" cy="60" rx="3.5" ry="3"/></g></pattern>
  <pattern id="crosses" width="28" height="28" patternUnits="userSpaceOnUse">
    <path d="M14,9 V19 M9,14 H19" stroke="{PAPER}" stroke-width="2.4" opacity=".08"/></pattern>
'''


KEEP = ' data-keep="1"'


def keep(svg):
    """Mark the animations in this piece as ones to keep."""
    return svg.replace("<animateTransform ", "<animateTransform" + KEEP + " ").replace("<animate ", "<animate" + KEEP + " ")


def calm(body):
    """Comfortable to look at: remove all motion except what was marked with keep()."""
    body = re.sub(r"<animate(?:Transform)?\b[^>]*/>", lambda m: m.group(0) if KEEP in m.group(0) else "", body)
    return body.replace(KEEP, "")


def doc(w, h, body, label):
    body = calm(body)
    defs = DEFS.replace("</defs>", LAW_DEFS + "</defs>") if ("url(#spots)" in body or "url(#crosses)" in body) else DEFS
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(label)}">{defs}{body}</svg>\n')


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")


def switching(law, spider):
    # one theme fully fades out before the other fades in, so they never blend on screen
    fade = lambda v, k: (f'<animate data-keep="1" attributeName="opacity" values="{v}" keyTimes="{k}" '
                         f'dur="{PERIOD}s" repeatCount="indefinite"/>')
    return (f'<g>{law}{fade("1;1;0;0;1", "0;.46;.48;.98;1")}</g>'
            f'<g opacity="0">{spider}{fade("0;0;1;1;0;0", "0;.48;.5;.94;.96;1")}</g>')


# ---------- shared shapes ----------
def hexagon(cx, cy, r):
    return " ".join(f"{cx+r*math.cos(math.radians(60*i-30)):.1f},{cy+r*math.sin(math.radians(60*i-30)):.1f}" for i in range(6))


def speed_lines(cx, cy, r0, r1, n, color=INK, op=.25):
    out = []
    for i in range(n):
        a, ra = 2 * math.pi * i / n, r0 + (i * 37 % 23)
        out.append(f'<line x1="{cx+ra*math.cos(a):.1f}" y1="{cy+ra*math.sin(a):.1f}" x2="{cx+r1*math.cos(a):.1f}" y2="{cy+r1*math.sin(a):.1f}"/>')
    return f'<g stroke="{color}" stroke-width="1.4" opacity="{op}">' + "".join(out) + "</g>"


# ---------- Spider-Man motifs ----------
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


# ---------- Law motifs ----------
def room(cx, cy, R, dur=4):
    return f'''<g><circle cx="{cx}" cy="{cy}" r="{R}" fill="{ROOMB}" fill-opacity=".10" stroke="{ROOMB}" stroke-width="2" stroke-dasharray="6 5">
<animate attributeName="r" values="{R};{R};0;{R}" keyTimes="0;.7;.78;1" dur="{dur}s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="1;1;0;1" keyTimes="0;.7;.78;1" dur="{dur}s" repeatCount="indefinite"/></circle>
<line x1="{cx}" y1="{cy}" x2="{cx+R}" y2="{cy}" stroke="{ROOMB}" stroke-width="1.5" opacity=".8">
<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{dur/2}s" repeatCount="indefinite"/></line></g>'''


def heart(cx, cy, s, fill, stroke=INK, beat=True):
    d = (f"M0,{s*.9:.1f} C{-s*1.6:.1f},{-s*.1:.1f} {-s*.8:.1f},{-s*1.2:.1f} 0,{-s*.45:.1f} "
         f"C{s*.8:.1f},{-s*1.2:.1f} {s*1.6:.1f},{-s*.1:.1f} 0,{s*.9:.1f} Z")
    anim = ('<animateTransform attributeName="transform" type="scale" values="1;1.22;1;1.12;1;1" '
            'keyTimes="0;.08;.16;.24;.32;1" dur="1.4s" repeatCount="indefinite"/>') if beat else ""
    return f'<g transform="translate({cx},{cy})"><path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="2">{anim}</path></g>'


def cube(cx, cy, r, fill, stroke, sw=3, top=None):
    """Isometric cube: a hexagon with the three inner edges (Shambles / Mes cubes)."""
    c30, s30 = r * math.cos(math.radians(30)), r * .5
    out = f'<polygon points="{hexagon(cx, cy, r)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    if top:
        out += f'<polygon points="{cx},{cy-r} {cx+c30:.1f},{cy-s30:.1f} {cx},{cy} {cx-c30:.1f},{cy-s30:.1f}" fill="{top}"/>'
    out += (f'<path d="M{cx},{cy} L{cx+c30:.1f},{cy-s30:.1f} M{cx},{cy} L{cx-c30:.1f},{cy-s30:.1f} M{cx},{cy} L{cx},{cy+r}" '
            f'stroke="{stroke}" stroke-width="{sw*.6:.1f}" opacity=".7"/>')
    return out


def mes(cx, cy, r):
    """A heart cut out and sealed in a ROOM cube, still beating."""
    return cube(cx, cy, r, ROOMB + "33", ROOMB, sw=2.5) + heart(cx, cy + 3, r * .32, RED, stroke=INK)


def ecg(x0, y, w, color, amp=1.0, sw=2.5, op=1, dur=3):
    beat = [(0, 0), (20, 0), (26, -5), (32, 0), (38, 0), (42, 6), (47, -26), (52, 14), (56, 0), (66, 0), (74, -7), (82, 0), (90, 0)]
    pts, x = [], 0
    while x < w:
        pts += [(x0 + x + dx, y + dy * amp) for dx, dy in beat if x + dx <= w]
        x += 90
    d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    return (f'<path d="{d}" pathLength="100" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" '
            f'opacity="{op}" stroke-dasharray="100 100"><animate attributeName="stroke-dashoffset" values="0;0;100;0" '
            f'keyTimes="0;.4;.401;1" dur="{dur}s" repeatCount="indefinite"/></path>')


def kikoku(cx, cy):
    """Law's nodachi: long blade, small guard, hilt wrapped with crosses."""
    hilt = "".join(f'<path d="M{x},-2 V2 M{x-2},0 H{x+2}" stroke="{PAPER}" stroke-width="1.3"/>' for x in range(-46, -14, 8))
    return (f'<g transform="translate({cx},{cy}) rotate(-42)">'
            f'<path d="M-8,-3.5 L60,-3.5 L72,0 L60,3.5 L-8,3.5 Z" fill="{PAPER}" stroke="{INK}" stroke-width="1"/>'
            f'<line x1="-6" y1="0" x2="60" y2="0" stroke="{ROOMB}" stroke-width="1" opacity=".7">'
            f'<animate attributeName="opacity" values=".1;.9;.1" dur="2.4s" repeatCount="indefinite"/></line>'
            f'<rect x="-13" y="-10" width="6" height="20" rx="1.5" fill="{LYEL}" stroke="{INK}" stroke-width="1.5"/>'
            f'<rect x="-52" y="-4.5" width="39" height="9" rx="2" fill="{INK}" stroke="{PAPER}" stroke-width="1"/>{hilt}</g>')


def polar_tang(cx, cy):
    """The Heart Pirates' yellow submarine, bobbing."""
    waves = "".join(f'<path d="M{cx-64+i*32},{cy+24} q8,-6 16,0 t16,0" fill="none" stroke="{ROOMB}" stroke-width="2"/>' for i in range(4))
    ports = "".join(f'<circle cx="{cx+dx}" cy="{cy+1}" r="3.6" fill="{ROOMB}" stroke="{INK}" stroke-width="1.5"/>' for dx in (-20, -7, 6, 19))
    return (f'{waves}<g><animateTransform attributeName="transform" type="translate" values="0,0;0,-3;0,0" dur="2.6s" repeatCount="indefinite"/>'
            f'<path d="M{cx+5},{cy-24} V{cy-34} H{cx+13}" fill="none" stroke="{INK}" stroke-width="2.5"/>'
            f'<rect x="{cx-11}" y="{cy-25}" width="22" height="14" rx="3" fill="{LYEL}" stroke="{INK}" stroke-width="2"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="44" ry="15" fill="{LYEL}" stroke="{INK}" stroke-width="2.5"/>'
            f'<path d="M{cx-44},{cy} l-8,-8 M{cx-44},{cy} l-8,8" stroke="{LYEL}" stroke-width="3"/>{ports}</g>')


def shambles(cx, cy):
    """Two cubes trading places."""
    def mover(dx_sign, fill):
        x = cx - 26 * dx_sign
        v = ";".join(f"{a*dx_sign},{b}" for a, b in [(0, 0), (0, 0), (26, -22), (52, 0), (52, 0), (26, 22), (0, 0)])
        return (f'<g>{cube(x, cy, 18, fill, INK, sw=2.5, top=PAPER + "66")}<animateTransform attributeName="transform" '
                f'type="translate" values="{v}" keyTimes="0;.3;.4;.5;.8;.9;1" dur="4s" repeatCount="indefinite"/></g>')
    return (f'<circle cx="{cx}" cy="{cy}" r="56" fill="{ROOMB}" fill-opacity=".08" stroke="{ROOMB}" stroke-width="2" stroke-dasharray="6 5"/>'
            + mover(1, LYEL) + mover(-1, ROOMB))


# ---------- assets ----------
PHOTO_B64 = base64.b64encode(open(PHOTO, "rb").read()).decode()
INTRO = "Trafalgar, tech aficionado, CS engineer to be, cuz why not?"


def header_law(k):
    W, H = 1000, 333
    b = f'<image href="data:image/jpeg;base64,{PHOTO_B64}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>'
    b += f'<text x="42" y="{H-150}" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{INK}">THE SURGEON OF DEATH</text>'
    b += ecg(40, H - 122, 220, INK, amp=.6, sw=2)
    b += (f'<g><rect x="40" y="{H-92}" width="200" height="56" fill="{INK}" stroke="{LYEL}" stroke-width="2.5"/>'
          f'<text x="140" y="{H-53}" text-anchor="middle" font-family="{TITLE}" font-size="32" font-weight="900" fill="{LYEL}" letter-spacing="5">ROOM.</text></g>')
    b += f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" fill="none" stroke="{INK}" stroke-width="3"/>'
    return W, H, b


def header_spider(k):
    t = SPIDER
    W, H = 1000, 333
    b = f'<rect width="{W}" height="{H}" fill="{RED}"/><rect width="{W}" height="{H}" fill="url(#dots)"/>'
    b += web(0, 0, 320, spokes=8, rings=7, a0=0, a1=90, color=INK, sw=1.5, op=.5)
    b += web(W, 0, 320, spokes=8, rings=7, a0=90, a1=180, color=INK, sw=1.5, op=.5)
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
    b += (f'<g><line x1="780" y1="0" x2="780" y2="112" stroke="{INK}" stroke-width="1.5"/>{spider(780, 120, 1.6)}'
          f'<animateTransform data-keep="1" attributeName="transform" type="rotate" values="-7 780 0;7 780 0;-7 780 0" dur="3.2s" repeatCount="indefinite"/></g>')
    b += (f'<g><rect x="30" y="26" width="336" height="46" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'
          f'<text x="46" y="57" font-family="{TITLE}" font-size="22" font-weight="900" fill="{INK}" letter-spacing="1">MEANWHILE, IN TUNIS...</text></g>')
    b += f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" fill="none" stroke="{INK}" stroke-width="3"/>'
    return W, H, b


BUBBLE = "M624,24 H946 Q970,24 970,48 V152 Q970,176 946,176 H700 L560,224 L650,176 H624 Q600,176 600,152 V48 Q600,24 624,24 Z"
BUBBLE_LINES = ['<tspan font-weight="700">Trafalgar</tspan>, tech aficionado,', 'CS engineer to be,']


def intro_law(k):
    W, H = 1000, 250
    lp, rp = f"M6,6 H580 L520,{H-6} H6 Z", f"M592,6 H{W-6} V{H-6} H532 Z"
    b = f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'
    b += f'<path d="{lp}" fill="{INK}" stroke="{INK}" stroke-width="4"/><path d="{lp}" fill="url(#crosses)"/>'
    b += f'<clipPath id="{k}lp"><path d="{lp}"/></clipPath><g clip-path="url(#{k}lp)">{keep(room(430, 125, 92, dur=5))}{mes(430, 125, 32)}</g>'
    b += f'<path d="{rp}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/><path d="{rp}" fill="url(#spots)"/>'
    b += f'<text x="34" y="50" font-family="{MONO}" font-size="13" letter-spacing="4" fill="{LYEL}">SURGEON OF DEATH · ENSI</text>'
    b += f'<text x="30" y="130" font-family="{TITLE}" font-size="76" font-weight="900" fill="{PAPER}" letter-spacing="2">ASSER</text>'
    b += f'<text x="32" y="168" font-family="{TITLE}" font-size="30" font-weight="900" fill="{PAPER}" opacity=".88" letter-spacing="6">SAADAOUI</text>'
    b += ecg(34, 186, 290, LYEL, amp=.5, sw=3)
    b += f'<text x="34" y="218" font-family="{MONO}" font-size="13" fill="{PAPER}" opacity=".85">a.k.a. Trafalgar · ENSI · Tunis</text>'
    b += f'<path d="{BUBBLE}" fill="{PAPER}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
    for i, l in enumerate(BUBBLE_LINES):
        b += f'<text x="624" y="{70+i*32}" font-family="{BODY}" font-size="20" fill="{INK}">{l}</text>'
    b += f'<polygon points="616,121 884,117 888,151 620,153" fill="{LYEL}"/>'
    b += f'<text x="624" y="144" font-family="{TITLE}" font-size="28" font-weight="900" fill="{INK}" letter-spacing="1">CUZ WHY NOT?</text>'
    b += f'<rect x="{W-302}" y="{H-38}" width="276" height="22" fill="{PAPER}"/>'
    b += f'<text x="{W-30}" y="{H-22}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{INK}">OSSEC · CPS · IEEE · team supernova</text>'
    b += f'<rect x="2" y="2" width="{W-4}" height="{H-4}" fill="none" stroke="{INK}" stroke-width="4"/>'
    return W, H, b


def intro_spider(k):
    t = SPIDER
    W, H = 1000, 250
    on_panel = PAPER
    b = f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'
    lp = f"M6,6 H580 L520,{H-6} H6 Z"
    rp = f"M592,6 H{W-6} V{H-6} H532 Z"
    b += f'<path d="{lp}" fill="{t["panel"]}" stroke="{INK}" stroke-width="4"/><path d="{lp}" fill="url(#{t["panel_dots"]})"/>'
    b += f'<clipPath id="{k}lp"><path d="{lp}"/></clipPath><g clip-path="url(#{k}lp)">'
    b += web(6, H - 6, 300, spokes=8, rings=7, a0=270, a1=360, color=INK, sw=1.5, op=.4) + pulse(440, 120, 110, color=PAPER)
    b += "</g>"
    b += f'<path d="{rp}" fill="{t["side"]}" stroke="{INK}" stroke-width="4"/><path d="{rp}" fill="url(#{t["side_dots"]})"/>'
    b += f'<clipPath id="{k}rp"><path d="{rp}"/></clipPath><g clip-path="url(#{k}rp)">{web(W-6, 6, 260, spokes=7, rings=6, a0=90, a1=180, color=PAPER, sw=1.2, op=.35)}</g>'
    b += f'<text x="34" y="50" font-family="{MONO}" font-size="13" letter-spacing="4" fill="{INK}">{t["tagline"]}</text>'
    b += f'<text x="30" y="130" font-family="{TITLE}" font-size="76" font-weight="900" fill="{on_panel}" letter-spacing="2">ASSER</text>'
    b += f'<text x="32" y="168" font-family="{TITLE}" font-size="30" font-weight="900" fill="{on_panel}" opacity=".88" letter-spacing="6">SAADAOUI</text>'
    b += f'<path d="M34,184 L300,176" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
    b += f'<text x="34" y="214" font-family="{MONO}" font-size="13" fill="{on_panel}" opacity=".85">a.k.a. Trafalgar · ENSI · Tunis</text>'
    b += f'<path d="{BUBBLE}" fill="{PAPER}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
    for i, l in enumerate(BUBBLE_LINES):
        b += f'<text x="624" y="{70+i*32}" font-family="{BODY}" font-size="20" fill="{INK}">{l}</text>'
    b += f'<text x="624" y="{70+2*32+10}" font-family="{TITLE}" font-size="28" font-weight="900" fill="{t["acc"]}" letter-spacing="1">CUZ WHY NOT?</text>'
    b += (f'<text x="{W-30}" y="{H-22}" text-anchor="end" font-family="{MONO}" font-size="12" '
          f'fill="{PAPER}">OSSEC · CPS · IEEE · team supernova</text>')
    b += f'<rect x="2" y="2" width="{W-4}" height="{H-4}" fill="none" stroke="{INK}" stroke-width="4"/>'
    return W, H, b


CREW = [("CHAIRMAN", "OSSEC", "Open Source Software ENSI Club"),
        ("TREASURER", "CPS", ""),
        ("EXPERT MEMBER", "IEEE", ""),
        ("COMPETITOR", "team supernova", "")]
HONOURS = [("2ND", "Go Data Science 5.0", "2nd / 350"),
           ("3RD", "ORBYX ML 2.0", "CVE triage"),
           ("3RD", "TSYP 14 · Track 2", "HawkEye")]


def crew_rows(bullet):
    b = ""
    for i, (role, org, sub) in enumerate(CREW):
        y = 98 + i * 52
        b += bullet(y)
        b += f'<text x="64" y="{y}" font-family="{TITLE}" font-size="19" font-weight="900" fill="{INK}" letter-spacing="1">{role}</text>'
        if sub:
            b += f'<text x="268" y="{y-8}" font-family="{BODY}" font-size="14.5" font-weight="700" fill="{INK}">{esc(org)}</text>'
            b += f'<text x="268" y="{y+9}" font-family="{BODY}" font-size="12.5" fill="{INK}" opacity=".85">{esc(sub)}</text>'
        else:
            b += f'<text x="268" y="{y-1}" font-family="{BODY}" font-size="14.5" fill="{INK}">{esc(org)}</text>'
        if i < len(CREW) - 1:
            b += f'<line x1="30" y1="{y+20}" x2="470" y2="{y+20}" stroke="{INK}" stroke-width="1" opacity=".25"/>'
    return b


def record_law(k):
    W, H = 1000, 290
    b = ""
    for x0, title in ((4, "HEART CREW"), (506, "BOUNTY BOARD")):
        b += f'<rect x="{x0}" y="4" width="490" height="{H-8}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
        b += f'<rect x="{x0+2}" y="6" width="486" height="{H-12}" fill="url(#spots)" opacity=".6"/>'
        b += f'<rect x="{x0}" y="4" width="270" height="46" fill="{INK}"/><rect x="{x0}" y="4" width="270" height="46" fill="url(#crosses)"/>'
        b += f'<text x="{x0+18}" y="37" font-family="{TITLE}" font-size="24" font-weight="900" fill="{LYEL}" letter-spacing="2">{title}</text>'
    b += crew_rows(lambda y: heart(40, y - 6, 7, LYEL, beat=False))
    for i, (rank, event, note) in enumerate(HONOURS):
        x, y, w, h = 522 + i * 156, 62, 144, 212
        cx = x + w / 2
        b += (f'<g><animateTransform attributeName="transform" type="rotate" values="-1.4 {cx} {y};1.4 {cx} {y};-1.4 {cx} {y}" '
              f'dur="5s" begin="{i*.8}s" repeatCount="indefinite"/>')
        b += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{AGED}" stroke="{INK}" stroke-width="3"/>'
        b += f'<rect x="{x+6}" y="{y+6}" width="{w-12}" height="{h-12}" fill="none" stroke="{INK}" stroke-width="1"/>'
        b += f'<text x="{cx}" y="{y+36}" text-anchor="middle" font-family="{TITLE}" font-size="26" font-weight="900" fill="{INK}" letter-spacing="2">WANTED</text>'
        b += f'<rect x="{x+14}" y="{y+46}" width="{w-28}" height="84" fill="{INK}"/><rect x="{x+14}" y="{y+46}" width="{w-28}" height="84" fill="url(#crosses)"/>'
        b += f'<text x="{cx}" y="{y+103}" text-anchor="middle" font-family="{TITLE}" font-size="42" font-weight="900" fill="{LYEL}">{rank}</text>'
        b += f'<text x="{cx}" y="{y+152}" text-anchor="middle" font-family="{BODY}" font-size="11.5" font-weight="700" fill="{INK}">{esc(event)}</text>'
        b += f'<text x="{cx}" y="{y+172}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{RED}">{esc(note)}</text>'
        b += f'<text x="{cx}" y="{y+196}" text-anchor="middle" font-family="{MONO}" font-size="8.5" letter-spacing="2" fill="{INK}" opacity=".7">DEAD OR ALIVE</text>'
        b += f'<circle cx="{cx}" cy="{y+3}" r="5" fill="{RED}" stroke="{INK}" stroke-width="1.5"/></g>'
    return W, H, b


def record_spider(k):
    t = SPIDER
    W, H = 1000, 290
    b = ""
    for x0, title in ((4, "TEAM-UPS"), (506, "HEADLINES")):
        b += f'<rect x="{x0}" y="4" width="490" height="{H-8}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
        b += f'<rect x="{x0}" y="4" width="200" height="46" fill="{t["panel"]}"/>'
        b += f'<text x="{x0+18}" y="37" font-family="{TITLE}" font-size="24" font-weight="900" fill="{PAPER}" letter-spacing="2">{title}</text>'
    b += f'<rect x="{W-140}" y="4" width="136" height="{H-8}" fill="url(#dots)" opacity=".5"/>'
    b += crew_rows(lambda y: spider(40, y - 9, .8, color=RED))
    for i, (rank, event, note) in enumerate(HONOURS):
        cx, cy, r = 591 + i * 160, 138, 50
        ring = RED
        b += f'<clipPath id="{k}m{i}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
        b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["ink"]}"/>'
        b += f'<g clip-path="url(#{k}m{i})">'
        b += web(cx, cy, r, spokes=8, rings=4, color=PAPER, sw=1, op=.35)
        b += (f'<rect x="{cx-r-30}" y="{cy-r}" width="24" height="{2*r}" fill="{PAPER}" opacity=".35" transform="skewX(-20)">'
              f'<animate attributeName="x" values="{cx-r-60};{cx+r+40};{cx+r+40}" keyTimes="0;.3;1" dur="4s" begin="{i*.5}s" repeatCount="indefinite"/></rect></g>')
        b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ring}" stroke-width="5"/>'
        b += (f'<circle cx="{cx}" cy="{cy}" r="{r+9}" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="4 5">'
              f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="18s" repeatCount="indefinite"/></circle>')
        b += f'<text x="{cx}" y="{cy+12}" text-anchor="middle" font-family="{TITLE}" font-size="34" font-weight="900" fill="{PAPER}">{rank}</text>'
        b += f'<text x="{cx}" y="{cy+r+40}" text-anchor="middle" font-family="{BODY}" font-size="14" font-weight="700" fill="{INK}">{esc(event)}</text>'
        b += f'<text x="{cx}" y="{cy+r+60}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{t["tag"]}">{esc(note)}</text>'
    return W, H, b


ROWS = [("ML", [("Py", "Python"), ("PT", "PyTorch"), ("HF", "Hugging Face"), ("SK", "scikit-learn"), ("PD", "pandas"), ("NP", "NumPy")]),
        ("BUILD", [("C", "C / C++"), ("JS", "JavaScript"), ("Re", "React"), ("No", "Node.js"), ("Fl", "Flask"), ("Lx", "Linux")])]


def kit_law(k):
    W, H = 1000, 340
    b = f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
    b += f'<rect x="4" y="4" width="260" height="46" fill="{INK}"/><rect x="4" y="4" width="260" height="46" fill="url(#crosses)"/>'
    b += f'<text x="22" y="37" font-family="{TITLE}" font-size="24" font-weight="900" fill="{LYEL}" letter-spacing="2">SURGICAL KIT</text>'
    b += f'<text x="{W-26}" y="34" text-anchor="end" font-family="{MONO}" font-size="12" fill="{RED}">room · scan · shambles · mes</text>'
    n = 0
    for ri, (label, items) in enumerate(ROWS):
        y = 120 + ri * 120
        col = LYEL if ri == 0 else ROOMB
        b += f'<text x="30" y="{y+4}" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{INK}">{label}</text>'
        b += f'<line x1="30" y1="{y+12}" x2="130" y2="{y+12}" stroke="{INK}" stroke-width="1.5"/>'
        b += f'<line x1="190" y1="{y}" x2="{190+5*150}" y2="{y}" stroke="{INK}" stroke-width="2" stroke-dasharray="8 5"/>'
        for i, (ab, name) in enumerate(items):
            cx = 190 + i * 150
            b += cube(cx, y, 40, PAPER, INK, sw=3, top=col + "88")
            b += (f'<polygon points="{hexagon(cx, y, 40)}" fill="{col}" opacity="0"><animate attributeName="opacity" '
                  f'values="0;.9;0;0" keyTimes="0;.06;.14;1" dur="7.2s" begin="{n*0.6:.1f}s" repeatCount="indefinite"/></polygon>')
            b += (f'<text x="{cx}" y="{y+16}" text-anchor="middle" font-family="{TITLE}" font-size="24" font-weight="900" fill="{INK}" '
                  f'stroke="{PAPER}" stroke-width="5" paint-order="stroke">{ab}</text>')
            b += f'<text x="{cx}" y="{y+62}" text-anchor="middle" font-family="{BODY}" font-size="14" font-weight="600" fill="{INK}">{esc(name)}</text>'
            n += 1
    return W, H, b


def kit_spider(k):
    t = SPIDER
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


def sign_law(k):
    W, H = 640, 76
    b = ecg(0, 44, 640, INK, amp=1, sw=2, op=.45, dur=4)
    b += f'<path d="M40,12 H620 L600,64 H20 Z" fill="{INK}" stroke="{INK}" stroke-width="2"/><path d="M40,12 H620 L600,64 H20 Z" fill="url(#crosses)"/>'
    b += f'<path d="M48,18 H612 L596,58 H28 Z" fill="none" stroke="{LYEL}" stroke-width="2"/>'
    b += f'<text x="320" y="49" text-anchor="middle" font-family="{TITLE}" font-size="28" font-weight="900" fill="{LYEL}" letter-spacing="3">OPERATIONS LOG</text>'
    return W, H, b


def sign_spider(k):
    t = SPIDER
    W, H = 640, 76
    b = speed_lines(320, 38, 60, 400, 70, op=.3)
    b += f'<path d="M40,12 H620 L600,64 H20 Z" fill="{t["panel"]}" stroke="{INK}" stroke-width="2"/>'
    b += f'<path d="M48,18 H612 L596,58 H28 Z" fill="none" stroke="{t["stroke"]}" stroke-width="2"/>'
    b += f'<text x="320" y="49" text-anchor="middle" font-family="{TITLE}" font-size="28" font-weight="900" fill="{PAPER}" letter-spacing="3">{t["sign"]}</text>'
    return W, H, b


CARDS = [  # repo, tag, title, two lines, alt text
    ("GROUND-TRUTH-UNDER-ATTACK-", "TSYP 14 · TRACK 2 · 3RD", "HawkEye", ["Four-layer defence against forged", "readings in weather sensors."],
     "HawkEye: four-layer defence against forged readings in weather sensors. TSYP 14, 3rd."),
    ("Go-Data-Science-2nd-Place-Solution", "GO DATA SCIENCE 5.0 · 2ND", "ESG Classifier", ["Sorts corporate text into E / S / G", "with a stacked ensemble."],
     "ESG Classifier: sorts corporate text into E, S and G with a stacked ensemble. Go Data Science 5.0, 2nd of 350."),
    ("ORBYX-ML-Challenge-3rd-Place-Solution", "ORBYX ML 2.0 · 3RD", "CVE Triage", ["Labels security advisories with", "DistilBERT + TF-IDF. LB 0.752."],
     "CVE Triage: labels security advisories with DistilBERT and TF-IDF. ORBYX ML 2.0, 3rd."),
    ("ossec-website", "OSSEC · CLUB SITE", "OSSEC", ["Site of the Open Source Software", "ENSI Club. React, Vite, Tailwind."],
     "OSSEC: website of the Open Source Software ENSI Club, built with React, Vite and Tailwind."),
    ("Tunihack-website", "OSSEC · HACKATHON SITE", "TuniHack", ["Site for TuniHack, the hackathon", "run by OSSEC at ENSI."],
     "TuniHack: website of the hackathon run by OSSEC."),
    ("Write-ups_capture_the_cup", "OSSEC · CTF · OCT 2026", "Capture The Cup", ["Forensics challenges I wrote:", "stego, appended ZIPs, PE, XOR."],
     "Capture The Cup: forensics challenges written for OSSEC's CTF, with write-ups."),
]
SCALPEL = (f'<path d="M50,99 L104,37 L110,43 L58,103 Z" fill="{PAPER}"/>'
           f'<path d="M104,37 L116,27 L118,35 L110,43 Z" fill="{LYEL}"/>')


def scan(cx, cy):
    """ROOM 'Scan': a dome sweeping over a file to find what's hidden in it."""
    f = (f'<path d="M{cx-18},{cy-26} H{cx+8} L{cx+20},{cy-14} V{cy+26} H{cx-18} Z" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>'
         f'<path d="M{cx+8},{cy-26} V{cy-14} H{cx+20}" fill="none" stroke="{INK}" stroke-width="1.5"/>'
         + "".join(f'<line x1="{cx-12}" y1="{cy-12+j*8}" x2="{cx+(14 if j % 2 else 6)}" y2="{cy-12+j*8}" stroke="{INK}" stroke-width="2" opacity=".5"/>' for j in range(4))
         + f'<path d="M{cx-6},{cy+22} V{cy+8} l10,3 -10,3" fill="{RED}" stroke="{INK}" stroke-width="1.2" opacity="0">'
           f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.45;.5;.9;1" dur="3s" repeatCount="indefinite"/></path>')
    sweep = (f'<rect x="{cx-48}" y="{cy-48}" width="96" height="4" fill="{ROOMB}" opacity=".9">'
             f'<animate attributeName="y" values="{cy-48};{cy+44};{cy-48}" dur="3s" repeatCount="indefinite"/></rect>')
    return (f'<circle cx="{cx}" cy="{cy}" r="46" fill="{ROOMB}" fill-opacity=".1" stroke="{ROOMB}" stroke-width="2" stroke-dasharray="6 5"/>'
            f'<clipPath id="scanclip"><circle cx="{cx}" cy="{cy}" r="46"/></clipPath>{f}<g clip-path="url(#scanclip)">{sweep}</g>')


LAW_ICONS = [("ROOM", lambda: room(79, 66, 46, dur=4) + SCALPEL),
             ("SHAMBLES", lambda: shambles(79, 66)),
             ("MES", lambda: mes(79, 66, 36)),
             ("KIKOKU", lambda: kikoku(76, 68)),
             ("POLAR TANG", lambda: polar_tang(82, 66)),
             ("SCAN", lambda: scan(79, 64))]


def card_text(b, W, H, tag, title, desc, tag_color):
    b += f'<text x="176" y="38" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{tag_color}">{esc(tag)}</text>'
    b += f'<text x="174" y="78" font-family="{TITLE}" font-size="{34 if len(title) < 15 else 29}" font-weight="900" fill="{INK}">{esc(title)}</text>'
    for j, line in enumerate(desc):
        b += f'<text x="176" y="{106+j*20}" font-family="{BODY}" font-size="14.5" fill="{INK}">{esc(line)}</text>'
    return b


def bar(W, H, color):
    return (f'<rect x="4" y="{H-12}" width="0" height="8" fill="{color}"><animate attributeName="width" values="0;{W-8};{W-8}" '
            f'keyTimes="0;.4;1" dur="4s" repeatCount="indefinite"/></rect>')


def card_law(k, i):
    repo, tag, title, desc, alt = CARDS[i]
    W, H = 570, 150
    name, icon = LAW_ICONS[i]
    b = f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
    b += f'<rect x="{W-110}" y="4" width="106" height="{H-8}" fill="url(#spots)"/>'
    b += f'<clipPath id="{k}ic{i}"><rect x="4" y="4" width="150" height="{H-8}"/></clipPath><g clip-path="url(#{k}ic{i})">'
    b += f'<rect x="4" y="4" width="150" height="{H-8}" fill="{INK}"/><rect x="4" y="4" width="150" height="{H-8}" fill="url(#crosses)"/>'
    b += icon()
    b += f'<text x="79" y="132" text-anchor="middle" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{LYEL}">{name}</text></g>'
    b = card_text(b, W, H, f"OP-0{i+1} · {tag}", title, desc, RED)
    return W, H, b + bar(W, H, LYEL), alt


def card_spider(k, i):
    t = SPIDER
    repo, tag, title, desc, alt = CARDS[i]
    W, H = 570, 150
    tag = t["pfx"].format(n=i + 1) + " · " + tag
    b = f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
    b += f'<clipPath id="{k}ic{i}"><rect x="4" y="4" width="150" height="{H-8}"/></clipPath><g clip-path="url(#{k}ic{i})">'
    b += f'<rect x="4" y="4" width="150" height="{H-8}" fill="{t["ink"]}"/><rect x="4" y="4" width="150" height="{H-8}" fill="url(#wdots)"/>'
    b += web(79, 75, 72, spokes=8, rings=5, color=PAPER, sw=1.3, op=.7) + pulse(79, 75, 64, color=RED, n=2, dur=2)
    b += spider(79, 72, 1.1, color=RED)
    b += "</g>"
    b += f'<rect x="{W-110}" y="4" width="106" height="{H-8}" fill="url(#dots)" opacity=".6"/>'
    b = card_text(b, W, H, tag, title, desc, t["tag"])
    return W, H, b + bar(W, H, RED), alt


def card_cross(k, i, n):
    """Crossover card for the main README: Law's ability on the left, Spidey's web strip on the right.
    It carries both themes at once, so it never falls out of step with the switching image above it."""
    repo, tag, title, desc, alt = CARDS[i]
    W, H = 570, 150
    name, icon = LAW_ICONS[i]
    sx = W - 104
    b = f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
    # Law side
    b += f'<clipPath id="{k}ic{i}"><rect x="4" y="4" width="150" height="{H-8}"/></clipPath><g clip-path="url(#{k}ic{i})">'
    b += f'<rect x="4" y="4" width="150" height="{H-8}" fill="{INK}"/><rect x="4" y="4" width="150" height="{H-8}" fill="url(#crosses)"/>'
    b += icon()
    b += f'<text x="79" y="132" text-anchor="middle" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{LYEL}">{name}</text></g>'
    # Spider side: a slanted navy strip, web from the corner, Spidey swinging in on a thread
    strip = f"M{sx+14},4 H{W-4} V{H-4} H{sx-14} Z"
    b += f'<clipPath id="{k}sp{i}"><path d="{strip}"/></clipPath><g clip-path="url(#{k}sp{i})">'
    b += f'<path d="{strip}" fill="{NAVY}"/><path d="{strip}" fill="url(#wdots)"/>'
    b += web(W - 4, 4, 130, spokes=6, rings=5, a0=90, a1=180, color=PAPER, sw=1.1, op=.45)
    px = sx + 52
    b += (f'<g><line x1="{px}" y1="0" x2="{px}" y2="70" stroke="{PAPER}" stroke-width="1.3"/>{spider(px, 80, .9, color=RED)}'
          f'<animateTransform attributeName="transform" type="rotate" values="-12 {px} 0;12 {px} 0;-12 {px} 0" '
          f'dur="{3 + i*.3:.1f}s" repeatCount="indefinite"/></g>')
    b += f'<text x="{px}" y="{H-20}" text-anchor="middle" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{PAPER}">CASE #{n}</text></g>'
    b += f'<path d="M{sx+14},4 L{sx-14},{H-4}" stroke="{INK}" stroke-width="4"/>'
    b = card_text(b, W, H, f"OP-0{n} · {tag}", title, desc, RED)
    return W, H, b, alt


NAVS = [("REPOS", "https://github.com/Asser-Saadaoui?tab=repositories"),
        ("OSSEC", "https://github.com/O-S-S-E-C")]


def nav(i, fill, fg, stroke):
    lab = NAVS[i][0]
    W, H = 150, 46
    b = f'<path d="M10,4 H{W-4} L{W-10},{H-4} H4 Z" fill="{fill}" stroke="{stroke}" stroke-width="3"/>'
    b += (f'<text x="{W/2}" y="31" text-anchor="middle" font-family="{TITLE}" font-size="{20 if len(lab) < 7 else 16}" '
          f'font-weight="900" fill="{fg}" letter-spacing="2">{lab}</text>')
    return W, H, b


# ---------- 3D contribution graph ----------
# Idea from the "3D Contribution Tower" in beydemirfurkan/awesome-github-profile (MIT),
# which uses yoshi389111/github-profile-3d-contrib. This is a fresh drawing, themed and
# kept inside the switching image so it flips with everything else.
def contributions(user="Asser-Saadaoui"):
    import json, subprocess, urllib.request
    q = ('query{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions '
         'weeks{contributionDays{date contributionCount weekday}}}}}}' % user)
    cache = os.path.join(OUT, "contrib.json")
    data = None
    try:
        tok = os.environ.get("GITHUB_TOKEN")
        if tok:
            req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(),
                                         {"Authorization": f"bearer {tok}", "User-Agent": "profile-generator"})
            data = json.load(urllib.request.urlopen(req, timeout=30))
        else:
            data = json.loads(subprocess.run(["gh", "api", "graphql", "-f", f"query={q}"],
                                             capture_output=True, text=True, timeout=60, check=True).stdout)
        cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        json.dump(cal, open(cache, "w"))
    except Exception as e:  # offline or no token: reuse the last fetch
        print("contributions: using cache,", type(e).__name__)
        cal = json.load(open(cache))
    weeks = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    counts = [c for w in weeks for _, c in w]
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    return dict(weeks=weeks, total=cal["totalContributions"], peak=max(counts), streak=best,
                active=sum(1 for c in counts if c))


CONTRIB = None
GW, GD = (11.4, -3.6), (6.6, 5.0)   # screen step for one week / one weekday


def iso(ox, oy, w, d, z=0):
    return ox + w * GW[0] + d * GD[0], oy + w * GW[1] + d * GD[1] - z


def level(c):
    return 0 if c == 0 else 1 if c <= 2 else 2 if c <= 6 else 3 if c <= 14 else 4


def towers(ox, oy, k, palette, windows=None, flat=2.0):
    """Isometric boxes, far to near. palette[level] = (top, left, front)."""
    peak = CONTRIB["peak"]
    out, peak_top = [], None
    for w in range(len(CONTRIB["weeks"]) - 1, -1, -1):
        for d, (date, c) in enumerate(CONTRIB["weeks"][w]):
            lv = level(c)
            h = flat if c == 0 else 6 + 88 * math.sqrt(c / peak)
            top, left, front = palette[lv]
            g = .9
            A, B = iso(ox, oy, w, d), iso(ox, oy, w + g, d)
            C, D = iso(ox, oy, w + g, d + g), iso(ox, oy, w, d + g)
            up = lambda P: (P[0], P[1] - h)
            pts = lambda *Ps: " ".join(f"{x:.1f},{y:.1f}" for x, y in Ps)
            out.append(f'<polygon points="{pts(A, D, up(D), up(A))}" fill="{left}"/>')
            out.append(f'<polygon points="{pts(D, C, up(C), up(D))}" fill="{front}"/>')
            out.append(f'<polygon points="{pts(up(A), up(B), up(C), up(D))}" fill="{top}"/>')
            if windows and h > 16:
                out.append(windows(D, C, h, w * 7 + d))
            if c == peak and peak_top is None:
                peak_top = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2 - h)
    return "".join(out), peak_top


def contrib_stats(x, y, label_col, value_col, k):
    items = [("TOTAL", str(CONTRIB["total"])), ("PEAK DAY", str(CONTRIB["peak"])),
             ("ACTIVE DAYS", str(CONTRIB["active"])), ("BEST STREAK", f'{CONTRIB["streak"]}d')]
    b = ""
    for i, (lab, val) in enumerate(items):
        cx, cy = x + (i % 2) * 130, y + (i // 2) * 64
        b += f'<text x="{cx}" y="{cy}" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="{label_col}">{lab}</text>'
        b += f'<text x="{cx}" y="{cy+34}" font-family="{TITLE}" font-size="32" font-weight="900" fill="{value_col}">{val}</text>'
    return b


def legend(x, y, colors, txt_col):
    b = f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="{txt_col}">LESS</text>'
    for i, c in enumerate(colors):
        b += f'<rect x="{x+44+i*20}" y="{y-11}" width="14" height="14" fill="{c}" stroke="{INK}" stroke-width="1"/>'
    return b + f'<text x="{x+52+len(colors)*20}" y="{y}" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="{txt_col}">MORE</text>'


CW, CH = 1000, 380
OX, OY = 340, 300


def contrib_law(k):
    W, H = CW, CH
    pal = [("#26262c", "#151518", "#1c1c21"),
           ("#7a6514", "#4a3d0c", "#5e4e10"), ("#b39012", "#6e590b", "#8c710e"),
           ("#e3b20f", "#8f700a", "#b48d0c"), (LYEL, "#a3820e", "#cfa412")]
    b = f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="{INK}" stroke="{INK}" stroke-width="4"/>'
    b += f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="url(#crosses)"/>'
    # ROOM dome over the operating table, with a scan sweeping across it
    dome = f'<ellipse cx="660" cy="190" rx="335" ry="172"/>'
    b += (f'<ellipse cx="660" cy="190" rx="335" ry="172" fill="{ROOMB}" fill-opacity=".06" stroke="{ROOMB}" stroke-width="2" '
          f'stroke-dasharray="7 6"><animate attributeName="stroke-dashoffset" values="0;-26" dur="1.6s" repeatCount="indefinite"/></ellipse>')
    body, top = towers(OX, OY, k, pal)
    b += body
    if top:
        b += (f'<line x1="{top[0]:.1f}" y1="{top[1]-4:.1f}" x2="{top[0]:.1f}" y2="{top[1]-30:.1f}" stroke="{ROOMB}" stroke-width="1.5" stroke-dasharray="3 3"/>'
              + keep(heart(round(top[0], 1), round(top[1] - 44, 1), 11, RED, stroke=INK)))
    # left column
    b += f'<rect x="4" y="4" width="300" height="46" fill="{LYEL}"/>'
    b += f'<text x="22" y="37" font-family="{TITLE}" font-size="24" font-weight="900" fill="{INK}" letter-spacing="2">OPERATING TABLE</text>'
    b += f'<text x="24" y="80" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{PAPER}" opacity=".8">ROOM · 12 MONTHS OF COMMITS</text>'
    b += ecg(24, 104, 250, LYEL, amp=.4, sw=2)
    b += contrib_stats(24, 150, ROOMB, PAPER, k)
    b += legend(24, 330, [p[0] for p in pal], PAPER)
    b += f'<text x="24" y="{H-20}" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{LYEL}" opacity=".8">MES · BUSIEST DAY KEEPS BEATING</text>'
    b += f'<rect x="2" y="2" width="{W-4}" height="{H-4}" fill="none" stroke="{INK}" stroke-width="4"/>'
    return W, H, b


def contrib_spider(k):
    W, H = CW, CH
    pal = [("#1b2550", "#0c1330", "#121a3e"),
           ("#2e3f86", "#141f52", "#1d2a68"), ("#3d55b3", "#1a2a6c", "#24378c"),
           ("#6b2a4f", "#2c1030", "#43183c"), (RED, "#7a1020", "#a3172a")]

    def windows(D, C, h, n):
        out = ""
        for j, z in enumerate(range(8, int(h) - 4, 9)):
            seed = (n * 31 + j * 17) % 7
            if seed > 3:
                continue
            u0, u1 = .25, .7
            P = lambda u, zz: (D[0] + u * (C[0] - D[0]), D[1] + u * (C[1] - D[1]) - zz)
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (P(u0, z), P(u1, z), P(u1, z + 4), P(u0, z + 4)))
            blink = (f'<animate attributeName="opacity" values="1;.2;1" dur="{3+seed}s" begin="{seed*.7:.1f}s" repeatCount="indefinite"/>'
                     if seed == 0 else "")
            out += f'<polygon points="{pts}" fill="{GOLD}">{blink}</polygon>'
        return out

    b = f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="{NAVY}"/><rect x="4" y="4" width="{W-8}" height="{H-8}" fill="url(#wdots)"/>'
    b += f'<circle cx="905" cy="70" r="34" fill="{PAPER}" opacity=".9"/><circle cx="917" cy="62" r="30" fill="{NAVY}" opacity=".35"/>'
    b += web(W - 4, 4, 230, spokes=7, rings=6, a0=90, a1=180, color=PAPER, sw=1.1, op=.3)
    body, top = towers(OX, OY, k, pal, windows=windows)
    b += body
    if top:  # Spidey swings over the busiest day
        ax, ay = top[0] + 120, 4
        b += (f'<g><line x1="{ax:.1f}" y1="{ay}" x2="{top[0]:.1f}" y2="{top[1]-40:.1f}" stroke="{PAPER}" stroke-width="1.5"/>'
              f'{spider(round(top[0], 1), round(top[1] - 30, 1), 1.1, color=RED)}'
              f'<animateTransform data-keep="1" attributeName="transform" type="rotate" values="-10 {ax:.1f} {ay};8 {ax:.1f} {ay};-10 {ax:.1f} {ay}" '
              f'dur="3.4s" repeatCount="indefinite"/></g>')
    b += f'<rect x="4" y="4" width="300" height="46" fill="{RED}"/>'
    b += f'<text x="22" y="37" font-family="{TITLE}" font-size="24" font-weight="900" fill="{PAPER}" letter-spacing="2">NIGHT PATROL</text>'
    b += (f'<g><rect x="22" y="64" width="250" height="28" fill="{GOLD}" stroke="{INK}" stroke-width="2"/>'
          f'<text x="32" y="83" font-family="{TITLE}" font-size="14" font-weight="900" fill="{INK}" letter-spacing="1">MEANWHILE, ON GITHUB...</text></g>')
    b += contrib_stats(24, 150, GOLD, PAPER, k)
    b += legend(24, 330, [p[0] for p in pal], PAPER)
    b += f'<text x="24" y="{H-20}" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{PAPER}" opacity=".7">ONE TOWER PER DAY</text>'
    b += f'<rect x="2" y="2" width="{W-4}" height="{H-4}" fill="none" stroke="{INK}" stroke-width="4"/>'
    return W, H, b


CONTRIB = contributions()


# ---------- write ----------
CREW_ALT = ("Crew: chairman of OSSEC (Open Source Software ENSI Club), CPS treasurer, IEEE expert member, team supernova. "
            "Honours: Go Data Science 5.0 2nd of 350, ORBYX ML Challenge 2.0 3rd, TSYP 14 Track 2 3rd.")
CONTRIB_ALT = (f"Contributions in the last 12 months, drawn as a 3D grid: {CONTRIB['total']} in total, "
               f"{CONTRIB['active']} active days, busiest day {CONTRIB['peak']}, best streak {CONTRIB['streak']} days.")
KIT_ALT = "Tools: Python, PyTorch, Hugging Face, scikit-learn, pandas, NumPy, C/C++, JavaScript, React, Node.js, Flask, Linux."
ASSETS = [("header", header_law, header_spider, "Header: Trafalgar Law manga panel, switching with a Spider-Man web over a city at night."),
          ("intro", intro_law, intro_spider, "Asser Saadaoui. " + INTRO),
          ("record", record_law, record_spider, CREW_ALT),
          ("kit", kit_law, kit_spider, KIT_ALT),
          ("contrib", contrib_law, contrib_spider, CONTRIB_ALT),
          ("sign", sign_law, sign_spider, "Operations log")]
for i in range(len(CARDS)):
    ASSETS.append((f"card-{i}", lambda k, i=i: card_law(k, i), lambda k, i=i: card_spider(k, i), ""))
for i in range(len(NAVS)):
    ASSETS.append((f"nav-{i}", lambda k, i=i: nav(i, INK, LYEL, LYEL), lambda k, i=i: nav(i, RED, PAPER, NAVY), NAVS[i][0].title()))

# One image for the switching part: every piece shares a single animation clock,
# so Law and Spider-Man always flip together (separate <img>s drift apart).
LAYOUT = [("header", 0, 0, 1), ("intro", 0, 357, 1), ("record", 0, 631, 1), ("contrib", 0, 945, 1)]
PROFILE_H = 945 + 380
FEATURED = [0, 1, 2, 5]   # cards on the main README; the editions show all of them
TOOLS = "Python · PyTorch · Hugging Face · scikit-learn · pandas · React · Node.js · C · Linux"
PROFILE_ALT = ("Asser Saadaoui. " + INTRO + " " + CREW_ALT + " " + CONTRIB_ALT +
               " Switches between a Trafalgar Law and a Spider-Man theme.")

for d in ("law", "spider", "cross"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)
pieces = {}
for name, law_fn, spider_fn, label in ASSETS:
    law, spi = law_fn("law"), spider_fn("spider")
    W, H = law[0], law[1]
    label = law[3] if len(law) == 4 else label
    open(f"{OUT}/law/{name}.svg", "w").write(doc(W, H, law[2], label))
    open(f"{OUT}/spider/{name}.svg", "w").write(doc(W, H, spi[2], label))
    pieces[name] = (law[2], spi[2], W, H)
for f in os.listdir(f"{OUT}/cross"):
    os.remove(f"{OUT}/cross/{f}")
for n, i in enumerate(FEATURED, 1):
    W, H, b, alt = card_cross("x", i, n)
    open(f"{OUT}/cross/card-{i}.svg", "w").write(doc(W, H, b, alt))

# nested <svg> clips each piece to its own box (the banner's speed lines would leak otherwise)
place = lambda idx: "".join(f'<svg x="{x}" y="{y}" width="{pieces[n][2]*sc:g}" height="{pieces[n][3]*sc:g}" '
                            f'viewBox="0 0 {pieces[n][2]} {pieces[n][3]}">{pieces[n][idx]}</svg>' for n, x, y, sc in LAYOUT)
open(f"{OUT}/profile.svg", "w").write(doc(1000, PROFILE_H, switching(place(0), place(1)), PROFILE_ALT))


# ---------- READMEs ----------
ROOT = os.path.dirname(os.path.abspath(OUT))
GH = "https://github.com/Asser-Saadaoui/"


def v(src):
    """Image URL plus a fingerprint of its content. Note: github.com redirects to raw.githubusercontent.com
    and drops the query, so this alone doesn't defeat the browser's 5-minute cache of the raw file."""
    import hashlib, re
    path = os.path.normpath(os.path.join(ROOT, re.sub(r"^(\.\./)+", "", src)))
    return f"{src}?v={hashlib.sha1(open(path, 'rb').read()).hexdigest()[:8]}"


def cards_html(src, which=None):
    which = list(range(len(CARDS))) if which is None else which
    rows = []
    for r in range(0, len(which), 2):
        rows.append('<p align="center">' + " ".join(
            f'<a href="{GH}{CARDS[i][0]}"><img src="{v(f'{src}/card-{i}.svg')}" alt="{esc(CARDS[i][4])}" width="49%"></a>'
            for i in which[r:r + 2]) + "</p>")
    return "\n\n".join(rows)


def navs_html(src):
    return '<p align="center">' + " ".join(
        f'<a href="{url}"><img src="{v(f'{src}/nav-{i}.svg')}" alt="{lab.title()}" width="115"></a>' for i, (lab, url) in enumerate(NAVS)) + "</p>"


def badges(color):
    return (f'<p align="center"><a href="https://github.com/Asser-Saadaoui"><img src="https://komarev.com/ghpvc/?username=Asser-Saadaoui&amp;style=flat-square&amp;color={color}&amp;label=PROFILE+VIEWS" alt="Profile views"></a> &nbsp; '
            f'<a href="https://github.com/Asser-Saadaoui?tab=followers"><img src="https://img.shields.io/github/followers/Asser-Saadaoui?style=flat-square&amp;label=FOLLOWERS&amp;color={color}&amp;labelColor=0b0b0d" alt="GitHub followers"></a></p>')


def footer(up):
    return (f'<p align="center"><sub><a href="{up}README.md">Profile</a> &nbsp;·&nbsp; <a href="{up}editions/law/README.md">Law edition</a>'
            f' &nbsp;·&nbsp; <a href="{up}editions/spider-man/README.md">Spider-Man edition</a></sub></p>')


main = f"""<img src="{v('assets/profile.svg')}" alt="{esc(PROFILE_ALT)}" width="100%">

<p align="center"><b>Asser Saadaoui</b> · CS engineering student at ENSI<br>
Chairman of <a href="https://github.com/O-S-S-E-C">OSSEC</a>, the Open Source Software ENSI Club · AI, cybersecurity and a bit of everything in software</p>

<p align="center"><sub>{TOOLS}</sub></p>

{cards_html("assets/cross", FEATURED)}

<p align="center"><sub><a href="https://github.com/Asser-Saadaoui?tab=repositories">All repositories</a> &nbsp;·&nbsp; <a href="https://github.com/O-S-S-E-C">OSSEC</a> &nbsp;·&nbsp; <a href="editions/law/README.md">Law edition</a> &nbsp;·&nbsp; <a href="editions/spider-man/README.md">Spider-Man edition</a></sub></p>

<p align="center"><img src="https://komarev.com/ghpvc/?username=Asser-Saadaoui&amp;style=flat-square&amp;color=0b0b0d&amp;label=PROFILE+VIEWS" alt="Profile views"></p>
"""
# The main README.md is hand-written; this script only refreshes the theme editions.

for theme, d, color in (("law", "law", "f5c518"), ("spider", "spider-man", "d7263d")):
    a = f"../../assets/{theme}"
    page = f"""<img src="{v(f'{a}/header.svg')}" alt="{'Trafalgar Law, manga panel.' if theme == 'law' else 'Spider-Man web over a city at night.'}" width="100%">

<img src="{v(f'{a}/intro.svg')}" alt="Asser Saadaoui. {esc(INTRO)}" width="100%">

<img src="{v(f'{a}/record.svg')}" alt="{esc(CREW_ALT)}" width="100%">

<img src="{v(f'{a}/kit.svg')}" alt="{esc(KIT_ALT)}" width="100%">

<img src="{v(f'{a}/contrib.svg')}" alt="{esc(CONTRIB_ALT)}" width="100%">

<p align="center"><img src="{v(f'{a}/sign.svg')}" alt="Operations log" width="64%"></p>

{cards_html(a)}

{navs_html(a)}

{badges(color)}

<hr>

{footer("../../")}
"""
    open(f"{ROOT}/editions/{d}/README.md", "w").write(page)
print("ok")
