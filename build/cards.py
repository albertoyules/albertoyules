"""Project cards for the README (assets/card-*.svg): a dark window with the
screenshot, a scan line that sweeps over it, status badge, text and tags.
Screenshots live in build/screens and are embedded inside each SVG."""
import base64
import io
import os
from PIL import Image
from gen import text, width, OUT

HERE = os.path.dirname(os.path.abspath(__file__))
W = 800
PAD = 22
SW = W - 2 * PAD            # screenshot width
SH = round(SW / 1.6)        # screenshot height
TOP = 50
H = TOP + SH + 196

C = dict(bg="#0B1416", bar="#101D20", border="#1F3A3E", dim="#5E7A7C", title="#F2F8F7",
         body="#A9BDBC", accent="#2CC5B8", accent2="#7BE0D6", chip="#123236", chipStroke="#24555A",
         chipText="#CFE6E3", live="#7EE787", team="#79C0FF", dev="#E3B341")

PROJECTS = [
    dict(slug="pipo", case="case_01", file="pipo.png", name="Pipo",
         badge=("live", "live"), crop=None,
         lines=["Passive web-security audit for small businesses:",
                "headers, GDPR, SPF/DKIM/DMARC, SEO and speed,",
                "explained in plain language. No intrusive scans."],
         tags=["Python", "FastAPI", "OSINT"]),
    dict(slug="jumex-lens", case="case_02", file="jumex-lens.png", name="JumeX Lens",
         badge=("team", "team project"), crop=None,
         lines=["Face recognition that enrols, verifies and identifies.",
                "ArcFace + YuNet, signed and encrypted templates,",
                "threat model. EER below 1% on LFW."],
         tags=["Python", "ArcFace", "Docker"]),
    dict(slug="jumex-sbom", case="case_03", file="jumex-sbom.png", name="JumeX SBOM",
         badge=("team", "team project"), crop=None,
         lines=["Reads the SBOM of an IoT project, matches CVE/NVD",
                "data and lets an LLM decide which vulnerabilities",
                "to fix first. Pass/fail against security criteria."],
         tags=["Flask", "MariaDB", "LLM"]),
    dict(slug="flagmate", case="case_04", file="flagmate.png", name="Flagmate",
         badge=("dev", "in development"), crop=None,
         lines=["My bachelor's thesis: capture-the-flag challenges",
                "that adapt to your level in every area, leagues and",
                "an AI referee against cheating. Open source, 2027."],
         tags=["Full stack", "AI agents", "Containers"]),
]


def embed(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    # cover-crop to 1.6
    target = 1.6
    if w / h > target:
        nw = round(h * target); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = round(w / target); im = im.crop((0, 0, w, nh))
    im = im.resize((SW * 2 // 1, SH * 2 // 1), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=86, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def card(p, delay):
    bcol = C[p["badge"][0]]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" role="img">',
         f"<title>{p['name']}: {' '.join(p['lines'])}</title>",
         "<style>@media (prefers-reduced-motion:no-preference){"
         f"@keyframes sweep{{0%,55%{{transform:translateY(-40px);opacity:0}}58%{{opacity:1}}92%{{opacity:1}}100%{{transform:translateY({SH+10}px);opacity:0}}}}"
         f".sweep{{animation:sweep 5.5s ease-in-out {delay}s infinite;opacity:0}}"
         "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}.dot{animation:pulse 1.6s ease-in-out infinite}"
         "@keyframes cur{50%{opacity:0}}.cur{animation:cur 1s steps(1) infinite}"
         "}</style>",
         f"""<defs>
<clipPath id="shot"><rect x="{PAD}" y="{TOP}" width="{SW}" height="{SH}" rx="10"/></clipPath>
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C['accent2']}" stop-opacity="0"/><stop offset=".9" stop-color="{C['accent2']}" stop-opacity=".22"/><stop offset="1" stop-color="{C['accent2']}" stop-opacity=".85"/></linearGradient>
<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset=".6" stop-color="#0B1416" stop-opacity="0"/><stop offset="1" stop-color="#0B1416" stop-opacity=".55"/></linearGradient>
</defs>""",
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{C["bg"]}" stroke="{C["border"]}" stroke-width="1.5"/>',
         f'<path d="M1 17 a16 16 0 0 1 16 -16 H{W-17} a16 16 0 0 1 16 16 V36 H1 Z" fill="{C["bar"]}"/>']
    for i, col in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        s.append(f'<circle cx="{24+i*20}" cy="19" r="6" fill="{col}"/>')
    s.append(text(f"~/projects/{p['case']}", W / 2, 24, "mono", 14, C["dim"], anchor="middle"))
    # screenshot + sweep
    s.append(f'<g clip-path="url(#shot)"><image x="{PAD}" y="{TOP}" width="{SW}" height="{SH}" preserveAspectRatio="xMidYMid slice" href="{embed(os.path.join(HERE, "screens", p["file"]))}"/>'
             f'<rect x="{PAD}" y="{TOP}" width="{SW}" height="{SH}" fill="url(#shade)"/>'
             f'<g class="sweep"><rect x="{PAD}" y="{TOP-30}" width="{SW}" height="34" fill="url(#beam)"/><rect x="{PAD}" y="{TOP+3}" width="{SW}" height="2" fill="{C["accent2"]}"/></g></g>')
    s.append(f'<rect x="{PAD}" y="{TOP}" width="{SW}" height="{SH}" rx="10" fill="none" stroke="{C["border"]}"/>')
    # badge on the screenshot
    label = p["badge"][1]
    bw = width(label, "monob", 14) + 40
    bx, by = W - PAD - 14 - bw, TOP + 14
    s.append(f'<rect x="{bx:.1f}" y="{by}" width="{bw:.1f}" height="30" rx="15" fill="#0B1416" fill-opacity=".85" stroke="{bcol}" stroke-opacity=".7"/>')
    s.append(f'<circle class="dot" cx="{bx+17:.1f}" cy="{by+15}" r="5" fill="{bcol}"/>')
    s.append(text(label, bx + 30, by + 20, "monob", 14, bcol))
    # text block
    y = TOP + SH + 50
    s.append(text("$ ", PAD + 2, y, "monob", 30, C["accent"]))
    nx = PAD + 2 + width("$ ", "monob", 30)
    s.append(text(p["name"], nx, y, "monob", 30, C["title"]))
    s.append(f'<rect class="cur" x="{nx + width(p["name"], "monob", 30) + 6:.1f}" y="{y-24}" width="14" height="28" fill="{C["accent"]}"/>')
    y += 38
    for line in p["lines"]:
        s.append(text(line, PAD + 2, y, "reg", 21, C["body"]))
        y += 29
    x = PAD + 2
    y += 8
    for t in p["tags"]:
        tw = width(t, "mono", 15) + 26
        s.append(f'<rect x="{x:.1f}" y="{y-21}" width="{tw:.1f}" height="30" rx="8" fill="{C["chip"]}" stroke="{C["chipStroke"]}"/>')
        s.append(text(t, x + 13, y - 1, "mono", 15, C["chipText"]))
        x += tw + 10
    s.append("</svg>")
    return "\n".join(s)


if __name__ == "__main__":
    for i, p in enumerate(PROJECTS):
        svg = card(p, delay=i * 1.3)
        open(os.path.join(OUT, f"card-{p['slug']}.svg"), "w").write(svg)
        print(f"card-{p['slug']}.svg  {len(svg)//1024} KB")
