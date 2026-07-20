# Building a Pre-Delivery Validation Script (and Catching a Bug In It)

## Objective

Build an automated Tier-1 validation script — the kind run against a
dataset before it reaches a client or a training pipeline — and run it
against real annotation exports from this repo, rather than treating
validation as a one-off manual QA pass.

## What The Script Checks

`scripts/validate_dataset.py` parses CVAT's native XML export format
and checks for:

1. Zero-area / micro shapes (accidental single-pixel clicks)
2. Coordinates outside frame bounds
3. Duplicate track IDs active within the same frame
4. Track continuity gaps (missing frames within an otherwise-visible
   track)
5. Aspect ratio anomalies for a given label (e.g. a `person` box wider
   than it is tall, configurable per label via `--aspect-check`)

## First Run — A Real Bug, Not a Clean Result

Running the script against the autonomous driving dataset
(`annotations/av_driving_domain/`) produced:

```
Validated 5 tracks, 0 total shape instances.
PASS -- no structural issues found.
```

This looked clean, but it wasn't actually validating anything. The
script only understood `<box>` XML elements, and the AV dataset's
shapes are `<cuboid>` and `<polyline>` elements — entirely different
tags the script wasn't written to parse. It silently skipped every
shape in the file and then reported a pass on zero examined shapes.

**Why this matters more than a normal bug**: a validation script that
reports "PASS" while having checked nothing is more dangerous than no
script at all. It creates false confidence — a QA reviewer or client
seeing a passing result would reasonably assume the data had actually
been checked.

### The Fix

The script was modified to explicitly track any shape type it
encounters that it doesn't know how to validate, and to surface that
as a loud warning rather than a silent skip:

```
WARNING -- this validator only checks <box> shapes.
The following shape types were present but NOT validated:
    <cuboid>: 430 instances -- NOT CHECKED
    <polyline>: 396 instances -- NOT CHECKED
    -> A result of 'no issues found' below does NOT mean
       these shapes are clean.

PARTIAL PASS (see warning above) -- no issues found among
validated shape types.
```

The result is now honest about its own scope, even though it still
doesn't validate cuboids or polylines — a known, stated limitation
rather than a hidden one. Extending the script with real cuboid/
polyline geometry checks is a natural next step, not done here to keep
this exercise focused on the specific lesson: verify your tooling
before trusting its output, the same discipline applied to the
annotations themselves throughout this repo.

## Second Run — Real Findings On The Crowd Scene Dataset

Running the (now-honest) script against `annotations/crowd_scene_reference/`
(a crowd scene tracking dataset, which uses plain `<box>` shapes — full
annotation methodology for this dataset is documented in my other repo,
linked in this repo's README):

```
Validated 4169 tracks, 5107 total <box> shape instances.

FOUND 5 issue(s) among validated shape types:

  [ASPECT-RATIO] track 2505 (person) frame 293: width/height=1.05
  [ASPECT-RATIO] track 2507 (person) frame 294: width/height=1.05
  [ASPECT-RATIO] track 2518 (person) frame 295: width/height=1.05
  [ASPECT-RATIO] track 2529 (person) frame 296: width/height=1.05
  [ASPECT-RATIO] track 2540 (person) frame 297: width/height=1.01
```

### Reading This Result Correctly

All five flags cluster in a five-frame window (293-297) with ratios
only marginally over 1.0 (barely wider than tall) — not the extreme
ratios (2.0, 3.0+) that usually indicate a genuine drawing error.
Given the source scene shows people seated on and around a bench, the
most likely explanation is a person sitting, bending, or leaning during
exactly this frame range, which would legitimately produce a
wider-than-tall box with no error involved at all.

**This is the intended behavior of a Tier-1 automated check**: it
surfaces candidates for a human to review, it does not make the final
call. Auto-rejecting these five frames without checking the actual
footage would risk discarding correct annotations of a legitimate body
position.

## Takeaways

- An automated validation script is only as trustworthy as its own test
  coverage — running it against a format it doesn't fully understand
  and getting a "PASS" is a failure mode worth explicitly guarding
  against, not an edge case to ignore.
- Automated flags are inputs to human review, not automatic rejections
  — treating a Tier-1 hit as a guaranteed error (rather than a candidate
  for Tier-2 human judgment) would have discarded legitimate data here.
