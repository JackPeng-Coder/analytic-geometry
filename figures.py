# -*- coding: utf-8 -*-
"""Generate clean SVG figures for the handbook."""
from __future__ import annotations

import math
from pathlib import Path

OUT = Path(__file__).resolve().parent / "src" / "figs"
OUT.mkdir(parents=True, exist_ok=True)

STYLE = """
<style>
  .bg { fill: #ffffff; }
  text { font-family: "Noto Serif SC","SimSun",serif; fill: #1f2933; font-size: 18px; }
  .math { font-family: "Cambria Math","Times New Roman",serif; font-style: italic; }
  .small { font-size: 14px; fill: #6b6258; }
  .tiny { font-size: 12px; fill: #6b6258; }
  .axis { stroke: #8a8177; stroke-width: 1.1; fill: none; }
  .curve { stroke: #1f5f6b; stroke-width: 2.3; fill: none; }
  .accent { stroke: #9a3b2e; stroke-width: 2.0; fill: none; }
  .thin { stroke: #9a8f7f; stroke-width: 1.0; fill: none; }
  .dash { stroke: #9a8f7f; stroke-width: 1.0; fill: none; stroke-dasharray: 5 5; }
  .dot { fill: #9a3b2e; }
  .dot2 { fill: #1f5f6b; }
  .incircle { stroke: #b8892f; stroke-width: 1.8; fill: none; }
  .labelbox { fill: #fffdf9; opacity: 0.86; }
  .label { paint-order: stroke; stroke: #fffdf9; stroke-width: 4px; stroke-linejoin: round; }
</style>
"""


def svg(body: str, w: int = 800, h: int = 420, viewbox: str | None = None) -> str:
    vb = viewbox or f"0 0 {w} {h}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" '
        f'width="{w}" height="{h}">{STYLE}<rect class="bg" x="0" y="0" width="800" height="420"/>'
        f"{body}</svg>"
    )


def axes(x0, y0, x1, y1, label_x=True, label_y=True):
    b = []
    b.append(f'<line class="axis" x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" marker-end="url(#arrow)"/>')
    b.append(f'<line class="axis" x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" marker-end="url(#arrow)"/>')
    if label_x:
        b.append(f'<text class="math small" x="{x1-12}" y="{y0+22}">x</text>')
    if label_y:
        b.append(f'<text class="math small" x="{x0-22}" y="{y1+12}">y</text>')
    b.append(f'<text class="small" x="{x0-10}" y="{y0+20}">O</text>')
    return "".join(b)


def marker_defs():
    return (
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" '
        'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        '<path d="M 0 0 L 10 5 L 0 10 z" fill="#8a8177"/></marker>'
        '<marker id="arrowT" viewBox="0 0 10 10" refX="8" refY="5" '
        'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        '<path d="M 0 0 L 10 5 L 0 10 z" fill="#1f5f6b"/></marker></defs>'
    )


def dot(x, y, cls="dot", r=4):
    return f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r}"/>'


def txt(x, y, s, anchor="middle", cls="math", size=None):
    extra = f' font-size="{size}"' if size else ""
    return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}"{extra}>{s}</text>'


def line(x1, y1, x2, y2, cls="thin"):
    return f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'


def right_angle(ax, ay, bx, by, cx, cy, size=12):
    """Right-angle square at A, between rays AB and AC."""
    ux, uy = bx - ax, by - ay
    vx, vy = cx - ax, cy - ay
    lu, lv = math.hypot(ux, uy) or 1, math.hypot(vx, vy) or 1
    ux, uy = ux / lu * size, uy / lu * size
    vx, vy = vx / lv * size, vy / lv * size
    return (
        f'<path class="thin" d="M {ax+ux:.1f} {ay+uy:.1f} '
        f'L {ax+ux+vx:.1f} {ay+uy+vy:.1f} '
        f'L {ax+vx:.1f} {ay+vy:.1f}"/>'
    )


def circle(cx, cy, r, cls="curve"):
    return f'<circle class="{cls}" cx="{cx}" cy="{cy}" r="{r}"/>'


def path(d, cls="curve"):
    return f'<path class="{cls}" d="{d}"/>'


def arc(cx, cy, r, a0, a1, cls="thin"):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy - r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy - r * math.sin(math.radians(a1))
    large = 1 if abs(a1 - a0) > 180 else 0
    sweep = 0 if a1 > a0 else 1
    return f'<path class="{cls}" d="M {x0:.1f} {y0:.1f} A {r} {r} 0 {large} {sweep} {x1:.1f} {y1:.1f}"/>'


def save(name, body, w=800, h=420, viewbox=None):
    (OUT / name).write_text(svg(body, w, h, viewbox), encoding="utf-8")
    print("wrote", name)


# ---------------------------------------------------------------- fig 1-1
def fig1_1():
    b = [marker_defs()]
    panels = [
        (0, "α 为锐角", "k > 0", 35),
        (270, "α 为钝角", "k &lt; 0", 140),
        (540, "α = 90°", "k 不存在", 90),
    ]
    for ox, title, sub, ang in panels:
        cx, cy = ox + 115, 300
        b.append(axes(cx, cy, cx + 135, cy - 170, label_x=False, label_y=False))
        a = math.radians(ang)
        if ang == 90:
            b.append(line(cx, cy, cx, cy - 150, "accent"))
            b.append(txt(cx + 18, cy - 78, "α", "middle", "math"))
            b.append(path(f"M {cx+14} {cy} L {cx+14} {cy-14} L {cx} {cy-14}", "thin"))
        else:
            ex, ey = cx + 140 * math.cos(a), cy - 140 * math.sin(a)
            b.append(line(cx, cy, ex, ey, "accent"))
            b.append(line(cx, cy, cx + 80, cy, "dash"))
            b.append(txt(cx + 52, cy - 16, "α", "middle", "math"))
            b.append(arc(cx, cy, 46, 0, ang, "thin"))
        b.append(txt(ox + 145, 360, title, "middle", "small"))
        b.append(txt(ox + 145, 384, sub, "middle", "small"))
    save("fig1-1.svg", "".join(b), 800, 330, "0 90 800 330")


# ---------------------------------------------------------------- fig 1-2
def fig1_2():
    b = [marker_defs()]
    b.append(axes(150, 330, 700, 60))
    # line x + y = 5 in math coords, mapped: x=150+60*X, y=330-60*Y
    def P(X, Y):
        return 150 + 60 * X, 330 - 60 * Y
    x1, y1 = P(0.5, 4.5)
    x2, y2 = P(4.5, 0.5)
    b.append(line(x1, y1, x2, y2, "accent"))
    b.append(txt(x1 + 8, y1 - 10, "l", "start", "math"))
    # P=(3.6,3.8); reflection in x+y=5 is P'=(1.2,1.4); H=(2.4,2.6)
    px, py = P(3.6, 3.8)
    hx, hy = P(2.4, 2.6)
    qx, qy = P(1.2, 1.4)
    b.append(dot(px, py))
    b.append(txt(px + 12, py - 12, "P", "start", "math"))
    b.append(dot(hx, hy, "dot2"))
    b.append(txt(hx - 12, hy + 22, "H", "end", "math"))
    b.append(dot(qx, qy, "dot"))
    b.append(txt(qx - 12, qy + 24, "P′", "end", "math"))
    b.append(line(px, py, qx, qy, "dash"))
    # right angle at H, aligned with the slope +1 line
    ux, uy = 12 / math.sqrt(2), 12 / math.sqrt(2)
    vx, vy = 12 / math.sqrt(2), -12 / math.sqrt(2)
    b.append(path(
        f"M {hx+ux:.1f} {hy+uy:.1f} "
        f"L {hx+ux+vx:.1f} {hy+uy+vy:.1f} "
        f"L {hx+vx:.1f} {hy+vy:.1f}", "thin"))
    b.append(txt(hx + 22, hy - 24, "垂直平分", "start", "tiny label"))
    save("fig1-2.svg", "".join(b), 660, 325, "100 35 660 325")


# ---------------------------------------------------------------- fig 2-1
def fig2_1():
    b = [marker_defs()]
    panels = [
        (0, "相离", "d > r"),
        (270, "相切", "d = r"),
        (540, "相交", "d &lt; r"),
    ]
    for ox, title, sub in panels:
        cx, cy = ox + 130, 235
        r = 78
        b.append(circle(cx, cy, r))
        b.append(dot(cx, cy, "dot2", 3))
        b.append(txt(cx - 14, cy + 20, "O", "end", "small"))
        # line
        if title == "相离":
            yy = cy - r - 38
            b.append(line(cx - 110, yy, cx + 110, yy, "accent"))
            b.append(line(cx, cy, cx, yy, "dash"))
            b.append(txt(cx + 8, (cy + yy) / 2, "d", "start", "math label"))
        elif title == "相切":
            yy = cy - r
            b.append(line(cx - 110, yy, cx + 110, yy, "accent"))
            b.append(line(cx, cy, cx, yy, "dash"))
            b.append(txt(cx + 8, (cy + yy) / 2 + 4, "d", "start", "math label"))
        else:
            yy = cy - 40
            b.append(line(cx - 120, yy, cx + 120, yy, "accent"))
            b.append(line(cx, cy, cx, yy, "dash"))
            b.append(txt(cx + 8, (cy + yy) / 2 + 4, "d", "start", "math label"))
        b.append(txt(ox + 130, 370, title, "middle", "small"))
        b.append(txt(ox + 130, 394, sub, "middle", "small"))
    save("fig2-1.svg", "".join(b), 800, 320, "0 100 800 320")


# ---------------------------------------------------------------- fig 2-2
def fig2_2():
    b = [marker_defs()]
    cx, cy, r = 380, 250, 135
    b.append(circle(cx, cy, r))
    b.append(dot(cx, cy, "dot2", 3))
    b.append(txt(cx + 12, cy - 10, "O", "start", "small label"))
    # chord
    half = math.sqrt(r * r - 95 * 95)
    ax, ay = cx - half, cy + 95
    bx, by = cx + half, cy + 95
    b.append(line(ax, ay, bx, by, "accent"))
    b.append(dot(ax, ay))
    b.append(txt(ax - 8, ay + 24, "A", "end", "math"))
    b.append(dot(bx, by))
    b.append(txt(bx + 8, by + 24, "B", "start", "math"))
    mx, my = (ax + bx) / 2, (ay + by) / 2
    b.append(dot(mx, my, "dot2", 3))
    b.append(txt(mx + 12, my + 24, "M", "start", "small label"))
    b.append(line(cx, cy, mx, my, "dash"))
    b.append(line(cx, cy, ax, ay, "thin"))
    b.append(txt(cx - 12, (cy + my) / 2, "d", "end", "math label"))
    b.append(txt((cx + ax) / 2 - 8, (cy + ay) / 2, "r", "middle", "math label"))
    b.append(path(f"M {mx+14} {my} L {mx+14} {my-14} L {mx} {my-14}", "thin"))
    save("fig2-2.svg", "".join(b), 400, 300, "180 100 400 300")


# ---------------------------------------------------------------- fig 2-3
def fig2_3():
    b = [marker_defs()]
    cx, cy, r = 300, 270, 100
    px, py = 610, 270
    b.append(circle(cx, cy, r))
    b.append(dot(cx, cy, "dot2", 3))
    b.append(txt(cx - 10, cy + 22, "C", "end", "small"))
    b.append(dot(px, py))
    b.append(txt(px + 12, py + 6, "P", "start", "math"))
    b.append(line(cx, cy, px, py, "dash"))
    # tangent points
    d = px - cx
    a = r * r / d
    h = math.sqrt(r * r - a * a)
    ax, ay = cx + a, cy - h
    bx, by = cx + a, cy + h
    b.append(line(px, py, ax, ay, "accent"))
    b.append(line(px, py, bx, by, "accent"))
    b.append(dot(ax, ay))
    b.append(txt(ax + 8, ay - 8, "A", "start", "math"))
    b.append(dot(bx, by))
    b.append(txt(bx + 8, by + 18, "B", "start", "math"))
    b.append(line(ax, ay, bx, by, "thin"))
    b.append(line(cx, cy, ax, ay, "thin"))
    b.append(line(cx, cy, bx, by, "thin"))
    b.append(right_angle(ax, ay, cx, cy, px, py))
    b.append(right_angle(bx, by, cx, cy, px, py))
    b.append(txt((px + ax) / 2 + 6, (py + ay) / 2 - 8, "切线长", "start", "tiny label"))
    b.append(txt((ax + bx) / 2 + 10, (ay + by) / 2 + 34, "切点弦", "start", "tiny label"))
    save("fig2-3.svg", "".join(b), 520, 260, "140 140 520 260")


# ---------------------------------------------------------------- fig 2-4
def fig2_4():
    b = [marker_defs()]
    # (center1, center2, y, label) with r1=40, r2=26
    panels = [
        (60, 160, 100, "外离"),
        (300, 366, 100, "外切"),
        (540, 590, 100, "相交"),
        (180, 194, 260, "内切"),
        (480, 486, 260, "内含"),
    ]
    r1, r2 = 40, 26
    for c1x, c2x, cy, name in panels:
        b.append(circle(c1x, cy, r1))
        b.append(circle(c2x, cy, r2))
        b.append(dot(c1x, cy, "dot2", 2.5))
        b.append(dot(c2x, cy, "dot2", 2.5))
        if name in ("外切", "内切"):
            b.append(dot(c1x + r1, cy, "dot2", 2.5))
        b.append(txt((c1x + c2x) / 2, cy + 60, name, "middle", "small"))
    save("fig2-4.svg", "".join(b), 800, 320, "0 30 800 320")


# ---------------------------------------------------------------- fig 2-5
def fig2_5():
    b = [marker_defs()]
    # coordinate system with origin at (300,220)
    b.append('<line class="axis" x1="100" y1="220" x2="770" y2="220" marker-end="url(#arrow)"/>')
    b.append('<line class="axis" x1="300" y1="380" x2="300" y2="50" marker-end="url(#arrow)"/>')
    b.append(txt(756, 242, "x", "end", "math small"))
    b.append(txt(278, 64, "y", "end", "math small"))
    b.append(txt(286, 242, "O", "end", "small label"))

    def P(X, Y):
        return 300 + 70 * X, 220 - 70 * Y

    # A(-2,0), B(2,0), lambda=2 -> center (10/3,0), radius 8/3
    ax, ay = P(-2, 0)
    bx, by = P(2, 0)
    cx, cy = P(10 / 3, 0)
    r = 8 / 3 * 70
    b.append(circle(cx, cy, r))
    b.append(dot(ax, ay))
    b.append(txt(ax, ay + 30, "A", "middle", "math label"))
    b.append(dot(bx, by))
    b.append(txt(bx, by + 30, "B", "middle", "math label"))
    b.append(dot(cx, cy, "dot2", 3))
    b.append(txt(cx + 4, cy + 30, "C", "middle", "small label"))
    # sample P on circle at 120 degrees
    ang = math.radians(120)
    px, py = cx + r * math.cos(ang), cy - r * math.sin(ang)
    b.append(dot(px, py))
    b.append(txt(px - 10, py - 12, "P", "end", "math label"))
    b.append(line(px, py, ax, ay, "accent"))
    b.append(line(px, py, bx, by, "accent"))
    b.append(txt(120, 75, "PA : PB = 2", "start", "small"))
    save("fig2-5.svg", "".join(b))


# ---------------------------------------------------------------- fig 3-1
def fig3_1():
    b = [marker_defs()]
    cx, cy, rx, ry = 400, 225, 235, 145
    c = math.sqrt(rx * rx - ry * ry)
    f1x, f2x = cx - c, cx + c
    b.append(f'<ellipse class="curve" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>')
    b.append(line(cx - 270, cy, cx + 270, cy, "dash"))
    b.append(line(cx, cy - 180, cx, cy + 180, "dash"))
    b.append(dot(f1x, cy, "dot2", 4))
    b.append(dot(f2x, cy, "dot2", 4))
    b.append(txt(f1x, cy + 26, "F₁", "middle", "math"))
    b.append(txt(f2x, cy + 26, "F₂", "middle", "math"))
    ang = math.radians(55)
    px, py = cx + rx * math.cos(ang), cy - ry * math.sin(ang)
    b.append(dot(px, py))
    b.append(txt(px + 10, py - 12, "P", "start", "math"))
    b.append(line(px, py, f1x, cy, "accent"))
    b.append(line(px, py, f2x, cy, "accent"))
    b.append(txt((px + f1x) / 2 - 10, (py + cy) / 2, "r₁", "end", "math label"))
    b.append(txt((px + f2x) / 2 + 10, (py + cy) / 2, "r₂", "start", "math label"))
    b.append(txt(400, 398, "|PF₁| + |PF₂| = 2a", "middle", "small"))
    save("fig3-1.svg", "".join(b), 520, 340, "140 70 520 340")


# ---------------------------------------------------------------- fig 3-2
def fig3_2():
    b = [marker_defs()]
    cx, cy, rx, ry = 400, 225, 235, 145
    c = math.sqrt(rx * rx - ry * ry)
    b.append(f'<ellipse class="curve" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>')
    b.append(line(cx - 270, cy, cx + 270, cy, "dash"))
    b.append(line(cx, cy - 180, cx, cy + 180, "dash"))
    b.append(dot(cx - rx, cy, "dot2", 3))
    b.append(dot(cx + rx, cy, "dot2", 3))
    b.append(dot(cx, cy - ry, "dot2", 3))
    b.append(dot(cx, cy + ry, "dot2", 3))
    b.append(dot(cx - c, cy, "dot", 3))
    b.append(dot(cx + c, cy, "dot", 3))
    b.append(txt(cx - rx - 10, cy + 30, "A₁", "end", "math label"))
    b.append(txt(cx + rx + 10, cy + 30, "A₂", "start", "math label"))
    b.append(txt(cx - 14, cy - ry - 10, "B₁", "end", "math label"))
    b.append(txt(cx - 14, cy + ry + 24, "B₂", "end", "math label"))
    b.append(txt(cx - c, cy + 30, "F₁", "middle", "math label"))
    b.append(txt(cx + c, cy + 30, "F₂", "middle", "math label"))
    b.append(txt(cx - 14, cy + 24, "O", "end", "small label"))
    b.append(line(cx, cy, cx + c, cy, "accent"))
    b.append(line(cx + c, cy, cx, cy - ry, "thin"))
    b.append(right_angle(cx, cy, cx, cy - ry, cx + c, cy, 10))
    b.append(txt(cx + c / 2, cy - 10, "c", "middle", "math label"))
    b.append(txt(cx - 16, (cy + cy - ry) / 2, "b", "end", "math label"))
    b.append(txt(cx + c / 2 + 8, cy - ry / 2 - 8, "a", "start", "math label"))
    save("fig3-2.svg", "".join(b), 520, 355, "140 50 520 355")


# ---------------------------------------------------------------- fig 3-3
def fig3_3():
    b = [marker_defs()]
    cx, cy, rx, ry = 400, 240, 235, 145
    c = math.sqrt(rx * rx - ry * ry)
    f1x, f2x = cx - c, cx + c
    b.append(f'<ellipse class="curve" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>')
    b.append(line(cx - 270, cy, cx + 270, cy, "dash"))
    ang = math.radians(62)
    px, py = cx + rx * math.cos(ang), cy - ry * math.sin(ang)
    b.append(f'<polygon points="{f1x},{cy} {f2x},{cy} {px},{py}" fill="#f3e6df" opacity="0.65" stroke="none"/>')
    b.append(line(f1x, cy, f2x, cy, "thin"))
    b.append(line(f1x, cy, px, py, "accent"))
    b.append(line(f2x, cy, px, py, "accent"))
    b.append(dot(f1x, cy, "dot", 3))
    b.append(dot(f2x, cy, "dot", 3))
    b.append(dot(px, py, "dot", 3))
    b.append(txt(f1x, cy + 26, "F₁", "middle", "math"))
    b.append(txt(f2x, cy + 26, "F₂", "middle", "math"))
    b.append(txt(px + 10, py - 12, "P", "start", "math"))
    b.append(txt((f1x + px) / 2 - 8, (cy + py) / 2, "r₁", "end", "math label"))
    b.append(txt((f2x + px) / 2 + 8, (cy + py) / 2, "r₂", "start", "math label"))
    b.append(txt(px - 4, py + 30, "θ", "middle", "math"))
    b.append(txt(400, 398, "|PF₁| + |PF₂| = 2a，  |F₁F₂| = 2c", "middle", "small"))
    save("fig3-4.svg", "".join(b), 520, 340, "140 70 520 340")


# ---------------------------------------------------------------- fig 3-4
def fig3_4():
    b = [marker_defs()]
    cx, cy, rx, ry = 400, 230, 235, 145
    c = math.sqrt(rx * rx - ry * ry)
    f1x, f2x = cx - c, cx + c
    b.append(f'<ellipse class="curve" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>')
    b.append(line(cx - 270, cy, cx + 270, cy, "dash"))
    b.append(dot(f1x, cy, "dot2", 3))
    b.append(dot(f2x, cy, "dot", 4))
    b.append(txt(f1x, cy + 26, "F₁", "middle", "math"))
    b.append(txt(f2x, cy + 26, "F₂", "middle", "math"))
    # chord through F2 with slope
    ang = math.radians(-62)
    dx, dy = math.cos(ang), -math.sin(ang)
    pts = []
    for s in (-1, 1):
        # solve intersection numerically
        lo, hi = 0, 300
        for _ in range(50):
            mid = (lo + hi) / 2
            x = f2x + s * mid * dx
            y = cy + s * mid * dy
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1:
                lo = mid
            else:
                hi = mid
        pts.append((f2x + s * lo * dx, cy + s * lo * dy))
    (ax, ay), (bx, by) = pts
    b.append(line(ax, ay, bx, by, "accent"))
    b.append(dot(ax, ay, "dot", 3))
    b.append(dot(bx, by, "dot", 3))
    b.append(txt(ax + 10, ay - 10, "A", "start", "math"))
    b.append(txt(bx + 10, by + 16, "B", "start", "math"))
    b.append(txt((ax + f2x) / 2 - 8, (ay + cy) / 2, "|AF₂|", "end", "tiny label"))
    b.append(txt(bx + 18, by - 20, "|BF₂|", "start", "tiny label"))
    save("fig3-3.svg", "".join(b), 520, 320, "140 70 520 320")


# ---------------------------------------------------------------- fig 4-1
def fig4_1():
    b = [marker_defs()]
    cx, cy, a, bb = 400, 220, 145, 100
    c = math.sqrt(a * a + bb * bb)
    # asymptotes
    b.append(line(cx - 300, cy - bb / a * 300, cx + 300, cy + bb / a * 300, "dash"))
    b.append(line(cx - 300, cy + bb / a * 300, cx + 300, cy - bb / a * 300, "dash"))
    # branches
    for sign in (-1, 1):
        pts = []
        for i in range(81):
            t = -2.4 + 4.8 * i / 80
            x = cx + sign * a * math.cosh(t)
            y = cy - bb * math.sinh(t)
            pts.append(f"{x:.1f},{y:.1f}")
        b.append(f'<polyline class="curve" points="{" ".join(pts)}"/>')
    b.append(line(cx, cy - 150, cx, cy + 150, "thin"))
    b.append(line(cx - 220, cy, cx + 220, cy, "thin"))
    b.append(dot(cx - a, cy, "dot2", 3))
    b.append(dot(cx + a, cy, "dot2", 3))
    b.append(dot(cx - c, cy, "dot", 3))
    b.append(dot(cx + c, cy, "dot", 3))
    b.append(txt(cx - a - 20, cy - 20, "A₁", "middle", "math label"))
    b.append(txt(cx + a + 20, cy - 20, "A₂", "middle", "math label"))
    b.append(txt(cx - c, cy + 46, "F₁", "middle", "math label"))
    b.append(txt(cx + c, cy + 46, "F₂", "middle", "math label"))
    b.append(txt(cx - 14, cy - 12, "O", "end", "small label"))
    b.append(txt(cx + 100, cy - 140, "y = ±(b/a)x", "start", "small label"))
    b.append(txt(cx + 225, cy + 20, "x", "start", "math small"))
    b.append(txt(cx - 20, cy - 145, "y", "end", "math small"))
    save("fig4-1.svg", "".join(b), 640, 330, "80 60 640 330")


# ---------------------------------------------------------------- fig 4-2
def fig4_2():
    b = [marker_defs()]
    cx, cy, a, bb = 400, 240, 120, 80
    c = math.sqrt(a * a + bb * bb)
    f1x, f2x = cx - c, cx + c
    # right branch
    pts = []
    for i in range(61):
        t = -1.8 + 3.6 * i / 60
        pts.append(f"{cx + a * math.cosh(t):.1f},{cy - bb * math.sinh(t):.1f}")
    b.append(f'<polyline class="curve" points="{" ".join(pts)}"/>')
    t = 1.4
    px, py = cx + a * math.cosh(t), cy - bb * math.sinh(t)
    b.append(f'<polygon points="{f1x},{cy} {f2x},{cy} {px},{py}" fill="#f3e6df" opacity="0.55" stroke="none"/>')
    b.append(line(f1x, cy, f2x, cy, "thin"))
    b.append(line(f1x, cy, px, py, "accent"))
    b.append(line(f2x, cy, px, py, "accent"))
    b.append(dot(f1x, cy, "dot", 3))
    b.append(dot(f2x, cy, "dot", 3))
    b.append(dot(px, py, "dot", 3))
    b.append(txt(f1x, cy + 26, "F₁", "middle", "math"))
    b.append(txt(f2x, cy + 30, "F₂", "middle", "math"))
    b.append(txt(px + 10, py - 10, "P", "start", "math label"))
    # incircle tangent at right vertex
    vx = cx + a
    r1 = math.hypot(px - f1x, py - cy)
    r2 = math.hypot(px - f2x, py - cy)
    yi = 2 * c * (cy - py) / (r1 + r2 + 2 * c)
    b.append(f'<circle class="incircle" cx="{vx}" cy="{cy - yi}" r="{yi}" fill="none"/>')
    b.append(dot(vx, cy, "dot2", 3))
    b.append(txt(vx, cy + 70, "A", "middle", "math label"))
    b.append(txt(vx + 8, cy - yi, "I", "start", "small label"))
    save("fig4-2.svg", "".join(b), 480, 300, "220 50 480 300")


# ---------------------------------------------------------------- fig 5-1
def fig5_1():
    b = [marker_defs()]
    vx, vy, p = 250, 240, 130
    b.append(line(vx - 40, vy, vx + 260, vy, "axis"))
    b.append(line(vx, vy + 170, vx, vy - 170, "axis"))
    b.append(line(vx - p / 2, vy - 170, vx - p / 2, vy + 170, "dash"))
    b.append(txt(vx - p / 2 - 8, vy - 150, "l", "end", "math"))
    pts = []
    for i in range(81):
        y = -150 + 300 * i / 80
        pts.append(f"{vx + y * y / (2 * p):.1f},{vy - y:.1f}")
    b.append(f'<polyline class="curve" points="{" ".join(pts)}"/>')
    b.append(dot(vx + p / 2, vy, "dot", 4))
    b.append(txt(vx + p / 2 + 10, vy + 28, "F", "start", "math label"))
    py = -118
    px = vx + py * py / (2 * p)
    b.append(dot(px, vy - py, "dot", 3))
    b.append(txt(px + 10, vy - py - 10, "P", "start", "math"))
    b.append(line(px, vy - py, vx + p / 2, vy, "accent"))
    b.append(line(px, vy - py, vx - p / 2, vy - py, "accent"))
    b.append(dot(vx - p / 2, vy - py, "dot2", 3))
    b.append(txt(vx - p / 2 - 8, vy - py + 20, "Q", "end", "math"))
    save("fig5-1.svg", "".join(b), 380, 355, "140 50 380 355")


# ---------------------------------------------------------------- fig 5-2
def fig5_2():
    b = [marker_defs()]
    panels = [
        (0, 0, "y² = 2px", "right"),
        (1, 0, "y² = -2px", "left"),
        (0, 1, "x² = 2py", "up"),
        (1, 1, "x² = -2py", "down"),
    ]
    for col, row, name, direction in panels:
        ox, oy = 20 + col * 390, 10 + row * 230
        cx, cy = ox + 190, oy + 115
        b.append(line(cx - 130, cy, cx + 130, cy, "axis"))
        b.append(line(cx, cy - 90, cx, cy + 90, "axis"))
        pts = []
        for i in range(51):
            t = -1 + 2 * i / 50
            if direction == "right":
                x, y = 80 * t * t, 80 * t
            elif direction == "left":
                x, y = -80 * t * t, 80 * t
            elif direction == "up":
                x, y = 80 * t, 80 * t * t
            else:
                x, y = 80 * t, -80 * t * t
            pts.append(f"{cx + x:.1f},{cy - y:.1f}")
        b.append(f'<polyline class="curve" points="{" ".join(pts)}"/>')
        if direction in ("right", "left"):
            fx = cx + (20 if direction == "right" else -20)
            dx = cx + (-20 if direction == "right" else 20)
            b.append(dot(fx, cy, "dot", 3))
            b.append(line(dx, cy - 80, dx, cy + 80, "dash"))
            b.append(txt(dx - 6, cy - 64, "l", "end", "small label"))
            b.append(txt(fx, cy + 22, "F", "middle", "small"))
        else:
            fy = cy - (20 if direction == "up" else -20)
            dy = cy - (-20 if direction == "up" else 20)
            b.append(dot(cx, fy, "dot", 3))
            b.append(line(cx - 80, dy, cx + 80, dy, "dash"))
            b.append(txt(cx - 64, dy - 6, "l", "end", "small label"))
            b.append(txt(cx + 20, fy + 4, "F", "start", "small"))
        b.append(txt(ox + 190, oy + 215, name, "middle", "math"))
    save("fig5-2.svg", "".join(b), 800, 480)


# ---------------------------------------------------------------- fig 5-3
def fig5_3():
    b = [marker_defs()]
    vx, vy, p = 250, 250, 100
    b.append(line(vx - 30, vy, vx + 240, vy, "axis"))
    b.append(line(vx, vy + 170, vx, vy - 190, "axis"))
    b.append(line(vx - p / 2, vy - 190, vx - p / 2, vy + 170, "dash"))
    b.append(txt(vx - p / 2 - 8, vy - 170, "l", "end", "math"))
    pts = []
    for i in range(85):
        y = -210 + 5 * i
        pts.append(f"{vx + y * y / (2 * p):.1f},{vy - y:.1f}")
    b.append(f'<polyline class="curve" points="{" ".join(pts)}"/>')
    f = (vx + p / 2, vy)
    b.append(dot(*f, "dot", 4))
    b.append(txt(f[0] + 8, vy + 30, "F", "start", "math label"))
    # focus chord t1=1, t2=-1/4
    t1, t2 = 1.0, -0.25
    ax, ay = vx + 2 * p * t1 * t1, vy - 2 * p * t1
    bx, by = vx + 2 * p * t2 * t2, vy - 2 * p * t2
    b.append(line(ax, ay, bx, by, "accent"))
    b.append(dot(ax, ay, "dot", 3))
    b.append(dot(bx, by, "dot", 3))
    b.append(txt(ax + 10, ay - 10, "A", "start", "math"))
    b.append(txt(bx - 10, by + 18, "B", "end", "math"))
    b.append(line(ax, ay, vx - p / 2, ay, "thin"))
    b.append(line(bx, by, vx - p / 2, by, "thin"))
    b.append(dot(vx - p / 2, ay, "dot2", 3))
    b.append(dot(vx - p / 2, by, "dot2", 3))
    b.append(txt(vx - p / 2 - 6, ay - 6, "A₁", "end", "tiny"))
    b.append(txt(vx - p / 2 - 6, by + 16, "B₁", "end", "tiny"))
    save("fig5-3.svg", "".join(b), 380, 420, "170 0 380 420")


# ---------------------------------------------------------------- fig 5-4
def fig5_4():
    b = [marker_defs()]
    vx, vy, p = 250, 250, 100
    b.append(line(vx - 30, vy, vx + 240, vy, "axis"))
    b.append(line(vx, vy + 170, vx, vy - 190, "axis"))
    b.append(line(vx - p / 2, vy - 190, vx - p / 2, vy + 170, "dash"))
    pts = []
    for i in range(85):
        y = -210 + 5 * i
        pts.append(f"{vx + y * y / (2 * p):.1f},{vy - y:.1f}")
    b.append(f'<polyline class="curve" points="{" ".join(pts)}"/>')
    f = (vx + p / 2, vy)
    b.append(txt(vx - p / 2 - 8, vy - 170, "l", "end", "math"))
    t1, t2 = 1.0, -0.25
    ax, ay = vx + 2 * p * t1 * t1, vy - 2 * p * t1
    bx, by = vx + 2 * p * t2 * t2, vy - 2 * p * t2
    px, py = vx + 2 * p * t1 * t2, vy - p * (t1 + t2)
    b.append(line(ax, ay, bx, by, "accent"))
    b.append(line(px, py, ax, ay, "thin"))
    b.append(line(px, py, bx, by, "thin"))
    ddx, ddy = f[0] - px, f[1] - py
    dl = math.hypot(ddx, ddy) or 1
    sx, sy = px + ddx / dl * 14, py + ddy / dl * 14
    b.append(line(sx, sy, *f, "dash"))
    b.append(dot(ax, ay, "dot", 3))
    b.append(dot(bx, by, "dot", 3))
    b.append(dot(px, py, "dot2", 4))
    b.append(dot(*f, "dot", 4))
    b.append(txt(ax + 10, ay - 10, "A", "start", "math"))
    b.append(txt(bx - 10, by + 18, "B", "end", "math"))
    b.append(txt(px - 10, py - 10, "P", "end", "math"))
    b.append(txt(f[0] + 8, vy + 30, "F", "start", "math label"))
    b.append(right_angle(px, py, ax, ay, bx, by, 10))
    b.append(right_angle(f[0], f[1], px, py, ax, ay, 10))
    save("fig5-4.svg", "".join(b), 380, 420, "160 0 380 420")


# ---------------------------------------------------------------- fig 6-1
def fig6_1():
    b = [marker_defs()]
    panels = [
        (0, "e &lt; 1", "椭圆"),
        (1, "e = 1", "抛物线"),
        (2, "e &gt; 1", "双曲线"),
    ]
    for i, label, name in panels:
        ox = 20 + i * 260
        cx, cy = ox + 130, 200
        b.append(line(cx - 105, cy, cx + 105, cy, "axis"))
        b.append(line(cx, cy - 110, cx, cy + 110, "axis"))
        if i == 0:
            b.append(f'<ellipse class="curve" cx="{cx}" cy="{cy}" rx="80" ry="55"/>')
            fx = cx + math.sqrt(80 * 80 - 55 * 55)
        elif i == 1:
            pts = []
            for j in range(41):
                t = -1 + 2 * j / 40
                pts.append(f"{cx + 55 * t * t},{cy - 70 * t}")
            b.append(f'<polyline class="curve" points="{" ".join(pts)}"/>')
            fx = cx + 70 * 70 / (4 * 55)
        else:
            for sign in (-1, 1):
                pts = []
                for j in range(41):
                    t = -1.7 + 3.4 * j / 40
                    pts.append(f"{cx + sign * 45 * math.cosh(t):.1f},{cy - 45 * math.sinh(t):.1f}")
                b.append(f'<polyline class="curve" points="{" ".join(pts)}"/>')
            fx = cx + math.sqrt(45 * 45 + 45 * 45)
        b.append(dot(fx, cy, "dot", 3))
        b.append(txt(fx, cy + 20, "F", "middle", "tiny"))
        b.append(txt(ox + 130, 350, label, "middle", "math"))
        b.append(txt(ox + 130, 378, name, "middle", "small"))
    save("fig6-1.svg", "".join(b), 800, 310, "0 80 800 310")


if __name__ == "__main__":
    fig1_1()
    fig1_2()
    fig2_1()
    fig2_2()
    fig2_3()
    fig2_4()
    fig2_5()
    fig3_1()
    fig3_2()
    fig3_3()
    fig3_4()
    fig4_1()
    fig4_2()
    fig5_1()
    fig5_2()
    fig5_3()
    fig5_4()
    fig6_1()
