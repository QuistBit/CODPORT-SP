# OPT R57B4 — reuse published face and scripted clips in GAME

Base commit `7ac23d6288f9d1b8b057a65ff4ab5cf51de199d1`.

The placed resource path publishes its face and scripted banks
before building the general clock bank. The general bank now
borrows immutable root and body records for matching leaf names
from those published banks. Exact source name and map epoch,
the source's ready check, and a complete clip pair are required.
Other clips still go through the file loader. The general bank
builds its own metadata and retains its existing selection,
validation and publication order.

The existing map reset retires the general bank before freeing
its source banks. The private storage scan uses the general
bank's captured revision to avoid dereferencing borrowed records
from a retired in-flight load. Owned metadata stays private until
the stage unwinds. The jumper bank is loaded after the general
bank and retains its own lifecycle.

The baseline Training log contains all 5 face and 60 scripted
names among the general bank's 263 clips. With the source banks
ready, this removes 65 additional opens, reads and decodes from
that bank, from 221 after R57B3 to 156. The counts describe the
observed roster, with gameplay wall time still to be measured.

## Verification

- Compiled the exact pre-change and candidate general-bank
  loader, reset and private storage scan in a GCC fixture.
  Twelve scenarios covered a complete bank, missing entries,
  mismatched names, busy and stale owners, file refusal,
  and map retirement during a later VFS read. Ordinal order,
  metadata, publication and refusal results matched.
  The complete test went from 67 file-loader calls to 2.
- ASan and UBSan reproduced the same results and each scenario's
  tracked clip allocations returned to zero.
- The full GAME entity host requires MSVC x86. Both versions
  issued identical GCC errors on that translation unit.
  Windows x86 build and the Training game run are unverified.

## Next boundary

Use `game_map_spawn/placed_resources` for the cold animation
resource comparison. Investigate the separate first connected
GSC tick through actor initialization and the original GSC
entry if the run supplies phase evidence. The jumper bank
loads later and would require a separate ownership check.
