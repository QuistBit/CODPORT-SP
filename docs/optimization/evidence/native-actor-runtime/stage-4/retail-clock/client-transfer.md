# Client clock continuity across SP publications

The original CGAME list at `[3010B8AC]+73EC` contains entity numbers. `0x30014A02..0x30014A73` iterates its count at `+73E8`, calls trap `A2` for each entity and, for each nonnull result, calls trap `93` once with the current frame interval in seconds. The separate loop at `0x30014C40..0x30014C86` indexes `centity[slot]` using the same numbers and then applies an entity-type condition. The earlier clock loop includes every listed entity with a DObj before that later presentation decision. The CGAME virtual image SHA-256 is `816a26bc520e229f6d3a1fd3fbf0b6ae747d5e9cc3e976ebf19cda544a510d75`.

```asm
30014A20  mov eax,[esi+eax]           ; slot from current snapshot
30014A24  push 0A2h                   ; current client DObj for this slot
30014A32  cmp eax,ebp                 ; ebp = 0
30014A34  je  30014A62
30014A36  fild dword ptr [3011E0A0h]   ; duration of this client frame
30014A53  push eax                    ; DObj returned by A2
30014A54  push 93h                    ; one client tree advance
00430F10  mov ax,[eax*2+89FC88h]      ; lookup in the current client table
00430F1D  movsx eax,ax
00430F20  imul eax,eax,58h
00430F23  add eax,888020h            ; address in ENGINE DObj pool
```

Current snapshot membership selects **which slots to visit**. The client table selects **which object each slot resolves to**. A transfer can replace the table entry even while CGAME is interpolating from an older snapshot. The original sequence contains no replay of missing draws. With a transfer but no `93`, even a zero-duration advance would change the outcome.

`0x431150` exchanges DObj references. `0x44D8E0` obtains the tree from the current DObj. `0x47B016..0x47B027` resolves the physical row from the tree's ordinal map. Six stores at `0x47B034/3B/42/48/4E/54` overwrite current client phase and cycle, goal weight, rate, remaining time and current weight. They leave the previous phase at row `+10h` and the previous cycle at `+16h`. A row surviving a composition change retains this client history. A newly allocated row with the same ordinal and backing address starts with the new record's data.

| Operation on a single physical leaf | Client phase/cycle | Previous client phase/cycle |
|---|---|---|
| Initial transfer | .875 / 7 | .03125 / 2 |
| Client draw with .25 s | .125 / 8 | .875 / 7 |
| New DObj handle with the same tree | .125 / 8 | .875 / 7 |
| Transfer, no client draw | .375 / 10 | .875 / 7 |
| Further transfer, still no client draw | .5 / 11 | .875 / 7 |
| Explicit client draw with zero seconds | .5 / 11 | .5 / 11 |
| Release then reuse of the backing row | .25 / 21 | .0625 / 4 |

The original instruction sequence produced 13 observations. The independent x86 C test compares all eight public clock fields and reachability on every recorded operation. It also inserts a differently ordered sibling, replaces an actor allocation, and verifies that rebasing leaves the scratch bytes for an absent ordinal untouched. The release is performed by `0x47CC90`. Model replacement and allocation of the replacement row are test inputs. Retail game assets are not required to run the C comparison.

```powershell
python tools/tests/probe_shared_dobj_client_transfer.py C:/Users/Deck/Documents/CoD1-Consolidated/research/binaries/ENGINE-final-fixups.bin --unicorn-path C:/Users/Deck/Documents/Codex/2026-11-17/new-chat/work/actor-audit/disasm-deps --output "$env:TEMP/client-transfer.json"
Get-FileHash "$env:TEMP/client-transfer.json",docs/optimization/evidence/native-actor-runtime/stage-4/retail-clock/client-transfer.json
python tools/tests/run_shared_dobj_client_transfer.py
```

The recorded results are in [client-transfer.json](client-transfer.json). Tree identity and row allocation identity are checked separately in [the shared rebase](../../../../../../src/qcommon/cod1_shared_dobj_transfer.h).
