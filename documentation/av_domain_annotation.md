# Specialized Domain Annotation: Autonomous Driving (Cuboids + Lane Polylines)

## Objective

Practice domain-specific annotation conventions for autonomous driving,
using CVAT's Cuboid and Polyline tools rather than general-purpose
bounding boxes — following the domain rules that make this annotation
type useful for real AV perception systems (3D orientation, lane
geometry, appropriate class scoping).

## Source Clip

- 1280x720, 30fps highway dashcam footage
- Task scoped to 200 frames (~6.7 seconds) for focused practice
- Contains: 2 lead vehicles, 1 motorcyclist entering mid-clip, visible
  curving lane markings

## Annotations Produced

```
Track 0 [car]:        200 frames (0-199), cuboid, depth offset ~68.5px
Track 1 [car]:        200 frames (0-199), cuboid, depth offset ~72.2px
Track 2 [motorcycle]: 30 frames (170-199), cuboid, depth offset ~120.8px
Track 3 [lane_marking]: 198 frames, polyline, 4 points/frame
Track 4 [lane_marking]: 198 frames, polyline, 4 points/frame
```

## Domain Rules Applied

**Cuboids over bounding boxes, with verified 3D geometry.** Each
vehicle's cuboid has a measurably different front-face and back-face
x-position (68-121 pixel depth offset), confirmed by parsing the
exported XML directly rather than relying on visual inspection —
proving these are genuine 3D wireframes, not flat boxes relabeled as
cuboids.

**Rider + vehicle as a single class.** The motorcyclist is labeled
`motorcycle` as one combined object rather than split into separate
`person` and `bicycle` labels — the autonomous driving convention,
since the perception system needs to reason about it as one physical
unit for trajectory prediction.

**Track scoped to actual appearance window.** The motorcycle track
correctly starts at frame 170 (when it enters the scene) rather than
being backfilled from frame 0 — avoiding a fabricated presence claim
for frames where the object wasn't actually there.

## A Real Correction Made Mid-Exercise

The first annotation pass produced lane polylines with only 2 points
each — a straight line connecting the start and end of the visible
lane marking. Checking the actual exported coordinates:

```
frame 1:  389.98,522.41 ; 615.20,352.75   (2 points only)
```

Since the road in this clip visibly curves, a 2-point straight line
cuts across that curve rather than tracing it — the same principle as
a loose bounding box, applied to line geometry instead of area.

**Fix applied**: redrew both lane polylines with 4 points each,
placed at the visible bends in the road. Re-exporting and checking the
slope between consecutive segments on the corrected version:

```
segment 1: slope = -0.781
segment 2: slope = -0.822
segment 3: slope = -0.778
```

The close-but-not-identical slopes confirm the points are tracing a
genuine (if gentle) curve rather than sitting on a perfectly straight
line — matching the actual road geometry in this section of the clip.

## Known Limitation

No occlusion event occurred for either tracked vehicle within this
200-frame window, so occlusion handling (verified extensively in the
crowd-scene exercise in this same repo) wasn't re-tested here. A full
production AV annotation job would need to confirm occlusion handling
specifically in 3D cuboid form, since estimating a hidden vehicle's
full 3D extent is a materially harder judgment call than estimating a
hidden 2D box.
