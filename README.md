# exploded-readme

Turns your GitHub profile into a phone taken apart in mid-air. Each app is a display layer with something moving on it, your stack is the logic board, your repositories are loose components, and your links are the screws.

<p align="center">
  <img src="docs/dark.png" width="48%" alt="Example profile in dark mode, on a green ground">
  <img src="docs/light.png" width="48%" alt="Example profile in light mode, on a yellow ground">
</p>

- Animated SVG only. Nothing is loaded from other servers, so nothing can go down.
- Every layer is a link.
- Separate colours for GitHub's dark and light mode.
- Animations stop for people who ask their system for less motion.
- Needs Python 3.9 or newer, and no packages.

## Make yours

1. Create a public repository with the same name as your GitHub username, and clone it. GitHub shows its README on your profile.
2. Clone this repository next to it and copy the example:

   ```
   git clone https://github.com/mucahitsimsek/exploded-readme
   cd exploded-readme
   cp profile.example.json profile.json
   ```

3. Put your own details into `profile.json`, then draw:

   ```
   python3 -m exploded profile.json --out ../your-username
   ```

4. Open the result, then commit and push your profile repository.

Run step 3 again whenever something changes. Only the part between the two `exploded-readme` comments is replaced, so text you add around it stays.

## profile.json

Only `name` and `intro` are required. Leave out a section and its layer disappears.

| Setting | What it is |
| --- | --- |
| `name` | Your name, one text per line |
| `intro` | One or two short lines under the name |
| `hint` | The small line below the intro |
| `apps` | Any number of layers: `name`, `lines` (up to two), `url`, `button`, `screen` |
| `stack` | Up to four groups: `name` and `items` |
| `parts` | Up to three repositories: `name`, `note`, `url`, `shape` |
| `links` | Up to five screws: `name` and `url` |
| `stack_title`, `parts_title` | The two headings |
| `colors` | `dark` and `light`, each with `ground` and `accent` |

`screen` is one of `tiles`, `ring`, `beam`, `gauge`, `code` or `chat`. `shape` is `chip`, `camera` or `battery`.

```json
"colors": {
  "dark": {"ground": "#0B4F3C", "accent": "#FFD84D"},
  "light": {"ground": "#FFC928", "accent": "#0D0C14"}
}
```

Text turns black or white by itself, depending on the ground. Long names shrink to fit.

## Add your own screen

A screen is a function in [`exploded/screens.py`](exploded/screens.py) that returns a flat 140 × 280 drawing and its CSS. Add it to `SCREENS` at the bottom of the file. The tilt, the frame and the hovering come for free.

## Good to know

- Text is drawn as outlines, because GitHub does not load fonts inside images. The bundled outlines cover Latin alphabets, including accents.
- To use another font on a Mac, run `swift fonts/dump_glyphs.swift YourFont.ttf 0 fonts/sans.json`, and the same for `bold.json`. Check that the font's licence allows it.

## Tests

```
python3 -m unittest
```

## License

The code is under the MIT License. The outlines in `fonts/` come from [Figtree](https://github.com/erikdkennedy/figtree) and stay under the [SIL Open Font License](fonts/OFL.txt).
