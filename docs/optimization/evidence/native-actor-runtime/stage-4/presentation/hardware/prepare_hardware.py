"""Generate a separate stock-source copy with the actual presentation observer."""
import argparse
import json
from pathlib import Path
import runpy
import shutil
from prepare import patch,replace
import scopes
from add_joint_probe import apply as add_joints

HERE=Path(__file__).resolve().parent


def prepare(checkout,out):
    if out.exists() or out.is_relative_to(checkout):
        raise ValueError('choose a new directory outside the checkout')
    for name in ('src','tools','main','packaging'):
        shutil.copytree(checkout/name,out/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    kit=checkout/'tools/tests/actor_owner_observer'
    runpy.run_path(str(kit/'prepare_shared_observer.py'))['apply'](out,False)
    for change in ('cg','model','submit','front'):patch(out,change)
    for rel in scopes.UNITS:scopes.patch(out,rel)
    add_joints(out)
    recorder=out/'src/win32/actor_owner_observer.c'
    text=replace(recorder.read_text(),'    LARGE_INTEGER q;','    LARGE_INTEGER q;\n    if(type==7)C1SPPerfFrame(arg);')
    recorder.write_text('extern void C1SPPerfFrame(int);\n'+text)
    main=out/'src/server/sv_main.c'
    text=main.read_bytes().decode('latin1')
    call='VM_Call(gvm, GAME_COD1_XANIM_PUBLISH, transfer ? 1 : 2, (int)C1SP_ABI);'
    text=replace(text,call,'C1SPPerfEvent(91,1,-1,-1);'+call+'C1SPPerfEvent(91,-1,-1,-1);')
    main.write_bytes(('extern void C1SPPerfEvent(int,int,int,int);\n'+text).encode('latin1'))
    config=out/'tools/windows-x86.json'
    data=json.loads(config.read_text())
    group,=[g for g in data['wolf']['compile'] if 'src/win32/actor_owner_observer.c' in g['sources']]
    for basename in ('hardware_trace.c','cost_observer.c'):
        relative='src/win32/'+basename
        shutil.copyfile(HERE/basename,out/relative)
        group['sources'].append(relative);data['wolf']['objects'].append(relative)
    data['wolf']['link'].append('/EXPORT:C1SPPerfEvent')
    config.write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('checkout',type=Path);p.add_argument('new_private_source',type=Path)
    a=p.parse_args();prepare(a.checkout.resolve(),a.new_private_source.resolve())
