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


def add_wave(x_start, x_end, mid_y, amp, fn, color="#1971c2", n=90, mirror=True, width=3, style="solid"):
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
        add_line(pts_neg, color=color, width=2, style="dashed", opacity=50)
    add_line(pts_pos, color=color, width=width, style=style, opacity=100)


# --- Physical model: C5 cylindrical open pipe (mm) ---
SCALE = 2.6                 # px per mm
L_PHYS_MM = 293.5
DL_MOUTH_MM = 30.0
DL_END_MM = 4.3
OCT_MM = 133.9              # acoustic center for C5
PHYS_MID_MM = L_PHYS_MM / 2 # 146.75 mm

# Tone holes: (name, x_phys_mm, dL_hole_mm)
HOLES = [
    ("B5", 128.0, 15.6),
    ("A5", 148.8, 16.1),
    ("G5", 172.1, 16.7),
    ("F5", 201.7, 13.9),
    ("E5", 212.7, 17.4),
    ("D5", 244.0, 18.0),
]

# Horizontal backbone coordinates
PIPE_X = 285.0
def mm_x(mm):
    return PIPE_X + mm * SCALE

PIPE_END = mm_x(L_PHYS_MM)          # 285 + 763.1 = 1048.1
EFF_START = mm_x(-DL_MOUTH_MM)      # 285 - 78.0 = 207.0
EFF_END = mm_x(L_PHYS_MM + DL_END_MM) # 1059.3
PHYS_MID_X = mm_x(PHYS_MID_MM)      # 666.55
OCT_X = mm_x(OCT_MM)                # 633.14
BADGE_X = EFF_END + 38              # ~1097

PIPE_H = 82
AMP = 30
HOLE_D = 14
ROW_YS = [195, 425, 630]

# --- Title ---
add_text(30, 24, "Open Pipe (C5, 523 Hz): Scaled Hole Map & Acoustic Effects", size=22, color="#1e1e1e")
add_text(30, 56, "Cylindrical bore d = 14 mm, wall t = 1.5 mm, tone holes d = 7 mm  |  L phys = 293.5 mm, L eff = 327.8 mm", size=14, color="#495057")

# Vertical guides across all 3 panels
add_line([(PIPE_X, 92), (PIPE_X, ROW_YS[2] + PIPE_H + 18)], color="#ced4da", width=1, style="dotted")
add_line([(PIPE_END, 92), (PIPE_END, ROW_YS[2] + PIPE_H + 18)], color="#ced4da", width=1, style="dotted")
add_line([(PHYS_MID_X, 92), (PHYS_MID_X, ROW_YS[0] + PIPE_H + 56)], color="#adb5bd", width=1, style="dashed")

# Top reference markers
add_text(PIPE_X, 92, "0 mm\n(mouth)", size=12, color="#495057", align="center")
add_text(PHYS_MID_X, 92, "146.7 mm\n(L phys / 2)", size=12, color="#495057", align="center")
add_text(PIPE_END, 92, "293.5 mm\n(open foot)", size=12, color="#495057", align="center")


def draw_open_pipe(pipe_y, show_mouth_ext=True, show_end_ext=True):
    # Bore fill
    base(
        "rectangle", PIPE_X, pipe_y, PIPE_END - PIPE_X, PIPE_H,
        strokeColor="transparent", backgroundColor="#f1f3f5", fillStyle="solid", strokeWidth=0,
    )
    if show_mouth_ext:
        w = PIPE_X - EFF_START
        base(
            "rectangle", EFF_START, pipe_y, w, PIPE_H,
            strokeColor="transparent", backgroundColor="#fff4e6", fillStyle="solid", strokeWidth=0, opacity=80,
        )
        add_line([(EFF_START, pipe_y), (PIPE_X, pipe_y)], color="#e8590c", width=2, style="dashed")
        add_line([(EFF_START, pipe_y + PIPE_H), (PIPE_X, pipe_y + PIPE_H)], color="#e8590c", width=2, style="dashed")
    if show_end_ext:
        w = EFF_END - PIPE_END
        base(
            "rectangle", PIPE_END, pipe_y, w, PIPE_H,
            strokeColor="transparent", backgroundColor="#fff4e6", fillStyle="solid", strokeWidth=0, opacity=80,
        )
        add_line([(PIPE_END, pipe_y), (EFF_END, pipe_y)], color="#e8590c", width=2, style="dashed")
        add_line([(PIPE_END, pipe_y + PIPE_H), (EFF_END, pipe_y + PIPE_H)], color="#e8590c", width=2, style="dashed")

    mid_y = pipe_y + PIPE_H / 2
    add_line([(EFF_START if show_mouth_ext else PIPE_X, mid_y), (EFF_END if show_end_ext else PIPE_END, mid_y)],
             color="#ced4da", width=1, style="dotted")
    # Top and bottom walls (open ends)
    add_line([(PIPE_X, pipe_y), (PIPE_END, pipe_y)], color="#343a40", width=3)
    add_line([(PIPE_X, pipe_y + PIPE_H), (PIPE_END, pipe_y + PIPE_H)], color="#343a40", width=3)


def draw_hole(cx, y, stroke="#1971c2", bg="#d0ebff", diam=HOLE_D):
    base(
        "ellipse", cx - diam / 2, y - diam / 2, diam, diam,
        strokeColor=stroke, backgroundColor=bg, fillStyle="solid", strokeWidth=2,
    )


# =====================================================================
# PANEL 1: Scaled Hole Map (all 6 tone holes + octave hole + end corr)
# =====================================================================
y1 = ROW_YS[0]
add_text(30, y1 + 14, "1. Scaled hole map\nAll 6 tone holes +\noctave vent", size=15, color="#1e1e1e")
draw_open_pipe(y1, show_mouth_ext=True, show_end_ext=True)

# Draw all 6 tone holes on top wall with clean non-overlapping labels
# Note: F5 (201.7) and E5 (212.7) are only 28.6px apart -> offset F5 left and E5 right
label_offsets = {
    "B5": (-10, -44),
    "A5": (0, -44),
    "G5": (0, -44),
    "F5": (-26, -44),
    "E5": (24, -44),
    "D5": (0, -44),
}
for name, mm, _ in HOLES:
    hx = mm_x(mm)
    draw_hole(hx, y1, stroke="#1971c2", bg="#d0ebff")
    dx, dy = label_offsets[name]
    lx = hx + dx
    ly = y1 + dy
    add_line([(hx, y1 - HOLE_D / 2 - 2), (lx, ly + 30)], color="#74c0fc", width=1)
    add_text(lx, ly, f"{name}\n{mm:.0f}mm", size=12, color="#1864ab", align="center")

# Octave hole on bottom wall (like a recorder thumb hole, at 133.9 mm)
draw_hole(OCT_X, y1 + PIPE_H, stroke="#e03131", bg="#ffc9c9", diam=11)
add_line([(OCT_X, y1 + PIPE_H + 8), (OCT_X + 18, y1 + PIPE_H + 28)], color="#e03131", width=1)
add_text(OCT_X + 22, y1 + PIPE_H + 24, "octave vent: 133.9 mm (45.6%, -12.9 mm from L/2)", size=12, color="#c92a2a", align="left")

# End correction labels below row 1
add_text((EFF_START + PIPE_X) / 2, y1 + PIPE_H + 10, "ΔL mouth\n30.0 mm", size=12, color="#d9480f", align="center")
add_text(EFF_END + 6, y1 + PIPE_H + 10, "ΔL end 4.3 mm", size=12, color="#d9480f", align="left")

add_badge(
    BADGE_X, y1 + 8, 195, 66,
    "Logarithmic spacing\n43.6% to 83.1% of bore\nOctave sits near B5/A5",
    stroke="#1971c2", bg="#e7f5ff", text_color="#1864ab", size=13,
)

# =====================================================================
# PANEL 2: Open Tone-Hole Leakage (G5 example, ΔL_hole = 16.7 mm)
# =====================================================================
y2 = ROW_YS[1]
mid2 = y2 + PIPE_H / 2
add_text(30, y2 + 14, "2. Tone-hole leakage\nPlaying G5 (784 Hz)\nholes 4–1 open", size=15, color="#1e1e1e")
draw_open_pipe(y2, show_mouth_ext=True, show_end_ext=False)

g5_mm = 172.1
g5_dl = 16.7
g5_hole_x = mm_x(g5_mm)
g5_node_x = mm_x(g5_mm + g5_dl)   # acoustic pressure node leaks 16.7 mm past hole!

# Highlight leakage zone ΔL_hole
base(
    "rectangle", g5_hole_x, y2 + 2, g5_node_x - g5_hole_x, PIPE_H - 4,
    strokeColor="transparent", backgroundColor="#d0ebff", fillStyle="solid", strokeWidth=0, opacity=65,
)

# Standing wave for G5 from EFF_START to g5_node_x
add_wave(EFF_START, g5_node_x, mid2, AMP, lambda t: math.sin(math.pi * t), color="#1971c2")

# Node dot at g5_node_x
base("ellipse", g5_node_x - 5, mid2 - 5, 10, 10, strokeColor="#1971c2", backgroundColor="#1971c2", fillStyle="solid", strokeWidth=1)

# Draw holes: B5, A5 closed (dark filled); G5, F5, E5, D5 open (blue)
for name, mm, _ in HOLES:
    hx = mm_x(mm)
    if mm < g5_mm:
        draw_hole(hx, y2, stroke="#343a40", bg="#495057")
    else:
        draw_hole(hx, y2, stroke="#1971c2", bg="#ffffff")

# Annotations for G5 hole vs leaked pressure node
add_text(mm_x(138.4), y2 - 26, "closed", size=12, color="#495057", align="center")
add_text(mm_x(212.7), y2 - 26, "open tone holes", size=12, color="#1864ab", align="center")

# Bracket/arrow showing ΔL_hole = 16.7 mm past G5 hole
add_line([(g5_hole_x, y2 + PIPE_H + 14), (g5_node_x, y2 + PIPE_H + 14)], color="#1864ab", width=2, start_arrow="arrow", end_arrow="arrow")
add_text((g5_hole_x + g5_node_x) / 2, y2 + PIPE_H + 22, "ΔL hole = 16.7 mm (wave leaks past hole)", size=12, color="#1864ab", align="center")

add_badge(
    BADGE_X, y2 + 8, 195, 66,
    "Finite hole inertia\nNode sits past hole ->\ndrill hole upstream",
    stroke="#1971c2", bg="#e7f5ff", text_color="#1864ab", size=13,
)

# =====================================================================
# PANEL 3: Open-Hole Lattice Cutoff (f_c ~ 2100 Hz)
# =====================================================================
y3 = ROW_YS[2]
mid3 = y3 + PIPE_H / 2
add_text(30, y3 + 14, "3. Lattice cutoff\nf_c ≈ 2100 Hz\nPitch vs. timbre", size=15, color="#1e1e1e")
draw_open_pipe(y3, show_mouth_ext=False, show_end_ext=False)

# Low-frequency wave (f < f_c): reflects at first open hole (G5)
add_wave(PIPE_X, g5_node_x, mid3 - 14, 15, lambda t: math.sin(2 * math.pi * t), color="#1971c2", mirror=False, width=3)
add_line([(g5_node_x - 8, mid3 - 14), (g5_hole_x - 36, mid3 - 14)], color="#1971c2", width=2, end_arrow="arrow")

# High-frequency wave (f > f_c): passes through open-hole lattice to foot
add_wave(PIPE_X, PIPE_END + 10, mid3 + 18, 12, lambda t: math.sin(10 * math.pi * t), color="#7950f2", mirror=False, width=2)
add_line([(PIPE_END + 10, mid3 + 18), (PIPE_END + 36, mid3 + 18)], color="#7950f2", width=2, end_arrow="arrow")

# Draw holes: B5, A5 closed; G5..D5 open
for name, mm, _ in HOLES:
    hx = mm_x(mm)
    if mm < g5_mm:
        draw_hole(hx, y3, stroke="#343a40", bg="#495057")
    else:
        draw_hole(hx, y3, stroke="#1971c2", bg="#ffffff")

add_text(mm_x(80), y3 - 24, "f < 2100 Hz: reflects at first open hole (sets pitch)", size=12, color="#1864ab", align="left")
add_text(mm_x(80), y3 + PIPE_H + 12, "f > 2100 Hz: propagates past open holes & radiates from foot (shapes timbre)", size=12, color="#5f3dc4", align="left")

add_badge(
    BADGE_X, y3 + 8, 195, 66,
    "High-pass lattice\nSmall holes -> darker\nLarge holes -> brighter",
    stroke="#7950f2", bg="#f3f0ff", text_color="#5f3dc4", size=13,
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
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "open-pipe-holes.excalidraw")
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

checkable = [
    e for e in elements
    if (e["type"] == "text" and not e.get("containerId"))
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
