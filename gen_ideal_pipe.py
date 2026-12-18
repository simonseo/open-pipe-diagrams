import json
import math

els = []
nid = [0]


def new_id():
    nid[0] += 1
    return f"e{nid[0]}"


def base(type_, x, y, w, h, **kw):
    eid = new_id()
    idx = nid[0]
    d = dict(
        id=eid,
        type=type_,
        x=round(x, 2),
        y=round(y, 2),
        width=round(w, 2),
        height=round(h, 2),
        angle=0,
        strokeColor="#1e1e1e",
        backgroundColor="transparent",
        fillStyle="solid",
        strokeWidth=2,
        strokeStyle="solid",
        roughness=0,
        opacity=100,
        groupIds=[],
        frameId=None,
        roundness=None,
        seed=idx * 7919,
        version=1,
        versionNonce=idx * 104729,
        isDeleted=False,
        boundElements=[],
        updated=1,
        link=None,
        locked=False,
    )
    d.update(kw)
    els.append(d)
    return d


def text_dims(s, size):
    lines = s.split("\n")
    max_len = max(len(line) for line in lines)
    w = max_len * size * 0.58
    h = len(lines) * size * 1.25
    return w, h


def add_text(x, y, s, size=15, color="#1e1e1e", align="left", font_family=2):
    w, h = text_dims(s, size)
    if align == "center":
        x = x - w / 2
    elif align == "right":
        x = x - w
    return base(
        "text", x, y, w, h,
        text=s,
        fontSize=size,
        fontFamily=font_family,
        textAlign=align,
        verticalAlign="top",
        containerId=None,
        originalText=s,
        autoResize=True,
        lineHeight=1.25,
        strokeColor=color,
    )


def add_badge(x, y, w, h, label, stroke="#1e1e1e", bg="#f8f9fa", text_color="#1e1e1e", size=14):
    rect = base(
        "rectangle", x, y, w, h,
        strokeColor=stroke,
        backgroundColor=bg,
        fillStyle="solid",
        strokeWidth=2,
        roundness={"type": 3},
    )
    tw, th = text_dims(label, size)
    txt = base(
        "text",
        x + (w - tw) / 2,
        y + (h - th) / 2,
        tw,
        th,
        text=label,
        fontSize=size,
        fontFamily=2,
        textAlign="center",
        verticalAlign="middle",
        containerId=rect["id"],
        originalText=label,
        autoResize=True,
        lineHeight=1.25,
        strokeColor=text_color,
    )
    rect["boundElements"].append({"id": txt["id"], "type": "text"})
    return rect


def add_line(pts, color="#1e1e1e", width=2, style="solid", opacity=100, start_arrow=None, end_arrow=None):
    x0, y0 = pts[0]
    rel = [[round(p[0] - x0, 2), round(p[1] - y0, 2)] for p in pts]
    xs = [p[0] for p in rel]
    ys = [p[1] for p in rel]
    w = max(xs) - min(xs)
    h = max(ys) - min(ys)
    type_ = "arrow" if (start_arrow or end_arrow) else "line"
    return base(
        type_, x0, y0, w, h,
        points=rel,
        lastCommittedPoint=None,
        startBinding=None,
        endBinding=None,
        startArrowhead=start_arrow,
        endArrowhead=end_arrow,
        strokeColor=color,
        strokeWidth=width,
        strokeStyle=style,
        opacity=opacity,
    )


def add_wave(x_start, x_end, mid_y, amp, fn, color="#1971c2", n=90, mirror=True, width=3, style="solid", opacity=100):
    span = x_end - x_start
    pts_pos = []
    pts_neg = []
    for i in range(n + 1):
        t = i / n
        x = x_start + t * span
        dy = amp * fn(t)
        pts_pos.append((x, mid_y - dy))
        pts_neg.append((x, mid_y + dy))
    if mirror:
        add_line(pts_neg, color=color, width=2, style="dashed", opacity=int(opacity * 0.5))
    add_line(pts_pos, color=color, width=width, style=style, opacity=opacity)


# --- Ideal open pipe model: C5 (523.25 Hz), L = c / (2 f0) = 327.8 mm ---
L_MM = 327.76
PIPE_X = 240.0
PIPE_W = 780.0
PIPE_END = PIPE_X + PIPE_W          # 1020.0
MID_X = PIPE_X + PIPE_W / 2.0       # 630.0 (exact L/2)
BADGE_X = PIPE_END + 36.0           # 1056.0
PIPE_H = 84
AMP = 32
HOLE_D = 14
ROW_YS = [195, 420, 625]


def frac_x(frac):
    return PIPE_X + frac * PIPE_W


# Equal-tempered ideal tone hole positions: x / L = 2^(-semitones/12)
HOLES = [
    ("B5", 2 ** (-11 / 12)),  # 0.5297 L (173.6 mm)
    ("A5", 2 ** (-9 / 12)),   # 0.5946 L (194.9 mm)
    ("G5", 2 ** (-7 / 12)),   # 0.6674 L (218.8 mm)
    ("F5", 2 ** (-5 / 12)),   # 0.7492 L (245.5 mm)
    ("E5", 2 ** (-4 / 12)),   # 0.7937 L (260.1 mm)
    ("D5", 2 ** (-2 / 12)),   # 0.8909 L (292.0 mm)
]

# --- Header ---
add_text(30, 24, "Ideal Open Pipe (C5, 523 Hz): Exact Hole Positions & Standing Waves", size=22, color="#1e1e1e")
add_text(30, 56, "Zero end corrections (ΔL = 0) & ideal open cuts  |  L = c / (2 f0) = 327.8 mm  |  x(f) = (f0 / f) L", size=14, color="#495057")

# Vertical guides across all 3 panels
add_line([(PIPE_X, 92), (PIPE_X, ROW_YS[2] + PIPE_H + 18)], color="#ced4da", width=1, style="dotted")
add_line([(PIPE_END, 92), (PIPE_END, ROW_YS[2] + PIPE_H + 18)], color="#ced4da", width=1, style="dotted")
add_line([(MID_X, 92), (MID_X, ROW_YS[2] + PIPE_H + 34)], color="#868e96", width=1, style="dashed")

# Top axis markers
add_text(PIPE_X, 92, "0\n(open mouth)", size=12, color="#495057", align="center")
add_text(MID_X, 92, "L/2 = 0.500 L\n(163.9 mm)", size=12, color="#495057", align="center")
add_text(PIPE_END, 92, "L = 1.000 L\n(327.8 mm)", size=12, color="#495057", align="center")


def draw_open_pipe(pipe_y):
    base(
        "rectangle", PIPE_X, pipe_y, PIPE_W, PIPE_H,
        strokeColor="transparent", backgroundColor="#f1f3f5", fillStyle="solid", strokeWidth=0,
    )
    mid_y = pipe_y + PIPE_H / 2
    add_line([(PIPE_X, mid_y), (PIPE_END, mid_y)], color="#ced4da", width=1, style="dotted")
    add_line([(PIPE_X, pipe_y), (PIPE_END, pipe_y)], color="#343a40", width=3)
    add_line([(PIPE_X, pipe_y + PIPE_H), (PIPE_END, pipe_y + PIPE_H)], color="#343a40", width=3)


def draw_hole(cx, y, stroke="#1971c2", bg="#d0ebff", diam=HOLE_D):
    base(
        "ellipse", cx - diam / 2, y - diam / 2, diam, diam,
        strokeColor=stroke, backgroundColor=bg, fillStyle="solid", strokeWidth=2,
    )


# =====================================================================
# PANEL 1: Ideal Hole Map (all 6 tone holes in L/2..L, octave at L/2)
# =====================================================================
y1 = ROW_YS[0]
add_text(30, y1 + 14, "1. Ideal hole map\nAll tone holes > L/2\nOctave at exact L/2", size=15, color="#1e1e1e")
draw_open_pipe(y1)

# Subtle shading showing unbroken upper half (0..L/2)
add_text(frac_x(0.25), y1 + PIPE_H / 2 - 9, "unbroken upper half (0 to L/2)", size=13, color="#868e96", align="center")

# Tone holes on top wall; F5 (0.749) & E5 (0.794) are 35px apart -> offset F5 slightly left, E5 right
label_dx = {"B5": 4, "A5": 0, "G5": 0, "F5": -20, "E5": 20, "D5": 0}
for name, frac in HOLES:
    hx = frac_x(frac)
    draw_hole(hx, y1, stroke="#1971c2", bg="#d0ebff")
    lx = hx + label_dx[name]
    ly = y1 - 46
    add_line([(hx, y1 - HOLE_D / 2 - 2), (lx, ly + 31)], color="#74c0fc", width=1)
    add_text(lx, ly, f"{name}\n{frac:.2f}L", size=12, color="#1864ab", align="center")

# Octave hole at exact dead center L/2 on bottom wall
draw_hole(MID_X, y1 + PIPE_H, stroke="#2f9e44", bg="#d3f9d8", diam=12)
add_line([(MID_X, y1 + PIPE_H + 8), (MID_X + 16, y1 + PIPE_H + 26)], color="#2f9e44", width=1)
add_text(MID_X + 20, y1 + PIPE_H + 22, "octave hole: exact L/2 (0.500 L, 163.9 mm)", size=12, color="#2b8a3e", align="left")

add_badge(
    BADGE_X, y1 + 8, 200, 68,
    "Pure geometric law\nx(f) = (f0 / f) L\nAll tone holes in L/2..L",
    stroke="#1971c2", bg="#e7f5ff", text_color="#1864ab", size=13,
)

# =====================================================================
# PANEL 2: Ideal Tone Hole (G5 at 2/3 L = 218.8 mm, clean truncation)
# =====================================================================
y2 = ROW_YS[1]
mid2 = y2 + PIPE_H / 2
add_text(30, y2 + 14, "2. Open tone hole\nPlaying G5 (784 Hz)\nHoles 4–1 open", size=15, color="#1e1e1e")
draw_open_pipe(y2)

g5_frac = 2 ** (-7 / 12)   # 0.6674 (~2/3)
g5_x = frac_x(g5_frac)

# Standing wave terminates cleanly RIGHT AT the G5 hole (P = 0)
add_wave(PIPE_X, g5_x, mid2, AMP, lambda t: math.sin(math.pi * t), color="#1971c2")
base("ellipse", g5_x - 5, mid2 - 5, 10, 10, strokeColor="#1971c2", backgroundColor="#1971c2", fillStyle="solid", strokeWidth=1)

for name, frac in HOLES:
    hx = frac_x(frac)
    if frac < g5_frac - 1e-4:
        draw_hole(hx, y2, stroke="#343a40", bg="#495057")
    else:
        draw_hole(hx, y2, stroke="#1971c2", bg="#ffffff")

add_text(frac_x(0.562), y2 - 26, "closed", size=12, color="#495057", align="center")
add_text(frac_x(0.79), y2 - 26, "open (unused bore below G5)", size=12, color="#1864ab", align="center")
add_text(g5_x, y2 + PIPE_H + 12, "P = 0 right at G5 hole (2/3 L = 218.8 mm)", size=12, color="#1864ab", align="center")

add_badge(
    BADGE_X, y2 + 8, 200, 68,
    "Clean truncation\nL' = (2/3) L\nf = (3/2) f0 = 784 Hz",
    stroke="#1971c2", bg="#e7f5ff", text_color="#1864ab", size=13,
)

# =====================================================================
# PANEL 3: Ideal Octave Hole at exact L/2 (kills 1st, preserves 2nd)
# =====================================================================
y3 = ROW_YS[2]
mid3 = y3 + PIPE_H / 2
add_text(30, y3 + 14, "3. Open octave hole\nAll tone holes closed\nVent open at L/2", size=15, color="#1e1e1e")
draw_open_pipe(y3)

# Killed 1st harmonic (faint red dashed)
add_wave(PIPE_X, PIPE_END, mid3, AMP, lambda t: math.sin(math.pi * t), color="#e03131", mirror=False, width=2, style="dashed", opacity=45)
# Surviving 2nd harmonic (blue standing wave envelope)
add_wave(PIPE_X, PIPE_END, mid3, AMP, lambda t: math.sin(2 * math.pi * t), color="#1971c2", mirror=True, width=3)

# Node dot at exact L/2
base("ellipse", MID_X - 5, mid3 - 5, 10, 10, strokeColor="#2f9e44", backgroundColor="#2f9e44", fillStyle="solid", strokeWidth=1)

# All tone holes closed
for _, frac in HOLES:
    draw_hole(frac_x(frac), y3, stroke="#343a40", bg="#495057")

# Open octave hole at exact L/2 on bottom wall
draw_hole(MID_X, y3 + PIPE_H, stroke="#2f9e44", bg="#d3f9d8", diam=12)

add_text(MID_X - 10, y3 - 26, "1st harmonic vented (P max)", size=12, color="#c92a2a", align="right")
add_text(MID_X + 10, y3 - 26, "2nd harmonic intact (P = 0)", size=12, color="#1864ab", align="left")
add_text(MID_X, y3 + PIPE_H + 14, "open vent at exact dead center L/2", size=12, color="#2b8a3e", align="center")

add_badge(
    BADGE_X, y3 + 8, 200, 68,
    "Exact center L/2\nFundamental killed\nOctave rings (2 f0)",
    stroke="#2f9e44", bg="#ebfbee", text_color="#2b8a3e", size=13,
)

# --- Save ---
doc = {
    "type": "excalidraw",
    "version": 2,
    "source": "https://excalidraw.com",
    "elements": els,
    "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None},
    "files": {},
}

import os
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ideal-open-pipe-holes.excalidraw")
with open(out, "w") as f:
    json.dump(doc, f, indent=2)

# --- Strict Validation ---
with open(out) as f:
    data = json.load(f)

elements = data["elements"]
ids = [e["id"] for e in elements]
assert len(ids) == len(set(ids)), "duplicate ids"
idset = set(ids)

for e in elements:
    if e.get("containerId"):
        assert e["containerId"] in idset, f"broken containerId {e['id']}"
    for b in e.get("boundElements") or []:
        assert b["id"] in idset, f"broken boundElement in {e['id']}"
    if e["type"] in ("line", "arrow"):
        assert e["points"][0] == [0, 0], f"line {e['id']} does not start at [0,0]"

# Allow only the intentional interior label "unbroken upper half (0 to L/2)" inside the bore fill
checkable = [
    e for e in elements
    if (e["type"] == "text" and not e.get("containerId") and "unbroken upper half" not in e.get("text", ""))
    or e["type"] in ("rectangle", "ellipse")
]

overlaps = []
for i in range(len(checkable)):
    a = checkable[i]
    for j in range(i + 1, len(checkable)):
        b = checkable[j]
        if a["type"] != "text" and b["type"] != "text":
            continue
        if (
            a["x"] < b["x"] + b["width"]
            and a["x"] + a["width"] > b["x"]
            and a["y"] < b["y"] + b["height"]
            and a["y"] + a["height"] > b["y"]
        ):
            overlaps.append((a.get("text", a["id"]), b.get("text", b["id"])))

assert not overlaps, f"overlaps detected: {overlaps}"
print(f"OK: {len(elements)} elements, 0 broken bindings, 0 overlaps -> {out}")
