"""
validate_dataset.py

Pre-delivery validation for CVAT "for video 1.1" (XML) annotation exports.

Implements the automated Tier-1 checks from a real annotation QA pipeline:
    1. Zero-area / micro shapes (accidental clicks)
    2. Coordinates outside frame bounds
    3. Duplicate track IDs active in the same frame
    4. Track continuity gaps (frames where a "visible" track has no
       corresponding shape, without being explicitly marked outside)
    5. Aspect ratio anomalies for box-type shapes (configurable per label --
       e.g. a "person" box wider than tall is usually a sign of an error)

This does NOT replace human QA. It catches the class of structural /
geometric errors that are tedious and error-prone for a human reviewer
to find by scrubbing frame by frame, so review time can be spent on
judgment calls (correct class? correct occlusion call?) instead of
arithmetic.

USAGE
    python validate_dataset.py --xml annotations.xml \
        --frame-width 1280 --frame-height 720 \
        --aspect-check person:tall
"""

import argparse
import xml.etree.ElementTree as ET
from collections import defaultdict


def get_box_corners(shape):
    """Return (xtl, ytl, xbr, ybr) for <box> elements."""
    return (
        float(shape.get("xtl")),
        float(shape.get("ytl")),
        float(shape.get("xbr")),
        float(shape.get("ybr")),
    )


def validate(xml_path, frame_width, frame_height, aspect_rules):
    tree = ET.parse(xml_path)
    root = tree.getroot()
    tracks = root.findall("track")

    issues = []
    unvalidated_shape_types = defaultdict(int)

    # --- Per-frame track ID collision map: frame -> [(track_id, label)] ---
    frame_presence = defaultdict(list)

    for track in tracks:
        track_id = track.get("id")
        label = track.get("label")

        # Flag any shape types present in this track that this validator
        # does not know how to check, so silent gaps are never reported
        # as a clean pass.
        for child in track:
            if child.tag != "box":
                unvalidated_shape_types[child.tag] += 1

        boxes = track.findall("box")
        for shape in boxes:
            frame = int(shape.get("frame"))
            outside = shape.get("outside") == "1"

            if outside:
                continue  # not actually present this frame

            frame_presence[frame].append((track_id, label))

            xtl, ytl, xbr, ybr = get_box_corners(shape)
            width = xbr - xtl
            height = ybr - ytl

            # CHECK 1: Zero-area / micro shapes
            if width <= 1 or height <= 1:
                issues.append(
                    f"[ZERO-AREA] track {track_id} ({label}) frame {frame}: "
                    f"{width:.1f}x{height:.1f}px"
                )

            # CHECK 2: Out of frame bounds
            if xtl < 0 or ytl < 0 or xbr > frame_width or ybr > frame_height:
                issues.append(
                    f"[OUT-OF-BOUNDS] track {track_id} ({label}) frame {frame}: "
                    f"box=({xtl:.1f},{ytl:.1f},{xbr:.1f},{ybr:.1f}) "
                    f"frame_size=({frame_width}x{frame_height})"
                )

            # CHECK 5: Aspect ratio anomaly (only for labels we have a rule for)
            if label in aspect_rules and height > 0:
                ratio = width / height
                expected = aspect_rules[label]
                if expected == "tall" and ratio > 1.0:
                    issues.append(
                        f"[ASPECT-RATIO] track {track_id} ({label}) frame {frame}: "
                        f"width/height={ratio:.2f} (expected taller than wide)"
                    )

        # CHECK 4: Track continuity gaps
        frame_nums = sorted(int(b.get("frame")) for b in boxes if b.get("outside") != "1")
        if frame_nums:
            expected_range = set(range(frame_nums[0], frame_nums[-1] + 1))
            actual = set(frame_nums)
            gaps = sorted(expected_range - actual)
            if gaps:
                issues.append(
                    f"[TRACK-GAP] track {track_id} ({label}): "
                    f"missing frames {gaps[:10]}"
                    f"{'...' if len(gaps) > 10 else ''} "
                    f"({len(gaps)} total gap frames)"
                )

    # CHECK 3: Duplicate track IDs active in the same frame
    # (True duplicate = same track_id appearing twice in one frame's
    # presence list -- shouldn't be structurally possible in valid CVAT
    # XML, but worth checking for corrupted/hand-edited exports)
    for frame, entries in frame_presence.items():
        ids = [e[0] for e in entries]
        seen = set()
        for tid in ids:
            if tid in seen:
                issues.append(f"[DUPLICATE-ID] track {tid} appears twice in frame {frame}")
            seen.add(tid)

    return (
        issues,
        len(tracks),
        sum(len(v) for v in frame_presence.values()),
        unvalidated_shape_types,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", required=True)
    parser.add_argument("--frame-width", type=int, required=True)
    parser.add_argument("--frame-height", type=int, required=True)
    parser.add_argument(
        "--aspect-check",
        action="append",
        default=[],
        help="label:tall to flag boxes wider than tall for that label",
    )
    args = parser.parse_args()

    aspect_rules = {}
    for rule in args.aspect_check:
        label, expected = rule.split(":")
        aspect_rules[label] = expected

    issues, track_count, box_count, unvalidated = validate(
        args.xml, args.frame_width, args.frame_height, aspect_rules
    )

    print(f"Validated {track_count} tracks, {box_count} total <box> shape instances.\n")

    if unvalidated:
        print("WARNING -- this validator only checks <box> shapes.")
        print("The following shape types were present but NOT validated:")
        for shape_type, count in unvalidated.items():
            print(f"    <{shape_type}>: {count} instances -- NOT CHECKED")
        print(
            "    -> A result of 'no issues found' below does NOT mean "
            "these shapes are clean.\n"
            "    -> Extend this script (or use a cuboid/polyline-aware "
            "checker) before treating this as a full pass.\n"
        )

    if not issues:
        status = "PASS" if not unvalidated else "PARTIAL PASS (see warning above)"
        print(f"{status} -- no issues found among validated shape types.")
    else:
        print(f"FOUND {len(issues)} issue(s) among validated shape types:\n")
        for issue in issues:
            print(" ", issue)
