# OPT R57A2E — remove Cast AI from persistent player transfer

Base commit `5de32b8c905851dc30a653d264aa57c9eb6d60ca`.

The persistent transfer in `g_save.c` writes a destination map, transfer
ID, player health and the selected client state fields to `current.psw`.
The Cast AI field table contained only its terminator, so the old
read/write routines resolved cast slot zero and transferred zero bytes.
Remove the empty routines, their function-table entries and both slot
lookups. Repository-wide references to these routines consisted of the
two direct calls and the generated save-function declarations and
entries. They were never assigned to a serialized callback field.

The field list, validation of the map and transfer ID, player lifetime
activity hooks, file publication and transfer ID reset keep their
original sequence. The RTCW actions that request persistent transfers
still call `G_SavePersistant`. The native GSC changelevel host keeps its
nonpersistent route. Full `.svg` save/load and the Cast AI player
statistics still have separate dependencies on `cast_state_t`.

## Verification

- Compiled the actual `g_save.c` and `q_shared.c` before and after the
  change on GCC x86-64 using the GAME feature defines and 609A headers.
- Linked the real persistence functions against mocked filesystem
  and cvar calls. Across 32 round trips, files matched byte-for-byte
  (856 bytes per file on this fixture), loaded values matched, and the
  filesystem, cvar and lifetime hook traces were identical. Checked
  missing saves, wrong destination and transfer ID, replay after ID
  reset, and short source and destination lengths. The old run
  resolved cast slot zero 66 times. The new run resolved it zero times.
- The ASan/UBSan run matched the candidate byte and call traces. Global
  ASan instrumentation was disabled for the GAME objects so the
  isolated link could discard unrelated save callbacks.
- Windows x86 gameplay and GAME/OPT_LOAD timings remain unmeasured.

## Next boundary

Move the single-player run statistics (play time, last load time and
attempts) behind their own owner. Preserve the `.svg` representation
and synchronize those fields at save/restore before considering a
smaller Cast AI allocation.
