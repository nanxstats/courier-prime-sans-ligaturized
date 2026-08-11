#!/usr/bin/env fontforge

import sys
from glob import glob
from pathlib import Path


LIGATURIZER_DIR = Path(__file__).resolve().parents[1] / "Ligaturizer"
sys.path.insert(0, str(LIGATURIZER_DIR))

import ligaturize


EXCLUDED_LIGATURES = {
    ("ampersand", "ampersand"),
    ("asciitilde", "at"),
    ("backslash", "slash"),
    ("period", "question"),
    ("question", "colon"),
    ("question", "equal"),
    ("question", "period"),
    ("question", "question"),
    ("semicolon", "semicolon"),
    ("slash", "backslash"),
}
RENAMED_FONTS = {
    "fonts/courier-prime-sans/CourierPrimeSans-*.otf": "Liga Courier Prime Sans",
}


def main():
    available = {tuple(spec["chars"]) for spec in ligaturize.ligatures}
    missing = EXCLUDED_LIGATURES - available
    if missing:
        raise ValueError("Ligaturizer is missing expected exclusions: %r" % sorted(missing))
    ligaturize.ligatures[:] = [
        spec
        for spec in ligaturize.ligatures
        if tuple(spec["chars"]) not in EXCLUDED_LIGATURES
    ]
    for pattern, family_name in RENAMED_FONTS.items():
        files = sorted(glob(pattern))
        if not files:
            raise ValueError("pattern did not match any fonts: %s" % pattern)
        for input_font in files:
            ligaturize.ligaturize_font(
                input_font,
                ligature_font_file=None,
                output_dir="fonts/output",
                prefix=None,
                output_name=family_name,
                copy_character_glyphs=False,
                scale_character_glyphs_threshold=0.1,
            )


if __name__ == "__main__":
    main()
