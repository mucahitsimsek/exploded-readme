"""Small SVG building blocks shared by every layer of the phone."""
import json
from html import escape
from pathlib import Path

WIDTH = 846
_FONTS = Path(__file__).resolve().parent.parent / "fonts"
_GLYPHS = {name: json.loads((_FONTS / f"{name}.json").read_text(encoding="utf-8")) for name in ("sans", "bold")}

class MissingGlyph(ValueError):
    """The bundled font has no outline for a character."""


_BASE_CSS = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def _glyph(font, character):
    glyph = _GLYPHS[font].get(character)
    if glyph is None:
        raise MissingGlyph(f'the font cannot draw "{character}"; Latin letters, digits and punctuation work')
    return glyph


def fit(content, size, max_width, font="sans"):
    """The largest size up to `size` at which the text fits into `max_width`."""
    width = text_width(content, size, font)
    return size if width <= max_width else size * max_width / width


def text_width(content, size, font="sans"):
    return sum(_glyph(font, c)["w"] for c in content) * size / 1000


def text(content, at, size, fill, font="sans", anchor="start"):
    """Text as outlines, so it looks the same on every machine."""
    x, y = at
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * text_width(content, size, font)
    parts, cursor = [], 0
    for c in content:
        glyph = _glyph(font, c)
        if glyph["d"]:
            parts.append(f'<path transform="translate({cursor:.0f})" d="{glyph["d"]}"/>')
        cursor += glyph["w"]
    scale = size / 1000
    return f'<g transform="translate({x:.1f} {y}) scale({scale:.4f})" fill="{fill}">{"".join(parts)}</g>'


def rect(box, fill, radius=0, extra=""):
    x, y, w, h = box
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" {extra}/>'


def circle(at, r, fill, extra=""):
    return f'<circle cx="{at[0]}" cy="{at[1]}" r="{r}" fill="{fill}" {extra}/>'


def line(d, color, width, extra=""):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round" {extra}/>')


def shape(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def group(content, css="", transform="", name=""):
    attributes = "".join(
        f' {key}="{value}"' for key, value in (("class", name), ("style", css), ("transform", transform)) if value)
    return f"<g{attributes}>{content}</g>"


def svg(size, body, css="", title=""):
    w, h = size
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img"><title>{escape(title)}</title><style>{css}{_BASE_CSS}</style>{body}</svg>')


def iso(content, at):
    """Lays flat content on the isometric plane. Its (0, 0) corner lands on `at`."""
    return f'<g transform="matrix(.866 .5 -.866 .5 {at[0]} {at[1]})">{content}</g>'


def slab(size, at, colors, depth, radius=20):
    """A rounded plate with thickness, seen from above. Colours are (top, side)."""
    w, h = size
    top, side = colors
    plate = lambda dy, fill: iso(rect((0, 0, w, h), fill, radius), (at[0], at[1] + dy))
    return "".join(plate(dy, side) for dy in range(depth, 0, -1)) + plate(0, top)


def clipped(content, box, radius, name):
    x, y, w, h = box
    return (f'<clipPath id="{name}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}"/></clipPath>'
            f'<g clip-path="url(#{name})">{content}</g>')
