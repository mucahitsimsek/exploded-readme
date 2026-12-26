"""The logic board: up to four groups of your stack as chips, with a readable list below."""
from .draw import WIDTH, circle, fit, iso, line, rect, slab, svg, text, text_width
from .phone import FLOAT_CSS, floating, guides
from .theme import BLACK, CHIP_COLORS, EDGE, LIME, METAL

_SIZE = (360, 260)
_AT = (500, 44)
_GUIDE_ENDS = ((458, 78), (579, 100), (700, 169))
_CHIP_BOXES = ((28, 28, 150, 92), (212, 28, 120, 78), (212, 146, 120, 82), (42, 150, 132, 82))
_TRACES = ("M178 60H212", "M178 84H196V170H212", "M103 120V150", "M174 200H212", "M272 106V146",
           "M50 120V244H200", "M332 60H348V244H240", "M120 28V12H300V28")
_LIST_TOP = 430
_LIST_ROW = 38


def _chip(name, color, box):
    x, y, w, h = box
    corner = (_AT[0] + .866 * (x - y), _AT[1] + .5 * (x + y) - 10)
    pins = "".join(rect((x + 10 + 14 * i, y - 6, 6, h + 12), METAL, 1) for i in range((w - 14) // 14))
    label = text(name, (w / 2, h / 2 + 10), fit(name, 29, w - 18, "bold"), BLACK, "bold", "middle")
    return iso(pins, _AT) + slab((w, h), corner, (color, EDGE), 10, 9) + iso(label + circle((13, 13), 4, BLACK), corner)


def _circuit():
    copper = "".join(line(d, "#3F6B5C", 5) for d in _TRACES)
    pulses = "".join(
        line(d, LIME, 5, f'pathLength="100" stroke-dasharray="14 100" style="animation:pulse 2.4s {-i * .37:.2f}s linear infinite"')
        for i, d in enumerate(_TRACES))
    holes = "".join(circle(at, 6, METAL) + circle(at, 3, BLACK) for at in ((14, 14), (346, 14), (14, 246), (346, 246)))
    return copper + pulses + holes


def _stack_list(theme, stack):
    column = 84 + max(text_width(entry.name, 23, "bold") for entry in stack) + 24
    out = ""
    for i, entry in enumerate(stack):
        y = _LIST_TOP + _LIST_ROW * i
        out += rect((48, y - 18, 22, 22), CHIP_COLORS[i], 6, f'stroke="{BLACK}" stroke-width="2"')
        out += text(entry.name, (84, y), 23, theme.ink, "bold")
        out += text(entry.items, (column, y), fit(entry.items, 23, WIDTH - 46 - column), theme.ink)
    return out


def board_picture(theme, profile, order):
    height = _LIST_TOP + _LIST_ROW * len(profile.stack) - 2
    css = FLOAT_CSS + "@keyframes pulse{from{stroke-dashoffset:14}to{stroke-dashoffset:-100}}"
    lines = "".join(guides(theme, end, 0, (x,)) for x, end in _GUIDE_ENDS)
    plate = slab(_SIZE, _AT, ("#12372D", "#0A211B"), 9, 16) + iso(_circuit(), _AT)
    chips = "".join(_chip(e.name, color, box) for e, color, box in zip(profile.stack, CHIP_COLORS, _CHIP_BOXES))
    title = text(profile.stack_title, (46, 84), fit(profile.stack_title, 46, 330, "bold"), theme.ink, "bold")
    body = rect((0, 0, WIDTH, height), theme.ground) + lines + floating(plate + chips, order) + title
    return svg((WIDTH, height), body + _stack_list(theme, profile.stack), css, profile.stack_title)
