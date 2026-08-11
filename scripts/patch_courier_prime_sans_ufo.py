#!/usr/bin/env python3

import argparse
import copy
import itertools
import math
import plistlib
import xml.etree.ElementTree as ET
from pathlib import Path


GLYPHS = ("zero", "asterisk")


def points(contour):
    return list(contour.findall("point"))


def xy(point):
    return float(point.attrib["x"]), float(point.attrib["y"])


def aligned(reference, candidate):
    reference_points = points(reference)
    candidate_points = points(candidate)
    if len(reference_points) != len(candidate_points):
        return math.inf, None

    best = (math.inf, None)
    for sequence in (candidate_points, list(reversed(candidate_points))):
        for offset in range(len(sequence)):
            rotated = sequence[offset:] + sequence[:offset]
            # Reversing a UFO contour also moves segment types to the opposite
            # on-curve points. Match the on/off-curve pattern here; the exact
            # segment types would incorrectly reject an otherwise compatible
            # contour with opposite winding.
            if any(
                (left.get("type") is None) != (right.get("type") is None)
                for left, right in zip(reference_points, rotated)
            ):
                continue
            cost = sum(
                (xy(left)[0] - xy(right)[0]) ** 2
                + (xy(left)[1] - xy(right)[1]) ** 2
                for left, right in zip(reference_points, rotated)
            )
            if cost < best[0]:
                best = cost, rotated
    return best


def match_contours(reference, candidate):
    if len(candidate) < len(reference):
        raise ValueError("not enough candidate contours")

    pairings = {}
    for left_index, left in enumerate(reference):
        for right_index, right in enumerate(candidate):
            pairings[left_index, right_index] = aligned(left, right)

    best = (math.inf, None)
    for indices in itertools.permutations(range(len(candidate)), len(reference)):
        costs = [
            pairings[index, candidate_index][0]
            for index, candidate_index in enumerate(indices)
        ]
        if all(math.isfinite(cost) for cost in costs) and sum(costs) < best[0]:
            best = sum(costs), indices
    if best[1] is None:
        raise ValueError("could not match compatible contours")

    matches = [
        (candidate_index, pairings[index, candidate_index][1])
        for index, candidate_index in enumerate(best[1])
    ]
    return matches


def read_glyph(ufo, glyph_name):
    path = ufo / "glyphs" / (glyph_name + ".glif")
    return path, ET.parse(path)


def write_glyph(path, tree):
    ET.indent(tree, space="  ")
    tree.write(path, encoding="UTF-8", xml_declaration=True)


def replace_outline(target_tree, design_tree):
    target_root = target_tree.getroot()
    old_outline = target_root.find("outline")
    new_outline = copy.deepcopy(design_tree.getroot().find("outline"))
    target_root.remove(old_outline)
    target_root.append(new_outline)


def stem_width(ufo):
    with (ufo / "fontinfo.plist").open("rb") as handle:
        values = plistlib.load(handle).get("postscriptStemSnapV", [])
    if not values:
        raise ValueError("missing postscriptStemSnapV in %s" % ufo)
    return max(values)


def contour_thickness(contour):
    coordinates = [xy(point) for point in points(contour)]
    center_x = sum(point[0] for point in coordinates) / len(coordinates)
    center_y = sum(point[1] for point in coordinates) / len(coordinates)
    xx = sum((point[0] - center_x) ** 2 for point in coordinates)
    yy = sum((point[1] - center_y) ** 2 for point in coordinates)
    xy_sum = sum(
        (point[0] - center_x) * (point[1] - center_y) for point in coordinates
    )
    angle = 0.5 * math.atan2(2 * xy_sum, xx - yy)
    normal_x, normal_y = -math.sin(angle), math.cos(angle)
    distances = [
        (x - center_x) * normal_x + (y - center_y) * normal_y
        for x, y in coordinates
    ]
    return max(distances) - min(distances)


def embolden_added_contour(contour, weight_delta):
    contour_points = points(contour)
    coordinates = [xy(point) for point in contour_points]
    center_x = sum(point[0] for point in coordinates) / len(coordinates)
    center_y = sum(point[1] for point in coordinates) / len(coordinates)
    xx = sum((point[0] - center_x) ** 2 for point in coordinates)
    yy = sum((point[1] - center_y) ** 2 for point in coordinates)
    xy_sum = sum(
        (point[0] - center_x) * (point[1] - center_y) for point in coordinates
    )
    angle = 0.5 * math.atan2(2 * xy_sum, xx - yy)
    normal_x, normal_y = -math.sin(angle), math.cos(angle)
    distances = [
        (x - center_x) * normal_x + (y - center_y) * normal_y
        for x, y in coordinates
    ]
    thickness = max(distances) - min(distances)
    if thickness <= 0:
        raise ValueError("added contour has no measurable stroke width")
    scale = (thickness + weight_delta) / thickness
    for point, (x, y), distance in zip(contour_points, coordinates, distances):
        adjustment = distance * (scale - 1)
        point.set("x", str(round(x + normal_x * adjustment)))
        point.set("y", str(round(y + normal_y * adjustment)))


def apply_bold_delta(bold_tree, regular_tree, design_tree, weight_delta):
    bold_outline = bold_tree.getroot().find("outline")
    regular_outline = regular_tree.getroot().find("outline")
    design_outline = design_tree.getroot().find("outline")
    bold_contours = list(bold_outline.findall("contour"))
    regular_contours = list(regular_outline.findall("contour"))
    design_contours = list(design_outline.findall("contour"))

    bold_matches = match_contours(bold_contours, regular_contours)
    matched_design = set()
    for bold_contour, (_, regular_points) in zip(bold_contours, bold_matches):
        regular_proxy = copy.deepcopy(bold_contour)
        for proxy, regular_point in zip(points(regular_proxy), regular_points):
            proxy.set("x", regular_point.get("x"))
            proxy.set("y", regular_point.get("y"))
        design_index, design_points = match_contours(
            [regular_proxy], design_contours
        )[0]
        matched_design.add(design_index)
        for bold_point, regular_point, design_point in zip(
            points(bold_contour), regular_points, design_points
        ):
            bold_x, bold_y = xy(bold_point)
            regular_x, regular_y = xy(regular_point)
            design_x, design_y = xy(design_point)
            bold_point.set("x", str(round(bold_x + design_x - regular_x)))
            bold_point.set("y", str(round(bold_y + design_y - regular_y)))

    for index, contour in enumerate(design_contours):
        if index not in matched_design:
            added = copy.deepcopy(contour)
            embolden_added_contour(added, weight_delta)
            bold_outline.append(added)


def validate_bold_asterisk(regular, bold):
    _, regular_tree = read_glyph(regular, "asterisk")
    _, bold_tree = read_glyph(bold, "asterisk")
    regular_contours = list(
        regular_tree.getroot().find("outline").findall("contour")
    )
    bold_contours = list(bold_tree.getroot().find("outline").findall("contour"))
    matches = match_contours(bold_contours, regular_contours)
    for bold_contour, (regular_index, _) in zip(bold_contours, matches):
        if contour_thickness(bold_contour) <= contour_thickness(
            regular_contours[regular_index]
        ):
            raise ValueError("bold asterisk stroke is not thicker than regular")


def patch_style(regular, bold, design, weight_delta):
    for glyph_name in GLYPHS:
        regular_path, regular_tree = read_glyph(regular, glyph_name)
        bold_path, bold_tree = read_glyph(bold, glyph_name)
        _, design_tree = read_glyph(design, glyph_name)
        apply_bold_delta(bold_tree, regular_tree, design_tree, weight_delta)
        replace_outline(regular_tree, design_tree)
        write_glyph(regular_path, regular_tree)
        write_glyph(bold_path, bold_tree)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sans-ufo-dir", type=Path, required=True)
    parser.add_argument("--code-ufo-dir", type=Path, required=True)
    args = parser.parse_args()

    sans = args.sans_ufo_dir
    code = args.code_ufo_dir
    regular = sans / "Courier Prime Sans.ufo"
    bold = sans / "Courier Prime Sans Bold.ufo"
    italic = sans / "Courier Prime Sans Italic.ufo"
    bold_italic = sans / "Courier Prime Sans Bold Italic.ufo"
    weight_delta = stem_width(bold) - stem_width(regular)
    if weight_delta <= 0:
        raise ValueError("bold stem width must exceed regular stem width")

    patch_style(regular, bold, code / "Courier Prime Code.ufo", weight_delta)
    patch_style(
        italic,
        bold_italic,
        code / "Courier Prime Code Italic.ufo",
        weight_delta,
    )
    validate_bold_asterisk(regular, bold)
    validate_bold_asterisk(italic, bold_italic)

    for ufo in (regular, italic, bold, bold_italic):
        for glyph_name in GLYPHS:
            _, tree = read_glyph(ufo, glyph_name)
            expected = 3 if glyph_name == "zero" else 5
            actual = len(tree.getroot().find("outline").findall("contour"))
            if actual != expected:
                raise ValueError(
                    "%s/%s has %d contours, expected %d"
                    % (ufo.name, glyph_name, actual, expected)
                )


if __name__ == "__main__":
    main()
