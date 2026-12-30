"""Compile the NOT_APPLIED cache proposal in an MSVC x86 environment.

Use a fresh build directory. Optional original comparison uses only a local
pinned ENGINE image; ASan runs candidate code without mapping retail code.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'tools/tests'))
import run_gsc_float32_randomfloat_test as process

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--proposal-root',type=Path,required=True)
    p.add_argument('--build-dir',type=Path,required=True)
    p.add_argument('--engine',type=Path)
    p.add_argument('--asan',action='store_true')
    p.add_argument('--history',action='store_true')
    a=p.parse_args();o=a.proposal_root.resolve();d=a.build_dir.resolve()
    if a.engine and (a.asan or a.history):p.error('Original comparison is a separate plain run')
    if a.engine:assert hashlib.sha256(a.engine.read_bytes()).hexdigest()=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
    manifest=json.loads(Path(__file__).with_name('proposal-inputs.json').read_text())
    for row in manifest['files']:assert hashlib.sha256((o/row['path']).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==row['proposal_normalized_sha256']
    compiler=shutil.which('cl.exe');assert compiler,'Initialize MSVC x86 first'
    d.mkdir(parents=True,exist_ok=False)
    source=Path(__file__).with_name('pose_cache_test.c')
    if a.history:
        text=(o/'tools/tests/shared_dobj_history_test.c').read_text()
        needle='    cod1DObjInstance_t *m = CD_NewInstance();';assert text.count(needle)==1
        text=text.replace(needle,needle+'\n    m->pose = (c1DObjPoseCache_t *)Z_Malloc(sizeof(*m->pose));').replace('disposed==2','disposed==3')
        # Preserve its existing relative includes without writing into checkout.
        for prefix in ('../../src/','../../tools/'):
            text=text.replace('"'+prefix,'"'+str(o/ prefix[6:]).replace('\\','/')+'/')
        source=d/'history.c';source.write_text(text)
    exe=d/'pose-cache.exe'
    flags=['/nologo','/W4','/O2','/MT','/std:c11','/DWIN32','/D_WINDOWS','/I'+str(o/'src/qcommon'),'/D_CRT_SECURE_NO_WARNINGS']
    if a.asan:flags+=['/fsanitize=address','/Zi'];shutil.copy2(Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
    command=[compiler,*flags,str(source),'/Fe:'+str(exe),'/Fo:'+str(d/'probe.obj'),'/link','/BASE:0x10000000','/DYNAMICBASE',*(['/DEBUG']if a.asan else [])]
    result={'status':'running','steps':[],'ASan_candidate':a.asan,'original_instructions_ASan':False,'original':bool(a.engine),'history':a.history}
    try:
        row=process.measure(command,d,'compile',process.windows_api(),90);result['steps'].append(row)
        assert row['exit_code']==0 and row['owned_child_reaped']and not row['timed_out']
        for n in range(1,4 if a.engine else 2):
            cmd=[str(exe),*([str(a.engine.resolve())]if a.engine else [])]
            row=process.measure(cmd,d,'run'+str(n),process.windows_api(),30);result['steps'].append(row)
            assert row['owned_child_reaped']and not row['timed_out']
            out=Path(row['stdout']).read_text();err=Path(row['stderr']).read_text()
            if row['exit_code']==0:
                assert ('POSE_CACHE_ORIGINAL_RESULT groups=6 rows=24 calls=33 bitwise=1 passed'in out if a.engine else 'PASS shared DObj history'in out if a.history else 'POSE_CACHE_COMPONENT_RESULT groups=9 passed'in out)
                result.update(status='passed',stdout=out.strip());break
            assert a.engine and 'segment 'in err and ' unavailable error487'in err,err
        else:raise RuntimeError('Original address reservation unavailable')
    finally:(d/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['stdout'])

if __name__=='__main__':main()
