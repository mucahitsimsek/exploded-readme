"""Writes the README block that puts the pictures together."""
from html import escape

START = "<!-- exploded-readme:start -->"
END = "<!-- exploded-readme:end -->"


def picture(name, alt, share=1, url=None):
    """One slice. `share` is how many slices stand side by side."""
    width = "100%" if share == 1 else f"{int(10000 / share) / 100:g}%"
    html = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/exploded/{name}-dark.svg">'
            f'<img src="assets/exploded/{name}-light.svg" width="{width}" align="top" alt="{escape(alt)}"></picture>')
    return f'<a href="{escape(url)}">{html}</a>' if url else html


def block(slices):
    # One line on purpose: a line break between two slices would show up as a gap.
    return f'{START}\n<p align="center">{"".join(slices)}</p>\n{END}'


def insert(readme, new_block):
    """Replaces the old block, or puts the new one on top of an existing README."""
    if START in readme and END in readme:
        before, rest = readme.split(START, 1)
        return before + new_block + rest.split(END, 1)[1]
    return new_block + ("\n\n" + readme if readme.strip() else "\n")
