"""Header where the name appears encrypted and decrypts letter by letter
(assets/header-decrypt.svg). Pure SVG + CSS, loops, respects reduced motion."""
import os
import random
from gen import text, width, OUT

random.seed(11)
W, H = 1000, 300
NAME = "ALBERTO YULES"
FS = 72
X0, YN = 60, 168
CW = width("M", "monob", FS)
POOL = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#$%&@*+=<>/{}"

C = dict(bg1="#081113", bg2="#0E2124", grid="#132B2E", scr="#1F8F88", scr2="#2CC5B8",
         flash="#7BE0D6", name="#F2F8F7", dim="#5E7A7C", sub="#A9BDBC", accent="#2CC5B8")

START = 0.35        # scrambling starts
FIRST = 0.9         # first letter resolves
STEP = 0.11         # delay between letters
TICK = 0.07         # how often a scrambled letter changes
FLASH = 0.14
END_NAME = FIRST + STEP * (len(NAME) - 1)
SUB_AT = END_NAME + 0.35
HOLD = 5.5
T = SUB_AT + 0.6 + HOLD
REENC = 0.975       # fraction of the loop where it encrypts again

rules = []
els = []
n = 0


def pc(t):
    return f"{100 * t / T:.3f}%"


def window(intervals, reenc=False):
    """Opacity keyframes: visible only inside the given (start, end) intervals (seconds)."""
    global n
    eps = 0.004
    stops = [("0%", 1 if (intervals and intervals[0][0] <= 0) else 0)]
    for a, b in intervals:
        if a > 0:
            stops.append((pc(a - eps), 0)); stops.append((pc(a), 1))
        stops.append((pc(b - eps), 1)); stops.append((pc(b), 0))
    if reenc:
        stops.append((f"{100*REENC-0.4:.3f}%", 0)); stops.append((f"{100*REENC:.3f}%", 1))
        stops.append(("100%", 1))
    else:
        stops.append(("100%", 0))
    name = f"w{n}"; n += 1
    kf = "".join(f"{p}{{opacity:{o}}}" for p, o in stops)
    rules.append(f"@keyframes {name}{{{kf}}}.{name}{{animation:{name} {T:.2f}s linear infinite}}")
    return name


def final_window(a):
    """Visible from a until the re-encryption point."""
    global n
    name = f"w{n}"; n += 1
    rules.append(f"@keyframes {name}{{0%,{pc(a-0.004)}{{opacity:0}}{pc(a)},{100*REENC-0.4:.3f}%{{opacity:1}}"
                 f"{100*REENC:.3f}%,100%{{opacity:0}}}}.{name}{{animation:{name} {T:.2f}s linear infinite}}")
    return name


for i, ch in enumerate(NAME):
    x = X0 + i * CW
    resolve = FIRST + STEP * i + random.uniform(-0.03, 0.03)
    # scrambled frames
    t = 0.0
    frames = []
    first = True
    while t < resolve:
        a, b = t, min(t + (START if first else TICK), resolve)
        frames.append((a, b))
        t = b
        first = False
    for k, (a, b) in enumerate(frames):
        g = random.choice(POOL)
        col = C["scr2"] if random.random() < 0.35 else C["scr"]
        cls = window([(a, b)], reenc=(k == 0))
        els.append(f'<g class="{cls}">{text(g, x, YN, "monob", FS, col)}</g>')
    if ch != " ":
        # brief bright flash, then the real letter
        cls = window([(resolve, resolve + FLASH)])
        els.append(f'<g class="{cls}">{text(ch, x, YN, "monob", FS, C["flash"])}</g>')
        cls = final_window(resolve + FLASH)
        els.append(f'<g class="{cls}">{text(ch, x, YN, "monob", FS, C["name"])}</g>')
    else:
        final_window(resolve)  # nothing to draw for the space

# reduced motion: show the final frame only
static_final = "".join(text(ch, X0 + i * CW, YN, "monob", FS, C["name"]) for i, ch in enumerate(NAME) if ch != " ")

bar_w = CW * len(NAME)
rules.append(f"@keyframes bar{{0%,{pc(START)}{{transform:scaleX(0)}}{pc(END_NAME+FLASH)},{100*REENC-0.4:.3f}%{{transform:scaleX(1)}}"
             f"{100*REENC:.3f}%,100%{{transform:scaleX(0)}}}}"
             f".bar{{transform-box:fill-box;transform-origin:left;animation:bar {T:.2f}s cubic-bezier(.3,0,.3,1) infinite}}")
sub_cls = final_window(SUB_AT)
ok_cls = final_window(SUB_AT + 0.25)
pending_cls = window([(0, SUB_AT + 0.25)], reenc=True)
lock_closed_cls = window([(0, END_NAME + FLASH)], reenc=True)
lock_open_cls = final_window(END_NAME + FLASH)

def lock(open_):
    cx, top = 862, 136
    body = f'<rect x="{cx-38}" y="{top+44}" width="76" height="62" rx="12" fill="none" stroke="COL" stroke-width="5"/>'
    hole = f'<circle cx="{cx}" cy="{top+70}" r="6" fill="COL"/><rect x="{cx-2.5}" y="{top+72}" width="5" height="16" rx="2.5" fill="COL"/>'
    if open_:
        shackle = f'<path d="M{cx-24} {top+44} V{top+12} a24 24 0 0 1 48 0 V{top+18}" transform="translate(0 -10)" fill="none" stroke="COL" stroke-width="5" stroke-linecap="round"/>'
        col = C["accent"]
    else:
        shackle = f'<path d="M{cx-24} {top+44} V{top+20} a24 24 0 0 1 48 0 V{top+44}" fill="none" stroke="COL" stroke-width="5" stroke-linecap="round"/>'
        col = C["dim"]
    return (shackle + body + hole).replace("COL", col)


style = ("<style>.static{display:none}"
         "@media (prefers-reduced-motion:reduce){.anim{display:none}.static{display:inline}}"
         "@media (prefers-reduced-motion:no-preference){" + "".join(rules) + "}</style>")

label = text("$ decrypt --key uma identity.enc", X0, 78, "mono", 16, C["dim"])
sub = text("Cybersecurity & AI student  ·  University of Málaga", X0, 250, "light", 24, C["sub"])
ok = text("[ decrypted ]", W - 60, 78, "monob", 16, C["accent"], anchor="end")
pending = text("[ decrypting ]", W - 60, 78, "mono", 16, C["dim"], anchor="end")

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img">
<title>Alberto Yules, Cybersecurity and AI student at the University of Málaga. The name appears encrypted and decrypts letter by letter.</title>
{style}
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C['bg1']}"/><stop offset="1" stop-color="{C['bg2']}"/></linearGradient>
<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{C['grid']}" stroke-width="1"/></pattern>
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>
<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)" opacity=".55"/>
<rect width="6" height="{H}" fill="{C['accent']}"/></g>
{label}
<g class="anim">
<g class="{pending_cls}">{pending}</g><g class="{ok_cls}">{ok}</g>
<g class="{lock_closed_cls}">{lock(False)}</g><g class="{lock_open_cls}">{lock(True)}</g>
{''.join(els)}
<rect x="{X0}" y="192" width="{bar_w:.1f}" height="3" rx="1.5" fill="{C['grid']}"/>
<rect class="bar" x="{X0}" y="192" width="{bar_w:.1f}" height="3" rx="1.5" fill="{C['accent']}"/>
<g class="{sub_cls}">{sub}</g>
</g>
<g class="static">{ok}{lock(True)}{static_final}<rect x="{X0}" y="192" width="{bar_w:.1f}" height="3" rx="1.5" fill="{C['accent']}"/>{sub}</g>
</svg>'''

if __name__ == "__main__":
    open(os.path.join(OUT, "header-decrypt.svg"), "w").write(svg)
    print(f"header-decrypt.svg ok · loop {T:.1f}s · {len(svg)//1024} KB")
