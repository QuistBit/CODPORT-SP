# OPT R57A2H — skip redundant AAS entity invalidation

Base commit `03e85144fbdfb97e2525a2fe77268d9679c4085c`.

Both AAS routing worlds share the default world's entity-info table.
`AAS_StartFrame` previously rewrote every record's validity and slot
number before advancing each routing world. Setup now forces the initial
slot numbering, and a successful `AAS_UpdateEntity` marks the table
dirty when it publishes a valid entity. The next invalidation clears
that state. An unloaded default world already rejects entity updates.

Each routing world still checks invalidation at its original point.
An update between the worlds makes the second check clear the table
again. World selection, time, frame counters, reachability work and
routing counters stay in their original order. The optimization
also preserves the first reset of dirty records after a map becomes
unloaded. The map loader and Cast AI frame callers use the same APIs.

## Verification

- Compiled and archived all 29 BotLib units under Linux x86-64 GCC
  with the configured BotLib header overlay and feature defines.
- Exercised the real BotLib frame and entity modules for 37 frame calls
  in the baseline, candidate and ASan/UBSan build. Checked missing
  worlds, a secondary world alone, valid entity publication and
  relinking, publication between world passes, dirty-to-unloaded
  transition and table replacement with a different size.
- For 32 candidate calls with both worlds unloaded, the 2,048-record
  table was mapped read-only. All calls completed without writing to
  it. The original two full passes visited 4,096 records per such call.
  This is a work-count reduction. Windows gameplay, millisecond
  timings and the 2 ms GAME target remain unverified.

## Next boundary

The three callers still enter the full BotLib frame API. Before
removing a call, verify its timing and world-selection effects on
startup, legacy scripts, bots and loaded routes. For the larger
Training startup delay, split the first GSC frame into measurable
phases within the existing profile instead of extrapolating from
the reduction in AAS table writes.
