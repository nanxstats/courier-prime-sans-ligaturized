#!/usr/bin/env fontforge

import os
import sys

import fontforge
import psMat


STYLE_METADATA = {
    "Regular": ("Regular", "Regular", 400, 64),
    "Italic": ("Italic", "Regular", 400, 1),
    "Bold": ("Bold", "Bold", 700, 32),
    "BoldItalic": ("Bold Italic", "Bold", 700, 33),
}
CELL_WIDTH = 1228
PANOSE_MONOSPACED = 9


def replace_sfnt_name(font, key, value):
    names = [row for row in font.sfnt_names if row[1] != key]
    names.append(("English (US)", key, value))
    font.sfnt_names = tuple(names)


def normalize_encoded_glyph_widths(font):
    for glyph in font.glyphs():
        if glyph.unicode < 0 or glyph.width in (0, CELL_WIDTH):
            continue
        glyph.transform(psMat.scale(float(CELL_WIDTH) / glyph.width, 1.0))
        glyph.width = CELL_WIDTH

    inconsistent = [
        glyph.glyphname
        for glyph in font.glyphs()
        if glyph.unicode >= 0 and glyph.width not in (0, CELL_WIDTH)
    ]
    if inconsistent:
        raise ValueError(
            "encoded glyphs have inconsistent widths: %s" % ", ".join(inconsistent)
        )


def main():
    if len(sys.argv) != 4 or sys.argv[2] not in STYLE_METADATA:
        raise SystemExit("usage: compile_ufo.py INPUT_UFO STYLE OUTPUT_OTF")

    input_ufo, style, output_font = sys.argv[1:]
    full_style, weight, os2_weight, os2_style_map = STYLE_METADATA[style]
    font = fontforge.open(input_ufo)
    try:
        font.familyname = "Courier Prime Sans"
        font.fontname = "CourierPrimeSans-%s" % style
        font.fullname = "Courier Prime Sans %s" % full_style
        font.weight = weight
        font.os2_weight = os2_weight
        font.os2_stylemap = os2_style_map
        panose = list(font.os2_panose)
        panose[3] = PANOSE_MONOSPACED
        font.os2_panose = tuple(panose)
        replace_sfnt_name(font, "SubFamily", full_style)
        replace_sfnt_name(font, "Preferred Styles", full_style)
        replace_sfnt_name(font, "WWS Subfamily", full_style)
        if font["m"].width != CELL_WIDTH:
            raise ValueError("Courier Prime Sans character width changed")
        font["Q"].unlinkRef()
        for glyph_name in ("A", "Q", "zero"):
            font[glyph_name].removeOverlap()
            if font[glyph_name].selfIntersects():
                raise ValueError("failed to remove overlap from %s" % glyph_name)
        normalize_encoded_glyph_widths(font)
        os.makedirs(os.path.dirname(output_font), exist_ok=True)
        font.generate(output_font)
    finally:
        font.close()


if __name__ == "__main__":
    main()
