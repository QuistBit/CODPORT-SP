"""Compose A52/A54/A64 over E0660 baseline. Never overwrite an input."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
HERE = Path(__file__).resolve().parent
load = lambda p: json.loads(p.read_bytes())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
F = 'src/game/cod1_gsc/gsc_fixture.c'
H = 'src/game/gsc_host/g_cod1_gsc_test.c'
B = 'src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc'
V = 'src/game/gsc_host/g_cod1_vm_profile53.h'


def provenance(profile):
    old = profile.parents[2]/'iteration-0655/game-fields/obj/game'
    now = profile.parent/'game-fields/obj/game'
    rsp = [old/'fixture.rsp', now/'test.rsp']
    deps = [x/'dependencies'/(Path(n).name+'.json') for x,n in zip([old,now],[F,H])]
    inputs = profile.parent/'game-inputs.json'
    pins = load(HERE/'pins.json')
    for n,h in pins['tools'].items():
        assert sha(HERE.parent/n) == h, n
    assert [sha(p) for p in [inputs, now/'link.rsp', *rsp, *deps]] == pins['records']
    assert str(old/'gsc_fixture.obj').lower() in (now/'link.rsp').read_text('utf-16').lower()
    flags, other = (p.read_text('utf-16').split('/I')[0] for p in rsp)
    assert flags == other and '/GL ' in flags and '/DCOD1_GSC_TEST_WIP=1' in flags
    flags = flags.replace('/GL ', '').encode('ascii')
    pinned = load(inputs)
    sets = {}
    for n,p in zip([F,H],deps):
        d = load(p)['Data']
        root = Path(d['Source']).parents[3]
        assert Path(d['Source']).relative_to(root).as_posix() == n
        local, external = set(), set()
        for x in map(Path, [d['Source']]+d['Includes']):
            if x.is_relative_to(root):
                key = x.relative_to(root).as_posix()
                assert sha(profile/key) == pinned[key]['sha256'], key
                local.add(key)
            else:
                external.add(x)
        sets[n] = (local, external)
    return sets, flags


def order(path, *tokens):
    s = path.read_text('latin1')
    index = 0
    for t in tokens:
        index = s.index(t,index)+len(t)


def verify(profile, kit):
    sets, flags = provenance(profile)
    a = load(HERE.parent/'audio-a54/manifest.json')
    m = load(HERE.parent/'audio-a64/manifest.json')
    m[B] = a[B]['after']
    root = kit/'overlay'
    assert {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()} == set(m)
    assert {k:sha(root/k) for k in m} == m
    assert set(m) & sets[F][0] == set(m)-{V}
    assert set(m) & sets[H][0] == {V}
    assert sha(kit/'host'/H) == sha(profile/H)
    assert (kit/'flags.rsp').read_bytes() == flags
    order(root/B, 'A52Open(', 'r237_profile_begin53(', 'ok=run_selected_task(r,chosen,budget);',
          'r237_profile_end53(p,GSC53_SOURCE,t);', 'A52Close(')
    order(root/F, '#define A64_RESULTS 1', '#include "gsc_vm_r243_thread_start.inc"',
          '#include "gsc_vm_results.inc"', 'row64[0]=A52Data.n+1;', 'A52Enter();',
          'A64Data.open=save64;', 'A52Leave(ok);', '#include "gsc_vm_entity_entry.inc"')
    order(root/V, 'static void A43Flush(void){','A64Flush();','A54Flush();','A52Flush();')
    for n in m:
        if n.endswith(('thread_start.inc','entity_entry.inc')):
            s = (root/n).read_text('latin1')
            count = 1 if n.endswith('thread_start.inc') else 2
            assert s.count('a64selected=1;') == s.count('A54Begin(') == s.count('A54End(') == count
    return sets, m


if __name__ == '__main__':
    profile, kit = (Path(s).resolve() for s in sys.argv[1:])
    assert not kit.exists() and profile.parents[2] not in kit.parents
    _, flags = provenance(profile)
    kit.mkdir(parents=True)
    (kit/'temp').mkdir()
    first = runpy.run_path(str(HERE.parent/'audio-a54/stage.py'))['build']
    last = runpy.run_path(str(HERE.parent/'audio-a64/stage.py'))['stage']
    a = first(profile, kit/'prior')
    assert a == load(HERE.parent/'audio-a54/manifest.json')
    last(profile,kit/'prior',kit/'overlay')
    (kit/'overlay'/B).write_bytes((kit/'prior'/B).read_bytes())
    # The unmodified host source uses the first explicit include directory for its header.
    (kit/'host'/H).parent.mkdir(parents=True)
    (kit/'host'/H).write_bytes((profile/H).read_bytes())
    (kit/'flags.rsp').write_bytes(flags)
    sets, manifest = verify(profile,kit)
    receipt = {'overlay':manifest, 'external':{str(x):sha(x) for _,s in sets.values() for x in s}}
    (kit/'inputs.json').write_text(json.dumps(receipt,sort_keys=True,indent=2))
    print(json.dumps(manifest,sort_keys=True))
