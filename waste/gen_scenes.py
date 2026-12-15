"""Generate waste/diagrams/scenes.html: illustrations for the waste-workers DEV post.

Reuses the character helpers from relatives/gen_comics.py (same anime style, same 'me').
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "relatives"))
from gen_comics import person, bubble, panel, strip, bg, darker, PEOPLE, FONT  # noqa: E402

W, H, PY = 670, 660, 300
P1, P2 = (20, 20), (710, 20)

# ---------------------------------------------------------------- extra characters
PEOPLE["bil"] = ("#80513a", "#2563eb")
BIL_HAIR = ('<path d="M88,150 Q80,64 150,50 Q220,64 212,150 L204,104 Q182,82 150,86 Q118,82 96,104 Z" fill="#111"/>'
            '<path d="M126,193 Q150,181 174,193 Q162,199 150,195 Q138,199 126,193 Z" fill="#111"/>')

def bil(x, y, s=0.9, mouth="grin", eye="normal", flip=False):
    return person("bil", x, y, s, mouth, eye, flip, extra=BIL_HAIR)

def sorter(x, y, s=0.9, mouth="flat", eye="half", flip=False):
    """The elderly woman who sorts the waste: grey hair, faded sari, tired eyes. Kept anonymous."""
    svg = person("amma", x, y, s, mouth, eye, flip, clothes="#0e7490")
    old_skin, new_skin = "#94603f", "#7a4a30"
    for f in (0.94, 0.78, 0.65):
        svg = svg.replace(darker(old_skin, f), darker(new_skin, f))
    return (svg.replace(old_skin, new_skin).replace(darker("#121216", 0.6), "#a8a29e").replace("#121216", "#cfcac4").replace("#16a34a", "#a16207")
               .replace('fill="#f59e0b"', 'fill="#94a3b8"'))

# ---------------------------------------------------------------- props
def plate(x, y, bones=False):
    s = f'<g transform="translate({x},{y})"><ellipse cx="0" cy="0" rx="78" ry="26" fill="#f8fafc" stroke="#94a3b8" stroke-width="4"/>'
    if bones:
        s += fishbone(-40, -6, 0.55)
    else:
        s += ('<ellipse cx="-18" cy="-4" rx="34" ry="12" fill="#b45309"/><ellipse cx="22" cy="-2" rx="26" ry="11" fill="#ea580c"/>'
              '<circle cx="-30" cy="-8" r="5" fill="#fde68a"/><circle cx="30" cy="-6" r="4" fill="#fef3c7"/>')
    return s + '</g>'

def fishbone(x, y, s=1.0, rot=0):
    ribs = "".join(f'<path d="M{20+i*16},0 L{12+i*16},-16 M{20+i*16},0 L{12+i*16},16" stroke="#e5e7eb" stroke-width="4" stroke-linecap="round"/>' for i in range(6))
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M10,0 L122,0" stroke="#e5e7eb" stroke-width="5" stroke-linecap="round"/>{ribs}'
            '<path d="M122,0 L150,-18 L156,0 L150,18 Z" fill="#e5e7eb" stroke="#9ca3af" stroke-width="2"/><circle cx="144" cy="-4" r="3" fill="#374151"/>'
            '<path d="M10,0 L-6,-14 L-2,0 L-6,14 Z" fill="#e5e7eb"/></g>')

def shards(x, y, s=1.0):
    pts = ["0,0 40,-70 58,-8", "50,4 110,-50 96,18", "-30,10 10,-36 18,24", "90,20 140,-10 128,34"]
    out = "".join(f'<polygon points="{p}" fill="#bae6fd" fill-opacity=".9" stroke="#0369a1" stroke-width="3"/>' for p in pts)
    out += '<path d="M14,-14 L30,-46 M70,-6 L96,-34" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
    return f'<g transform="translate({x},{y}) scale({s})">{out}</g>'

def banana(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M0,0 Q30,-40 70,-30 Q40,-14 20,20 Z" fill="#facc15" stroke="#a16207" stroke-width="3"/>'
            '<path d="M10,6 Q-10,-30 10,-60 Q16,-26 30,0 Z" fill="#fde047" stroke="#a16207" stroke-width="3"/>'
            '<path d="M24,4 Q60,0 76,30 Q44,18 26,24 Z" fill="#eab308" stroke="#a16207" stroke-width="3"/></g>')

def diaper(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M0,0 L90,0 L80,46 Q45,70 10,46 Z" fill="#f1f5f9" stroke="#64748b" stroke-width="3"/>'
            '<rect x="6" y="4" width="18" height="12" rx="3" fill="#7dd3fc"/><rect x="66" y="4" width="18" height="12" rx="3" fill="#7dd3fc"/></g>')

def carry_bag(x, y, s=1.0, inner=""):
    return (f'<g transform="translate({x},{y}) scale({s})">{inner}'
            '<path d="M0,40 L180,40 L166,220 Q90,236 14,220 Z" fill="#f8fafc" fill-opacity=".72" stroke="#64748b" stroke-width="4"/>'
            '<path d="M30,40 Q40,-10 70,40 M110,40 Q140,-10 150,40" stroke="#64748b" stroke-width="6" fill="none"/></g>')

def dustbin(x, y, s=1.0, color="#16a34a", label="", lid=True, inner=""):
    lab = (f'<text x="90" y="150" text-anchor="middle" font-size="26" font-weight="900" font-family="Segoe UI" fill="#fff">{label}</text>') if label else ""
    top = f'<rect x="-8" y="-6" width="196" height="26" rx="10" fill="{darker(color,0.75)}"/>' if lid else ""
    return (f'<g transform="translate({x},{y}) scale({s})">{inner}'
            f'<path d="M0,10 L180,10 L160,260 L20,260 Z" fill="{color}" stroke="#111" stroke-width="4"/>'
            f'<path d="M40,40 L50,230 M90,40 L90,230 M140,40 L130,230" stroke="{darker(color,0.8)}" stroke-width="6"/>{top}{lab}</g>')

def stink(x, y):
    return "".join(f'<path d="M{x+i*26},{y} q-12,-16 0,-32 q12,-16 0,-32" stroke="#65a30d" stroke-width="4" fill="none" opacity=".8"/>' for i in range(3))

def phone(x, y, s=1.0, screen=""):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect width="230" height="420" rx="30" fill="#111"/>'
            f'<rect x="12" y="30" width="206" height="360" rx="14" fill="#f8fafc"/>{screen}<rect x="85" y="10" width="60" height="8" rx="4" fill="#333"/></g>')

def laptop(x, y):
    return (f'<g transform="translate({x},{y})"><rect width="260" height="160" rx="10" fill="#1f2937"/><rect x="12" y="12" width="236" height="136" rx="6" fill="#0f172a"/>'
            '<path d="M30,40 L120,40 M30,64 L190,64 M30,88 L150,88 M30,112 L200,112" stroke="#5eead4" stroke-width="6" stroke-linecap="round" opacity=".8"/>'
            '<path d="M-20,160 L280,160 L300,182 L-40,182 Z" fill="#374151"/></g>')

def caption(text, x=14, y=14):
    return (f'<g transform="translate({x},{y})"><rect width="{len(text)*13+28}" height="40" fill="#fde047" stroke="#111" stroke-width="3"/>'
            f'<text x="14" y="28" font-size="21" font-weight="800" font-family="Segoe UI" fill="#111">{text}</text></g>')

def narration(x, y, w, lines, size=26):
    """A narrator box (no speaker), so the text is not put in anyone's mouth."""
    lh = size * 1.3; h = len(lines) * lh + 30
    t = "".join(f'<text x="{x+w/2}" y="{y+22+size+i*lh:.0f}" text-anchor="middle" font-size="{size}" font-weight="700" font-family="{FONT}" fill="#111">{l}</text>' for i, l in enumerate(lines))
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h:.0f}" rx="6" fill="#fffbeb" stroke="#111" stroke-width="4"/>' + t

strips = []

# 0 ── COVER: the dustbin between us
cover_bg = bg("#0f172a", "#1e293b", 1360, 660, "#334155")
inside = diaper(70, -40, 0.8) + shards(20, -30, 0.8) + fishbone(30, -50, 0.8, -15) + banana(120, -50, 0.9)
cover = (person("me", 40, 250, 0.95, "frown", "normal") +
         dustbin(560, 330, 1.25, "#475569", inner=inside) + stink(620, 320) +
         sorter(1000, 250, 0.95) +
         '<rect x="250" y="40" width="860" height="140" rx="18" fill="#111" opacity=".85"/>'
         '<text x="680" y="100" text-anchor="middle" font-size="44" font-weight="900" font-family="Segoe UI" fill="#fff">Whose hand touches it next?</text>'
         '<text x="680" y="150" text-anchor="middle" font-size="26" font-weight="600" font-family="Segoe UI" fill="#fbbf24">AI for the people who clean up after us</text>')
strips.append(strip("cover", panel(20, 20, 1360, 660, cover_bg, cover)))

# 1 ── FISH CURRY NIGHT → EVERYTHING IN ONE BIN
sofa = '<rect x="0" y="560" width="670" height="100" fill="#7c2d12"/><rect x="0" y="520" width="670" height="60" rx="20" fill="#9a3412"/>'
strips.append(strip("fishcurry",
    panel(*P1, W, H, bg("#fef3c7", "#fdba74") + '<rect x="200" y="20" width="270" height="150" rx="10" fill="#111"/><text x="335" y="110" text-anchor="middle" font-size="44">🎬</text>',
          person("me", 20, PY, 0.9, "grin", "closed") + bil(340, PY, flip=True) + sofa +
          plate(170, 590) + plate(500, 590, bones=True) +
          bubble(20, 60, 230, 100, ["Best fish fry", "EVER! 🐟"], 150, 300, 24) +
          bubble(440, 70, 210, 90, ["Top-class! 😋"], 520, 300, 22), "Movie night"),
    panel(*P2, W, H, bg("#e0f2fe", "#bae6fd"),
          dustbin(40, 360, 1.15, "#475569", lid=False,
                  inner=carry_bag(20, -120, 0.75, shards(40, 60, 0.6)) + fishbone(-20, -10, 0.8, -30) + banana(140, -20) + diaper(90, -40, 0.8)) +
          stink(110, 330) + person("me", 400, PY + 40, 0.75, "smile", "closed", flip=True) +
          bubble(330, 70, 320, 130, ["Bones, broken mirror,", "peels… all in.", "Not my problem 😌"], 520, 350, 22), "Next morning")))

# 2 ── THE THOUGHT AT MY DESK
desk = '<rect x="0" y="560" width="670" height="100" fill="#78716c"/>'
strips.append(strip("realize",
    panel(*P1, W, H, bg("#e2e8f0", "#cbd5e1"),
          person("me", 190, PY - 90, 0.9, "wow", "wide") + desk + laptop(205, 440) +
          bubble(30, 40, 600, 120, ["Wait… where did that", "broken glass go? 😨"], 330, 225, 28, think=True), "At the office, mid-task"),
    panel(*P2, W, H, bg("#fee2e2", "#fecaca", floor="#a8a29e"),
          sorter(330, PY, 0.9, "frown", "half", flip=True) +
          carry_bag(60, 330, 1.2, shards(40, 70, 0.8) + fishbone(20, 120, 0.7, 10)) +
          '<g transform="translate(110,250)"><circle r="40" fill="#dc2626"/><text y="18" text-anchor="middle" font-size="52" font-weight="900" fill="#fff">!</text></g>' +
          narration(40, 70, 590, ["Nothing on the bag warns her.", "Her hands go in first."]), "7 AM, the next stop")))

# 3 ── "WHICH BIN?" IDEA
app = ('<rect x="12" y="30" width="206" height="60" fill="#0f766e"/><text x="115" y="70" text-anchor="middle" font-size="24" font-weight="900" font-family="Segoe UI" fill="#fff">Which bin?</text>'
       + shards(60, 170, 0.75) +
       '<rect x="24" y="210" width="182" height="44" rx="10" fill="#dc2626"/><text x="115" y="240" text-anchor="middle" font-size="20" font-weight="900" font-family="Segoe UI" fill="#fff">⚠ HAZARDOUS</text>'
       '<text x="115" y="290" text-anchor="middle" font-size="17" font-weight="700" font-family="Segoe UI" fill="#111">Wrap in newspaper</text>'
       '<text x="115" y="316" text-anchor="middle" font-size="17" font-weight="700" font-family="Segoe UI" fill="#111">Write “SHARP” on it</text>'
       '<text x="115" y="362" text-anchor="middle" font-size="16" font-weight="600" font-family="Segoe UI" fill="#0f766e">🎙 తెలుగు · हिन्दी · தமிழ்</text>')
parcel = ('<g transform="translate(250,450)"><rect width="170" height="90" rx="8" fill="#e7e5e4" stroke="#57534e" stroke-width="4"/>'
          '<path d="M0,30 L170,30 M60,0 L60,90" stroke="#a8a29e" stroke-width="3"/><rect x="20" y="40" width="130" height="40" fill="#dc2626"/>'
          '<text x="85" y="70" text-anchor="middle" font-size="26" font-weight="900" font-family="Segoe UI" fill="#fff">SHARP</text></g>')
strips.append(strip("whichbin",
    panel(*P1, W, H, bg("#ccfbf1", "#99f6e4"),
          person("me", 20, PY, 0.9, "talk") + phone(400, 140, 1.0, app) +
          bubble(20, 60, 340, 110, ["Broken mirror…", "which bin? 📷"], 160, 300, 25), "Idea: ask before you throw"),
    panel(*P2, W, H, bg("#fef9c3", "#fde68a"),
          dustbin(20, 330, 0.7, "#16a34a", "WET") + dustbin(150, 330, 0.7, "#2563eb", "DRY") +
          dustbin(20, 520, 0.55, "#dc2626", "") + parcel +
          sorter(360, PY, 0.9, "smile", "closed", flip=True) +
          narration(40, 70, 590, ["Three bins. One red label.", "Thirty seconds for us,", "safe hands for her. 🙏"], 25), "What she finds instead")))

html = ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{margin:0;padding:0}body{background:#888}'
        'section.fig{width:1400px;height:700px;margin:0 0 30px}</style></head><body>' + "".join(strips) + '</body></html>')
(HERE / "diagrams").mkdir(exist_ok=True)
(HERE / "diagrams" / "scenes.html").write_text(html, encoding="utf-8")
print("wrote", len(strips), "scenes")
