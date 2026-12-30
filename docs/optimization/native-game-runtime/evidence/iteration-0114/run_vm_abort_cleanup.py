"""Exercise actual proposed VM_Call and resident abort cleanup lifetime.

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
    if a.asan:shutil.copy2(Path(cc).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
    exe=d/'evaluation.exe'
    cmd=[cc,'/nologo','/W4','/O2','/MT','/I'+str(o/'src/server'),'/I'+str(o/'src/qcommon'),'/I'+str(d),'/DWIN32','/D_WINDOWS','/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[]),str(e/'vm_abort_cleanup_test.c'),'/Fe:'+str(exe),'/Fo:'+str(d/'test.obj'),'/link',*(['/DEBUG']if a.asan else[])]
    result={'status':'running','steps':[],'ASan':a.asan,'genuine_GAME':False}
    try:
        for label,command in [('compile',cmd),('run',[str(exe)])]:
            row=process.measure(command,d,label,process.windows_api(),90);result['steps'].append(row)
            assert row['exit_code']==0 and row['owned_child_reaped']and not row['timed_out']
        out=Path(result['steps'][-1]['stdout']).read_text();assert 'VM_EVALUATION_RESULT groups=29 calls=42 cleanup=4 abort_cleanups=6 explicit_releases=5 passed'in out
        result.update(status='passed',groups=29,calls=42,stdout=out.strip())
    finally:(d/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['stdout'])

if __name__=='__main__':main()
