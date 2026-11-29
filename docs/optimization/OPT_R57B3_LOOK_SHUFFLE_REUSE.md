# OPT R57B3 — reuse the placed Look/Shuffle clips in GAME

Base commit `1572c35849ca70de81fc78f1b7843bff7a541d1b`.

The placed general clock bank now uses exact name matches to borrow
decoded root and body data from the published Look/Shuffle bank of the
same map epoch. The original loader remains the fallback for clips
without a complete published source. Loop validation, ordinal order,
the general bank's metadata construction and publication checks stay
in place.

The Look/Shuffle bank owns the shared data. `ActorGenericReset` retires
the general bank before freeing the source. A partially built general
bank frees its own metadata and owned clips on failure. If a subsequent
VFS callback retires the source, the stage's private-storage scan
skips the expired aliases and still guards its own allocations.

All 42 exact names from Look/Shuffle appear in the baseline's 263
general clock clip records. For that workload with the published
source bank, the general bank needs 221 clip opens, reads and
decodes. Final wall time and peak memory require a game run.

## Verification

- Built the exact baseline and candidate general-bank load, cleanup
  and private-storage logic under GCC with scripted VFS and owner
  callbacks. Seven scenarios covered normal repeat initialization,
  absent, partial, busy and stale donors, a file refusal, and source
  retirement during a later file read. Publication, selected ordinals,
  metadata and refusal outcomes matched. With 42 shared clips and two
  other clips, the second bank reduced its loader calls from 44 to 2.
- ASan and UBSan reproduced the same results. Tracked clip
  allocations returned to zero after every scenario.
- The full GAME entity host reports identical missing MSVC x86
  dependencies and compiler errors in the GCC baseline and candidate.
  The Windows build and gameplay remain unverified.

## Next boundary

Compare `game_map_spawn/placed_resources` on a cold Training run and
keep the connected player's first GSC tick separate. The face,
scripted and jumper banks have their own resource checks and reset
paths. Verify their ownership before sharing any remaining duplicate
clips. Full saves still depend on Cast AI and AAS.
