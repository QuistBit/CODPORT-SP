# OPT R57B7 — remove the repeated final placed-cohort check

Base commit `b7c7f9ef54c5b515d3cdc400d6a3621a00a8a439`.

The first GSC tick executes placed actor initialization. Its
`placed_cohort_liveness` check validates the retained tasks,
calls the map and distinct entity owners, then checks the full
witness after each successful callback. The final success path
used to check the whole witness again after releasing its local
reentry guard. The witness check does not read that guard.

The function now returns success after the existing last full
check. All callbacks retain their call order, callback fences,
birth serial checks and failure results. The snapshot still
compares the full task and Results bytes at each required check.
The scheduler, actor order and scripts are unchanged.

## Verification

- Compiled the complete GSC VM translation unit using GCC and
  the configured GAME feature defines with the local
  `__cdecl` compatibility spelling.
- Compared the baseline and candidate with the real VM
  structures in 60 scenarios. Owner deduplication and call
  order, refusal, callback reentry, lost guards, changed serials
  and mutated tasks, Results or certificates all matched.
  One complete witness check was removed on each success.
  With two map and three entity owners, calls went from 7 to 6.
  ASan and UBSan reproduced the same results.

## Next boundary

Use the R57B5 `gsc_actor_start` and `gsc_client_start` scopes
to measure how much of the first Training GSC tick remains
in placed actor initialization. The current fixture measures
work counts. A Windows x86 build and game run are still needed
for wall-clock comparisons and the steady-state GAME budget.
