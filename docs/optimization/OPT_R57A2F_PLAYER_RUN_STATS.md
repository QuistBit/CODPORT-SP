# OPT R57A2F — own the local run statistics outside Cast AI

Base commit `374d4727961e0a3aed2a57fe4b307c12d595675d`.

The local player's total play time, time base and attempt count now have
one runtime owner in `g_save.c`. SP initialization and new-level
admission reset that owner. The legacy server-frame hook still advances
time at its original point. The pending-save/reloading pause and
strictly-greater-than-one-second update threshold are preserved.
Mission stats keep the existing lookup and the existing Cast AI
accessors delegate slot zero to the new owner. Other slots retain
their own counters and the legacy boss timing update.

Full saves take the header play time from the local stats and insert
all three values into the existing slot-zero cast record before
encoding. Loading a slot-zero record imports the values before the
existing end-of-load attempt increment, time-base reset and play-time
floor. No save version, struct size, field offset or field order
changes. The legacy Cast AI frame still calls the time update. That
placement preserves the conditions under which it runs.

## Verification

- GCC x86-64 compiled the before and after versions of `g_main.c`,
  `g_save.c` and the three modified Cast AI translation units using the
  GAME feature defines and each group's configured headers, including
  609A. A relocatable link resolved the new cross-module calls.
- In a differential fixture, production save codecs and cast-record
  readers/writers produced 192 identical encoded records across 64
  scenarios with null callback fields. Checked both local and legacy
  cast slots, state immediately before and after restore, clamping to
  saved play time, attempts, pause and the one-second boundary. The
  candidate reproduced the same bytes and counters under ASan/UBSan.
- The record fixture used mocked I/O and did not exercise a complete
  on-disk save. Windows x86 gameplay, startup and GAME timings remain
  unmeasured.

## Next boundary

Identify the Cast AI frame effects needed by ordinary BSP59 SP
without RTCW cast. Keep the run clock at the same point and honor its
existing gates when separating it from AAS/bot work. Check those
dependencies before reducing the Cast AI allocation.
