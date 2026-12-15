"""Animated terminal for the profile README (assets/terminal.svg).
Pure SVG + CSS: works inside GitHub's image proxy, no external service.
With 'reduce motion' turned on, the final frame is shown without animation."""
import os
from gen import text, width, OUT

W, H = 1000, 452
FS = 16            # font size
LH = 27            # line height
X0, Y0 = 34, 92    # first baseline
CW = width("M", "mono", FS)

C = dict(bg="#0B1416", bar="#101D20", border="#1F3A3E", user="#2CC5B8", path="#7BE0D6",
         sym="#5E7A7C", cmd="#E6EDF3", out="#A9BDBC", name="#FFFFFF",
         ok="#7EE787", warn="#E3B341", bad="#FF7B72", dim="#5E7A7C")

PROMPT = [("alberto@uma", "user", "monob"), (":", "sym", "mono"), ("~", "path", "monob"), ("$ ", "sym", "mono")]

# (kind, segments). Segments: (text, colour key, font)
SCRIPT = [
    ("cmd", "whoami"),
    ("out", [("Alberto Yules", "name", "monob"), ("  ·  Cybersecurity & AI student, University of Málaga", "out", "mono")]),
    ("gap", None),
    ("cmd", "cat focus.txt"),
    ("out", [("> ", "user", "mono"), ("web security   ", "cmd", "mono"), ("> ", "user", "mono"), ("biometrics   ", "cmd", "mono"),
             ("> ", "user", "mono"), ("IoT/OT security   ", "cmd", "mono"), ("> ", "user", "mono"), ("applied AI", "cmd", "mono")]),
    ("gap", None),
    ("cmd", "pipo scan --passive tunegocio.es"),
    ("out", [("[+] ", "ok", "monob"), ("TLS certificate ............ ", "out", "mono"), ("valid", "ok", "mono")]),
    ("out", [("[!] ", "warn", "monob"), ("DMARC record ............... ", "out", "mono"), ("missing", "warn", "mono")]),
    ("out", [("[x] ", "bad", "monob"), ("CMS version ................ ", "out", "mono"), ("outdated", "bad", "mono")]),
    ("out", [("    score ", "dim", "mono"), ("72/100", "warn", "monob"), ("  ·  report ready in 41 s", "dim", "mono")]),
    ("gap", None),
    ("cmd", "./flagmate --status"),
    ("out", [("building ", "out", "mono"), ("[", "dim", "mono"), ("#############.......", "user", "mono"), ("]", "dim", "mono"),
             ("  bachelor's thesis · open source in 2027", "out", "mono")]),
    ("end", None),
]

TYPE = 0.055       # seconds per typed character
LOOP_HOLD = 6.0    # seconds the full screen stays before clearing


def segs(seg_list, x, y):
    out = []
    for t, col, f in seg_list:
        out.append(text(t, x, y, f, FS, C[col]))
        x += width(t, f, FS)
    return "".join(out), x


def build():
    events = []  # (element_svg, kind, start, n_chars)
    t = 0.6
    y = Y0
    body = []
    css = []
    idx = 0
    for kind, data in SCRIPT:
        if kind == "gap":
            y += LH * 0.45
            continue
        if kind in ("cmd", "end"):
            p, x = segs(PROMPT, X0, y)
            body.append((f'<g class="a{idx}">{p}</g>', "show", t, 0, idx)); idx += 1
            if kind == "end":
                cur = f'<rect class="cur" x="{x:.1f}" y="{y-FS+2:.1f}" width="{CW*0.9:.1f}" height="{FS+3}" fill="{C["user"]}"/>'
                body.append((f'<g class="a{idx}">{cur}</g>', "show", t, 0, idx)); idx += 1
                break
            t += 0.35
            c = text(data, x, y, "mono", FS, C["cmd"])
            body.append((f'<g class="a{idx}">{c}</g>', "type", t, len(data), idx)); idx += 1
            t += len(data) * TYPE + 0.45
        else:
            s, _ = segs(data, X0, y)
            body.append((f'<g class="a{idx}">{s}</g>', "show", t, 0, idx)); idx += 1
            t += 0.28
        y += LH
    T = t + LOOP_HOLD
    pc = lambda v: f"{100*v/T:.3f}%"
    for _, kind, start, n, i in body:
        if kind == "show":
            css.append(f"@keyframes k{i}{{0%,{pc(start)}{{opacity:0}}{pc(start+0.01)},97%{{opacity:1}}98%,100%{{opacity:0}}}}"
                       f".a{i}{{animation:k{i} {T:.2f}s linear infinite}}")
        else:
            end = start + n * TYPE
            css.append(f"@keyframes k{i}{{0%{{clip-path:inset(0 100% 0 0)}}"
                       f"{pc(start)}{{clip-path:inset(0 100% 0 0);animation-timing-function:steps({n},end)}}"
                       f"{pc(end)},97%{{clip-path:inset(0 0 0 0)}}98%,100%{{clip-path:inset(0 100% 0 0)}}}}"
                       f".a{i}{{animation:k{i} {T:.2f}s linear infinite}}")
    css.append("@keyframes blink{50%{opacity:0}}.cur{animation:blink 1.05s steps(1) infinite}")
    return body, css, T


def svg():
    body, css, T = build()
    title = "alberto@uma: ~"
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img">',
         "<title>Terminal: whoami prints Alberto Yules, Cybersecurity and AI student at the University of Málaga. "
         "Focus: web security, biometrics, IoT/OT security, applied AI. A passive Pipo scan finds a valid TLS certificate, "
         "a missing DMARC record and an outdated CMS, score 72 of 100. Flagmate, the bachelor's thesis, is being built.</title>",
         "<style>@media (prefers-reduced-motion:no-preference){" + "".join(css) + "}</style>",
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{C["bg"]}" stroke="{C["border"]}" stroke-width="1.5"/>',
         f'<path d="M1 15 a14 14 0 0 1 14 -14 H{W-15} a14 14 0 0 1 14 14 V44 H1 Z" fill="{C["bar"]}"/>',
         f'<line x1="1" y1="44" x2="{W-1}" y2="44" stroke="{C["border"]}"/>']
    for i, col in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        s.append(f'<circle cx="{26+i*22}" cy="22.5" r="6.5" fill="{col}"/>')
    s.append(text(title, W / 2, 28, "mono", 13.5, C["dim"], anchor="middle"))
    for el, *_ in body:
        s.append(el)
    s.append("</svg>")
    return "\n".join(s)


if __name__ == "__main__":
    open(os.path.join(OUT, "terminal.svg"), "w").write(svg())
    print("terminal.svg ok")
