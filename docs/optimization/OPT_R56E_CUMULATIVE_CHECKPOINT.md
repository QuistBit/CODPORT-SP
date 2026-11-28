# OPT R56E — cumulative verification checkpoint

Baseline R56A3B c35553c32221885b2117123cf6ac90b9bef9a6dc; reviewed head 642ef89976ff7bfd45e78ecc0b322d73e5fe6e4e. GitHub compare reports 11 commits ahead, 0 behind, seven changed paths (four VM source files, two R56B1 test files, one R56B1 report). No master/pathfinder change in this range. GitHub combined status and PR-triggered workflow run queries returned empty; this is not CI success.

## Actual local verification, 2026-11-28

Extracted function text checked by FNV-1a against connector source: old animation_length_ratio (990 bytes, 6aee05b9), current animation_length_ratio (1192 bytes, 628306cd), animation_namespace_atom_find56 (502 bytes, a621b9fb).
Local fixture in /mnt/data/r56e used these functions unchanged except macro renaming the old ratio. GCC C11 O2 and Clang C11 O2 with -Wall -Wextra -Werror; Clang O1 ASan+UBSan with -fno-sanitize-recover=all. All three compiled and ran.
Each run: 2,499,170 ratio comparisons (frames 0..4096, fps 0..121, rounding 0..4; compare status, bits and exact flag, plus null output rejection); 43,872 lookup comparisons across 16 sizes 0..4096, duplicates, gaps, hits, misses and reversed unsorted arrays. Totals: 7,497,510 ratio and 131,616 lookup comparisons, zero mismatches or sanitizer findings. Fixture models only the namespace layout and symbolic rounding constants, not full runtime or host callbacks. No timing benchmark.

R56D1 whole-program binding loop appends increasing expression indices; scoped function-admission path retains linear first-match behavior. R56D2 uses uint64_t for scaled residue (normalized denominator <=4095), preserving the rounding and exactness decisions. Resource authority checks unchanged in both diffs.

## Outstanding verification

R56B1 has a repository fixture and prior report. R56B2/B3/C1/C2 changes are present in the branch; earlier reported standalone test totals for those steps are not independently reproduced at this checkpoint. The complete Results evaluator, collector, native callbacks and context cancellation must be tested together; no claim of full GAME compilation, gameplay validation or FPS improvement. R56A3B is the comparison baseline, not a re-test of all preceding R56A changes.

Before merging to master: compile GAME in the normal Windows environment; test training from a fresh SP launch without special cfg, grenade pickups, obstacle course including seven-actor ladder descent, transition to us_intro; compare identical Deck launch settings and R55/R56 timing logs (worst-frame and p95/p99, not average FPS alone). If any regression, isolate B/C/D changes individually. Do not mix R57 load-time changes into this baseline until it is measured. Pathfinder remains paused.
