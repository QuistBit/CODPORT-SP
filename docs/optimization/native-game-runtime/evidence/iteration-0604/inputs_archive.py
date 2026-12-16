from pathlib import Path
w=Path('build/native-game-runtime/iteration-0604')
s=w.parent/'iteration-0602/owner-study/integration/sample-loop'
mapping={
 "initial.py": "initial.py",
 "assemble.py": "assemble.py",
 "service.json": "service.json",
 "sample.inc": "sample.inc",
 "set.py": "set.py",
 "SET.json": "SET.json",
 "sources.json": "sources.json",
 "fixture.py": "fixture.py",
 "extract.py": "extract.py",
 "resident.inc": "resident.inc",
 "probe.cmd": "probe.cmd",
 "pcm.c": "pcm.c",
 "host.c": "host.c",
 "old.c": "old.c",
 "before.c": "before.c",
 "al_backend.cpp": "al_backend.cpp",
 "al_step.inc": "al_step.inc",
 "al_setup.py": "al_setup.py",
 "al.cmd": "al.cmd",
 "proofs.py": "proofs.py",
 "TESTS.json": "TESTS.json",
 "review.py": "review.py",
 "BUILD.json": "BUILD.json",
 "plain.txt": "plain.txt",
 "control.txt": "control.txt",
 "loopback.txt": "loopback.txt"
}
def provide(name,other):
    p=w/name
    assert p.resolve()==w.resolve()/name
    data=(s/other).read_bytes()
    if __name__!='verify' and not p.exists():
        with p.open('xb') as f:f.write(data)
    assert p.read_bytes()==data,p
for k,f in mapping.items():provide(k,f)
