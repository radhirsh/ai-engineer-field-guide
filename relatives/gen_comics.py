"""Generate relatives/diagrams/comics.html: comic strips for 'Explaining AI to Indian Relatives'."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONT = "'Comic Sans MS','Segoe Print',cursive"

# ---------------------------------------------------------------- characters
def darker(hexc, f=0.8):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))

def eyes(kind, brow="#15151c", glasses=None):
    s = []
    if kind == "closed":      # happy ^^
        s.append('<path d="M112,154 Q126,140 140,154" stroke="#15151c" stroke-width="5" fill="none" stroke-linecap="round"/>')
        s.append('<path d="M160,154 Q174,140 188,154" stroke="#15151c" stroke-width="5" fill="none" stroke-linecap="round"/>')
    else:
        for cx in (126, 174):
            s.append(f'<ellipse cx="{cx}" cy="151" rx="15" ry="14" fill="#fff"/>')
            dx = 1 if cx == 126 else -1
            s.append(f'<circle cx="{cx+dx}" cy="153" r="10.5" fill="#3b2416"/><circle cx="{cx+dx}" cy="154" r="5" fill="#0f0905"/>')
            s.append(f'<circle cx="{cx+dx+4}" cy="148" r="3.6" fill="#fff"/>')
            if kind == "half":  # deadpan lids
                s.append(f'<path d="M{cx-16},151 L{cx+16},151 L{cx+16},136 L{cx-16},136 Z" fill="SKIN"/>')
                s.append(f'<path d="M{cx-16},151 L{cx+16},151" stroke="#15151c" stroke-width="5" stroke-linecap="round"/>')
            elif kind == "wide":
                s.append(f'<ellipse cx="{cx}" cy="151" rx="15" ry="14" fill="none" stroke="#15151c" stroke-width="3"/>')
            else:
                s.append(f'<path d="M{cx-17},146 Q{cx},131 {cx+17},144" stroke="#15151c" stroke-width="5" fill="none" stroke-linecap="round"/>')
    by = 120 if kind == "wide" else 126
    s.append(f'<path d="M108,{by+2} Q124,{by-9} 141,{by-1}" stroke="{brow}" stroke-width="6.5" fill="none" stroke-linecap="round"/>')
    s.append(f'<path d="M159,{by-1} Q176,{by-9} 192,{by+2}" stroke="{brow}" stroke-width="6.5" fill="none" stroke-linecap="round"/>')
    if glasses == "rect":
        s.append('<rect x="104" y="134" width="44" height="34" rx="9" fill="#fff" fill-opacity=".15" stroke="#1f2937" stroke-width="4.5"/><rect x="152" y="134" width="44" height="34" rx="9" fill="#fff" fill-opacity=".15" stroke="#1f2937" stroke-width="4.5"/><path d="M148,148 L152,148 M104,146 L92,140 M196,146 L208,140" stroke="#1f2937" stroke-width="4"/>')
    if glasses == "round":
        s.append('<circle cx="126" cy="152" r="21" fill="#fff" fill-opacity=".15" stroke="#9a7b4f" stroke-width="4"/><circle cx="174" cy="152" r="21" fill="#fff" fill-opacity=".15" stroke="#9a7b4f" stroke-width="4"/><path d="M147,150 L153,150" stroke="#9a7b4f" stroke-width="4"/>')
    return "".join(s)

MOUTHS = {
    "smile": '<path d="M131,202 Q150,218 169,202" stroke="#4a2418" stroke-width="4.5" fill="none" stroke-linecap="round"/>',
    "grin": '<path d="M128,198 Q150,226 172,198 Z" fill="#4a2418"/><path d="M133,200 L167,200 L164,206 L136,206 Z" fill="#fff"/>',
    "talk": '<path d="M134,200 Q150,224 166,200 Z" fill="#4a2418"/><ellipse cx="150" cy="210" rx="7" ry="4" fill="#c0614a"/>',
    "wow": '<ellipse cx="150" cy="206" rx="10" ry="12" fill="#4a2418"/>',
    "flat": '<path d="M136,205 L164,205" stroke="#4a2418" stroke-width="4.5" stroke-linecap="round"/>',
    "frown": '<path d="M134,210 Q150,198 166,210" stroke="#4a2418" stroke-width="4.5" fill="none" stroke-linecap="round"/>',
    "wobbly": '<path d="M132,206 Q138,200 144,206 Q150,212 156,206 Q162,200 168,206" stroke="#4a2418" stroke-width="4" fill="none" stroke-linecap="round"/>',
}

CURLS = [(92,122,17),(98,94,21),(114,66,22),(140,48,23),(168,46,23),(192,60,22),(206,88,21),(210,118,17),
         (128,84,19),(156,74,21),(182,86,19),(116,100,12),(142,96,12),(168,96,12),(190,102,11),(88,144,12),(213,142,12)]

def hair_me():
    s = ['<path d="M82,158 Q72,64 150,38 Q228,64 218,158 L208,116 Q192,100 150,102 Q108,100 92,116 Z" fill="#15151c"/>']
    s += [f'<circle cx="{x}" cy="{y}" r="{r}" fill="#1c1c26"/>' for x, y, r in CURLS]
    s += [f'<path d="M{x-r*0.45:.0f},{y+r*0.2:.0f} Q{x-r*0.5:.0f},{y-r*0.55:.0f} {x+r*0.25:.0f},{y-r*0.5:.0f}" stroke="#4a4a5e" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/>' for x, y, r in CURLS[1:8]]
    return "".join(s)

def lady_hair(color, bun=True):
    back = f'<circle cx="150" cy="44" r="30" fill="{color}"/>' if bun else ""
    front = (f'<path d="M86,160 Q78,58 150,50 Q222,58 214,160 L206,112 Q184,86 152,82 L150,90 L148,82 Q116,86 94,112 Z" fill="{color}"/>'
             f'<path d="M150,52 L150,86" stroke="{darker(color,0.6) if color!="#d6d3d1" else "#a8a29e"}" stroke-width="3"/>')
    return back, front

PEOPLE = {
    #        skin       clothes   extra-clothes
    "me":    ("#8b5a3c", "#0f766e"),
    "uncle": ("#7a4b2f", "#f8fafc"),
    "aunty": ("#9c6644", "#db2777"),
    "paati": ("#8a5a3e", "#7c3aed"),
    "amma":  ("#94603f", "#ea580c"),
    "kid":   ("#8b5a3c", "#facc15"),
}

def person(who, x, y, s=1.0, mouth="smile", eye="normal", flip=False, clothes=None, extra=""):
    skin, cl = PEOPLE[who]
    cl = clothes or cl
    neck = darker(skin, 0.78)
    out = []
    behind = ""
    front_hair = ""
    gl = None
    brow = "#15151c"
    if who == "me":
        front_hair = hair_me()
    elif who == "uncle":
        gl = "rect"; brow = "#4b5563"
        front_hair = ('<path d="M84,150 Q80,104 104,90 Q96,128 98,160 Z" fill="#6b7280"/><path d="M216,150 Q220,104 196,90 Q204,128 202,160 Z" fill="#6b7280"/>'
                      '<path d="M118,70 Q150,58 182,70" stroke="#6b7280" stroke-width="4" fill="none"/>'
                      '<path d="M120,190 Q150,176 180,190 Q174,204 150,196 Q126,204 120,190 Z" fill="#374151"/>')
    elif who in ("aunty", "amma"):
        behind, front_hair = lady_hair("#121216")
        front_hair += f'<circle cx="150" cy="116" r="{6 if who=="aunty" else 4.5}" fill="#dc2626"/>'
        front_hair += '<circle cx="92" cy="184" r="7" fill="#f59e0b"/><circle cx="208" cy="184" r="7" fill="#f59e0b"/>'
    elif who == "paati":
        gl = "round"; brow = "#9ca3af"
        behind, front_hair = lady_hair("#d6d3d1")
        front_hair += '<circle cx="150" cy="116" r="4.5" fill="#dc2626"/><path d="M98,160 L106,164 M202,160 L194,164 M118,176 Q122,182 118,188 M182,176 Q178,182 182,188" stroke="#5e3822" stroke-width="2.5" fill="none"/>'
    elif who == "kid":
        front_hair = '<path d="M86,150 Q80,70 150,54 Q220,70 214,150 L206,112 L192,100 L184,114 L170,96 L160,112 L146,94 L136,112 L122,98 L114,114 L96,108 Z" fill="#15151c"/>'
    t = f'translate({x},{y}) scale({s})' + (' translate(300,0) scale(-1,1)' if flip else '')
    out.append(f'<g transform="{t}">')
    out.append(behind)
    # body
    out.append(f'<path d="M30,420 Q36,300 112,274 L150,292 L188,274 Q264,300 270,420 Z" fill="{cl}"/>')
    out.append(f'<path d="M30,420 Q36,300 112,274 L120,280 Q64,306 58,420 Z" fill="#000" opacity=".12"/>')
    if who in ("aunty", "amma"):
        pallu = "#facc15" if who == "aunty" else "#16a34a"
        out.append(f'<path d="M70,320 L112,274 L150,292 L262,420 L196,420 Z" fill="{pallu}"/><path d="M70,320 L112,274 L124,280 L84,330 Z" fill="#b45309" opacity=".5"/>')
    if who == "paati":
        out.append('<path d="M30,420 Q36,300 112,274 L150,330 L188,274 Q264,300 270,420 Z" fill="#a78bfa"/><path d="M60,380 L240,380 M50,400 L250,400" stroke="#ede9fe" stroke-width="5"/>')
    if who == "uncle":
        out.append('<path d="M150,292 L150,420" stroke="#cbd5e1" stroke-width="3"/><circle cx="150" cy="330" r="4" fill="#94a3b8"/><circle cx="150" cy="360" r="4" fill="#94a3b8"/>')
    out.append(f'<path d="M124,228 L124,282 Q150,300 176,282 L176,228 Z" fill="{neck}"/>')
    if who in ("me", "kid"):
        out.append('<path d="M112,272 L150,310 L130,324 L102,284 Z" fill="#f8fafc"/><path d="M188,272 L150,310 L170,324 L198,284 Z" fill="#f8fafc"/>')
    # head
    out.append(f'<ellipse cx="91" cy="160" rx="13" ry="19" fill="{darker(skin,0.94)}"/><ellipse cx="209" cy="160" rx="13" ry="19" fill="{darker(skin,0.94)}"/>')
    out.append(f'<path d="M92,118 Q92,60 150,56 Q208,60 208,118 L206,168 Q200,214 150,240 Q100,214 94,168 Z" fill="{skin}"/>')
    out.append('<ellipse cx="114" cy="188" rx="12" ry="6" fill="#c0614a" opacity=".35"/><ellipse cx="186" cy="188" rx="12" ry="6" fill="#c0614a" opacity=".35"/>')
    out.append(f'<path d="M151,162 Q145,181 153,185" stroke="{darker(skin,0.65)}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    out.append(front_hair)
    out.append(eyes(eye, brow, gl).replace("SKIN", skin))
    if not (who == "uncle" and mouth in ("smile", "flat")):
        out.append(MOUTHS[mouth])
    out.append(extra)
    out.append('</g>')
    return "".join(out)

SWEAT = '<path d="M226,96 Q238,116 230,126 Q218,130 216,118 Q216,108 226,96 Z" fill="#7dd3fc" stroke="#0369a1" stroke-width="2"/>'
FACEPALM = '<g><rect x="96" y="126" width="110" height="60" rx="30" fill="#8b5a3c" stroke="#5e3822" stroke-width="3"/><path d="M116,128 L116,110 M136,126 L136,104 M156,126 L156,104 M176,128 L176,110" stroke="#8b5a3c" stroke-width="16" stroke-linecap="round"/></g>'

def bubble(x, y, w, h, lines, tx, ty, size=25, fill="#fff", think=False):
    cx, cy = x + w / 2, y + h / 2
    tail = f'<path d="M{cx-22},{y+h-4} L{tx},{ty} L{cx+18},{y+h-4} Z" fill="{fill}" stroke="#111" stroke-width="4" stroke-linejoin="round"/>' if not think else \
        f'<circle cx="{(cx+tx)/2}" cy="{(y+h+ty)/2}" r="9" fill="{fill}" stroke="#111" stroke-width="3"/><circle cx="{tx}" cy="{ty}" r="5" fill="{fill}" stroke="#111" stroke-width="3"/>'
    if ty < y:  # tail upward
        tail = f'<path d="M{cx-22},{y+4} L{tx},{ty} L{cx+18},{y+4} Z" fill="{fill}" stroke="#111" stroke-width="4" stroke-linejoin="round"/>'
    body = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="28" fill="{fill}" stroke="#111" stroke-width="4"/>'
    cover = f'<rect x="{cx-26}" y="{y+h-8 if ty>y else y+2}" width="48" height="8" fill="{fill}"/>' if not think else ""
    lh = size * 1.25
    y0 = cy - (len(lines) - 1) * lh / 2 + size * 0.35
    txt = "".join(f'<text x="{cx}" y="{y0+i*lh:.0f}" text-anchor="middle" font-size="{size}" font-weight="700" font-family="{FONT}" fill="#111">{l}</text>' for i, l in enumerate(lines))
    return tail + body + cover + txt

def panel(x, y, w, h, bg, inner, cap=None):
    c = f'<g transform="translate(14,14)"><rect width="{len(cap)*13+28}" height="40" fill="#fde047" stroke="#111" stroke-width="3"/><text x="14" y="28" font-size="21" font-weight="800" font-family="Segoe UI" fill="#111">{cap}</text></g>' if cap else ""
    return (f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{bg}{inner}{c}</svg>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#111" stroke-width="7"/>')

def strip(id_, *panels_, title=None):
    t = ""
    if title:
        t = f'<text x="700" y="0" text-anchor="middle" font-size="1">{title}</text>'
    return f'<section class="fig" id="{id_}"><svg viewBox="0 0 1400 700" width="1400" height="700"><rect width="1400" height="700" fill="#fff"/>{"".join(panels_)}{t}</svg></section>'

def bg(c1, c2, w=670, h=660, floor="#e7d9c2"):
    return (f'<defs><linearGradient id="bg{c1[1:]}{c2[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#bg{c1[1:]}{c2[1:]})"/><rect y="{h-70}" width="{w}" height="70" fill="{floor}"/>')

def lights(w):
    s = f'<path d="M0,40 Q{w/4},90 {w/2},40 T{w},40" stroke="#78350f" stroke-width="2" fill="none"/>'
    cols = ["#facc15", "#f472b6", "#60a5fa", "#4ade80", "#fb923c"]
    for i in range(1, 16):
        px = i * w / 16; py = 40 + 50 * abs(__import__("math").sin(3.14159 * px / (w / 2))) * 0.9
        s += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="8" fill="{cols[i%5]}"/>'
    return s

def marigold(x, y):
    return f'<g transform="translate({x},{y})">' + "".join(f'<circle cx="0" cy="{i*26}" r="13" fill="{"#f97316" if i%2 else "#facc15"}"/>' for i in range(8)) + '</g>'

W, H = 670, 660
P1, P2 = (20, 20), (710, 20)
PY = 300  # person top y in a panel, scale 0.9 -> bottom ~678

def two(id_, a, b):
    return strip(id_, panel(*P1, W, H, *a), panel(*P2, W, H, *b))

strips = []

# 0 ── COVER: the family function
cover_bg = bg("#7c2d12", "#c2410c", 1360, 660, "#78350f") + lights(1360) + marigold(30, 60) + marigold(1320, 60)
cover = (person("aunty", 20, 300, 0.85, "talk") + person("uncle", 270, 290, 0.88, "talk") +
         person("me", 540, 230, 1.0, "flat", "wide", extra=SWEAT) +
         person("paati", 840, 300, 0.85, "talk") + person("amma", 1090, 300, 0.85, "smile", "closed") +
         bubble(40, 110, 240, 80, ["Salary kitna?"], 140, 300, 26) +
         bubble(300, 70, 250, 110, ["So what do you", "DO exactly?"], 400, 290, 26) +
         bubble(860, 80, 230, 110, ["Still single?"], 960, 300, 26) +
         bubble(1110, 130, 220, 80, ["My son! 🥰"], 1200, 300, 24) +
         '<rect x="380" y="18" width="600" height="62" rx="14" fill="#111" opacity=".85"/><text x="680" y="62" text-anchor="middle" font-size="40" font-weight="900" font-family="Segoe UI" fill="#fff" stroke="#111" stroke-width="2">Explaining AI to Indian Relatives</text>')
strips.append(strip("cover", panel(20, 20, 1360, 660, cover_bg, cover)))

# 1 ── ROBOTS
strips.append(two("robots",
    (bg("#fef3c7", "#fde68a"), person("uncle", 20, PY, 0.9, "talk") + person("me", 340, PY, 0.9, "talk", flip=True) +
     bubble(20, 70, 330, 120, ["Beta! I heard", "you make ROBOTS!"], 150, 300) +
     bubble(330, 80, 320, 150, ["Not robots, uncle.", "Multi-agent LLM", "orchestration with—"], 500, 305, 23), "Family wedding, 7:42 PM"),
    (bg("#fef3c7", "#fde68a"), person("uncle", 20, PY, 0.9, "grin", "closed") + person("me", 340, PY, 0.9, "flat", "half", flip=True, extra=SWEAT) +
     bubble(40, 70, 420, 120, ["EVERYONE! My nephew", "makes ROBOTS! 🤖"], 170, 300, 26) +
     bubble(470, 200, 160, 80, ["…yes."], 520, 300, 26, think=True), "3 seconds later")))

# 2 ── SHARMA JI
strips.append(two("sharmaji",
    (bg("#fce7f3", "#fbcfe8"), person("aunty", 20, PY, 0.9, "talk") + person("me", 340, PY, 0.9, "smile", flip=True) +
     bubble(20, 60, 400, 150, ["Sharma ji's son also", "does AI. He is in", "AMERICA. 🇺🇸"], 150, 300, 24) +
     bubble(420, 220, 220, 90, ["Which AI, aunty?"], 520, 305, 22), None),
    (bg("#fce7f3", "#fbcfe8"), person("aunty", 20, PY, 0.9, "grin", "closed") + person("me", 340, PY, 0.9, "flat", "half", flip=True) +
     bubble(30, 60, 420, 130, ["The one that pays", "in DOLLARS, beta."], 150, 300, 26) +
     bubble(470, 220, 170, 80, ["📉"], 520, 305, 30, think=True), None)))

# 3 ── RISHTA with human-in-the-loop
screen = ('<g transform="translate(130,150)"><rect width="420" height="300" rx="18" fill="#0f172a" stroke="#334155" stroke-width="8"/>'
          '<text x="30" y="60" font-size="24" font-weight="800" font-family="Consolas" fill="#5eead4">RishtaAgent v1.0</text>'
          '<text x="30" y="110" font-size="22" font-family="Consolas" fill="#e2e8f0">Matching candidates…</text>'
          '<text x="30" y="160" font-size="22" font-family="Consolas" fill="#fbbf24">confidence: 42%</text>'
          '<text x="30" y="210" font-size="22" font-family="Consolas" fill="#f87171">&lt; 90% → ESCALATE</text>'
          '<text x="30" y="260" font-size="22" font-family="Consolas" fill="#e2e8f0">human reviewer: AMMA</text></g>')
strips.append(two("rishta",
    (bg("#ede9fe", "#ddd6fe"), person("paati", 20, PY, 0.9, "talk") + person("me", 340, PY, 0.9, "wow", "wide", flip=True, extra=SWEAT) +
     bubble(20, 60, 440, 150, ["Your AI is so clever.", "Can it find you a", "nice girl? 👀"], 150, 300, 25), "Paati enters the chat"),
    (bg("#ede9fe", "#ddd6fe"), screen + person("amma", 400, 330, 0.8, "grin", "closed") +
     bubble(380, 40, 270, 90, ["Approved ✅"], 520, 330, 28), "Human-in-the-loop")))

# 4 ── WHATSAPP forward / next-word prediction
phone = '<g transform="translate(420,440) rotate(12)"><rect width="80" height="140" rx="12" fill="#111"/><rect x="7" y="12" width="66" height="112" rx="4" fill="#22c55e"/><text x="12" y="70" font-size="14" font-weight="800" fill="#fff">FWD x200</text></g>'
board = '<g transform="translate(20,90)" font-family="Segoe UI"><rect width="330" height="200" rx="10" fill="#fff" stroke="#94a3b8" stroke-width="7"/><text x="20" y="50" font-size="22" font-weight="800" font-family="Segoe UI" fill="#334155">The cat sat on the …</text><rect x="20" y="80" width="190" height="24" rx="5" fill="#8b5cf6"/><text x="220" y="100" font-size="20" font-weight="700" fill="#334155">mat</text><rect x="20" y="120" width="70" height="24" rx="5" fill="#c4b5fd"/><text x="100" y="140" font-size="20" font-weight="700" fill="#334155">sofa</text><text x="20" y="182" font-size="18" font-style="italic" fill="#64748b">predicts words, not facts</text></g>'
strips.append(two("whatsapp",
    (bg("#dcfce7", "#bbf7d0"), person("uncle", 120, PY, 0.9, "grin") + phone +
     bubble(30, 50, 610, 150, ["ChatGPT says hot water", "cures EVERYTHING.", "I forwarded to 200 groups!"], 300, 300, 25), "Uncle's WhatsApp University"),
    (bg("#dcfce7", "#bbf7d0"), board + person("me", 350, PY, 0.9, "talk", flip=True) +
     bubble(370, 40, 280, 150, ["Uncle, it predicts", "the next word.", "It doesn't CHECK."], 500, 300, 22) +
     person("uncle", 20, 420, 0.6, "talk") + bubble(30, 305, 270, 100, ["So… forward", "to 400 groups?"], 130, 448, 23), "Me, a trained professional")))

# 5 ── WHAT DO YOU DO ALL DAY
strips.append(two("allday",
    (bg("#ffedd5", "#fed7aa"), person("amma", 20, PY, 0.9, "talk") + person("me", 340, PY, 0.9, "smile", flip=True) +
     bubble(20, 50, 400, 160, ["If AI does all the work,", "what do YOU do", "all day, kanna?"], 150, 300, 23) +
     bubble(430, 170, 220, 100, ["I check if the", "AI is right."], 520, 305, 22), None),
    (bg("#ffedd5", "#fed7aa"), person("amma", 20, PY, 0.9, "grin", "closed") + person("me", 340, PY, 0.9, "flat", "half", flip=True) +
     bubble(20, 40, 630, 170, ["So you correct copies.", "You're a TEACHER! Your appa", "wanted you to be a teacher only! 🙏"], 330, 300, 24), "Amma, solving my career in one line")))

# 6 ── KID COUSIN "Done ✅"
strips.append(two("cousin",
    (bg("#e0f2fe", "#bae6fd"), person("kid", 60, 400, 0.65, "grin") + person("me", 340, PY, 0.9, "smile", flip=True) +
     bubble(20, 120, 330, 150, ["Bhaiya! I built an", "app with AI in", "5 minutes! 📱"], 160, 400, 23) +
     bubble(400, 100, 250, 130, ["Nice! What if", "it fails?"], 520, 300, 23), "12-year-old cousin, unstoppable"),
    (bg("#e0f2fe", "#bae6fd"), person("kid", 60, 400, 0.65, "talk") + person("me", 340, PY, 0.9, "flat", "half", flip=True) +
     bubble(20, 100, 330, 160, ["Fails? It said", "\"Done ✅\"", "so it's done."], 160, 400, 24) +
     bubble(380, 80, 270, 130, ["…that's what", "they ALL say."], 520, 300, 23), "Every agent ever")))

# 7 ── GOVERNMENT JOB finale
fin_bg = bg("#fde68a", "#fb923c", 1360, 660, "#78350f") + lights(1360)
fin = (person("uncle", 30, 300, 0.85, "talk") + person("aunty", 280, 310, 0.83, "talk") +
       person("me", 545, 240, 1.0, "flat", "half", extra=SWEAT) +
       person("paati", 840, 310, 0.83, "talk") + person("amma", 1090, 300, 0.85, "talk") +
       bubble(260, 50, 840, 130, ["EVERYONE, together: Okay okay, AI is very nice…", "but when are you getting a GOVERNMENT JOB?"], 680, 170, 28) +
       '<g transform="translate(25,25)"><rect width="150" height="56" rx="8" fill="#111"/><text x="75" y="37" text-anchor="middle" font-size="24" font-weight="900" fill="#fde047">THE END</text></g>')
strips.append(strip("govtjob", panel(20, 20, 1360, 660, fin_bg, fin)))

# 8 ── GLOSSARY card
rows = [("LLM", "A very well-read parrot 🦜"), ("Hallucination", "Uncle's WhatsApp forward"), ("RAG", "Open-book exam 📖"),
        ("AI Agent", "Tireless intern. Confident liar. 😅"), ("Human-in-the-loop", "Asking Amma before deciding"),
        ("Fine-tuning", "Tuition classes for the model"), ("Tokens", "Paying per word, like a telegram ✉️"), ("Evals", "Board exams, but every week")]
g = '<rect width="1400" height="700" fill="#fffbeb"/><text x="60" y="80" font-size="44" font-weight="900" font-family="Segoe UI" fill="#111">AI Glossary for Relatives 📖</text>'
for i, (k, v) in enumerate(rows):
    cx, cy = 60 + (i % 2) * 670, 130 + (i // 2) * 130
    g += (f'<rect x="{cx}" y="{cy}" width="630" height="108" rx="18" fill="#fff" stroke="#111" stroke-width="4"/>'
          f'<text x="{cx+24}" y="{cy+44}" font-size="28" font-weight="900" font-family="Segoe UI" fill="#c2410c">{k}</text>'
          f'<text x="{cx+24}" y="{cy+84}" font-size="23" font-weight="700" font-family="{FONT}" fill="#111">= {v}</text>')
strips.append(f'<section class="fig" id="glossary"><svg viewBox="0 0 1400 700" width="1400" height="700">{g}</svg></section>')

html = ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{margin:0;padding:0}body{background:#888}'
        'section.fig{width:1400px;height:700px;margin:0 0 30px}</style></head><body>' + "".join(strips) + '</body></html>')
(HERE / "diagrams").mkdir(exist_ok=True)
(HERE / "diagrams" / "comics.html").write_text(html, encoding="utf-8")
print("wrote", len(strips), "strips")
