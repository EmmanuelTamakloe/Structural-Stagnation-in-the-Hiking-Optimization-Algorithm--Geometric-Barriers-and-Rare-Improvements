# Source provenance

This document records the upstream source files inspected for the manuscript *Structural Stagnation in the Hiking Optimization Algorithm: Geometric Barriers and Rare Improvements*. The machine-readable identities and file digests are in `source_pins.json`.

## Original continuous HOA source

- Repository: [DayoSun/The-Hiking-Optimization-Algorithm](https://github.com/DayoSun/The-Hiking-Optimization-Algorithm)
- Commit: `a780b58c574f5855fe588e6151ef6aa50a11426a`
- File: [HOA_v2.m](https://github.com/DayoSun/The-Hiking-Optimization-Algorithm/blob/a780b58c574f5855fe588e6151ef6aa50a11426a/HOA_v2.m)
- Git blob hash: `b43987bbf95b486aeb93dae49cc689c0cdc2720d`
- SHA-256: `c1c21c98324094fc1cc32f70316b80c5921256676f38a2328685acf9c99118b7`
- Recorded file size: 3,553 bytes.

The manuscript inspects the integer angle draw, the radian tangent call and the sweep-factor draw in this pinned source. The Python HOA-R model uses the released radian convention. The separate native GNU Octave script uses the unmodified upstream source. Obtain the raw file at the pinned commit and place it in `native_verification/source/HOA_v2.m`. Follow the root README to check its hash and run the native verification.

## Binary derivative inspected in the manuscript

- Repository: [nazpashaei/BHOA-CM](https://github.com/nazpashaei/BHOA-CM)
- Commit: `75b71f693078e4f9a7dc72a5baafc2f7e95ef491`
- File: [BinarHiking-GA.R](https://github.com/nazpashaei/BHOA-CM/blob/75b71f693078e4f9a7dc72a5baafc2f7e95ef491/BinarHiking-GA.R)
- Git blob hash: `f2d8706bf202c54fe3d222341a9e332d2b023e23`
- SHA-256: `830cdb064320dba5ffbcadae9105f9c90cd9b90be1d9f7638bd6cd93c3d0c4d9`
- Recorded file size: 10,155 bytes.

The R source was inspected for its angle and sweep conventions. Its additional transfer and genetic operators are not included in the Python HOA experiments, and this file is not required to execute the reproducibility workflow.

## Scope of source verification

The source records identify the exact file versions used in the source inspection. The historical source hashes are retained unchanged in `source_pins.json`. The independent native Octave result is recorded separately under `native_verification/`. The upstream source files themselves are not redistributed in this archive. The Python notebooks do not require them or external benchmark data.

The Python reproductions use the stated update conventions and their own seeded random streams. The native Octave check uses three independent native runs on centered Sphere. The two comparisons therefore assess the implementation and numerical behavior rather than bitwise agreement between different random-number generators.
