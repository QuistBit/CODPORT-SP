from pathlib import Path
w=Path('build/native-game-runtime/iteration-0603')
s=w.parent/'iteration-0602/owner-study'
mapping={
 "design.py": "draft.py",
 "readers.cmd": "readers.cmd",
 "readers-asan.cmd": "readers-asan.cmd",
 "evaluate.py": "evaluate.py",
 "PILOT.json": "PILOT.json",
 "pilot_plain.txt": "pilot/correct.log",
 "pilot_asan.txt": "asan/correct.log",
 "pilot_cost.txt": "pilot/short.log",
 "reduce.cmd": "integration/run.cmd",
 "headers.c": "integration/headers.c",
 "extra_items.cmd": "integration/items.cmd",
 "extra_items.py": "integration/items.py",
 "extra_prepare.py": "integration/prepare.py",
 "control.py": "integration/control.py",
 "control.cmd": "integration/control.cmd",
 "common.json": "integration/common-only/RESULT.json",
 "link_test.py": "integration/link_test.py",
 "link_test.cmd": "integration/link_test.cmd",
 "LINKS.json": "integration/common-only/LINKS.json",
 "paired_lf.py": "integration/paired_lf.py",
 "PAIRED_SET.json": "integration/PAIRED_SET.json",
 "check_pair.py": "integration/check_pair.py",
 "PAIRED_BUILD.json": "integration/PAIRED_BUILD.json",
 "consumers.py": "integration/consumers.py",
 "CONSUMERS.json": "integration/CONSUMERS.json",
 "timing.py": "integration/timing.py",
 "TIMING.json": "timing/TIMING.json",
 "items.txt": "integration/items.txt",
 "headers.txt": "integration/headers.txt",
 "profile_b.txt": "integration/profile_b.txt",
 "profile_d.txt": "integration/profile_d.txt",
 "profile_e.txt": "integration/profile_e.txt",
 "profile_i.txt": "integration/profile_i.txt",
 "patches.py": "integration/patches.py",
 "replay.py": "integration/portable/replay.py",
 "plan.json": "integration/portable/plan.json",
 "KIT.txt": "integration/portable/README.txt",
 "kit.py": "integration/kit.py"
}
def provide(name,other):
    p=w/name
    assert p.resolve()==w.resolve()/name
    data=(s/other).read_bytes()
    if __name__!='verify' and not p.exists():
        with p.open('xb') as f:f.write(data)
    assert p.read_bytes()==data,p
for k,f in mapping.items():provide(k,f)
for f in ["reader_vm.inc","reader_session.inc","reader_api.inc","reader_game.inc","reader_refs.inc","reader_node.inc","reader_view.inc"]:provide(f,f)
