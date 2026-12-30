# E0239 / iteration0237 — native ZIP read/close and required CRC restoration

Parent `093330eb31f3fe3eed6b0839d0aec105bfb6bdbf`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools/GAME unchanged. New unactivated review full `190a7bcc824a462ab7e868bb8e14f34c8359c9c8` / src `c93e81ea406840035ce47d62e167613bce3bd3b4`,16files; only unzip.c changes since E0238. Increment/complete patches replay to the exact source tree.

Restored native per-stream CRC32 accumulation and full-read close validation. The inherited unzip source had both stored/deflate CRC updates and the close error gate disabled. A private generated IEEE table and native eight-byte update order now return the original CRC error while preserving partial-read cleanup and64KiB buffering.

## Corrected interpretation and implementation

Earlier E0237/E0238 wording about CRC covered header/metadata consistency and verified output bytes. It did **not** establish per-stream accumulated CRC or close-time validation. This investigation found both CRC update blocks and the final close comparison commented out in the port. Those older outcomes must not be read as proof of this missing mechanism.

Native read49e7f0 is476bytes, close49eaa0 is110bytes and CRC497dc0 is288bytes. Together with the reused current-open/coherency they form5complete functions/1674bytes/55unchanged conditional instructions. Read takes EAXowner/ECXrequested length/stack output; close takes EDIowner and returns status. CRC takes EAXprevious CRC/ECXbytes/EDXcount, returns0 for NULL data and uses complemented reflected IEEE polynomial0xedb88320 with eight-byte unrolling. All256table values generated mathematically match the original immutable table at5373b0; no original instruction/table resource payload is published.

The new private unzCRC32 helper is connected to stored-copy and deflate-produced bytes. Close now reports UNZ_CRCERROR(-105) after a complete read with a mismatch, then retires the owner as before. Partial-read close retains original behavior and does not infer a full checksum. No new public ABI/Cvar, structure-size, buffer-size or original-resource change. ENGINE-level handling of the returned close status remains the responsibility of existing callers; no new fatal/drop behavior is invented.

## Verification

Forty groups per profile execute complete original read/close/CRC and prerequisites against actual production providers. Three stored/deflated payloads include an incompressible131071byte entry; chunk sizes1/17/4096/65536exercise repeated refills, EOF, zero request, partial read and canaries. Actual seek/read failures, malformed deflate, CRC mismatch, real stored-data corruption and double close retain expected codes and balanced ownership. Native allocation/refill stay16KiB; production stays64KiB. Original read→CRC and open→close remain native calls. Real current1.1.3 inflater/CRT boundaries are explicit; original1.1.4 inflater/heap and arbitrary mixed shared-active ENGINE snapshots remain unaccepted.

The exact legacy source shows12CRC-state mismatches and two missed CRC errors (explicit mismatch plus actual authored stored-data corruption). The candidate has0/0. Both profiles pass their declared diagnostic assertions plain+ASan; the legacy diagnostic PASS is not acceptance of missing checks. All tracked owners retire, live0. Original instructions are uninstrumented; fixture/production/provider adapters are ASan-instrumented. [Candidate plain](read-close-plain-receipt.json), [ASan](read-close-asan-receipt.json), [legacy](legacy-plain-receipt.json), [ASan](legacy-asan-receipt.json), [contract/provenance](STREAM_CRC_PROVENANCE.json), [flow audit](CONTROL_FLOW_AUDIT.json).

105fresh actual VFS/ZIP/OS/Cvar/Cmd groups pass plain+ASan, retaining3original-resource and51effective StringEd-file/2666entry controls. ENGINE unzip.c rebuilt and linked with61byte-identical qualified objects;3unchanged DLLs reused, no warnings. [Commands/dependencies/header/source/object/binary hashes](validation-summary.json). Fixture-only assembler reserved names, private error constants and a renamed helper were corrected in fresh directories; no correctness check was disabled to satisfy them.

## Cost of required validation

Four fixed ABBA blocks/eight release runs per source process256rounds/805306368bytes through three simultaneous stored/deflate streams at64KiB. Both verify output bytes; the legacy control lacks the native checksum mechanism. This quantifies correctness cost and has no optional-optimization acceptance gate.

| Metric | Legacy checks disabled | Restored CRC |
|---|---:|---:|
| Median timed CPU, seconds |0.914062|3.601562|
| Median timed wall, seconds |0.924877|3.645468|
| Runs |8|8|

Median paired CPU ratio **3.874929 (+287.49%)** is the measured bulk decompression/integrity cost on this VPS. Requested zone peak/allocation count are unchanged. This is not a full GAME/server-tick or load-time estimate and no acceleration is claimed. [Raw metrics/hardware/commands/source and binary hashes](benchmark.json). E0238's16KiB rejection belongs to its prior checksum-disabled source hash; it was not remeasured or generalized to this restored provider.64KiB remains unchanged, with no automatic buffer experiment restart.

No new game/audio run, source activation, distribution or merge. Campaign/config/restart integration and the engine response to close status remain pending. The server-owner/OFF sound/user E0185 GAME/ZIP are preserved. The bounded ZIP mechanism is sufficiently qualified to return to the higher-priority native VM work; remaining codec/heap/mixed snapshot acceptance is recorded separately rather than extending testing infrastructure indefinitely.

Reproduce in configured x86 MSVC developer environment with private original image and review/control snapshots:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0237/run_read_close.py --root . --image <private-ENGINE-image> --build-dir <fresh-output>
python docs/optimization/native-game-runtime/evidence/iteration-0237/run_crc_cost.py --root . --build-dir <fresh-output>
```

Add --asan or --legacy-control to the functional runner as appropriate. Next: NCR-100N1 return to P1/P7: measure the surviving compact-stack→classic native-argument boundary in active GAME before redesign. Reconcile existing VM experiments first; confirm actual StackValue/Value sizes and STACK_HOST_ARGS/stack_value_read paths in gsc_stack_exec.inc, including native global/method dispatch and stack_deliver_event. Use existing production VM/Session fixtures, recorded counters and E0185 ScriptedInvoke/Mutate evidence to separate argument copies/allocations from actual handler cost and weight significant native operations. Do not repeat rejected float-query/FACE/eager-FP experiments. Preserve strings/arrays/function/entity ownership, wait/notify/endon/reentry and R43–R57; no dummy-handler/full-tick inference. Implement only a measured, proven boundary improvement with actual GAME compile/regressions; if negligible, record it and choose a more expensive ready native mechanism. Keep unactivated FS16file, server-owner and OFF reviews separate.
