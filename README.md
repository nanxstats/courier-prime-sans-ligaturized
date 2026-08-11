# Courier Prime Sans Ligaturized

[Courier Prime Sans](https://github.com/quoteunquoteapps/CourierPrimeSans)
customized with character designs from
[Courier Prime Code](https://github.com/quoteunquoteapps/CourierPrimeCode) and
programming ligatures from [Fira Code](https://github.com/tonsky/FiraCode) via
[Ligaturizer](https://github.com/ToxicFrog/Ligaturizer).

The result keeps Courier Prime Sans's letterforms and 1228-unit monospaced
advance while adding two coding-oriented character changes:

- The plain zero is replaced by Courier Prime Code's slashed zero.
- The asterisk uses Courier Prime Code's lower, larger design.

Courier Prime Code provides Regular and Italic source designs. For Bold and
Bold Italic, the build applies the corresponding regular design changes to the
matching bold Courier Prime Sans outlines. The added zero slash is thickened by
the difference between Courier Prime Sans's regular and bold stem widths. This
retains the weight and italic construction of all four Sans variants.

## Screenshots

<p align="center">
<img src="documentation/screenshot-matrix.gif" width="92%">
</p>

<!--
clear; sleep 2; text='The Matrix has you...'; for ((i=1; i<=${#text}; i++)); do printf '%s' "$text[$i]"; sleep "0.$((RANDOM % 11 + 2))"; done; sleep 2
-->

![](documentation/screenshot-btop.png)

## Install

Install with Homebrew:

```bash
brew install --cask nanxstats/tap/font-courier-prime-sans-ligaturized
```

Or install the generated fonts from `fonts/` using your OS font manager.
The repository generates:

- `LigaCourierPrimeSans-Regular.otf`
- `LigaCourierPrimeSans-Italic.otf`
- `LigaCourierPrimeSans-Bold.otf`
- `LigaCourierPrimeSans-BoldItalic.otf`

### VS Code

In VS Code, press `Cmd` + `Shift` + `P`, select
`Preferences: Open User Settings (JSON)`, and configure:

```json
"editor.fontFamily": "'Liga Courier Prime Sans', monospace",
"editor.fontLigatures": "'calt', 'liga'",
"terminal.integrated.fontFamily": "'Liga Courier Prime Sans', monospace",
"terminal.integrated.fontLigatures.enabled": true,
```

### Ghostty

Open Ghostty settings (`Cmd` + `,`) and set:

```ini
font-family = Liga Courier Prime Sans
```

Press `Cmd` + `Shift` + `,` to reload the configuration.

## Build

Run `make` or `make build` in the repository root. The build requires `git`,
Python 3, FontForge, and FontTools (`ttx`).

The Makefile will:

- Reuse local `CourierPrimeSans/`, `CourierPrimeCode/`, and `Ligaturizer/`
  checkouts when present. Missing repositories are shallow-cloned from their
  upstream GitHub repositories.
- Initialize only Ligaturizer's `fonts/fira` submodule, with shallow history.
- Copy the four Courier Prime Sans UFOs into `build/ufo/`, leaving the upstream
  checkout unchanged.
- Patch `zero` and `asterisk` from the matching Courier Prime Code design and
  derive appropriately weighted Bold and Bold Italic outlines.
- Compile the patched UFOs to intermediate OTFs with explicit Regular, Italic,
  Bold, and Bold Italic names, weights, and style-selection metadata.
- Merge overlapping contours in `A`, `Q`, and `zero` so their intersections
  render solidly.
- Normalize every encoded spacing glyph to the 1228-unit cell width so font
  metadata and font discovery tools classify the output as monospaced, and set
  the corresponding PANOSE and fixed-pitch metadata explicitly.
- Stage the OTFs under `Ligaturizer/fonts/courier-prime-sans/` and rename the
  output family to `Liga Courier Prime Sans`.
- Add Fira Code ligatures without copying its ordinary character glyphs, while
  omitting the exclusions below.
- Validate the expected source glyph contour counts, 1228-unit character
  advance, intermediate files, and final files.
- Copy the four completed OTFs to `fonts/`.

`make cleanup` removes generated intermediates and any source checkout created
by the Makefile, but preserves pre-existing local checkouts and final fonts.
`make clean` also removes the generated `fonts/` directory.

### Dropped ligatures

These ligatures are intentionally omitted:

`&&`, `~@`, `\/`, `.?`, `?:`, `?=`, `?.`, `??`, `;;`, `/\`
