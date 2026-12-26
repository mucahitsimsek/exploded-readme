"""The phone: its glass with your name on top, and one display layer per app."""
from .draw import WIDTH, circle, clipped, fit, group, iso, line, rect, shape, slab, svg, text, text_width
from .screens import SCREENS
from .theme import BLACK, EDGE

LAYER_HEIGHT = 264
_SIZE = (140, 280)
_COLUMN_X = 700                      # the back corner of every layer
_CORNERS = (458, 579, 700, 821)      # where the four corners fall, left to right
_BEZEL = 6
_NAME_SIZE = 150
_NAME_ROW = 144
_TEXT_WIDTH = 390                    # room left of the phone
SOFT = 'opacity=".8"'

FLOAT_CSS = ("@keyframes float{0%,100%{transform:translateY(-4px)}50%{transform:translateY(5px)}}"
             "@keyframes apart{from{transform:translateY(-130px);opacity:0}to{transform:translateY(0);opacity:1}}")


def guides(theme, height, start=0, corners=_CORNERS):
    """Dashed assembly lines."""
    return line("".join(f"M{x} {start}V{height}" for x in corners), theme.ink, 2, 'stroke-dasharray="3 9" opacity=".5"')


def floating(content, order):
    """Layers slide apart when the page opens, then hover."""
    hover = group(content, f"animation:float 6s {-order * .9:.1f}s ease-in-out infinite")
    return group(hover, f"animation:apart .9s {order * .16:.2f}s cubic-bezier(.2,.8,.2,1) both")


def soft(content):
    return f"<g {SOFT}>{content}</g>"


def rounded_top(height, color):
    return shape(f"M0 {height}V28Q0 0 28 0H{WIDTH - 28}Q{WIDTH} 0 {WIDTH} 28V{height}Z", color)


def _glass(theme, top):
    w, h = _SIZE
    at = (_COLUMN_X, top)
    glare = shape("M-60 0H-20L-120 280H-160ZM-8 0H4L-96 280H-108Z", theme.ink, 'opacity=".45"')
    glare = clipped(group(glare, "animation:sheen 5s 1.2s ease-in-out infinite"), (0, 0, w, h), 20, "glass")
    pane = rect((0, 0, w, h), theme.ink, 20, 'fill-opacity=".16"') + glare
    pane += rect((1, 1, w - 2, h - 2), "none", 19, f'stroke="{theme.ink}" stroke-width="2.5"')
    pane += rect((47, 12, 46, 13), BLACK, 7) + circle((84, 18.5), 3, EDGE)
    rim = iso(rect((0, 0, w, h), "none", 20, f'stroke="{theme.ink}" stroke-width="2" opacity=".5"'), (at[0], at[1] + 7))
    return rim + iso(pane, at)


def hero_picture(theme, profile):
    name_bottom = 152 + _NAME_ROW * (len(profile.name) - 1)
    top = name_bottom + 54
    height = top + 250
    css = FLOAT_CSS + "@keyframes sheen{0%,20%{transform:translateX(0)}70%,100%{transform:translateX(330px)}}"
    size = min(fit(row, _NAME_SIZE, WIDTH - 90, "bold") for row in profile.name)
    words = "".join(
        text(row, (42, name_bottom - _NAME_ROW * i), size, theme.ink, "bold") for i, row in enumerate(reversed(profile.name)))
    y = name_bottom + 112
    for row in profile.intro:
        words += text(row, (48, y), fit(row, 25, _TEXT_WIDTH, "bold"), theme.ink, "bold")
        y += 34
    words += soft(text(profile.hint, (48, y + 8), fit(profile.hint, 21, _TEXT_WIDTH), theme.ink))
    lines = guides(theme, height, top + 75, _CORNERS[:1]) + guides(theme, height, top + 105, _CORNERS[1:])
    body = rounded_top(height, theme.ground) + lines + floating(_glass(theme, top), 0) + words
    return svg((WIDTH, height), body, css, " ".join(profile.name))


def app_picture(theme, app, order):
    w, h = _SIZE
    at = (_COLUMN_X, 22)
    content, css = SCREENS[app.screen]()
    screen = clipped(content, (_BEZEL, _BEZEL, w - 2 * _BEZEL, h - 2 * _BEZEL), 15, "screen")
    display = slab(_SIZE, at, (BLACK, EDGE), 10) + iso(screen, at)
    body = rect((0, 0, WIDTH, LAYER_HEIGHT), theme.ground) + guides(theme, LAYER_HEIGHT)
    return svg((WIDTH, LAYER_HEIGHT), body + floating(display, order) + _callout(theme, app), FLOAT_CSS + css, app.name)


def _callout(theme, app):
    out = text(app.name, (46, 84), fit(app.name, 46, _TEXT_WIDTH, "bold"), theme.ink, "bold")
    rows = (text(row, (48, 120 + 28 * i), fit(row, 22, _TEXT_WIDTH), theme.ink) for i, row in enumerate(app.lines[:2]))
    label = f"{app.button} ↗"
    width = round(text_width(label, 20, "bold")) + 36
    out += soft("".join(rows)) + rect((48, 172, width, 42), theme.accent, 21)
    out += text(label, (66, 200), 20, theme.accent_ink, "bold")
    return out + line(f"M{48 + width + 12} 193H440L472 178", theme.ink, 2.5) + circle((472, 178), 5, theme.ink)
