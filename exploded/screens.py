"""What a display layer can show. Flat 140 x 280 drawings, tilted later by the caller."""
import math

from .draw import circle, group, line, rect, text
from .theme import AQUA, BLACK, LIME, ORANGE, PINK, RED, WHITE


def tiles():
    """Tiles fall down four lanes and light up on the hit line."""
    css = "@keyframes fall{from{transform:translateY(-70px)}to{transform:translateY(290px)}}@keyframes hit{0%,100%{opacity:.35}50%{opacity:1}}"
    lanes = line("M35 0V280M70 0V280M105 0V280", "#4A3E9E", 1.5)
    tiles = "".join(
        group(rect((lane * 35 + 3, 0, 29, 58), color, 6), f"animation:fall 3.6s {-delay}s linear infinite")
        for lane, delay, color in ((0, 0, WHITE), (2, .9, PINK), (1, 1.8, WHITE), (3, 2.7, LIME), (3, .5, WHITE), (0, 2.2, PINK)))
    hit = rect((0, 226, 140, 5), LIME, extra='style="animation:hit .9s infinite"')
    return rect((0, 0, 140, 280), "#1C1458") + lanes + tiles + hit, css


def ring():
    """The level ring closes while the stats grow."""
    css = ("@keyframes ring{0%{stroke-dashoffset:.9}70%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:.9}}"
           "@keyframes grow{0%{transform:scaleX(.15)}70%,92%{transform:scaleX(1)}100%{transform:scaleX(.15)}}")
    arc = circle((70, 92), 44, "none", 'stroke="#0B5A54" stroke-width="13"')
    arc += line("M70 48A44 44 0 1 1 69.9 48", LIME, 13, 'pathLength="1" stroke-dasharray="1" style="animation:ring 5s infinite"')
    label = text("UP", (70, 104), 34, WHITE, "bold", "middle")
    stats = "".join(
        rect((18, 168 + 25 * i, 104, 12), "#0B5A54", 6)
        + rect((18, 168 + 25 * i, w, 12), color, 6, 'style="transform-origin:18px 0;animation:grow 5s infinite"')
        for i, (w, color) in enumerate(((96, PINK), (70, AQUA), (84, ORANGE), (58, WHITE))))
    return rect((0, 0, 140, 280), "#063B38") + arc + label + stats, css


def beam():
    """A beam leaves the lamp, turns at two mirrors and lights the target."""
    css = ("@keyframes beam{0%,10%{stroke-dashoffset:1;opacity:1}55%,88%{stroke-dashoffset:0;opacity:1}96%,100%{stroke-dashoffset:0;opacity:0}}"
           "@keyframes lit{0%,52%{opacity:0;transform:scale(.3)}60%,88%{opacity:1;transform:scale(1)}96%,100%{opacity:0;transform:scale(.3)}}")
    dots = "".join(circle((28 + 28 * c, 40 + 40 * r), 1.8, "#8A6A2F") for c in range(4) for r in range(6))
    path = "M28 240V160H112V72"
    ray = "".join(line(path, color, w, 'pathLength="1" stroke-dasharray="1" style="animation:beam 5s linear infinite"')
                   for color, w in ((ORANGE, 11), ("#FFF2B8", 5)))
    mirrors = line("M16 172L40 148M100 172L124 148", WHITE, 8)
    target = circle((112, 62), 15, "none", 'stroke="#8A6A2F" stroke-width="5"')
    target += group(circle((112, 62), 27, ORANGE, 'opacity=".5"') + circle((112, 62), 15, "#FFF2B8"), "transform-origin:112px 62px;animation:lit 5s infinite")
    return rect((0, 0, 140, 280), "#2B1A08") + dots + ray + mirrors + rect((15, 234, 26, 26), ORANGE, 7) + target, css


def gauge():
    """The needle climbs to the limiter over a bouncing level meter."""
    css = ("@keyframes rev{0%{transform:rotate(-120deg)}40%{transform:rotate(60deg)}46%{transform:rotate(20deg)}70%,78%{transform:rotate(118deg)}74%,82%{transform:rotate(102deg)}100%{transform:rotate(-120deg)}}"
           "@keyframes bounce{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}")
    ticks = ""
    for i in range(9):
        a = math.radians(-210 + 30 * i)
        ticks += line(f"M{70 + 40 * math.cos(a):.1f} {92 + 40 * math.sin(a):.1f}L{70 + 50 * math.cos(a):.1f} {92 + 50 * math.sin(a):.1f}", RED if i > 6 else WHITE, 5)
    needle = group(line("M70 98V56", RED, 7), "transform-origin:70px 92px;animation:rev 5s infinite")
    bars = "".join(
        rect((16 + 14 * i, 180, 9, 78), RED if i > 5 else WHITE, 4, f'style="transform-origin:0 258px;animation:bounce {.5 + (i * 7 % 5) * .13:.2f}s {-i * .17:.2f}s infinite"')
        for i in range(8))
    return rect((0, 0, 140, 280), BLACK) + ticks + needle + circle((70, 92), 8, WHITE) + bars, css


def code():
    """Lines of code write themselves."""
    css = "@keyframes type{0%{stroke-dashoffset:1}60%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:1}}"
    rows = ((20, 78, PINK), (32, 108, WHITE), (32, 92, AQUA), (44, 118, WHITE), (44, 80, LIME), (32, 70, WHITE), (20, 40, PINK), (20, 96, AQUA), (32, 114, WHITE))
    body = "".join(
        line(f"M{x1} {42 + 25 * i}H{x2}", color, 9, f'pathLength="1" stroke-dasharray="1" style="animation:type 6s {i * .22:.2f}s both infinite"')
        for i, (x1, x2, color) in enumerate(rows))
    return rect((0, 0, 140, 280), "#17151F") + body, css


def chat():
    """Messages pop up one after another."""
    css = "@keyframes pop{0%,8%{transform:scale(0)}16%,90%{transform:scale(1)}100%{transform:scale(0)}}"
    bubbles = ((14, 40, 82, 34, WHITE), (50, 86, 76, 34, LIME), (14, 132, 98, 50, WHITE), (40, 194, 86, 34, LIME))
    body = "".join(
        rect((x, y, w, h), color, 13, f'style="transform-origin:{x if x < 20 else x + w}px {y + h}px;animation:pop 6s {i * .6:.1f}s both infinite"')
        for i, (x, y, w, h, color) in enumerate(bubbles))
    return rect((0, 0, 140, 280), "#123B5C") + body, css


SCREENS = {"tiles": tiles, "ring": ring, "beam": beam, "gauge": gauge, "code": code, "chat": chat}
