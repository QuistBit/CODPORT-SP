# A56 | Ordinary GAME component

A55's current-row test now executes ActorProneInvoke, Run, Math, Fence, Apply and the original E0303 Generic Core with intact callbacks. The source branch is fixed at 3783b4f6. Only the two authenticated E0661 files from ordinary-src can replace source. The candidate selects private SetWeight via the actual aim_at_pos include prefix with GAMEDLL and COD1_GSC_TEST_WIP. A second unmodified SetWeight instance supplies the independent stock expectation in both runs. Verification by preprocessing finds the full-copy body in both oracles and only the candidate performs target-sized copies.

Use a fresh worker-local scratch location with no spaces for the fixture. Set $lead to the integration root and $main to the local original Main directory. Run in the linked repository in PowerShell, checking each native exit code.

```powershell
$d = 'docs/coordination/work/audio-a56'
$w = 'build/worker/a56-replay'
New-Item -ItemType Directory -Path $w -ErrorAction Stop
foreach ($i in 0,1) {
    $sub = @('stock','private')[$i]
    python -I -B "$d/prepare.py" $lead "$w/$sub" $i
    if ($LASTEXITCODE) { throw 'prepare' }
    & "$d/probe.cmd" "$w/$sub"
    if ($LASTEXITCODE) { throw 'compile' }
    python -I -B "$d/run.py" $lead "$w/$sub" $main
    if ($LASTEXITCODE) { throw 'run' }
}
python -I -B "$d/verify.py" $w
if ($LASTEXITCODE) { throw 'preprocess' }
```

The retained E0303 fixture supplies controlled Session, controller, clock, resource bank and entity setup. Source paths are redirected to a local subset extracted with Git. The owner uses real look and sentient snapshot checks. The no-ground path is intentional. Any unexpected ground or hit query aborts. The E0333 fixture supplies only resources and world setup. Its modified Core, extra VM permission and prepared mutation are absent. The driver receives 51 individually SHA-checked members in memory including the real ATR and clips 280, 282 and 284. The numeric state is a controlled active pose from E0333. No map state is imported from E0660.

Both x86 runs passed 10 cases each with identical output SHA256 2bfb1bcc8c777d7b2481bfe2150b176852d15d67ac20b40e0b5670a04ea2c212. Each configuration used 166 local and 61 toolchain includes. Both compiles emitted C4405 and C4090 in unchanged headers. In each of the fixture modes 1 and 2, the selected 1000 ms row executes three private writes after two SetAnim calls, commits a changed tree equal to the full stock oracle and advances revision once. The selected 950 row, pending notify and bad second binding reject without writes. Revoking Current after three writes rejects before publication. Checks cover nodes, names, notify state, actor storage, face frame, tick, revision and complete row header on refusal. The counter wrapper checks each destination differs from live nodes. This tests immediate ownership and rollback, without exercising the scheduler, terrain, map startup or performance.
