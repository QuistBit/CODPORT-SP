# OPT R57B6 — walk placed-cohort task slots in order

Base commit `a301d39fc195c6d8b7d95dfcba8f73d11d88c464`.

Placed actor startup captures its retained tasks by walking the
VM directory in ascending slot order. The first pass of
`placed_cohort_same` validates each captured slot, allocation,
Task bytes and Results bytes. The subsequent directory pass used
to search from the start of the snapshot for every live slot. It now
walks the already ordered snapshot with a forward-only cursor.

There is no callback between the two passes. Missing directory
slots, dead retained tasks, replaced allocations, changes to
retained task and Results bytes, and disallowed live additions
still refuse the check. In the mode that permits new tasks, the
birth serial rule is unchanged. The witnesses and their callback
fences continue to run at their original sites. Scheduling order,
actor initialization and script commands are unchanged.

## Verification

- Compiled the complete GSC VM translation unit using GCC and the
  configured GAME feature defines, with a local adaptation for
  the MSVC `__cdecl` spelling.
- Compared the exact baseline check against the candidate on
  5,121 calls using the real VM types, snapshot constructor and
  task directory. Covered retained tasks, task replacement,
  missing and dead slots, new births both before and after the
  cutoff, Results byte changes and clock changes. All decisions
  matched. The dense synthetic 128-slot check reduced membership
  comparisons from 8,256 to 128, while retaining byte comparison.
  ASan and UBSan reproduced the same results.
- No gameplay timing was measured. The existing Training profile
  identifies the first GSC tick, with no fresh phase durations
  from R57B5 available.

## Next boundary

Compare the first Training GSC tick with `gsc_actor_start` and
`gsc_client_start` from R57B5 to locate the dominant phase.
The exact witness continues to compare live task and Results
bytes and to call every distinct owner check. Changes to those
checks need their own evidence and equivalence proof.
