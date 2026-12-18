# A61 • Previous-row command through two native clock steps

The retained A59 receipt passed. The experiment keeps a scripted face clock and the same two actor records throughout. It calls ActorProneInvoke at the early trigger stage, advances through the native Begin and Step implementations at course time, then calls ActorProneFrame. This is the order of the affected boundaries in the runner path of g_cod1_training_turret_host.inc (741, 825) and g_cod1_actor_look_host.inc (278). The fixture drives those boundaries directly.

|Operation|Tree ms|Prone ms|Revision|282 and 284 current|282 and 284 goal|
|---|---:|---:|---:|---|---|
|Previous state|950|950|2|0, 0|0, 0|
|First early command at 1000|950|1000|3|.0007, .0007|.5, .5|
|Begin then Step|1000|1000|4 then 5|.5, .5|.5, .5|
|Same-tick frame|1000|1000|5|.5, .5|.5, .5|
|Second early command at 1050|1000|1000|6|.5, .5|.5, .5|
|Begin then Step|1050|1000|7 then 8|.5, .5|.5, .5|
|Refusal after three private writes|1050|1000|8|.5, .5|.5, .5|
|Frame retry and same-tick repeat|1050|1050|9|.5, .5|1, 0|

The first forced weight evaluation changes the stored angle from 11.25 to 22.5 degrees. ActorProneRun publishes proneTick 1000. The first frame therefore returns before tracing. At 1050 the same command reproduces the stored numeric pose, leaving proneTick 1000 even though the graph committed. This permits real frame work. The analytic horizontal plane in A58 produced six queries per attempt. Revoking Current after three writes retained the complete prior state. Retry committed once. The repeated frame did no queries or writes.

Each Begin rejected a skipped generation. Each Step refused the second current callback with the proposal still private and left resume untouched. Retry finished without a packet, and duplicate Step refused. The checks cover header, lease and owner identity, native imported rows and registration generations, dense storage, names, notification state, actor, face, entity, workspace release and adjacent owner. Only a closed no-note step is covered.

## What a reset would mean

The supplied 282 and 284 each decode to zero intervals and zero frequency. Their zero phases alone cannot establish continuity. The two headers in the private instrumented copy count entries and actual writes to the phase reset branches. Both leaves had two SetAnim and four SetWeight visits including the rejected proposal. Neither visited a leaf or sync reset branch. Both selected sync index zero. A static zero phase and a repeated target are insufficient evidence of restart. The other active leaf 166 began at the fixture seed .25 and reached .075000003 then .150000006 through C1XAnimStep. Its first result reflects the fixture's old-phase state. Only the two resulting steps demonstrate progression here.

## Scope and replay

Stage authenticates A58 and the E0661 pair through A59, then pins six Git texts at 3783b4f67fa11f67f9269726a6442b6203378b70. It selects native-only frame code, preserves the real clock, closure, lease checks, packet decoder and transaction, and omits the profiling wrappers. It keeps the idle entrance branches only and refuses active controller grants. A59 supplies a non-owned command fixture, selected scripted owner, source clips, harness Current and synthetic host/session state. Frequencies come from decoded metadata. No busy controller, script VM, actual map collision, orientation, motion or client rendering is simulated as successful. A live test must establish the command's actual issuer and frame generation, ownership through intervening callbacks, terrain result, note/resume path and downstream presentation.

For retained verification run the following command from sp-audio.

```powershell
python -I -B docs/coordination/work/audio-a61/verify.py build/worker/a61
```

For a new isolated measurement set $main to the retained Main directory and choose a fresh destination. Stop on any nonzero exit.

```powershell
$d = 'docs/coordination/work/audio-a61'
$p = 'build/worker/a61/replay'
python -I -B "$d/stage.py" build/worker/a58 build/worker/a59/input $p
if ($LASTEXITCODE) { throw 'stage' }
& docs/coordination/work/audio-a59/probe.cmd $p
if ($LASTEXITCODE) { throw 'compile' }
python -I -B -c "import pathlib,subprocess,sys;pathlib.Path(sys.argv[1]).write_bytes(subprocess.check_output([sys.executable,'-I','-B',*sys.argv[2:]]))" "$p/result.log" "$d/run.py" build/worker/a59/input $p $main
if ($LASTEXITCODE) { throw 'component' }
python -I -B "$d/verify.py" "$p/result.log"
```

The first extraction omitted a closing brace and failed compilation. The corrected x86 /MP1 control p2 and counter variant p3 both passed, with 210 local and 62 external includes each. The shared output fields match exactly. C4101 comes from unused legacy locals, C4090, C4102 and C4405 remain in inherited inputs. The retained verifier accounts for MSVC lowercasing dependency names. Counter run SHA256 is 0e53199d310bfa1bc9e06799219f48836cb4211460df5b0d18b15fd0d0feba59. This test makes no timing claim.
