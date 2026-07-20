# Specialized Domain Annotation & QA Pipeline — Obed Alfred

## About

Financial Analyst transitioning into data annotation and data analysis.
This repo is a companion to my primary annotation portfolio
([video-annotation-portfolio](https://github.com/Obedalfred8381/video-annotation-portfolio)),
focused specifically on domain-specialized annotation and pre-delivery
quality assurance tooling.

## What's In This Repository

Two connected exercises, documenting real work encountered mid-task
rather than only a polished final result:

1. **Specialized domain annotation (autonomous driving)** — cuboid and
   lane-polyline annotation on dashcam footage, including a real
   correction made to lane-tracing point density mid-exercise.
2. **Pre-delivery dataset validation** — a tested Python validation
   script, run against both the autonomous driving data above and a
   crowd-scene tracking dataset, including a real bug caught in the
   script itself (a silent false "PASS" on shape types it didn't
   understand).

```
specialized-domain-and-qa-pipeline/
├── README.md
├── media/
│   └── av_driving_clip.mp4
├── annotations/
│   ├── av_driving_domain/           # cuboid + polyline XML export
│   └── crowd_scene_reference/       # reference dataset used to
│                                    # demonstrate the validation script
│                                    # (full annotation process for this
│                                    # dataset is documented in my other
│                                    # repo, linked above)
├── scripts/
│   └── validate_dataset.py
└── documentation/
    ├── av_domain_annotation.md
    └── validation_script_findings.md
```

## Skills Demonstrated

- Domain-specific annotation: 3D cuboids with verified depth geometry
  (confirmed by parsing exported XML, not visual inspection), lane
  polylines with curve-appropriate point density
- Writing and debugging a pre-delivery validation script — including
  catching a false-pass bug in the validator itself before treating its
  output as trustworthy
- Correctly distinguishing an automated QA flag (a candidate for human
  review) from a confirmed error (an automatic rejection) — applied to
  a real result, not a hypothetical
- Verification discipline: every claim in this repo's documentation is
  checked against the actual exported XML data

## How To Read This Repo

Short on time? Read `documentation/validation_script_findings.md` first
— it covers a QA tool that initially misreported its own coverage,
caught and fixed, plus a real judgment call on an automated flag that
turned out not to be an error.

## Related Work

- [video-annotation-portfolio](https://github.com/Obedalfred8381/video-annotation-portfolio) —
  model-assisted annotation pipeline (YOLOv8 + CVAT), full crowd-scene
  tracking documentation
- Document annotation portfolio (sentiment analysis, NER, scanned
  documents, invoices, KYC forms — Label Studio, Doccano, CVAT):
  [link to other repos here]
