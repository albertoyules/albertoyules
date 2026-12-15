"""Generates the SVG assets of the GitHub profile README.
Text is converted to vector paths so it looks identical everywhere
(GitHub does not load web fonts inside SVG images)."""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
FONTS = {
    "serif": os.path.join(_F, "texgyrepagella-bold.otf"),
    "light": os.path.join(_F, "FiraSans-Light.ttf"),
    "reg": os.path.join(_F, "FiraSans-Regular.ttf"),
    "med": os.path.join(_F, "FiraSans-Medium.ttf"),
    "semi": os.path.join(_F, "FiraSans-SemiBold.ttf"),
    "mono": os.path.join(_F, "jbm-400.ttf"),
    "monob": os.path.join(_F, "jbm-700.ttf"),
}
_cache = {}


def font(name):
    if name not in _cache:
        f = TTFont(FONTS[name])
        _cache[name] = (f, f.getGlyphSet(), f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    return _cache[name]


def width(text, name, size, track=0.0):
    f, gs, cmap, hmtx, upem = font(name)
    s = size / upem
    w = sum(hmtx[cmap[ord(c)]][0] for c in text) * s
    return w + track * size * max(len(text) - 1, 0)


def text(t, x, y, name, size, fill, track=0.0, anchor="start", extra=""):
    """Return an SVG <path> for string t with baseline at y."""
    f, gs, cmap, hmtx, upem = font(name)
    s = size / upem
    if anchor == "end":
        x -= width(t, name, size, track)
    elif anchor == "middle":
        x -= width(t, name, size, track) / 2
    pen = SVGPathPen(gs)
    cx = x
    for c in t:
        g = cmap[ord(c)]
        tp = TransformPen(pen, (s, 0, 0, -s, cx, y))
        gs[g].draw(tp)
        cx += hmtx[g][0] * s + track * size
    return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'


THEMES = {
    "dark": dict(bg1="#0A1719", bg2="#0F2427", dot="#1E3A3E", name="#EEF5F4", sub="#9FB4B3",
                 accent="#2CC5B8", accent2="#7BE0D6", chip="#123236", chipStroke="#24555A",
                 chipText="#CFE6E3", shield="#10292C"),
    "light": dict(bg1="#F6FAF9", bg2="#E9F2F1", dot="#D3E3E1", name="#1F2933", sub="#55656F",
                  accent="#0E6E6E", accent2="#14A3A3", chip="#FFFFFF", chipStroke="#B9D3D1",
                  chipText="#1F4F52", shield="#DDEDEB"),
}


def header(theme):
    c = THEMES[theme]
    W, H = 1000, 300
    p = []
    p.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img">')
    p.append("<title>Alberto Yules: Cybersecurity and AI student at the University of Málaga. "
             "Web security, biometrics, IoT/OT security, applied AI.</title>")
    p.append("""<style>
.scan{opacity:0}
@media (prefers-reduced-motion:no-preference){
@keyframes scan{0%{transform:translateY(-10px);opacity:0}10%{opacity:1}80%{opacity:1}100%{transform:translateY(190px);opacity:0}}
.scan{animation:scan 3.6s cubic-bezier(.45,0,.55,1) infinite}
@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}
.n1{animation:pulse 2.4s ease-in-out infinite}
.n2{animation:pulse 2.4s ease-in-out .8s infinite}
.n3{animation:pulse 2.4s ease-in-out 1.6s infinite}
@keyframes up{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.u1{animation:up .7s ease-out both}
.u2{animation:up .7s ease-out .15s both}
.u3{animation:up .7s ease-out .3s both}
.u4{animation:up .7s ease-out .45s both}
@keyframes check{from{stroke-dashoffset:60}to{stroke-dashoffset:0}}
.chk{stroke-dasharray:60;animation:check .9s ease-out 1s both}
}
</style>""")
    p.append(f"""<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c['bg1']}"/><stop offset="1" stop-color="{c['bg2']}"/></linearGradient>
<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{c['dot']}"/></pattern>
<linearGradient id="fadeR" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>
<mask id="m"><rect width="{W}" height="{H}" fill="url(#fadeR)"/></mask>
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c['accent2']}" stop-opacity="0"/><stop offset=".85" stop-color="{c['accent2']}" stop-opacity=".35"/><stop offset="1" stop-color="{c['accent2']}" stop-opacity=".9"/></linearGradient>
<clipPath id="sh"><path d="M820 52 L905 82 V150 C905 205 868 240 820 258 C772 240 735 205 735 150 V82 Z"/></clipPath>
</defs>""")
    p.append(f'<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath><g clip-path="url(#card)">')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    p.append(f'<rect width="{W}" height="{H}" rx="18" fill="url(#dots)" mask="url(#m)"/>')
    p.append(f'<rect x="0" y="0" width="6" height="{H}" fill="{c["accent"]}"/></g>')

    # --- left: text
    x0 = 58
    p.append(f'<g class="u1">{text("CYBERSECURITY  &  AI   ·   UNIVERSITY OF MÁLAGA", x0, 78, "med", 13, c["accent"], track=0.16)}</g>')
    p.append(f'<g class="u2">{text("Alberto Yules", x0 - 2, 146, "serif", 62, c["name"])}</g>')
    p.append(f'<g class="u3">{text("Secure by design, built to be used.", x0, 186, "light", 21, c["sub"])}</g>')
    chips = ["Web security", "Biometrics", "IoT / OT security", "Applied AI"]
    cx = x0
    g = ['<g class="u4">']
    for ch in chips:
        w = width(ch, "reg", 14) + 30
        g.append(f'<rect x="{cx:.1f}" y="214" width="{w:.1f}" height="32" rx="16" fill="{c["chip"]}" stroke="{c["chipStroke"]}"/>')
        g.append(f'<circle cx="{cx+14:.1f}" cy="230" r="3" fill="{c["accent2"]}"/>')
        g.append(text(ch, cx + 22, 235, "reg", 14, c["chipText"]))
        cx += w + 10
    g.append("</g>")
    p.append("".join(g))

    # --- right: shield with network + scanning beam
    shield = "M820 52 L905 82 V150 C905 205 868 240 820 258 C772 240 735 205 735 150 V82 Z"
    p.append(f'<path d="{shield}" fill="{c["shield"]}" stroke="{c["accent"]}" stroke-width="2.5"/>')
    nodes = [(790, 110), (850, 100), (775, 165), (865, 160), (820, 205), (820, 140)]
    edges = [(0, 5), (1, 5), (2, 5), (3, 5), (4, 5), (0, 1), (2, 4), (3, 4), (0, 2), (1, 3)]
    p.append('<g clip-path="url(#sh)">')
    for a, b in edges:
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c["accent"]}" stroke-opacity=".45" stroke-width="1.4"/>')
    for i, (x, y) in enumerate(nodes):
        cls = ["n1", "n2", "n3"][i % 3]
        r = 7 if i == 5 else 4.5
        p.append(f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r}" fill="{c["accent2"]}"/>')
    p.append(f'<g class="scan"><rect x="730" y="40" width="180" height="28" fill="url(#beam)"/>'
             f'<rect x="730" y="67" width="180" height="1.6" fill="{c["accent2"]}"/></g>')
    p.append("</g>")
    # check badge
    p.append(f'<circle cx="890" cy="232" r="19" fill="{c["accent"]}"/>')
    p.append(f'<path class="chk" d="M881 232 l6 6 l12 -13" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append("</svg>")
    return "\n".join(p)


def flagmate():
    W, H = 1280, 800
    c = THEMES["dark"]
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img">',
         "<title>Flagmate, adaptive cybersecurity challenge platform. In development.</title>",
         f"""<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0A1719"/><stop offset="1" stop-color="#123236"/></linearGradient>
<pattern id="d" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#1E3A3E"/></pattern></defs>""",
         f'<rect width="{W}" height="{H}" fill="url(#g)"/><rect width="{W}" height="{H}" fill="url(#d)"/>']
    # flag mascot
    p.append('<g transform="translate(120 250)">'
             '<rect x="0" y="0" width="12" height="300" rx="6" fill="#CFE6E3"/>'
             '<path d="M12 10 C80 -10 120 40 190 20 C220 12 240 8 260 14 L260 140 C200 128 170 160 110 150 C70 144 40 130 12 140 Z" fill="#2CC5B8"/>'
             '<circle cx="105" cy="68" r="11" fill="#0A1719"/><circle cx="160" cy="62" r="11" fill="#0A1719"/>'
             '<circle cx="109" cy="64" r="3.5" fill="#fff"/><circle cx="164" cy="58" r="3.5" fill="#fff"/>'
             '<path d="M112 100 Q134 116 156 98" fill="none" stroke="#0A1719" stroke-width="6" stroke-linecap="round"/>'
             '</g>')
    x = 470
    p.append(text("BACHELOR'S THESIS  ·  IN DEVELOPMENT", x, 230, "med", 22, c["accent"], track=0.14))
    p.append(text("Flagmate", x - 4, 330, "serif", 110, c["name"]))
    p.append(text("Capture-the-flag challenges that adapt", x, 395, "light", 34, c["sub"]))
    p.append(text("to your level, area by area.", x, 440, "light", 34, c["sub"]))
    rows = [("Web", "Level 3", .72), ("Crypto", "Level 2", .48), ("Forensics", "Level 1", .30)]
    y = 510
    for name, lvl, v in rows:
        p.append(f'<rect x="{x}" y="{y}" width="640" height="54" rx="12" fill="#123236" stroke="#24555A"/>')
        p.append(text(name, x + 24, y + 35, "med", 22, "#CFE6E3"))
        p.append(f'<rect x="{x+200}" y="{y+22}" width="300" height="10" rx="5" fill="#1E3A3E"/>')
        p.append(f'<rect x="{x+200}" y="{y+22}" width="{300*v:.0f}" height="10" rx="5" fill="#2CC5B8"/>')
        p.append(text(lvl, x + 616, y + 35, "reg", 20, "#9FB4B3", anchor="end"))
        y += 70
    p.append("</svg>")
    return "\n".join(p)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for t in THEMES:
        open(os.path.join(OUT, f"header-{t}.svg"), "w").write(header(t))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "screens", "flagmate.svg"), "w").write(flagmate())
    print("ok")
