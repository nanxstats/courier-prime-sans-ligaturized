# Agent guidelines

- This repo builds a customized, ligaturized Courier Prime Sans family.
- Source fonts are the four UFOs under `CourierPrimeSans/ufo/`: Regular,
  Italic, Bold, and Bold Italic.
- Courier Prime Code supplies only Regular and Italic designs. Patch `zero`
  with its slashed-zero design and `asterisk` with its lower, larger design.
  Derive Bold and Bold Italic changes from the matching Courier Prime Sans
  regular-to-bold weight delta; do not insert unmodified regular outlines into
  bold fonts.
- Work on staged UFO copies under `build/ufo/`; do not modify either upstream
  font checkout.
- Preserve Courier Prime Sans's 1228-unit character advance.
- Remove overlaps from `A`, `Q`, and `zero` during compilation so intersecting
  contours render as solid shapes.
- Preserve normal OpenType family metadata: Regular and Italic use weight 400;
  Bold and Bold Italic use weight 700 with matching style-selection bits.
- Expected outputs land in `fonts/` as `LigaCourierPrimeSans-Regular.otf`,
  `LigaCourierPrimeSans-Italic.otf`, `LigaCourierPrimeSans-Bold.otf`, and
  `LigaCourierPrimeSans-BoldItalic.otf`.
- Keep the ligature exclusions: `&&`, `~@`, `\/`, `.?`, `?:`, `?=`, `?.`,
  `??`, `;;`, `/\`.
- Reuse local Courier Prime Sans, Courier Prime Code, and Ligaturizer checkouts
  when available. Shallow-clone missing repositories and initialize only
  Ligaturizer's `fonts/fira` submodule with shallow history.
- Respect existing changes; never reset or revert unless explicitly told.
- Prefer fast read/search tools (`rg`, `rg --files`); avoid destructive commands.
- Use `apply_patch` for edits; keep ASCII; add comments only when clarifying
  non-obvious logic.
- Follow sandbox/approval rules; request escalation when network or restricted
  paths are required.
- No heavy formatting in replies; reference files with clickable code paths
  (for example, `fonts/LigaCourierPrimeSans-Regular.otf`).
- When automating, include validation or assertions where practical; summarize
  key outcomes succinctly.
