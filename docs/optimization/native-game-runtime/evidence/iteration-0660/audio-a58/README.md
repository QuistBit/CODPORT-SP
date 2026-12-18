# A58 | Previous-row admission at the immediate owner

The control combines the E0303 src tree at 3783b4f6 with the two E0661 ordinary changes. The test candidate applies the four source sections of the retained E0333 prone-command.patch by unique full context, including the shifted Aim site. No game diagnostics are applied. The harness adapts the Core wrapper and counts entries, writes and traces outside those files. See expected.json for exact LF hashes.

## Results

The control's only case reaches Generic Core through ActorProneInvoke and ActorProneRun. The selected closed row at 950 ms refuses UPDATE_PRONE at 1000 ms before mutation. The extracted function line 85 is exactly generic_host line 499. Under identical inputs the candidate accepts the command, performs two SetAnim operations and three private SetWeight calls, commits once and preserves the 950 ms tree clock. No instruction or session data from a live run is replayed.

All 20 candidate cases passed.

* Command case 0 exercises TRIGGERS +50, COURSE +100, EXCLUSIVE +150 and CURRENT +50 ms. Case 1 checks a current row. The committed nodes, names and notify state match the stock numerical oracle. The face frame remains byte-identical.
* Cases 2 and 3 use ActorProneFrame. The real ground query runs six traces on an analytic horizontal plane in each case and reaches Core once. Only the current row writes. The previous row refuses after ground processing. The current frame's numerical oracle uses the returned pose, so this is not an independent terrain accuracy test.
* Cases 4–7 and 10–13 independently invalidate open state, VM busy status, frame generation, queued notices, previous time, logical bucket time, game frame or poison state. Each refuses before any writes. Cases 8 and 9 revoke the resource revision or open VM frame respectively after three writes. Case 14 refuses Current after three writes. All preserve the original row, actor, face frame and tree contents. The injected external revocation itself remains in force.
* Ordinary setAimAnims and aimAtPos use the real provider from A57. Aim refuses a previous row before entering Core, at phase 2. A current row enters once and commits three writes. The source-owned Aim call passes zero by inspection. The separate source-owned flagged-all adapter passes one by inspection. Neither source-owned adapter is exercised.

## Scope of the permission

In this prone path the added command argument is !frame. It does not independently authenticate a VM invocation. A synchronous non-frame caller still needs the controller or foreign-mutation gate and an active valid actor. The previous-row branch additionally requires an existing selected graph with no gun or detached MG, an open native VM frame between TRIGGERS and EXCLUSIVE, current session identity, generation, epoch, logical time, actor lease and resources. The selected actor frame must be closed, unpoisoned, without pending count, match ownership and exactly equal previousTime. A nonzero frame serial must precede the VM generation by one. Scripted owners require gameFrame + 1 and a 50, 100 or 150 ms difference. Non-scripted rows have a 50 ms gate in the validator, but this prone Apply also requires scripted locomotion closure. The clock validator alone is insufficient. Standard typed Generic, Face and Scripted commands and the existing separate look-node proposal retain their own paths.

The fixture supplies controlled Session metadata, time and allocation inputs. It uses the real phase producer, row validator, CanMutate, general clock predicate and locomotion closure. The alternate non-general closure branch aborts. The A57 source pose is active on 166. A56 supplies the three prone clips. A total of 127 input entries pass through memory. Geometry is an explicit test plane. Source-owned dispatch, caller script provenance, subsequent clock stepping, full GAME, ABI and mission progression remain integration questions. The first compilation stopped at a misplaced harness prototype. The corrected builds retain the existing C4405/C4090 warnings.

## Replay

Keep sibling audio-a56 and audio-a57 and the same retained integration paths. Set $lead and $main as in A57 and use a fresh local scratch path. Capture raw output bytes with Python so shell encoding does not alter hashes.

```powershell
$d = 'docs/coordination/work/audio-a58'
$w = 'build/worker/a58-replay'
New-Item -ItemType Directory -Path $w -ErrorAction Stop
foreach ($i in 0,1) {
    $sub = @('c1','p2')[$i]
    python -I -B "$d/stage.py" $lead "$w/$sub" $i
    if ($LASTEXITCODE) { throw 'stage' }
    & "docs/coordination/work/audio-a57/probe.cmd" "$w/$sub"
    if ($LASTEXITCODE) { throw 'compile' }
    python -I -B -c "import subprocess,sys,pathlib;pathlib.Path(sys.argv[1]).write_bytes(subprocess.check_output([sys.executable,'-I','-B',*sys.argv[2:]]))" "$w/$sub.log" "$d/run.py" $lead "$w/$sub" $main
    if ($LASTEXITCODE) { throw 'case' }
}
python -I -B "$d/verify.py" $w
if ($LASTEXITCODE) { throw 'receipts' }
```

For retained verification alone use `python -I -B docs/coordination/work/audio-a58/verify.py build/worker/a58`. The two builds each have 206 local and 62 toolchain includes. No linked module inspection is required.
