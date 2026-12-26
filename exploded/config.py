"""Reads profile.json and explains what is wrong with it."""
import json
import re
from dataclasses import dataclass, field

from .parts import PART_SHAPES
from .screens import SCREENS
from .theme import CHIP_COLORS, Theme

MAX_PARTS = 3
MAX_LINKS = 5
_COLOR = re.compile(r"#[0-9a-fA-F]{6}")
_DEFAULT_THEMES = {
    "dark": {"ground": "#0B4F3C", "accent": "#FFD84D"},
    "light": {"ground": "#FFC928", "accent": "#0D0C14"},
}


class ConfigError(ValueError):
    """Something in profile.json needs fixing."""


@dataclass(frozen=True)
class App:
    name: str
    url: str
    lines: tuple
    button: str = "Open"
    screen: str = "code"


@dataclass(frozen=True)
class StackGroup:
    name: str
    items: str


@dataclass(frozen=True)
class Part:
    name: str
    url: str
    note: str = ""
    shape: str = "chip"


@dataclass(frozen=True)
class Link:
    name: str
    url: str


@dataclass(frozen=True)
class Profile:
    name: tuple
    intro: tuple
    themes: tuple
    hint: str = "Click a layer to open it."
    stack_title: str = "Logic board"
    parts_title: str = "Open source"
    apps: tuple = field(default=())
    stack: tuple = field(default=())
    parts: tuple = field(default=())
    links: tuple = field(default=())


def load(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ConfigError(f"{path.name} is not valid JSON: {error}") from error
    return parse(data)


def parse(data):
    if not isinstance(data, dict):
        raise ConfigError("the file must contain one JSON object")
    data = dict(data)
    themes = _themes(data.pop("colors", {}))
    lists = {
        "apps": _items(data, "apps", App),
        "stack": _items(data, "stack", StackGroup, len(CHIP_COLORS)),
        "parts": _items(data, "parts", Part, MAX_PARTS),
        "links": _items(data, "links", Link, MAX_LINKS),
    }
    profile = _build(Profile, {**data, **lists, "themes": themes}, "profile")
    _check_choice([app.screen for app in profile.apps], SCREENS, "screen")
    _check_choice([part.shape for part in profile.parts], PART_SHAPES, "shape")
    return profile


def _items(data, key, kind, limit=None):
    items = data.pop(key, [])
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise ConfigError(f'"{key}" must be a list of objects')
    if limit and len(items) > limit:
        raise ConfigError(f'"{key}" has room for {limit}, found {len(items)}')
    return tuple(_build(kind, item, f"{key}[{i}]") for i, item in enumerate(items))


def _build(kind, values, where):
    known = set(kind.__dataclass_fields__)
    unknown = sorted(set(values) - known)
    if unknown:
        raise ConfigError(f'{where}: unknown setting "{unknown[0]}"')
    values = {key: tuple(value) if isinstance(value, list) else value for key, value in values.items()}
    _check_texts(kind, values, where)
    try:
        return kind(**values)
    except TypeError as error:
        raise ConfigError(f"{where}: {str(error).split('() ')[-1]}") from error


def _check_texts(kind, values, where):
    for key, value in values.items():
        expected = kind.__dataclass_fields__[key].type
        if expected is str and not isinstance(value, str):
            raise ConfigError(f'{where}: "{key}" must be a text')
        if key in ("name", "intro", "lines") and expected is tuple:
            if not isinstance(value, tuple) or not all(isinstance(row, str) for row in value):
                raise ConfigError(f'{where}: "{key}" must be a list of texts, one per line')
        if key == "url" and not value.startswith(("https://", "http://", "mailto:")):
            raise ConfigError(f'{where}: "url" must start with https://')


def _check_choice(used, allowed, what):
    for name in used:
        if name not in allowed:
            raise ConfigError(f'unknown {what} "{name}", choose from: {", ".join(allowed)}')


def _themes(colors):
    if not isinstance(colors, dict) or set(colors) - set(_DEFAULT_THEMES):
        raise ConfigError('"colors" may only contain "dark" and "light"')
    themes = []
    for name, defaults in _DEFAULT_THEMES.items():
        chosen = {**defaults, **colors.get(name, {})}
        if set(chosen) != set(defaults) or not all(_COLOR.fullmatch(str(c)) for c in chosen.values()):
            raise ConfigError(f'colors.{name} takes "ground" and "accent", written like #1A2B3C')
        themes.append(Theme(name, **chosen))
    return tuple(themes)
