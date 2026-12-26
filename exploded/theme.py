"""Materials of the phone, and the colours that change between dark and light mode."""
from dataclasses import dataclass

LIME = "#E8FF5A"
PINK = "#FF7AC6"
AQUA = "#4DE3D0"
ORANGE = "#FF8A3D"
RED = "#FF4B4B"
WHITE = "#FFFFFF"
BLACK = "#0D0C14"
EDGE = "#33313F"
METAL = "#C9CCDA"
METAL_SIDE = "#7E8198"
CHIP_COLORS = (LIME, AQUA, PINK, ORANGE)

_LIGHT_GROUND = 0.36    # grounds brighter than this get dark text


@dataclass(frozen=True)
class Theme:
    name: str
    ground: str
    accent: str

    @property
    def ink(self):
        return BLACK if _luminance(self.ground) > _LIGHT_GROUND else WHITE

    @property
    def accent_ink(self):
        return BLACK if _luminance(self.accent) > _LIGHT_GROUND else WHITE


def _luminance(color):
    channels = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    linear = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in channels]
    return .2126 * linear[0] + .7152 * linear[1] + .0722 * linear[2]
