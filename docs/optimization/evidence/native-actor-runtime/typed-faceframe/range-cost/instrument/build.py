import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import shutil

def main(repo,source,stock,host,out,prepare):
    overlay=Path(__file__).resolve().parent
    unit=Path('src/game/gsc_host/g_cod1_entity_host.c')
    inputs=stock/'obj/inputs';objects=stock/'obj/game'
    vm=runpy.run_path(str(repo/'tools/tests/actor_owner_observer/stage5_profile.py'))
    groups=json.loads((source/'tools/windows-x86.json').read_bytes())['game']['compile']
    idx,group=next((i,g) for i,g in enumerate(groups) if unit.as_posix() in g['sources'])
    all_headers=json.loads((source/'tools/windows-headers.json').read_bytes())
    overrides=all_headers.get(group.get('headers'),{})
    variants=set().union(*map(set,all_headers.values()))
    t=out/'unit'
    if prepare:
        t.mkdir(parents=True,exist_ok=False)
        used={}
        deps=json.loads((objects/'dependencies'/(unit.name+'.json')).read_text(encoding='utf-8-sig'))['Data']['Includes']
        for f in [inputs/unit,*map(Path,deps)]:
            if not f.is_relative_to(inputs):continue
            rel=f.relative_to(inputs);key=rel.as_posix()
            baseline=source/overrides.get(key,key) if key in variants else f
            p=overlay/rel
            effective=baseline
            if p.exists():
                assert vm['sha'](baseline)==vm['sha'](source/rel)
                used[key]={'stock_sha256':vm['sha'](baseline),'candidate_sha256':vm['sha'](p)}
                effective=p
            dest=t/rel;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(effective,dest)
        assert len(used)==len(list((overlay/'src').rglob('*.inc')))==6
        (out/'source.json').write_text(json.dumps(used,indent=2)+'\n')
        return
    flags=vm['args'](objects/f'compile-{idx}.rsp')
    vm['invoke']('cl',flags[:flags.index('/sourceDependencies')]+['/Fo'+str(out/'host.obj'),str(t/unit)],out,'cl-host')
    inp=out/'input';inp.mkdir()
    for name in ('WolfSP.exe','cgamex86.dll','uix86.dll'):shutil.copyfile(host/'input'/name,inp/name)
    shutil.copytree(host/'training-r57-accept',out/'training-r57-accept')
    state=out/'training-r57-accept/state'
    link=[v for v in vm['args'](objects/'link.rsp') if not v.lower().startswith(('/map:','/out:','/pdb:','/implib:'))]
    ix=link.index(str(objects/(unit.stem+'.obj')));link[ix]=str(out/'host.obj')
    vm['invoke']('link',link+['/OUT:'+str(inp/'qagamex86.dll'),'/MAP:'+str(state/'game.map'),'/IMPLIB:'+str(out/'game.lib')],out,'link')
    text=(state/'game.map').read_text()
    addr=int(re.search(r'^\s*\S+\s+_g_clients\s+([0-9a-f]+)',text,re.I|re.M)[1],16)
    base=int(re.search(r'Preferred load address is (\w+)',text)[1],16)
    data=json.loads((state/'state.json').read_bytes());data['base']=addr-base;(state/'state.json').write_text(json.dumps(data))
    record=json.loads((host/'receipt.json').read_bytes())
    record.update(modules={p.name:vm['sha'](p) for p in inp.iterdir()},source=json.loads((out/'source.json').read_bytes()),
                  stock_game_sha256=vm['sha'](stock/'bin/qagamex86.dll'),changed_tu=unit.as_posix())
    (out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for key in ('repo','source','stock','host','out'):a.add_argument(key,type=Path)
    a.add_argument('--prepare',action='store_true')
    p=a.parse_args()
    main(*(getattr(p,k).resolve() for k in ('repo','source','stock','host','out')),p.prepare)
