"""Exercise actual proposed VM/pool/pose query, reentry and error lifetime.

MSVC x86 is required. Module load/unload, GAME entry body and map inputs are
authored leaves; no original GAME or QVM execution is claimed.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'tools/tests'))
import run_gsc_float32_randomfloat_test as process

def fragment(text,signature):
    a=text.index(signature);start=text.index('{',a);depth=0
    for i in range(start,len(text)):
        if text[i]=='{':depth+=1
        elif text[i]=='}':
            depth-=1
            if not depth:return text[a:i+1]+'\n'
    raise ValueError(signature)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args()
    o=a.proposal_root.resolve();d=a.build_dir.resolve();e=Path(__file__).parent
    for row in json.loads((e/'proposal-inputs.json').read_text())['files']:
        assert hashlib.sha256((o/row['path']).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==row['proposal_normalized_sha256']
    cc=shutil.which('cl.exe');assert cc,'Initialize MSVC x86 first';d.mkdir(parents=True,exist_ok=False)
    text=(o/'src/qcommon/vm.c').read_text()
    for name,sig in [('vm_call_production.inc','int QDECL VM_Call('),('vm_before_free_production.inc','static void VM_BeforeFree(')]:
        (d/name).write_text(fragment(text,sig))
    def function(text,signature):
     a=text.index(signature);start=text.index('{',a);depth=0
     for i in range(start,len(text)):
      if text[i]=='{':depth+=1
      elif text[i]=='}':
       depth-=1
       if not depth:return text[a:i+1]+'\n'
     raise ValueError(signature)
    spatial=(o/'src/server/sv_cod1_spatial.inc').read_text();prefix=spatial[:spatial.index('static void SV_Cod1SpatialClearScene')];(d/'spatial_production.inc').write_text(prefix+'\n'.join(function(spatial,signature)for signature in ['static int CS_TableReady(','static int CS_KeyEqual(','static int CS_KeyValid(']))
    dobj=(o/'src/server/sv_cod1_dobj.inc').read_text();(d/'dobj_helpers_production.inc').write_text(dobj[:dobj.index('static int CD_OwnedHull(')])
    query=(o/'src/server/sv_cod1_dobj_query.inc').read_text();(d/'query_production.inc').write_text(function(query,'static int CD_QueryResourcesValid(')+'\n#include "sv_cod1_dobj_pose.inc"\n'+function(query,'int SV_Cod1DObjQuery('))
    (d/'old_query_production.inc').write_text((e/'legacy_query.inc').read_text())
    if a.asan:shutil.copy2(Path(cc).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
    exe=d/'evaluation.exe'
    cmd=[cc,'/nologo','/W4','/O2','/MT','/I'+str(o/'src/server'),'/I'+str(o/'src/qcommon'),'/I'+str(d),'/DWIN32','/D_WINDOWS','/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[]),str(e/'dobj_pose_query_test.c'),'/Fe:'+str(exe),'/Fo:'+str(d/'test.obj'),'/link',*(['/DEBUG']if a.asan else[])]
    result={'status':'running','steps':[],'ASan':a.asan,'genuine_GAME':False}
    try:
        for label,command in [('compile',cmd),('run',[str(exe)])]:
            row=process.measure(command,d,label,process.windows_api(),90);result['steps'].append(row)
            assert row['exit_code']==0 and row['owned_child_reaped']and not row['timed_out']
        out=Path(result['steps'][-1]['stdout']).read_text();assert 'DOBJ_POSE_QUERY_RESULT groups=35 queries=37 entries=23 allocations=59 frees=59 passed'in out
        result.update(status='passed',groups=35,queries=37,entries=23,allocations=59,stdout=out.strip())
    finally:(d/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['stdout'])

if __name__=='__main__':main()
