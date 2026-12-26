"""Usage: python3 -m exploded profile.json --out path/to/your/profile/repo"""
import argparse
import sys
from pathlib import Path

from . import config
from .board import board_picture
from .draw import MissingGlyph
from .parts import part_picture, screw_picture, title_picture
from .phone import app_picture, hero_picture
from .readme import block, insert, picture


def slices(profile):
    """(file name, README html, draw function) for every slice, top to bottom."""
    yield "name", picture("name", " ".join(profile.name + profile.intro)), lambda t: hero_picture(t, profile)
    for i, app in enumerate(profile.apps):
        name = f"app-{i + 1}"
        alt = " ".join((f"{app.name}:", *app.lines))
        yield name, picture(name, alt, url=app.url), lambda t, a=app, n=i + 1: app_picture(t, a, n)
    if profile.stack:
        alt = ". ".join(f"{entry.name}: {entry.items}" for entry in profile.stack)
        yield "stack", picture("stack", alt), lambda t: board_picture(t, profile, len(profile.apps) + 1)
    if profile.parts:
        yield "parts", picture("parts", profile.parts_title), lambda t: title_picture(t, profile.parts_title)
    count = len(profile.parts)
    for i, part in enumerate(profile.parts):
        name = f"part-{i + 1}"
        yield name, picture(name, f"{part.name}: {part.note}", count, part.url), lambda t, p=part, n=i: part_picture(t, p, n, count)
    links = len(profile.links)
    for i, link in enumerate(profile.links):
        name = f"link-{i + 1}"
        yield name, picture(name, link.name, links, link.url), lambda t, k=link, n=i: screw_picture(t, k, n, links)


def build(profile, out):
    drawn = [(name, html, {t.name: draw(t) for t in profile.themes}) for name, html, draw in slices(profile)]
    assets = out / "assets" / "exploded"
    assets.mkdir(parents=True, exist_ok=True)
    for name, _, versions in drawn:
        for theme, content in versions.items():
            (assets / f"{name}-{theme}.svg").write_text(content, encoding="utf-8")
    readme = out / "README.md"
    current = readme.read_text(encoding="utf-8") if readme.exists() else ""
    readme.write_text(insert(current, block(html for _, html, _ in drawn)), encoding="utf-8")
    return len(drawn)


def main():
    parser = argparse.ArgumentParser(prog="exploded", description="Draws your profile README as an exploded phone.")
    parser.add_argument("config", type=Path, help="your profile.json")
    parser.add_argument("--out", type=Path, default=Path("."), help="folder of your profile repository")
    options = parser.parse_args()
    try:
        count = build(config.load(options.config), options.out)
    except (config.ConfigError, MissingGlyph, OSError) as error:
        sys.exit(f"exploded: {error}")
    print(f"Drew {count} slices and updated {options.out / 'README.md'}")


if __name__ == "__main__":
    main()
