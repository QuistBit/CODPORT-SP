# A72 · Retained Training capture with A68 and X71

Use the E0660 baseline profile-src, its A38 client and unchanged single-map course and shutdown. Hash the whole file after exit. Keep the command stream, full origin/ABI checks and interval receipts with the new pair identities. The old E0660 hashes cannot authorize a different pair. X71 sources here were reviewed from Git revision in pins.json. The file pins include no private paths.

## Required switches

* Keep logfile=2, g_cod1FrameProfile=1, g_cod1AnimProfile=1 and g_cod1VmProfile=1. Keep E0660 cg_e0330Route=maps/training.bsp, s_e0331Pcm=1, ui_e0337ClickPregame=1, cl_anglespeedkey=0.1, sv_fps=20, g_skill=1, native modules and retained rendering controls. See iteration-0658/live.py and receipt.py, plus pins.json for the common settings. Verify actual renderer and paths in the leader manifest.
* Keep g_cod1QueueShadow, g_cod1QueueDirty, g_cod1QueueVerified, g_cod1VmSource and g_cod1VmBreakdown at zero. In A68 g_cod1_vm_profile53.h 45–55 and 194–218, breakdown forces detail. Extra modes invalidate A43Phase, which checks scan/dispatch counts and clock status. Disabling VM bypasses the profiler. Frame enables the early CURRENT binding. Only this binding measures A68. No additional SOURCE cvar is needed. Use the x86 MSVC COD1_GSC_TEST_WIP profile. Preserve A68's two GAME consumers gsc_fixture.c and g_cod1_gsc_test.c with all six replacements.
* Keep g_cod1SharedDObj, cg_cod1SharedDObjCompare and cg_cod1SharedDObjRender at zero. X71 needs both private replacements under cg_ents.c. Check true compiler includes on both sides. A setting omitted from report.json is listed under unreported. This is no proof of the runtime value. Require X72 to confirm mode zero in A30C field 18 and closure of 8/9/12/13 and the cache/blend counts on seven owners. Preserve A28C roles, A38S/C words, X71 transforms and complete X72 coverage.

## Size and traffic

| E0660 | bytes, LF | lines | OPT_FRAME / OPT_ANIM / OPT_VM53 bytes | A43 generations | early SOURCE | remaining bytes at max new traffic |
|---|---:|---:|---|---:|---:|---:|
| baseline | 4263812 | 25784 | 963577 / 1172020 / 306989 | 2205 | 6222 | 3650248 |
| candidate | 4304612 | 25883 | 982431 / 1180531 / 369133 | 2260 | 6517 | 3609448 |

No previously enabled stream can be removed under the same evidence contract. A40 needs the three sealed main, host and animation lanes including their final partial windows. A42 uses the native_other totals. OPT_VM53 is sampled per lane and at slow phases (8 ms), required by receipt.py, and insufficient for reconstructing all SOURCE calls. Do not filter the console, change flush cadence or enable detail. No added per-tick printing is needed. E0660 already omitted OPT_SOURCE55, OPT_BREAK55, OPT_QUEUE54 and OPT_DIRTY54. Retain the full raw log locally. Only the aggregate JSON needs transfer.

The 16 MiB ceiling comes from X71 inspect71.py, X72 gates.py and X73 clock73.py. A46 train37.py and wire38.py limits 38744 and 41992 apply to their selected tags. They do not bound total physical lines. A new measurement must independently confirm actual byte size. The estimate holds only at the retained volume of all other lines.

| Marker | records | per line × words | max payload bytes | emitter buffer |
|---|---:|---:|---:|---:|
| A64 | 32768 | 3 × 18 | 486 | 512 |
| A54 | 16384 | 6 × 9 | 486 | 512 |
| A52 | 16384 | 4 × 13 | 468 | 512 |
| X71 | 64 | two lines of 52 per record | 468 | 480 |

One space and up to eight hex digits per word. With decimal indices, tags and LF, longest new data lines are 500 bytes. Allowing 128 bytes per trailer or header gives at most 17883 additional lines and 8863156 bytes. No new line approaches 1024. This says nothing about occupancy. The root caps have historical headroom. The number of synchronous children and live X71 submissions still need independent confirmation. Old X72 checks covered 16 and 11 submissions respectively. Never truncate to fit.

## Verification

Run beside audio-a43, a52, a54, a60, a64 (all with audio- prefix). Keep assertions enabled.

```
python -I -B test.py BUILD/native-campaign-runtime
python -I -B volume.py CONSOLE REPORT_JSON SHA256
```

The first command verifies both pinned histories and two synthetic transport fixtures including empty child output and full-width values. Sixteen edited variants are rejected. The second command reads a complete new console and report. It requires the unprefixed E0660 format, epoch 1 and QPC 10000000 Hz. It checks shutdown adjacency A64 → A54 → A52 → A43 → A42, physical width, missing groups, bad flags, counts and checksums using existing decoders. It ties A52 to A43 early field 18 and A64 to roots plus children. X71 and other peer tags receive presence checks only. The preflight does not certify task meaning, peer checksums, final map closure, or a caller-provided digest on its own.

After preflight require the complete A46 archive and course cost receipts, then A68 source.py with the same archive, raw console and COST.json, A69 course.py with matching arm and interval, and X72 gates.py with console and SHA without history mode. Check A30 windows, A29/A34 commands and leaves, A28S/C, A38 and seven-owner course stages together. Do not add a child's time to inclusive SOURCE, equate a repeated tick with a repeated invocation, or use absent X71 rows as zero motion. A changed owner, incomplete final flush or different shutdown interval blocks the join.
