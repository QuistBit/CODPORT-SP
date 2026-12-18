# A59 | E0661 private SetWeight under E0333 admission

Both new files match the retained A58 control exactly after LF normalization. Direct lookup of the uncommitted Aim blob was unavailable, so the two authorized checkout texts were read once into a worker-local projection and authenticated using the Git blob framing and SHA-1.

| Input | Blob | LF SHA256 |
| --- | --- | --- |
| actor_aim_at_pos | 19598dd307e6a9b1d67d7be3c736a50992704749 | 40f8a150f74025120f51dcc4bd5c93cf11ea0ff466238422275cdf9b06597111 |
| cod1_actor_aim_weight14 | ae11250f01b391b60a9d87a8cf9215049349947e | 175c3aa5b086a39a9e066e074f111084eeba4a82429ecb7f5f19a97344e6943e |

The A58 control and patched receipts were verified offline. Only the source-owned Aim Core call gains the explicit zero argument in its E0333 adaptation. Stage checks that exact difference and the unchanged private weight header. The new cases reuse the approved p2 sources and phase gates. The external test inputs are two frozen resource receipts, the Git witness already used by A57 and the same authenticated local archives. No gameplay file is written.

## New checks

One previous-row UpdateProne owner and one current-row Aim owner each receive ten consecutive calls. There is no world reset within either sequence. Two successes are followed by four failure-and-retry pairs. The harness forces failure of the first, second or third SetWeight allocation, then refuses Current after all three writes. The next valid call must succeed, with a single revision increment and unchanged clock.

All 20 outcomes matched. Twelve calls committed and eight refused. The checks cover full dense node storage against the stock numerical oracle, all notification state including owner identity, live names, actor and entity storage, face frame, a neighboring owner, the original header on refusal, Aim reply preservation and transaction cleanup. Each call reacquires the native owner, verifies imported revision and identity and reconciles every materialized server row, registration generation and flag. Rejected calls preserve row membership and complete preexisting XAnim rows. Dormant absent rows must have no weight or token.

The first version incorrectly expected every successful command to change node bytes. With the controlled unchanged pose, Prone overwrites the two SetAnim leaves during the following weight sequence. The first call changed node values and five subsequent successful transactions reproduced the same stock result. All six successful Aim targets changed values. Every successful call still performed three private writes. Each SetWeight copied 32 bytes into and 32 bytes out of scratch while retaining the original full-size allocation request. These are source-level copies inside the header only. No timing, allocator throughput, later clock step, VM scheduling or live map progression is inferred.

## Reproduction

Use the retained worker root and $main pointing to the original Main. The replay directory must be fresh. For verification without rerunning anything use the last command alone.

```powershell
$d = 'docs/coordination/work/audio-a59'
$w = 'build/worker/a59'
$p = "$w/replay"
python -I -B "$d/stage.py" build/worker/a58 "$w/input" $p
if ($LASTEXITCODE) { throw 'inputs' }
& "$d/probe.cmd" $p
if ($LASTEXITCODE) { throw 'compile' }
python -I -B "$d/run.py" "$w/input" $p $main
if ($LASTEXITCODE) { throw 'continuation' }
python -I -B "$d/verify.py" $w
```

The x86 probe retains the A53 owner response flags including /O2 /Ob2 /Oy- /MT /GS /Gy /fp:precise /GL /MP1, GAMEDLL and COD1_GSC_TEST_WIP. The fixture adds its query flags and /we4013. The actual header selection is checked at compile time. Only its allocator, free and memcpy calls are counted. The first full run exposed an undeclared observation wrapper in the older fixture. A matching static forward declaration removes C4013. The final set5 result equals set3 byte for byte. Remaining header and fixture warnings are C4090, C4102 and C4405. There are 207 local and 62 toolchain includes. The final output SHA256 is 9c6603c9fc4b0e621347a2666069d20ba8ba4830767e79e517a1273faea2ffd0.
