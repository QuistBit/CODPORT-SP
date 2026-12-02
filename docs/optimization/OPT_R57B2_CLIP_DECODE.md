# OPT R57B2 — reuse the validated XAnim root during GAME clip loading

Base commit `04ad07e4b275f0b8a9372a463e9bff619dde02fd`.

`TurretBankRead` opens and reads a clip into a private buffer. The
previous path decoded the root first, then decoded it again inside
the body decoder. Root decoding allocates a record, validates all
serialized tracks and reads the authored notes. Both calls examined
the same immutable buffer.

The paired decoder passes the already validated root to the same
body track decoder. File operations, map epoch checks, track values,
authored note order, packing and the caller's cleanup on refusal are
preserved. If the body fails, the returned root still belongs to the
caller. The separate body-only API still validates the source before
decoding. The paired decoder removes the allocation failure that was
possible only for the redundant temporary root.

The Training baseline logged 263 clips in the general clock bank
during cold GAME initialization. That bank used this loader once per
clip, so the change eliminates 263 root decodes for that workload.
The root record was 115,120 bytes on Linux x86-64. In that ABI the
removed temporary allocation requests would total roughly 29 MiB
across the bank. This describes allocation traffic over the load,
with elapsed time and peak memory still to be measured.

## Verification

- Compiled the exact original and current GAME VFS loader, clip
  packing and decoders with GCC. The differential fixture matched
  decoded root, notes, body tracks, return status, VFS call counts,
  ownership and allocation cleanup across 9,560 loader calls and 96
  body-only cases. Inputs covered valid clips, truncations, corrupted
  bytes, allocation failures and retired map epochs.
- The 3,208 successful loader calls performed two root decodes each on
  the baseline and one each in the candidate. ASan and UBSan agreed
  with the optimized builds. LeakSanitizer was unavailable in this
  environment. The fixture's allocation ledger returned to zero
  after every case.
- The full GAME entity host still requires MSVC x86 features. GCC
  reports the same diagnostics for that translation unit at the base
  and candidate. Windows x86 build, Training execution and timing
  comparisons remain unverified.

## Next boundary

Use `game_map_spawn/placed_resources` from R57B1 to quantify this
load path. Compare the first connected GSC tick separately. Several
placed animation banks also request some of the same clip paths.
Trace their ownership, publication and retirement before sharing
decoded objects across banks.
