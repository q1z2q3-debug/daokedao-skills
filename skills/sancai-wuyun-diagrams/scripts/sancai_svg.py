"""Deterministic SVG diagrams for the cup and channel models.

Geometry:
- Cup: one bottom disc (色) + four vertical wall petals (受想行识), 90° each.
- Pipe: five longitudinal wall petals (色受想行识), 72° each.

The petals are sectors around the circumference, never concentric layers
and never segments along the length.
"""

from __future__ import annotations

import math
from xml.sax.saxutils import escape

INK = "#2b2925"
PAPER = "#fffdf8"
SAND = "#d8b08a"
SAND2 = "#e2c39e"
SAGE = "#bfd3c6"
TEAL = "#8fb0a9"
BLUE = "#b8cbd8"
WATER = "#d9ecf2"
WATER_DEEP = "#2f5b57"
ACCENT = "#a6543c"
MUTED = "#6b645a"

CUP_LABELS = ["识", "受", "想", "行"]
CUP_COLORS = [BLUE, SAND2, SAGE, TEAL]
PIPE_LABELS = ["色", "受", "想", "行", "识"]
PIPE_COLORS = [SAND, SAND2, SAGE, TEAL, BLUE]

FONT_STYLE = (
    "<style>text{font-family:'Noto Sans CJK SC','PingFang SC',"
    "'Microsoft YaHei',sans-serif;}</style>"
)


def _p(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    rad = math.radians(deg)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def _fmt(v: float) -> str:
    return f"{v:.2f}"


def sector_path(
    cx: float,
    cy: float,
    r_out: float,
    r_in: float,
    a0: float,
    a1: float,
    cut: float = 1.4,
) -> str:
    """Annular sector from a0 to a1, clockwise on screen (y down)."""
    a0 += cut / 2
    a1 -= cut / 2
    x0, y0 = _p(cx, cy, r_out, a0)
    x1, y1 = _p(cx, cy, r_out, a1)
    xi1, yi1 = _p(cx, cy, r_in, a1)
    xi0, yi0 = _p(cx, cy, r_in, a0)
    return (
        f"M{_fmt(x0)},{_fmt(y0)} "
        f"A{_fmt(r_out)},{_fmt(r_out)} 0 0 1 {_fmt(x1)},{_fmt(y1)} "
        f"L{_fmt(xi1)},{_fmt(yi1)} "
        f"A{_fmt(r_in)},{_fmt(r_in)} 0 0 0 {_fmt(xi0)},{_fmt(yi0)} Z"
    )


def pie_sector_path(
    cx: float,
    cy: float,
    r: float,
    a0: float,
    a1: float,
    cut: float = 1.0,
) -> str:
    """Solid pie sector from the centre, used for the fully solid pipe."""
    a0 += cut / 2
    a1 -= cut / 2
    x0, y0 = _p(cx, cy, r, a0)
    x1, y1 = _p(cx, cy, r, a1)
    return (
        f"M{_fmt(cx)},{_fmt(cy)} "
        f"L{_fmt(x0)},{_fmt(y0)} "
        f"A{_fmt(r)},{_fmt(r)} 0 0 1 {_fmt(x1)},{_fmt(y1)} Z"
    )


def text(
    x: float,
    y: float,
    value: str,
    size: float = 14,
    fill: str = INK,
    anchor: str = "middle",
    weight: int = 400,
) -> str:
    return (
        f'<text x="{_fmt(x)}" y="{_fmt(y)}" font-size="{size}" '
        f'fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">'
        f"{escape(value)}</text>"
    )


def line(x1: float, y1: float, x2: float, y2: float, stroke: str = INK, sw: float = 1, dash: str = "") -> str:
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
        f'stroke="{stroke}" stroke-width="{sw}"{dash_attr}/>'
    )


def arrow(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: str = WATER_DEEP,
    sw: float = 2,
    head: float = 9,
) -> str:
    ang = math.atan2(y2 - y1, x2 - x1)
    left = (x2 - head * math.cos(ang - 0.42), y2 - head * math.sin(ang - 0.42))
    right = (x2 - head * math.cos(ang + 0.42), y2 - head * math.sin(ang + 0.42))
    return (
        line(x1, y1, x2, y2, color, sw)
        + f'<polygon points="{_fmt(x2)},{_fmt(y2)} {_fmt(left[0])},{_fmt(left[1])} {_fmt(right[0])},{_fmt(right[1])}" fill="{color}"/>'
    )


def water_circle(cx: float, cy: float, r: float) -> str:
    return (
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r)}" '
        f'fill="{WATER}" fill-opacity="0.92" stroke="{WATER_DEEP}" stroke-width="1"/>'
        + f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r * 0.55)}" '
        f'fill="none" stroke="{WATER_DEEP}" stroke-width="0.8" stroke-opacity="0.45"/>'
    )


def leak(cx: float, cy: float, deg: float, r_start: float, r_end: float, label: str = "漏") -> str:
    x1, y1 = _p(cx, cy, r_start, deg)
    x2, y2 = _p(cx, cy, r_end, deg)
    lx, ly = _p(cx, cy, r_end + 18, deg)
    return (
        arrow(x1, y1, x2, y2, WATER_DEEP, 2.2)
        + f'<path d="M{_fmt(x1)},{_fmt(y1)} q6,-10 12,0 q6,10 12,0" '
        f'fill="none" stroke="{WATER}" stroke-width="7" stroke-opacity="0.85"/>'
        + text(lx, ly + 4, label, 14, WATER_DEEP, weight=700)
    )


def svg_header(width: int, height: int, title: str, desc: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-labelledby="title desc">'
        f"<title id=\"title\">{escape(title)}</title>"
        f"<desc id=\"desc\">{escape(desc)}</desc>"
        f"{FONT_STYLE}"
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{PAPER}"/>'
    )



def oblique_cup_geometry(cx_top: float, cy_top: float, cx_bottom: float, cy_bottom: float,
                         top_rx: float, top_ry: float, bot_rx: float, bot_ry: float):
    """Oblique cup: opened top ellipse, slanted body, four wall petals.

    Returns (parts, meta). Coordinates are absolute. The cup is seen from
    above and to the side, not as a flat front elevation.
    """
    left_top = cx_top - top_rx
    right_top = cx_top + top_rx
    left_bot = cx_bottom - bot_rx
    right_bot = cx_bottom + bot_rx
    h = cy_bottom - cy_top
    parts = []
    # shadow
    parts.append(f'<ellipse cx="{(cx_top + cx_bottom) / 2:.2f}" cy="{cy_bottom + 40:.2f}" rx="{max(top_rx * 1.1, bot_rx * 1.8):.2f}" ry="24" fill="{INK}" fill-opacity="0.07"/>')
    # glass body
    parts.append(
        f'<path d="M{left_top:.2f},{cy_top:.2f} '
        f'C{left_top:.2f},{cy_top + h * 0.55:.2f} {left_bot - 18:.2f},{cy_bottom - h * 0.18:.2f} {left_bot:.2f},{cy_bottom:.2f} '
        f'L{right_bot:.2f},{cy_bottom:.2f} '
        f'C{right_bot + 18:.2f},{cy_bottom - h * 0.18:.2f} {right_top:.2f},{cy_top + h * 0.55:.2f} {right_top:.2f},{cy_top:.2f} '
        f'C{cx_top + top_rx * 0.55:.2f},{cy_top + top_ry * 0.96:.2f} {cx_top - top_rx * 0.55:.2f},{cy_top + top_ry * 0.96:.2f} {left_top:.2f},{cy_top:.2f} Z" '
        f'fill="url(#cupGlass)" stroke="{INK}" stroke-width="1.3"/>'
    )
    # inner cavity: narrower at bottom, centered on the tilted axis
    inner_top_l = cx_top - top_rx * 0.84
    inner_top_r = cx_top + top_rx * 0.84
    inner_bot_l = cx_bottom - bot_rx * 0.72
    inner_bot_r = cx_bottom + bot_rx * 0.72
    parts.append(
        f'<path d="M{inner_top_l:.2f},{cy_top:.2f} '
        f'C{inner_top_l:.2f},{cy_top + h * 0.55:.2f} {inner_bot_l - 12:.2f},{cy_bottom - h * 0.16:.2f} {inner_bot_l:.2f},{cy_bottom:.2f} '
        f'L{inner_bot_r:.2f},{cy_bottom:.2f} '
        f'C{inner_bot_r + 12:.2f},{cy_bottom - h * 0.16:.2f} {inner_top_r:.2f},{cy_top + h * 0.55:.2f} {inner_top_r:.2f},{cy_top:.2f} Z" '
        f'fill="url(#void)" stroke="none"/>'
    )
    # outer rim + inner rim; the deeper ellipse makes the opening legible
    parts.append(f'<ellipse cx="{cx_top:.2f}" cy="{cy_top:.2f}" rx="{top_rx:.2f}" ry="{top_ry:.2f}" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    parts.append(f'<ellipse cx="{cx_top:.2f}" cy="{cy_top:.2f}" rx="{top_rx * 0.9:.2f}" ry="{top_ry * 0.78:.2f}" fill="#eaf4f5" fill-opacity="0.22" stroke="none"/>')
    # bottom disc
    parts.append(f'<ellipse cx="{cx_bottom:.2f}" cy="{cy_bottom:.2f}" rx="{bot_rx * 0.92:.2f}" ry="{bot_ry:.2f}" fill="{SAND}" fill-opacity="0.66" stroke="{INK}" stroke-width="1.2"/>')
    parts.append(f'<ellipse cx="{cx_bottom:.2f}" cy="{cy_bottom:.2f}" rx="{bot_rx * 0.78:.2f}" ry="{bot_ry * 0.8:.2f}" fill="{SAND2}" fill-opacity="0.35" stroke="none"/>')
    # four petals on the visible front wall
    top_x = [left_top + (2 * top_rx) * i / 4 for i in range(5)]
    bot_x = [left_bot + (2 * bot_rx) * i / 4 for i in range(5)]
    cup_names = ["受", "想", "行", "识"]
    cup_colors = [SAND2, SAGE, TEAL, BLUE]
    # the front wall starts on the lower (front) half of the opening ellipse,
    # not on its center line; this is what makes the view oblique.
    top_y = [
        cy_top + top_ry * math.sqrt(max(0.0, 1 - ((x - cx_top) / top_rx) ** 2))
        for x in top_x
    ]
    for j in range(4):
        ty0 = top_y[j] + 2
        ty1 = top_y[j + 1] + 2
        by0 = cy_bottom + 7
        by1 = cy_bottom + 1
        d = (
            f'M{top_x[j]:.2f},{ty0:.2f} '
            f'C{top_x[j] + 6:.2f},{ty0 + h * 0.34:.2f} {bot_x[j] - 8:.2f},{by0 - h * 0.3:.2f} {bot_x[j]:.2f},{by0:.2f} '
            f'L{bot_x[j + 1]:.2f},{by1:.2f} '
            f'C{bot_x[j + 1] + 8:.2f},{by1 - h * 0.3:.2f} {top_x[j + 1] - 6:.2f},{ty1 + h * 0.34:.2f} {top_x[j + 1]:.2f},{ty1:.2f} Z'
        )
        parts.append(f'<path class="petal" d="{d}" fill="{cup_colors[j]}" fill-opacity="0.56" stroke="{INK}" stroke-width="0.9"/>')
    meta = {
        "top_x": top_x,
        "bot_x": bot_x,
        "left_top": left_top,
        "right_top": right_top,
        "left_bot": left_bot,
        "right_bot": right_bot,
        "cx_top": cx_top,
        "cy_top": cy_top,
        "cx_bottom": cx_bottom,
        "cy_bottom": cy_bottom,
        "top_rx": top_rx,
        "top_ry": top_ry,
        "bot_rx": bot_rx,
        "bot_ry": bot_ry,
        "names": cup_names,
    }
    return parts, meta


def cup_oblique_svg(title: str = "杯 · 四瓣壁（斜视）") -> str:
    """Standalone oblique cup: same four petals + color bottom, seen from above-side."""
    width, height = 900, 720
    parts = [
        svg_header(
            width,
            height,
            title,
            "斜俯视杯：色为底，受想行识四瓣竖壁；杯口为椭圆，能看见内壁与杯底。",
        )
    ]
    parts.append('<defs>'
        '<linearGradient id="cupGlass" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity=".78"/>'
        '<stop offset=".45" stop-color="#dcece9" stop-opacity=".36"/>'
        '<stop offset="1" stop-color="#9fc4bd" stop-opacity=".28"/>'
        '</linearGradient>'
        '<radialGradient id="void" cx=".5" cy=".42" r=".7">'
        '<stop offset="0" stop-color="#d9ecf2" stop-opacity=".62"/>'
        '<stop offset="1" stop-color="#d9ecf2" stop-opacity=".06"/>'
        '</radialGradient></defs>')
    parts.append(text(40, 52, title, 26, INK, "start", 700))
    parts.append(text(40, 82, "斜俯视：看得见杯口、四瓣竖壁和杯底；不是平面正视图。", 14, MUTED, "start"))
    parts.append(text(40, 106, "色为底；受、想、行、识为四瓣壁。", 13, MUTED, "start"))

    geom, meta = oblique_cup_geometry(450, 200, 430, 590, 175, 68, 120, 36)
    parts.extend(geom)
    # labels around the opening
    parts.append(text(450, 100, "杯 · 斜视", 15, MUTED))
    parts.append(text(285, 164, "受", 19, INK, weight=700))
    parts.append(text(370, 132, "想", 19, INK, weight=700))
    parts.append(text(530, 132, "行", 19, INK, weight=700))
    parts.append(text(615, 164, "识", 19, INK, weight=700))
    parts.append(text(430, 470, "容", 20, WATER_DEEP, weight=700))
    parts.append(f'<ellipse cx="430" cy="458" rx="78" ry="100" fill="none" stroke="{WATER_DEEP}" stroke-width="1" stroke-opacity="0.24" stroke-dasharray="4 6"/>')
    parts.append(line(430, 625, 430, 598, MUTED, 1))
    parts.append(text(430, 650, "色（底）", 16, INK, weight=700))
    parts.append(text(40, 690, "杯口是椭圆：斜看才见内壁；四瓣仍是竖切通体。", 13, MUTED, "start"))
    parts.append("</svg>")
    return "\n".join(parts)


def cup_svg(missing: int = 0, title: str = "杯 · 四瓣壁（俯视）") -> str:
    """Cup: color bottom + four vertical wall petals; missing one leaks."""
    if not 0 <= missing <= 3:
        raise ValueError("cup missing must be 0..3")
    width, height = 780, 560
    cx, cy = 250, 300
    r_out, r_in, r_water = 145, 110, 102
    parts = [
        svg_header(
            width,
            height,
            title,
            "杯壁四瓣：受想行识；色为底。少任何一瓣，杯壁出现缺口，水从缺口漏出。",
        )
    ]
    parts.append(text(40, 52, title, 26, INK, "start", 700))
    parts.append(text(40, 82, "四瓣竖切，不是四段横切；缺一瓣，水从缺口走。", 14, MUTED, "start"))
    parts.append(text(40, 106, "色为底；受、想、行、识为四瓣壁。", 13, MUTED, "start"))

    # bottom disc + water
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_in}" fill="#f3e7d2" stroke="{INK}" stroke-width="1.2"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_in - 8}" fill="#efe0c7" stroke="none"/>')
    parts.append(water_circle(cx, cy, r_water))

    # petals
    meters = []
    for i, (name, color) in enumerate(zip(CUP_LABELS, CUP_COLORS)):
        a0, a1 = i * 90, (i + 1) * 90
        mid = (a0 + a1) / 2
        d = sector_path(cx, cy, r_out, r_in, a0, a1)
        if i == missing:
            parts.append(
                f'<path class="petal missing" d="{d}" fill="{ACCENT}" fill-opacity="0.12" '
                f'stroke="{ACCENT}" stroke-width="1.4" stroke-dasharray="6 5"/>'
            )
            parts.append(text(*_p(cx, cy, r_out + 34, mid), f"缺 {name}", 16, ACCENT, weight=700))
            meters.append((name, mid, False))
        else:
            parts.append(
                f'<path class="petal" d="{d}" fill="{color}" fill-opacity="0.9" '
                f'stroke="{INK}" stroke-width="1.1"/>'
            )
            parts.append(text(*_p(cx, cy, r_out + 34, mid), name, 18, INK, weight=700))
            meters.append((name, mid, True))

    # vertical cut lines
    for a in (0, 90, 180, 270):
        x1, y1 = _p(cx, cy, r_in - 2, a)
        x2, y2 = _p(cx, cy, r_out + 2, a)
        parts.append(line(x1, y1, x2, y2, INK, 1.4))

    # center water + bottom label
    parts.append(text(cx, cy + 6, "水", 18, WATER_DEEP, weight=700))
    parts.append(line(cx, cy + 168, cx, cy + 116, MUTED, 1))
    parts.append(text(cx, cy + 188, "色（底）", 15, INK, weight=700))

    # leak at missing sector
    for name, mid, present in meters:
        if not present:
            parts.append(leak(cx, cy, mid, r_water - 3, r_out + 68, "漏"))
            break

    parts.append(text(cx, 132, "四瓣竖切", 18, INK, weight=700))
    parts.append(text(cx, 154, "缺任何一瓣，水都留不住", 13, MUTED))

    # small side view
    parts.append(side_cup_icon(640, 300))
    parts.append(text(40, 530, "杯：缺一瓣 → 侧壁开口 → 装不住水", 13, MUTED, "start"))
    parts.append("</svg>")
    return "\n".join(parts)


def side_cup_icon(cx: float, cy: float) -> str:
    """Small schematic side view: four vertical divisions, one gap."""
    top = cy - 110
    bottom = cy + 110
    left, right = cx - 70, cx + 70
    return "\n".join(
        [
            f'<g opacity="0.98">',
            text(cx, top - 22, "侧视", 13, MUTED),
            f'<path d="M{left},{top} L{right},{top} L{right - 22},{bottom - 20} Q{right - 26},{bottom} {right - 46},{bottom} L{left + 46},{bottom} Q{left + 26},{bottom} {left + 22},{bottom - 20} Z" '
            f'fill="{PAPER}" stroke="{INK}" stroke-width="1.2"/>',
            f'<ellipse cx="{cx}" cy="{top}" rx="70" ry="16" fill="#f3e7d2" stroke="{INK}" stroke-width="1"/>',
            line(left + 35, top + 6, left + 35, bottom - 8, MUTED, 1),
            line(cx, top + 4, cx, bottom - 4, MUTED, 1),
            line(right - 35, top + 6, right - 35, bottom - 8, MUTED, 1),
            f'<path d="M{right - 12},{top + 18} L{right - 12},{bottom - 30}" stroke="{ACCENT}" stroke-width="1.2" stroke-dasharray="5 4"/>',
            text(cx, bottom + 26, "四瓣竖分", 12, MUTED),
            "</g>",
        ]
    )






def three_view_svg(title: str = "杯 · 三视图（四瓣竖壁）") -> str:
    """Orthographic three-view sheet: front, top, left.

    The cup body is shown without a handle. Four vertical petals are split
    around the circumference; each elevation shows only its visible half.
    Hidden petals are stated in the footer, not drawn as extra side boards.
    """
    width, height = 1600, 1180
    cx_m, cx_l, cx_p = 450, 1080, 450
    y_top, y_bot = 220, 620
    r_top, r_bot = 170, 110
    y_plan, r_plan, r_inner = 850, 170, 65
    c_recv, c_think, c_act, c_cons = "#8fac6b", "#d98a4e", "#d8a0a1", "#7b9aa8"
    c_color = "#23425f"
    ink = "#2b2925"
    muted = "#6b645a"
    paper = "#fffdf8"

    def cup_elevation(cx: float, bands: list[tuple[float, float, str, str]]) -> list[str]:
        out = []
        left_t, right_t = cx - r_top, cx + r_top
        left_b, right_b = cx - r_bot, cx + r_bot
        seam_t, seam_b = 0.7071 * r_top, 0.7071 * r_bot
        # body
        out.append(f'<path d="M{left_t},{y_top} L{left_b},{y_bot} L{right_b},{y_bot} L{right_t},{y_top} Z" '
                   f'fill="#f4ecde" stroke="{ink}" stroke-width="2"/>')
        # three visible vertical bands
        for name, fill, side in bands:
            if side == "left":
                d = (f"M{left_t},{y_top} L{cx-seam_t},{y_top} L{cx-seam_b},{y_bot} "
                     f"L{left_b},{y_bot} Z")
            elif side == "centre":
                d = (f"M{cx-seam_t},{y_top} L{cx+seam_t},{y_top} L{cx+seam_b},{y_bot} "
                     f"L{cx-seam_b},{y_bot} Z")
            else:
                d = (f"M{cx+seam_t},{y_top} L{right_t},{y_top} L{right_b},{y_bot} "
                     f"L{cx+seam_b},{y_bot} Z")
            out.append(f'<path class="view-band" d="{d}" fill="{fill}" fill-opacity="0.78"/>')
        # seams + rim
        out.append(line(cx-seam_t, y_top, cx-seam_b, y_bot, ink, 1.2))
        out.append(line(cx+seam_t, y_top, cx+seam_b, y_bot, ink, 1.2))
        out.append(line(left_t, y_top, right_t, y_top, ink, 2))
        out.append(line(left_t + 10, y_top + 7, right_t - 10, y_top + 7, ink, 1.2))
        # bottom 色 band
        out.append(f'<path d="M{left_b},{y_bot} L{right_b},{y_bot} L{right_b-5},{y_bot-15} '
                   f'L{left_b+5},{y_bot-15} Z" fill="{c_color}" fill-opacity="0.9"/>')
        # highlight
        out.append(f'<path d="M{left_t+18},{y_top+20} L{left_b+12},{y_bot-28}" fill="none" '
                   f'stroke="#ffffff" stroke-width="6" stroke-opacity="0.28"/>')
        return out

    def plan_view() -> list[str]:
        out = []
        out.append(f'<circle cx="{cx_p}" cy="{y_plan}" r="{r_plan}" fill="#f4ecde" stroke="{ink}" stroke-width="2"/>')
        out.append(f'<circle cx="{cx_p}" cy="{y_plan}" r="{r_plan-10}" fill="#fffaf0" stroke="#5a5247" stroke-width="1.2"/>')
        # four petals: 受 top, 想 right, 行 bottom, 识 left
        for name, color, a0, a1 in [
            ("受", c_recv, 225, 315),
            ("想", c_think, -45, 45),
            ("行", c_act, 45, 135),
            ("识", c_cons, 135, 225),
        ]:
            d = sector_path(cx_p, y_plan, r_plan - 12, r_inner, a0, a1, cut=1.2)
            out.append(f'<path class="petal" d="{d}" fill="{color}" fill-opacity="0.9" stroke="{ink}" stroke-width="1.4"/>')
        # radial seams
        for a in (45, 135, 225, 315):
            x1, y1 = _p(cx_p, y_plan, r_inner, a)
            x2, y2 = _p(cx_p, y_plan, r_plan - 12, a)
            out.append(line(x1, y1, x2, y2, ink, 1.2))
        # center 色
        out.append(f'<circle cx="{cx_p}" cy="{y_plan}" r="{r_inner}" fill="{c_color}" stroke="#2f3f4c" stroke-width="1.5"/>')
        out.append(f'<circle cx="{cx_p}" cy="{y_plan}" r="{r_inner-8}" fill="none" stroke="#ffffff" stroke-width="2" stroke-opacity="0.15"/>')
        # labels inside
        for name, deg in [("受", 270), ("想", 0), ("行", 90), ("识", 180)]:
            x, y = _p(cx_p, y_plan, 112, deg)
            out.append(text(x, y + 6, name, 20, ink, "middle", 600))
        out.append(text(cx_p, y_plan - 2, "色", 22, "white", "middle", 600))
        out.append(text(cx_p, y_plan + 22, "底", 13, "#dbe6ee"))
        return out

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        '<desc id="desc">杯体三视图：主视图、俯视图、左视图；色为底，受想行识四瓣竖壁。</desc>',
        "<style>text{font-family:'Noto Serif CJK SC','Songti SC',serif;}</style>",
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{paper}"/>',
        text(60, 60, title, 32, ink, "start", 700),
        text(60, 98, "主视图看前壁，俯视图看四瓣，左视图看侧壁；色为底，受想行识各 90°。", 15, muted, "start"),
        text(60, 126, "杯体三视图；杯柄只是顶视识别符，不参与四瓣计数。", 13, muted, "start"),
    ]

    # projection lines first
    for y in (y_top, y_bot):
        parts.append(line(620, y, 910, y, "#b7afa2", 1, "7 7"))
    for x in (280, 620):
        parts.append(line(x, 640, x, y_plan, "#b7afa2", 1, "7 7"))

    # main view
    parts.append(text(cx_m, 180, "主视图", 18, muted))
    parts += cup_elevation(cx_m, [("识", c_cons, "left"), ("行", c_act, "centre"), ("想", c_think, "right")])
    for label, x in [("识", 305), ("行", 450), ("想", 595)]:
        parts.append(text(x, 204, label, 17, ink, "middle", 600))
    parts.append(text(450, 662, "色（底）", 13, muted))

    # left view
    parts.append(text(cx_l, 180, "左视图", 18, muted))
    parts += cup_elevation(cx_l, [("受", c_recv, "left"), ("识", c_cons, "centre"), ("行", c_act, "right")])
    for label, x in [("受", 935), ("识", 1080), ("行", 1225)]:
        parts.append(text(x, 204, label, 17, ink, "middle", 600))
    parts.append(text(1080, 662, "色（底）", 13, muted))

    # top view
    parts.append(text(cx_p, 1060, "俯视图", 18, muted))
    parts += plan_view()

    # footer
    parts.append(text(60, 1108, "四瓣：受想行识各 90°，竖切通体；色在底。缺一瓣，整条壁缺，水漏。", 13, muted, "start"))
    parts.append(text(60, 1136, "主视图可见识/行/想，后壁受被遮；左视图可见受/识/行，右壁想被遮。四瓣都在，不是四块侧板。", 13, muted, "start"))
    parts.append("</svg>")
    return "\n".join(parts)


def teacup_svg(title: str = "茶杯 · 五蕴皆空") -> str:
    """Top-view ceramic teacup: 色 bottom + four petals + handle.

    The reference is a five-part bowl; this is deliberately a four-petal cup:
    color is the bottom, 受想行识 are the four wall petals. The handle keeps it
    from being read as a bowl.
    """
    width, height = 1440, 1080
    cx, cy = 520, 470
    r_wall, r_rim, r_inner = 300, 315, 115
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        '<desc id="desc">茶杯顶视：色为杯底，受想行识为四瓣壁；另加杯柄，区别于碗。</desc>',
        "<style>text{font-family:'Noto Serif CJK SC','Songti SC',serif;}</style>",
        '<defs>',
        '<radialGradient id="teacupBg" cx=".5" cy=".42" r=".75">'
        '<stop offset="0" stop-color="#f6f0e4"/><stop offset="1" stop-color="#e7ded0"/>'
        '</radialGradient>',
        '<radialGradient id="teacupWall" cx=".38" cy=".32" r=".78">'
        '<stop offset="0" stop-color="#fffdf6"/><stop offset=".62" stop-color="#efe7d8"/>'
        '<stop offset="1" stop-color="#d8ccb9"/>'
        '</radialGradient>',
        '<radialGradient id="teacupColor" cx=".4" cy=".34" r=".72">'
        '<stop offset="0" stop-color="#42688f"/><stop offset=".55" stop-color="#23425f"/>'
        '<stop offset="1" stop-color="#12263a"/>'
        '</radialGradient>',
        '<radialGradient id="teacupGlaze" cx=".42" cy=".3" r=".7">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity=".42"/>'
        '<stop offset=".55" stop-color="#ffffff" stop-opacity=".10"/>'
        '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/>'
        '</radialGradient>',
        '<filter id="teacupSoft"><feGaussianBlur stdDeviation="18"/></filter>',
        '</defs>',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#teacupBg)"/>',
    ]

    # soft shadow
    parts.append(f'<ellipse cx="{cx + 35}" cy="{cy + 55}" rx="360" ry="330" fill="#3b3024" fill-opacity="0.10" filter="url(#teacupSoft)"/>')

    # handle: drawn first so the rim covers its two joins
    parts.append('<g>')
    parts.append(f'<path d="M805,345 C930,315 1000,395 992,485 C985,575 915,625 805,605" '
                 f'fill="#e9dfce" stroke="#3b3832" stroke-width="11"/>')
    parts.append(f'<path d="M828,372 C925,350 965,415 958,485 C950,550 895,590 828,575" '
                 f'fill="none" stroke="#fff8ea" stroke-width="5" stroke-opacity="0.62"/>')
    parts.append('</g>')

    # outer wall + rim
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_rim}" fill="url(#teacupWall)" stroke="#3b3832" stroke-width="4"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_wall}" fill="#f4ecde" stroke="#5a5247" stroke-width="2"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_wall - 7}" fill="none" stroke="#ffffff" stroke-width="3" stroke-opacity="0.55"/>')
    # outer rim shine
    parts.append(f'<path d="M245,430 A300,300 0 0 1 440,185" fill="none" stroke="#ffffff" stroke-width="9" stroke-opacity="0.36" stroke-linecap="round"/>')

    # four petals: top 受, right 想, bottom 行, left 识
    petals = [
        ("受", "#8fac6b", 225, 315),
        ("想", "#d98a4e", -45, 45),
        ("行", "#d8a0a1", 45, 135),
        ("识", "#7b9aa8", 135, 225),
    ]
    for name, color, a0, a1 in petals:
        d = sector_path(cx, cy, r_wall - 8, r_inner, a0, a1, cut=0.7)
        parts.append(f'<path class="petal" d="{d}" fill="{color}" fill-opacity="0.92" stroke="#3b3832" stroke-width="1.2"/>')
        parts.append(f'<path class="glaze" d="{d}" fill="url(#teacupGlaze)" stroke="none"/>')

    # central 色: the bottom of the cup
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_inner}" fill="url(#teacupColor)" stroke="#2f3f4c" stroke-width="2"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_inner - 9}" fill="none" stroke="#ffffff" stroke-width="2" stroke-opacity="0.16"/>')

    # radial seams
    for a in (45, 135, 225, 315):
        x1, y1 = _p(cx, cy, r_inner - 1, a)
        x2, y2 = _p(cx, cy, r_wall - 7, a)
        parts.append(line(x1, y1, x2, y2, "#3b3832", 1.4))

    # gentle throwing rings in the four petals
    for rr in (r_inner + 35, r_inner + 82, r_inner + 128):
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="#ffffff" stroke-width="1.1" stroke-opacity="0.13"/>')

    # labels / caption
    parts.append(text(60, 70, title, 30, INK, "start", 700))
    parts.append(text(60, 106, "碗的五瓣改成茶杯的四瓣：色在底，受想行识在壁；空为容。", 16, MUTED, "start"))
    parts.append(text(60, 132, "杯柄是茶杯的识别符；四瓣仍是竖切通体，不是五层、不是五段。", 13, MUTED, "start"))
    # large empty line
    parts.append(f'<text x="{cx}" y="930" font-size="48" fill="{INK}" text-anchor="middle" letter-spacing=".08em">五蕴皆空</text>')
    parts.append(text(cx, 976, "色为底 · 受想行识四瓣 · 空为容", 15, MUTED))

    # legend
    parts.append(text(1080, 250, "五蕴", 22, MUTED, "start"))
    legend = [
        ("色", "#23425f"),
        ("受", "#8fac6b"),
        ("想", "#d98a4e"),
        ("行", "#d8a0a1"),
        ("识", "#7b9aa8"),
    ]
    for i, (name, color) in enumerate(legend):
        y = 300 + i * 72
        parts.append(f'<circle cx="1088" cy="{y - 7}" r="14" fill="{color}" stroke="#3b3832" stroke-width="0.8"/>')
        parts.append(text(1128, y, name, 26, INK, "start"))
    parts.append(text(1080, 700, "四瓣环色 · 色在中央", 13, MUTED, "start"))
    parts.append("</svg>")
    return "\n".join(parts)


def pipe_svg(missing: int = 0, title: str = "管 · 五瓣壁（横放）") -> str:
    """Pipe: five longitudinal wall petals; missing one leaks along length."""
    if not 0 <= missing <= 4:
        raise ValueError("pipe missing must be 0..4")
    width, height = 860, 540
    cx, cy = 250, 290
    r_out, r_in, r_water = 135, 100, 92
    parts = [
        svg_header(
            width,
            height,
            title,
            "管壁五瓣：色受想行识；五瓣沿管长纵分，缺一瓣沿全长漏。",
        )
    ]
    parts.append(text(40, 52, title, 26, INK, "start", 700))
    parts.append(text(40, 82, "五瓣沿管长纵分，不是五层、不是五段（五断）；缺一瓣，沿全长漏。", 14, MUTED, "start"))
    parts.append(text(40, 106, "管没有底：色也是壁的一瓣。", 13, MUTED, "start"))

    # water and wall ring
    parts.append(water_circle(cx, cy, r_water))
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_in}" fill="none" stroke="{INK}" stroke-width="1"/>')

    missing_mid = 0
    for i, (name, color) in enumerate(zip(PIPE_LABELS, PIPE_COLORS)):
        a0, a1 = i * 72, (i + 1) * 72
        mid = (a0 + a1) / 2
        d = sector_path(cx, cy, r_out, r_in, a0, a1, cut=1.6)
        if i == missing:
            missing_mid = mid
            parts.append(
                f'<path class="petal missing" d="{d}" fill="{ACCENT}" fill-opacity="0.12" '
                f'stroke="{ACCENT}" stroke-width="1.5" stroke-dasharray="6 5"/>'
            )
            parts.append(text(*_p(cx, cy, r_out + 34, mid), f"缺 {name}", 15, ACCENT, weight=700))
        else:
            parts.append(
                f'<path class="petal" d="{d}" fill="{color}" fill-opacity="0.92" '
                f'stroke="{INK}" stroke-width="1.1"/>'
            )
            parts.append(text(*_p(cx, cy, r_out + 34, mid), name, 17, INK, weight=700))

    # radial cut lines
    for a in range(0, 360, 72):
        x1, y1 = _p(cx, cy, r_in - 2, a)
        x2, y2 = _p(cx, cy, r_out + 2, a)
        parts.append(line(x1, y1, x2, y2, INK, 1.3))

    parts.append(text(cx, cy + 6, "水", 18, WATER_DEEP, weight=700))
    parts.append(leak(cx, cy, missing_mid, r_water - 3, r_out + 74, "漏"))
        # side view
    sx0, sx1, sy0, sy1 = 540, 800, 230, 330
    scy = (sy0 + sy1) / 2
    parts.append(text(670, 208, "横放", 14, MUTED))
    parts.append(
        f'<path d="M{sx0} {sy0} L{sx1} {sy0} L{sx1} {sy1} L{sx0} {sy1} Z" '
        f'fill="#f3e7d2" stroke="{INK}" stroke-width="1.3"/>'
    )
    parts.append(f'<ellipse cx="{sx0}" cy="{scy}" rx="22" ry="50" fill="{WATER}" stroke="{INK}" stroke-width="1.1"/>')
    parts.append(f'<ellipse cx="{sx0}" cy="{scy}" rx="13" ry="34" fill="{WATER_DEEP}" fill-opacity="0.22" stroke="none"/>')
    parts.append(f'<ellipse cx="{sx1}" cy="{scy}" rx="22" ry="50" fill="{WATER}" stroke="{INK}" stroke-width="1.1"/>')
    parts.append(f'<ellipse cx="{sx1}" cy="{scy}" rx="13" ry="34" fill="{WATER_DEEP}" fill-opacity="0.22" stroke="none"/>')
    # hole along the length
    parts.append(f'<rect x="{sx0 + 28}" y="{scy - 14}" width="220" height="28" rx="5" fill="#2b2925" fill-opacity="0.92"/>')
    parts.append(text(sx0 + 138, scy + 5, "缺一瓣", 13, "#f7f3ea", weight=700))
    # spray
    for dx in (80, 120, 160):
        parts.append(arrow(sx0 + dx, scy - 15, sx0 + dx - 18, scy - 58, WATER_DEEP, 1.3, 7))
    parts.append(text(670, 374, "一瓣缺，沿全长漏", 12, MUTED))
    parts.append(text(40, 510, "杯：色为底；管：色亦一瓣。五瓣是周向分瓣，不是同心层，也不是五断。", 13, MUTED, "start"))
    parts.append("</svg>")
    return "\n".join(parts)




def _pipe_rot2(p, ang):
    x, y, z = p
    return (
        x * math.cos(ang) - y * math.sin(ang),
        x * math.sin(ang) + y * math.cos(ang),
        z,
    )


def _pipe_proj3(p, yaw, pitch, f=100000.0):
    x, y, z = p
    x1 = x * math.cos(yaw) - z * math.sin(yaw)
    z1 = x * math.sin(yaw) + z * math.cos(yaw)
    y2 = y * math.cos(pitch) - z1 * math.sin(pitch)
    z2 = y * math.sin(pitch) + z1 * math.cos(pitch)
    s = f / (f - z2)
    return x1 * s, -y2 * s, z2


def _pipe_hull(points):
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _pipe3d_view(cx, cy, w, h, yaw_deg, pitch_deg, rot_deg, clip_id, colors, paper, ink,
                 wall=0.82, length=560.0, radius=110.0):
    """One orthographic 3D pipe view.

    The cylinder is projected from an oblique camera, the screen image is
    rotated so the pipe axis is horizontal, and the five colour bands are
    clipped to the true silhouette. The end face is a true projected annulus;
    its bore stays paper with no colour.
    """
    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    angle = math.radians(rot_deg)
    rb = radius * wall
    x_end = length / 2
    raw = []
    nx, na = 24, 6
    for j in range(5):
        for i in range(nx):
            x0 = -length / 2 + length * i / nx
            x1 = -length / 2 + length * (i + 1) / nx
            for k in range(na):
                t0 = math.radians(j * 72 + k * 72 / na)
                t1 = math.radians(j * 72 + (k + 1) * 72 / na)
                for x in (x0, x1):
                    for t in (t0, t1):
                        raw.append(_pipe_proj3((x, radius * math.cos(t), radius * math.sin(t)), yaw, pitch))
    pts = [_pipe_rot2(p, angle) for p in raw]
    minx = min(p[0] for p in pts)
    maxx = max(p[0] for p in pts)
    miny = min(p[1] for p in pts)
    maxy = max(p[1] for p in pts)
    scale = min(w / (maxx - minx), h / (maxy - miny))
    ox = cx - (minx + maxx) / 2 * scale
    oy = cy - (miny + maxy) / 2 * scale

    def T(p):
        return ox + p[0] * scale, oy + p[1] * scale

    hull_pts = [T(p) for p in _pipe_hull([(p[0], p[1]) for p in pts])]
    hull_d = 'M ' + ' L '.join(f'{p[0]:.1f},{p[1]:.1f}' for p in hull_pts) + ' Z'
    bbox = (ox + minx * scale, oy + miny * scale, ox + maxx * scale, oy + maxy * scale)

    out = [
        f'<ellipse cx="{(bbox[0] + bbox[2]) / 2:.1f}" cy="{bbox[3] + 12:.1f}" '
        f'rx="{(bbox[2] - bbox[0]) * .48:.1f}" ry="11" fill="{ink}" opacity=".10" filter="url(#pipe3dShadow)"/>',
        f'<clipPath id="{clip_id}"><path d="{hull_d}"/></clipPath>',
        f'<g clip-path="url(#{clip_id})">',
        f'<rect x="{bbox[0] - 2}" y="{bbox[1] - 2}" width="{bbox[2] - bbox[0] + 4}" height="{bbox[3] - bbox[1] + 4}" fill="#f7f0e4"/>',
    ]
    fracs = [0.15, 0.18, 0.28, 0.23, 0.16]
    bounds = [bbox[1]]
    acc = 0
    for f in fracs:
        acc += f
        bounds.append(bbox[1] + (bbox[3] - bbox[1]) * acc)
    for i, color in enumerate(colors):
        out.append(
            f'<rect x="{bbox[0] - 2}" y="{bounds[i]:.1f}" width="{bbox[2] - bbox[0] + 4}" '
            f'height="{bounds[i + 1] - bounds[i] + .4:.1f}" fill="{color}" fill-opacity=".92"/>'
        )
    out += [
        f'<rect x="{bbox[0] - 2}" y="{bbox[1] - 2}" width="{bbox[2] - bbox[0] + 4}" height="{bbox[3] - bbox[1] + 4}" fill="url(#pipe3dshade)"/>',
        f'<path d="M{bbox[0] + 10},{bbox[1] + 12} L{bbox[2] - 10},{bbox[1] + 14}" stroke="#ffffff" stroke-width="8" stroke-opacity=".30"/>',
        f'<path d="M{bbox[0] + 10},{bbox[3] - 9} L{bbox[2] - 10},{bbox[3] - 11}" stroke="#000000" stroke-width="6" stroke-opacity=".16"/>',
        '</g>',
        f'<path d="{hull_d}" fill="none" stroke="{ink}" stroke-width="1.8"/>',
    ]

    def end_circle(r):
        pts2 = []
        for k in range(72):
            t = 2 * math.pi * k / 72
            pts2.append(T(_pipe_rot2(_pipe_proj3((x_end, r * math.cos(t), r * math.sin(t)), yaw, pitch), angle)))
        return pts2

    outer = end_circle(radius)
    inner = end_circle(rb)
    d_outer = 'M ' + ' L '.join(f'{p[0]:.1f},{p[1]:.1f}' for p in outer) + ' Z'
    d_inner = 'M ' + ' L '.join(f'{p[0]:.1f},{p[1]:.1f}' for p in inner) + ' Z'
    out.append(f'<path d="{d_outer}" fill="{paper}" stroke="none"/>')
    out.append(f'<path d="{d_inner}" fill="{paper}" stroke="none"/>')
    for j, color in enumerate(colors):
        a0, a1 = 234 + j * 72, 234 + (j + 1) * 72
        ring = []
        for k in range(9):
            a = math.radians(a0 + (a1 - a0) * k / 8)
            ring.append((x_end, radius * math.cos(a), radius * math.sin(a)))
        for k in range(8, -1, -1):
            a = math.radians(a0 + (a1 - a0) * k / 8)
            ring.append((x_end, rb * math.cos(a), rb * math.sin(a)))
        pp = [T(_pipe_rot2(_pipe_proj3(p, yaw, pitch), angle)) for p in ring]
        dp = 'M ' + ' L '.join(f'{p[0]:.1f},{p[1]:.1f}' for p in pp) + ' Z'
        out.append(f'<path class="cap-petal" d="{dp}" fill="{color}" stroke="{ink}" stroke-width=".7"/>')
    out.append(f'<path d="{d_outer}" fill="none" stroke="{ink}" stroke-width="1.8"/>')
    out.append(f'<path d="{d_inner}" fill="none" stroke="{ink}" stroke-width="1.2"/>')
    return out


def pipe_three_view_svg(title: str = "管 · 三视图（五瓣纵壁）") -> str:
    """Three-view sheet of a horizontal five-petal pipe, with a 3D tube model."""
    width, height = 1600, 1120
    x0, x1 = 240, 780
    y0, y1 = 270, 470
    cy = (y0 + y1) / 2
    yt0, yt1 = 690, 890
    cyt = (yt0 + yt1) / 2
    cx_end, cy_end, r_end, r_bore = 1120, 370, 100, 82
    ink, muted, paper = "#2b2925", "#6b645a", "#fffdf8"
    c_color, c_recv, c_think, c_act, c_cons = "#2f4d6d", "#4f9c7e", "#d2693e", "#c48e9a", "#7b9aa8"
    colors = [c_color, c_recv, c_think, c_act, c_cons]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        '<desc id="desc">管体三视图：主视图、俯视图为 3D 管体，左视图为 A 向端面；五瓣沿管长通体，色也是壁的一瓣。</desc>',
        "<style>text{font-family:'Noto Serif CJK SC','Songti SC',serif;}</style>",
        '<defs>',
        '<linearGradient id="pipe3dshade" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity=".40"/>'
        '<stop offset=".25" stop-color="#ffffff" stop-opacity=".08"/>'
        '<stop offset=".55" stop-color="#000000" stop-opacity="0"/>'
        '<stop offset=".82" stop-color="#000000" stop-opacity=".10"/>'
        '<stop offset="1" stop-color="#000000" stop-opacity=".26"/>'
        '</linearGradient>',
        '<filter id="pipe3dShadow" x="-20%" y="-40%" width="140%" height="180%">'
        '<feGaussianBlur stdDeviation="6"/></filter>',
        '</defs>',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{paper}"/>',
        text(60, 60, title, 32, ink, "start", 700),
        text(60, 98, "五瓣沿管长纵分；色也是壁的一瓣，管没有单独的底；缺一瓣，沿全长漏/失压。", 15, muted, "start"),
        text(60, 124, "主视/俯视是 3D 管体：五色包覆、明暗与端面透视；五瓣全貌在 A 向端面。是五瓣，不是五层，也不是五段。", 13, muted, "start"),
    ]

    # projection lines
    for y in (y0, y1):
        parts.append(line(x1, y, cx_end - r_end, y, "#b7afa2", 1, "7 7"))
    for x in (x0, x1):
        parts.append(line(x, y1 + 20, x, yt0, "#b7afa2", 1, "7 7"))

    # 3D main view
    parts.append(text((x0 + x1) / 2, 225, "主视图（3D 侧视）", 18, muted))
    parts += _pipe3d_view(510, 370, 520, 220, 40, 12, -10, "pipe3d-main", colors, paper, ink)
    parts.append(text(510, 512, "薄壁 · 3D 五色包覆", 12, muted))
    parts.append(text(510, 535, "五色沿管长包覆；是五瓣，不是五层", 12, muted))

    # 3D top view
    parts.append(text((x0 + x1) / 2, 935, "俯视图（3D 顶视）", 18, muted))
    parts += _pipe3d_view(510, 790, 520, 210, 30, 45, -22, "pipe3d-top", colors, paper, ink)
    parts.append(text(510, 970, "五色沿管长；端面五瓣见 A 向", 12, muted))

    # A-direction end view
    parts.append(text(cx_end, 225, "左视图（A 向端面）", 18, muted))
    parts.append(f'<circle cx="{cx_end}" cy="{cy_end}" r="{r_end}" fill="{paper}" stroke="{ink}" stroke-width="2"/>')
    for name, color, a0, a1 in [
        ("色", c_color, 234, 306),
        ("受", c_recv, 306, 378),
        ("想", c_think, 18, 90),
        ("行", c_act, 90, 162),
        ("识", c_cons, 162, 234),
    ]:
        d = sector_path(cx_end, cy_end, r_end, r_bore, a0, a1, cut=1.4)
        parts.append(f'<path class="petal" d="{d}" fill="{color}" fill-opacity="0.94" stroke="{ink}" stroke-width="1.2"/>')
    parts.append(f'<circle cx="{cx_end}" cy="{cy_end}" r="{r_bore}" fill="none" stroke="{ink}" stroke-width="1.2"/>')
    for a in (234, 306, 18, 90, 162):
        x1p, y1p = _p(cx_end, cy_end, r_bore, a)
        x2p, y2p = _p(cx_end, cy_end, r_end, a)
        parts.append(line(x1p, y1p, x2p, y2p, ink, 1.2))
    parts.append(text(cx_end, cy_end - 3, "空", 20, ink, "middle", 700))
    parts.append(text(cx_end, cy_end + 20, "通", 12, muted))
    parts.append(text(1285, 278, "五蕴", 18, muted, "start"))
    for i, (name, color) in enumerate(zip(["色", "受", "想", "行", "识"], colors)):
        yy = 312 + i * 42
        parts.append(f'<circle cx="1292" cy="{yy - 6}" r="9" fill="{color}" stroke="{ink}" stroke-width="0.8"/>')
        parts.append(text(1318, yy, name, 17, ink, "start"))
    parts.append(text(cx_end, cy_end + r_end + 36, "薄壁 · 五瓣仍闭合；色亦一瓣", 13, muted))

    parts.append(arrow(805, 370, 990, 370, muted, 1.5, 8))
    parts.append(text(890, 350, "A 向", 14, muted))

    parts.append(line(205, y0, 205, y1, "#9b9386", 1))
    parts.append(arrow(205, y0 + 18, 205, y0, "#9b9386", 1.2, 7))
    parts.append(arrow(205, y1 - 18, 205, y1, "#9b9386", 1.2, 7))
    parts.append(text(188, cy, "D", 16, muted))
    parts.append(line(x0, 540, x1, 540, "#9b9386", 1))
    parts.append(arrow(x0 + 18, 540, x0, 540, "#9b9386", 1.2, 7))
    parts.append(arrow(x1 - 18, 540, x1, 540, "#9b9386", 1.2, 7))
    parts.append(text(510, 568, "管长", 13, muted))

    parts.append(text(60, 990, "五瓣：色受想行识各 72°，沿管长通体；不是同心五层，也不是沿长度切五段。", 14, "#4f4a42", "start"))
    parts.append(text(60, 1016, "主视/俯视的五色是同一圈管壁的包覆；五瓣全见在 A 向端面。空处无色留白。", 14, "#4f4a42", "start"))
    parts.append("</svg>")
    return "\n".join(parts)


def pipe_wall_series_svg(title: str = "管壁：由薄到厚，至实心") -> str:
    """Four pipe sections: thin, medium, thick, solid.

    The five petals stay the same; only the bore shrinks. The last panel has
    no bore, so it is solid: the wall remains, but the pipe's use is gone.
    """
    width, height = 1800, 1000
    centers = [240, 680, 1120, 1560]
    cy, r_out = 370, 120
    ink, muted, paper = "#2b2925", "#6b645a", "#fffdf8"
    c_color, c_recv, c_think, c_act, c_cons = "#2f4d6d", "#4f9c7e", "#d2693e", "#c48e9a", "#7b9aa8"
    petals = [("色", c_color), ("受", c_recv), ("想", c_think), ("行", c_act), ("识", c_cons)]
    stages = [
        ("薄壁", 102, "壁 15% · 空 85%", ""),
        ("中壁", 78, "壁 35% · 空 65%", ""),
        ("厚壁", 52, "壁 57% · 空 43%", ""),
        ("实心", 0, "壁 100% · 空 0", "空尽，不通；不成管"),
    ]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        '<desc id="desc">管壁由薄到厚再到实心的四段对照：五瓣不变，空腔渐小，实心则不通。</desc>',
        "<style>text{font-family:'Noto Serif CJK SC','Songti SC',serif;}</style>",
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{paper}"/>',
        text(60, 60, title, 32, ink, "start", 700),
        text(60, 98, "五瓣始终是五瓣；变的只是壁厚与空腔。壁越厚，空越小；到实心，空尽而通失。", 15, muted, "start"),
        text(60, 124, "这不是“越多越好”：管之所以为管，在壁闭合，也在空可通。", 13, muted, "start"),
        arrow(240, 168, 1560, 168, "#b7afa2", 1.4, 8),
        text(900, 150, "壁渐厚 · 空渐小 · 至实心", 14, muted),
    ]

    for i, (cx, (name, r_bore, detail, warning)) in enumerate(zip(centers, stages)):
        # inter-panel arrow
        if i < len(centers) - 1:
            parts.append(arrow(cx + r_out + 12, cy, centers[i + 1] - r_out - 12, cy, "#c9c0b3", 1.2, 7))
        # outer ring
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_out}" fill="#f4ecde" stroke="{ink}" stroke-width="2"/>')
        if r_bore > 0:
            # five annular petals
            for j, (label, color) in enumerate(petals):
                a0, a1 = 234 + j * 72, 234 + (j + 1) * 72
                d = sector_path(cx, cy, r_out, r_bore, a0, a1, cut=1.3)
                parts.append(f'<path class="petal" d="{d}" fill="{color}" fill-opacity="0.94" stroke="{ink}" stroke-width="1.1"/>')
            # bore
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_bore}" fill="none" stroke="{ink}" stroke-width="1.4"/>')
            parts.append(text(cx, cy + min(8, r_bore * 0.10), "空", max(12, min(24, r_bore * 0.26)), ink, "middle", 600))
            # seams
            for a in range(234, 234 + 360, 72):
                x1, y1 = _p(cx, cy, r_bore, a)
                x2, y2 = _p(cx, cy, r_out, a)
                parts.append(line(x1, y1, x2, y2, ink, 1.1))
        else:
            # solid: five pie sectors to the centre
            for j, (label, color) in enumerate(petals):
                a0, a1 = 234 + j * 72, 234 + (j + 1) * 72
                d = pie_sector_path(cx, cy, r_out, a0, a1, cut=0.8)
                parts.append(f'<path class="petal" d="{d}" fill="{color}" fill-opacity="0.96" stroke="{ink}" stroke-width="1.1"/>')
            for a in range(234, 234 + 360, 72):
                x1, y1 = _p(cx, cy, 0, a)
                x2, y2 = _p(cx, cy, r_out, a)
                parts.append(line(x1, y1, x2, y2, ink, 1.1))
            # tiny centre mark
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="3" fill="{ink}"/>')

        parts.append(text(cx, 540, name, 24, ink, "middle", 700))
        parts.append(text(cx, 574, detail, 13, muted, "middle"))
        if warning:
            parts.append(text(cx, 602, warning, 12, ACCENT, "middle", 600))
        else:
            parts.append(text(cx, 602, "五瓣完整，仍可通", 12, muted, "middle"))

    # legend
    parts.append(text(60, 790, "五蕴为壁：", 15, muted, "start"))
    lx = 210
    for label, color in petals:
        parts.append(f'<circle cx="{lx}" cy="785" r="10" fill="{color}" stroke="{ink}" stroke-width="0.8"/>')
        parts.append(text(lx + 20, 791, label, 16, ink, "start"))
        lx += 92
    parts.append(f'<circle cx="760" cy="785" r="10" fill="none" stroke="{ink}" stroke-width="1"/>')
    parts.append(text(780, 791, "空（通）", 16, ink, "start"))

    parts.append(text(60, 850, "薄壁、中壁、厚壁都还是管；到实心，五瓣虽在，空腔已无，通性随之失去。", 14, "#4f4a42", "start"))
    parts.append(text(60, 878, "管壁五瓣各 72°，沿管长通体；不是同心五层，也不是沿长度切五段。", 14, "#4f4a42", "start"))
    parts.append("</svg>")
    return "\n".join(parts)


def fusion_svg(title: str = "杯是杯，管是管：两种立体") -> str:
    """A semi-transparent 3D-ish scene: cup upright, pipe horizontal.

    This is a conceptual composite, not a physical apparatus. The cup and pipe
    keep their own wall counts; the sand ribbon links 色-as-bottom to 色-as-petal.
    """
    width, height = 1440, 960
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        '<desc id="desc">半透明同框示意：杯是杯的立体，管是管的立体；杯为色底加受想行识四瓣竖壁，管为色受想行识五瓣纵壁、横放；不合成一器。</desc>',
        FONT_STYLE,
        '<defs>',
        '<linearGradient id="paper" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#fbf7ef"/><stop offset="1" stop-color="#f1e9da"/>'
        '</linearGradient>',
        '<linearGradient id="cupGlass" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity=".78"/>'
        '<stop offset=".45" stop-color="#dcece9" stop-opacity=".36"/>'
        '<stop offset="1" stop-color="#9fc4bd" stop-opacity=".28"/>'
        '</linearGradient>',
        '<linearGradient id="pipeGlass" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity=".76"/>'
        '<stop offset=".5" stop-color="#e6f1ef" stop-opacity=".36"/>'
        '<stop offset="1" stop-color="#a9c8c2" stop-opacity=".28"/>'
        '</linearGradient>',
        '<radialGradient id="void" cx=".5" cy=".42" r=".7">'
        '<stop offset="0" stop-color="#d9ecf2" stop-opacity=".62"/>'
        '<stop offset="1" stop-color="#d9ecf2" stop-opacity=".06"/>'
        '</radialGradient>',
        '</defs>',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#paper)"/>',
    ]

    # title / subtitle
    parts.append(text(60, 70, title, 30, INK, "start", 700))
    parts.append(text(60, 106, "杯是杯的立体，管是管的立体；同以五蕴为壁，不合成一器。半透明只示意壁与腔。", 15, MUTED, "start"))
    parts.append(text(60, 132, "杯：色为底，空为容；管：色亦一瓣，空为通。四壁与五壁各自成立。", 13, MUTED, "start"))

    # ---------- cup: oblique, opening visible ----------
    geom, meta = oblique_cup_geometry(450, 235, 420, 690, 175, 68, 105, 36)
    parts.extend(geom)
    parts.append(text(450, 165, "杯 · 斜视", 15, MUTED))
    parts.append(text(285, 205, "受", 19, INK, weight=700))
    parts.append(text(370, 180, "想", 19, INK, weight=700))
    parts.append(text(530, 180, "行", 19, INK, weight=700))
    parts.append(text(615, 205, "识", 19, INK, weight=700))
    parts.append(text(430, 480, "容", 20, WATER_DEEP, weight=700))
    parts.append(f'<ellipse cx="430" cy="468" rx="80" ry="105" fill="none" stroke="{WATER_DEEP}" stroke-width="1" stroke-opacity="0.24" stroke-dasharray="4 6"/>')
    parts.append(line(420, 725, 420, 698, MUTED, 1))
    parts.append(text(420, 765, "色（底）", 16, INK, weight=700))

    # ---------- pipe ----------
    pipe_cx, pipe_cy = 1030, 470
    pipe_rx, pipe_ry = 55, 130
    pipe_left, pipe_right = 800, 1260
    parts.append(f'<ellipse cx="{pipe_cx}" cy="{pipe_cy + 150}" rx="270" ry="25" fill="{INK}" fill-opacity="0.07"/>')
    # body
    parts.append(
        f'<path d="M{pipe_left},{pipe_cy - pipe_ry} L{pipe_right},{pipe_cy - pipe_ry} '
        f'L{pipe_right},{pipe_cy + pipe_ry} L{pipe_left},{pipe_cy + pipe_ry} Z" '
        f'fill="url(#pipeGlass)" stroke="{INK}" stroke-width="1.3"/>'
    )
    # five longitudinal meridians: wall petals around the circumference, not layers
    band_edges = [340, 392, 444, 496, 548, 600]
    band_centers = [(band_edges[i] + band_edges[i + 1]) / 2 for i in range(5)]
    band_names = ["识", "行", "想", "受", "色"]
    band_colors = [BLUE, TEAL, SAGE, SAND2, SAND]
    for i in range(5):
        y = band_centers[i]
        d = f"M{pipe_left},{y} Q{pipe_cx},{y + 4} {pipe_right},{y}"
        parts.append(f'<path d="{d}" stroke="{band_colors[i]}" stroke-width="16" stroke-opacity="0.13" fill="none"/>')
        parts.append(f'<path d="{d}" stroke="{band_colors[i]}" stroke-width="3.2" stroke-opacity="0.92" fill="none"/>')
        parts.append(f'<circle cx="{pipe_left + 12}" cy="{y}" r="3.2" fill="{band_colors[i]}"/>')

    # left end cross-section: five sectors in perspective
    parts.append(f'<ellipse cx="{pipe_left}" cy="{pipe_cy}" rx="{pipe_rx}" ry="{pipe_ry}" fill="{WATER}" fill-opacity="0.22" stroke="{INK}" stroke-width="1.2"/>')
    parts.append(f'<g transform="translate({pipe_left} {pipe_cy}) scale(1 {pipe_ry / pipe_rx})">')
    for i, color in enumerate(PIPE_COLORS):
        a0, a1 = i * 72, (i + 1) * 72
        d = sector_path(0, 0, pipe_rx, 12, a0, a1, cut=1.4)
        parts.append(f'<path d="{d}" fill="{color}" fill-opacity="0.58" stroke="{INK}" stroke-width="0.8"/>')
    parts.append('</g>')
    parts.append(f'<ellipse cx="{pipe_left}" cy="{pipe_cy}" rx="12" ry="28" fill="{WATER_DEEP}" fill-opacity="0.18" stroke="none"/>')
    parts.append(text(pipe_left, 318, "截面五瓣", 12, MUTED))
    # right end
    parts.append(f'<ellipse cx="{pipe_right}" cy="{pipe_cy}" rx="{pipe_rx}" ry="{pipe_ry}" fill="{WATER}" fill-opacity="0.20" stroke="{INK}" stroke-width="1.2"/>')
    parts.append(f'<ellipse cx="{pipe_right}" cy="{pipe_cy}" rx="12" ry="28" fill="{WATER_DEEP}" fill-opacity="0.16" stroke="none"/>')

    # pipe labels outside right
    label_x = 1322
    for i, name in enumerate(band_names):
        y = (band_edges[i] + band_edges[i + 1]) / 2
        color = ACCENT if name == "色" else INK
        parts.append(line(pipe_right + 8, y, label_x - 10, y, MUTED, 0.8))
        parts.append(text(label_x, y + 5, name, 15, color, "start", 700 if name == "色" else 400))
    parts.append(text(pipe_cx, 300, "横放 · 五瓣沿管长纵分", 15, MUTED))
    parts.append(text(pipe_cx, 470, "通", 20, WATER_DEEP, weight=700))
    parts.append(text(pipe_cx, 640, "管 · 横", 15, MUTED))

    # center comparison block: same wall, different vessels; no physical bridge
    mid_x = 668
    parts.append(f'<circle cx="{mid_x}" cy="252" r="17" fill="none" stroke="{MUTED}" stroke-width="0.8"/>')
    parts.append(text(mid_x, 258, "同", 17, MUTED, weight=700))
    parts.append(text(mid_x, 286, "五蕴为壁", 13, MUTED))
    parts.append(f'<circle cx="{mid_x}" cy="336" r="17" fill="none" stroke="{MUTED}" stroke-width="0.8"/>')
    parts.append(text(mid_x, 342, "异", 17, MUTED, weight=700))
    parts.append(text(mid_x, 370, "杯：色在底", 12, MUTED))
    parts.append(text(mid_x, 392, "管：色在一瓣", 12, MUTED))
    parts.append(text(mid_x, 442, "色：同色，不同位", 13, "#8a5a3f", weight=700))
    parts.append(text(mid_x, 468, "杯是杯，管是管", 13, INK))
    parts.append(text(mid_x, 492, "同框，不合成一器", 12, MUTED))

    # bottom legend
    parts.append(line(60, 780, 1380, 780, INK, 0.8, "8 4"))
    parts.append(text(60, 810, "杯：色为底，四瓣竖壁；空为容。缺一瓣，水留不住。", 14, INK, "start"))
    parts.append(text(60, 838, "管：色受想行识五瓣纵壁，横放；色亦一瓣；空为通。缺一瓣，沿全长漏。", 14, INK, "start"))
    parts.append(text(60, 866, "同框：杯是杯，管是管；同用五蕴，不合成一器。不是五层，不是五段（五断）。", 13, MUTED, "start"))
    parts.append("</svg>")
    return "\n".join(parts)
