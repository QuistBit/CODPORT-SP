# A57 | Ordinary GAME Aim and TAG_EYE

The test starts with the E0305 SourceWorld fixture for the E0303 source tree at 3783b4f6. It stops setup before the original GetEye query and enters the current 950 ms row. It invokes ActorImmediateInvoke for setAimAnims, then ActorLookInvoke for aimAtPos. The real ActorLookBegin, ActorLookPreparePose, ActorLookTagWorld, G_Cod1ActorFaceTagWorld, G_Cod1ActorFaceTagMatrix and ActorFaceTagMatrixRead bodies match Git. The matrix observer in the retained fixture delegates to the original function. ActorAimAtPos, ActorAimTransaction, ActorAimApply and Generic Core execute on both paths. The selected header prefix is included at its GAME site. Only the two authorized files and the owner include generated from them differ after stage-root normalization.

Use a fresh worker-local scratch location with no spaces for the fixture. Set $lead to the integration root and $main to the local original Main directory. Run in the linked repository in PowerShell, checking each native exit code.

```powershell
$d = 'docs/coordination/work/audio-a57'
$w = 'build/worker/a57-replay'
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


Run at the retained integration location so that original absolute include paths can be redirected. Each step is local. The first preparation needs the original pinned fixture. The input driver verifies both archive digests, the archived witness digest, 117 individual members, then resolves the six standing clips at ordinals 40–42 and 15–17 via the source profile. It streams these 124 entries into memory. Archive case aliases must be unique. Two early loader attempts stopped before executing the component due to the separate ATR archive and model name casing. The fixed loader checks both. The witness supplies four-model composition. The driver computes the tag from actual resources for the controlled run pose. It never uses the witness as a successful tag reply.

The expected result uses a separate real TAG_EYE query followed by a tag cache reset, the actual weights function, three SetAnim operations and three reference SetWeight operations. Preprocessing confirmed the stock reference in both builds and private SetWeight in only the candidate. A missing model composition rejects in phase 5. A missing final shoot body rejects after two writes. Revoked current authority after three writes rolls the operation back. Stale graph tick and wrong aim catalog reject in phase 2. Success changes the tree, returns the float payload and increments revision once. Actor storage, all nodes, names, notification state, tick, and the original row header and caller output on rejection are checked.

Both DObj settings passed all six cases on each build (24 total). The two run outputs matched byte for byte with SHA256 c7d67c5868ae71547dc63ed5f7ae988d54eaa8455ef1b64a98be3cb83500fbbc. Input stream SHA256 7cb88c6a5bfb581e2b28f4bc9f9cd6e2b8ad7f1ea4fff46a49e8973c1e7a4ebc. Both x86 compilations used 202 local and 61 toolchain includes. Shared warnings C4405 and C4090 remain in headers and the retained fixture.

This measures functional behavior of a controlled ordinary call. Session, time, outer file transport and resource registration are fixture inputs. The source-owned controller route is excluded, unrelated methods abort and absent orientation, motion, stance and move-delta private ranges are empty. No claim about map reachability, rendering, post-commit revocation or runtime savings.
