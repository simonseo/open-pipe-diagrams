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


def add_text(x, y, s, size=16, color="#1e1e1e", align="left", font_family=2):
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


def add_badge(x, y, w, h, label, stroke="#1e1e1e", bg="#f8f9fa", text_color="#1e1e1e", size=15):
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
    """Create a line/arrow with points[0] == [0, 0] as required by Excalidraw."""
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


def add_wave(x_start, x_end, mid_y, amp, fn, color="#1971c2", n=90):
    """Draw standing-wave pressure envelope (+fn solid, -fn dashed)."""
    width = x_end - x_start
    pts_pos = []
    pts_neg = []
    for i in range(n + 1):
        t = i / n
        x = x_start + t * width
        dy = amp * fn(t)
        pts_pos.append((x, mid_y - dy))
        pts_neg.append((x, mid_y + dy))
    # Dashed mirror envelope first, solid primary wave on top
    add_line(pts_neg, color=color, width=2, style="dashed", opacity=55)
    add_line(pts_pos, color=color, width=3, style="solid", opacity=100)


# Layout constants (aligned backbone across all 3 rows)
PIPE_X = 260
PIPE_W = 540
PIPE_END = PIPE_X + PIPE_W        # 800
CENTER_X = PIPE_X + PIPE_W / 2    # 530 (physical L/2)
PIPE_H = 88
AMP = 34
HOLE_D = 16
BADGE_X = PIPE_END + 55           # 855 (35px past right end-correction)

ROW_YS = [110, 270, 445]          # top y of each pipe

# Top reference labels
add_text(PIPE_X, 42, "mouth end", size=14, color="#495057", align="center")
add_text(CENTER_X, 42, "L/2 (physical center)", size=14, color="#495057", align="center")
add_text(PIPE_END, 42, "open end", size=14, color="#495057", align="center")

# Vertical dashed reference line at physical center L/2
add_line(
    [(CENTER_X, 68), (CENTER_X, ROW_YS[2] + PIPE_H + 34)],
    color="#868e96",
    width=1,
    style="dashed",
    opacity=80,
)

# Subtle open-end vertical guides at 0 and L
for gx in (PIPE_X, PIPE_END):
    add_line(
        [(gx, 68), (gx, ROW_YS[2] + PIPE_H + 14)],
        color="#ced4da",
        width=1,
        style="dotted",
        opacity=80,
    )


def draw_open_pipe(pipe_y, ext_left=0, ext_right=0):
    """Draw an open-ended pipe (top and bottom walls only, no end caps)."""
    # Interior fill (no stroke)
    base(
        "rectangle", PIPE_X, pipe_y, PIPE_W, PIPE_H,
        strokeColor="transparent",
        backgroundColor="#f1f3f5",
        fillStyle="solid",
        strokeWidth=0,
    )
    # Dashed acoustic end-correction extensions (if any)
    if ext_left > 0:
        base(
            "rectangle", PIPE_X - ext_left, pipe_y, ext_left, PIPE_H,
            strokeColor="transparent",
            backgroundColor="#fff4e6",
            fillStyle="solid",
            strokeWidth=0,
            opacity=75,
        )
        add_line([(PIPE_X - ext_left, pipe_y), (PIPE_X, pipe_y)], color="#e8590c", width=2, style="dashed")
        add_line([(PIPE_X - ext_left, pipe_y + PIPE_H), (PIPE_X, pipe_y + PIPE_H)], color="#e8590c", width=2, style="dashed")
    if ext_right > 0:
        base(
            "rectangle", PIPE_END, pipe_y, ext_right, PIPE_H,
            strokeColor="transparent",
            backgroundColor="#fff4e6",
            fillStyle="solid",
            strokeWidth=0,
            opacity=75,
        )
        add_line([(PIPE_END, pipe_y), (PIPE_END + ext_right, pipe_y)], color="#e8590c", width=2, style="dashed")
        add_line([(PIPE_END, pipe_y + PIPE_H), (PIPE_END + ext_right, pipe_y + PIPE_H)], color="#e8590c", width=2, style="dashed")

    # Center axis (P = 0 baseline)
    mid_y = pipe_y + PIPE_H / 2
    add_line(
        [(PIPE_X - ext_left, mid_y), (PIPE_END + ext_right, mid_y)],
        color="#adb5bd",
        width=1,
        style="dotted",
    )
    # Top & bottom solid walls (open at both ends!)
    add_line([(PIPE_X, pipe_y), (PIPE_END, pipe_y)], color="#343a40", width=3)
    add_line([(PIPE_X, pipe_y + PIPE_H), (PIPE_END, pipe_y + PIPE_H)], color="#343a40", width=3)


def draw_hole(cx, pipe_y, stroke="#e03131", bg="#ffc9c9"):
    base(
        "ellipse",
        cx - HOLE_D / 2,
        pipe_y - HOLE_D / 2,
        HOLE_D,
        HOLE_D,
        strokeColor=stroke,
        backgroundColor=bg,
        fillStyle="solid",
        strokeWidth=2,
    )


def draw_node_dot(cx, mid_y, color="#2f9e44"):
    r = 5
    base(
        "ellipse", cx - r, mid_y - r, r * 2, r * 2,
        strokeColor=color, backgroundColor=color, fillStyle="solid", strokeWidth=1,
    )


# --- Row 1: Ideal open pipe, 1st harmonic (fundamental) ---
y1 = ROW_YS[0]
mid1 = y1 + PIPE_H / 2
add_text(30, y1 + 16, "Ideal open pipe\n1st harmonic", size=16, color="#1e1e1e")
draw_open_pipe(y1)
add_wave(PIPE_X, PIPE_END, mid1, AMP, lambda t: math.sin(math.pi * t), color="#e03131")
draw_hole(CENTER_X, y1, stroke="#e03131", bg="#ffc9c9")
add_text(CENTER_X + 14, y1 - 26, "octave hole (at P max)", size=13, color="#e03131")
add_badge(
    BADGE_X, y1 + 14, 175, 60,
    "Fundamental killed\nhole vents peak",
    stroke="#e03131", bg="#fff5f5", text_color="#c92a2a", size=14,
)

# --- Row 2: Ideal open pipe, 2nd harmonic (octave) ---
y2 = ROW_YS[1]
mid2 = y2 + PIPE_H / 2
add_text(30, y2 + 16, "Ideal open pipe\n2nd harmonic", size=16, color="#1e1e1e")
draw_open_pipe(y2)
add_wave(PIPE_X, PIPE_END, mid2, AMP, lambda t: math.sin(2 * math.pi * t), color="#1971c2")
draw_node_dot(CENTER_X, mid2, color="#2f9e44")
draw_hole(CENTER_X, y2, stroke="#2f9e44", bg="#d3f9d8")
add_text(CENTER_X + 14, y2 - 26, "octave hole (at P = 0)", size=13, color="#2f9e44")
add_badge(
    BADGE_X, y2 + 14, 175, 60,
    "Octave rings cleanly\nhole matches node",
    stroke="#2f9e44", bg="#ebfbee", text_color="#2b8a3e", size=14,
)

# --- Row 3: Real open-pipe instrument (end corrections shift node toward mouth end) ---
y3 = ROW_YS[2]
mid3 = y3 + PIPE_H / 2
EXT_L = 74   # larger end correction at embouchure / labium
EXT_R = 20   # smaller end correction at open foot
EFF_START = PIPE_X - EXT_L          # 186
EFF_END = PIPE_END + EXT_R          # 820
ACOUSTIC_MID = (EFF_START + EFF_END) / 2  # 503 (27px left of physical L/2 = 530)

add_text(30, y3 + 16, "Real open pipe\n2nd harmonic", size=16, color="#1e1e1e")
draw_open_pipe(y3, ext_left=EXT_L, ext_right=EXT_R)
add_wave(EFF_START, EFF_END, mid3, AMP, lambda t: math.sin(2 * math.pi * t), color="#1971c2")
draw_node_dot(ACOUSTIC_MID, mid3, color="#e8590c")
draw_hole(ACOUSTIC_MID, y3, stroke="#e8590c", bg="#ffe8cc")

# Shift indicator arrow from physical L/2 to acoustic midpoint
add_line(
    [(CENTER_X, y3 - 26), (ACOUSTIC_MID, y3 - 26)],
    color="#e8590c", width=2, end_arrow="arrow",
)
add_text(ACOUSTIC_MID - 8, y3 - 36, "shifted toward mouth", size=13, color="#d9480f", align="right")

# End-correction labels underneath row 3
add_text(EFF_START + EXT_L / 2, y3 + PIPE_H + 10, "ΔL mouth", size=13, color="#d9480f", align="center")
add_text(PIPE_END + EXT_R / 2, y3 + PIPE_H + 10, "ΔL end", size=13, color="#d9480f", align="center")
add_text(ACOUSTIC_MID, y3 + PIPE_H + 10, "acoustic center", size=13, color="#d9480f", align="center")

add_badge(
    BADGE_X, y3 + 14, 175, 60,
    "Hole is off-center\nfollows acoustic L/2",
    stroke="#e8590c", bg="#fff4e6", text_color="#d9480f", size=14,
)

doc = {
    "type": "excalidraw",
    "version": 2,
    "source": "https://excalidraw.com",
    "elements": els,
    "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None},
    "files": {},
}

import os
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "octave-hole.excalidraw")
with open(out, "w") as f:
    json.dump(doc, f, indent=2)

# --- Validation ---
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
        assert e["points"][0] == [0, 0], f"line {e['id']} does not start at [0,0]: {e['points'][0]}"

# Overlap check: standalone text vs standalone text, and standalone text vs all rectangles/ellipses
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
        # Allow intentional hole/node ellipses overlapping pipe rectangles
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
