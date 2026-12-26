"""Loose parts: your repositories as phone components, and your links as screws."""
from .draw import WIDTH, circle, fit, group, iso, line, rect, shape, slab, svg, text
from .phone import FLOAT_CSS, floating, soft
from .theme import AQUA, BLACK, EDGE, LIME, METAL, METAL_SIDE, PINK, RED, WHITE

_TITLE_HEIGHT = 80
_PART_HEIGHT = 270
_SCREW_HEIGHT = 170
_CORNER = 28


def _camera():
    css = "@keyframes rec{50%{opacity:.15}}@keyframes glint{50%{transform:translate(5px,5px)}}"
    at = (141, 22)
    lens = lambda x, y: (circle((x, y), 25, EDGE) + circle((x, y), 19, BLACK) + circle((x, y), 11, "#3B34C9")
                         + circle((x - 5, y - 5), 4, WHITE, 'style="animation:glint 4s ease-in-out infinite"'))
    face = lens(36, 36) + lens(94, 36) + lens(36, 94) + circle((94, 94), 11, RED, 'style="animation:rec 1.4s infinite"')
    return slab((130, 130), at, (METAL, METAL_SIDE), 16, 32) + iso(face, at), css


def _battery():
    css = "@keyframes charge{0%{transform:scaleY(.12)}80%,100%{transform:scaleY(1)}}"
    at = (172, 18)
    level = rect((12, 14, 66, 136), LIME, 8, 'style="transform-origin:0 150px;animation:charge 4s ease-in-out infinite"')
    bolt = shape("M50 48L26 88H43L38 118L64 76H47Z", BLACK)
    face = rect((12, 14, 66, 136), "#2D2B3A", 8) + level + bolt
    return slab((90, 164), at, (BLACK, EDGE), 16, 16) + iso(rect((30, -7, 30, 8), METAL, 2), at) + iso(face, at), css


def _chip():
    css = "@keyframes write{0%{stroke-dashoffset:1}60%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:1}}"
    at = (141, 26)
    pins = "".join(rect((12 + 19 * i, -8, 9, 142), METAL, 2) + rect((-8, 12 + 19 * i, 142, 9), METAL, 2) for i in range(6))
    rows = "".join(
        line(f"M22 {32 + 21 * i}H{end}", color, 8, f'pathLength="1" stroke-dasharray="1" style="animation:write 4s {i * .3:.1f}s both infinite"')
        for i, (end, color) in enumerate(((104, AQUA), (84, WHITE), (98, WHITE), (62, PINK))))
    return iso(pins, (at[0], at[1] + 12)) + slab((126, 126), at, (BLACK, EDGE), 14, 12) + iso(rows, at), css


PART_SHAPES = {"camera": _camera, "battery": _battery, "chip": _chip}


def title_picture(theme, title):
    body = rect((0, 0, WIDTH, _TITLE_HEIGHT), theme.ground)
    body += text(title, (46, 56), fit(title, 46, WIDTH - 92, "bold"), theme.ink, "bold")
    return svg((WIDTH, _TITLE_HEIGHT), body, "", title)


def part_picture(theme, part, order, count):
    w = WIDTH / count
    drawing, css = PART_SHAPES[part.shape]()
    centred = group(floating(drawing, order), transform=f"translate({w / 2 - 141:.1f} 0)")
    label = text(part.name, (w / 2, 222), fit(part.name, 26, w - 24, "bold"), theme.ink, "bold", "middle")
    label += soft(text(part.note, (w / 2, 249), fit(part.note, 18, w - 24), theme.ink, "sans", "middle"))
    body = rect((0, 0, w, _PART_HEIGHT), theme.ground) + centred + label
    return svg((w, _PART_HEIGHT), body, FLOAT_CSS + css, part.name)


def _screw_ground(w, position, count):
    """Rounded at the outer corners, so the last row closes the poster."""
    left = _CORNER if position == 0 else 0
    right = _CORNER if position == count - 1 else 0
    h = _SCREW_HEIGHT
    return f"M0 0H{w}V{h - right}Q{w} {h} {w - right} {h}H{left}Q0 {h} 0 {h - left}Z"


def screw_picture(theme, link, position, count):
    w, middle = WIDTH / count, WIDTH / count / 2
    ground = shape(_screw_ground(w, position, count), theme.ground)
    thread = rect((middle - 11, 62, 22, 44), METAL_SIDE, 5) + line("".join(f"M{middle - 13} {76 + 9 * i}L{middle + 13} {71 + 9 * i}" for i in range(4)), EDGE, 3)
    head = "".join(iso(circle((0, 0), 30, METAL_SIDE), (middle, 48 + dy)) for dy in range(10, 0, -1)) + iso(circle((0, 0), 30, METAL), (middle, 48))
    slot = group(line("M-15 0H15M0 -15V15", BLACK, 8), f"animation:turn 5s {position * .5:.1f}s cubic-bezier(.6,0,.2,1) infinite")
    label = text(link.name, (middle, 140), fit(link.name, 22, w - 16, "bold"), theme.ink, "bold", "middle")
    css = "@keyframes turn{0%,30%{transform:rotate(0)}70%,100%{transform:rotate(360deg)}}"
    return svg((w, _SCREW_HEIGHT), ground + thread + head + iso(slot, (middle, 48)) + label, css, link.name)
