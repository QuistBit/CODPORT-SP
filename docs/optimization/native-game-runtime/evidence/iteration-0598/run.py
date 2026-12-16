from pathlib import Path
import hashlib,sys,subprocess,zipfile
kind=sys.argv[1]
assert kind in ('plain','asan','base')
with zipfile.ZipFile(Path(sys.argv[2])/'pak4.pk3') as z:
    raw=z.read('maps/pathfinder.gsc')
assert hashlib.sha256(raw).hexdigest()=='7d42c29df4d94e5801984a5c0bf31f039bf31c03145d6e120b21a4164a36a984'
segment=b''.join(raw.splitlines(keepends=True)[2503:2521])
assert b'spawnTrigger.target = "null";' in segment and b'waittill' in segment
# Keep the original line numbers, source spelling and first wait. Close
# only the test function here. The original continuation belongs to live play.
source=b'\n'*2503+segment+b'\n}\nmain(){ gate = getent("gate", "targetname"); preSpawnAlive(gate); gate.targetname = "awake"; }\n'
proc=subprocess.run([str(Path(kind)/'test.exe'),kind],input=source,timeout=120)
assert not proc.returncode,proc.returncode
print('segment',len(segment),hashlib.sha256(segment).hexdigest())
