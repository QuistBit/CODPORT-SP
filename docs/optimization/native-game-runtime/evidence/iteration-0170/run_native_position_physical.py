"""Actual disjoint finite native OpenAL/EAL backend with local loopback DLL."""
from pathlib import Path
import argparse,sys,json,shutil,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--openal',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args()
root=a.proposal_root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
cc=Path(shutil.which('cl.exe'));shutil.copyfile(a.openal,d/'soft_oal.dll')
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
source=Path(__file__).with_name('native_position_physical_test.cpp')
paths=['src/client/snd_al_lab.cpp','src/client/snd_al_lab.h','src/client/snd_al_loaded.inc','src/client/snd_al_native.inc','src/client/al_eal/Chunk.cpp','src/client/al_eal/EalMan.cpp','tools/tests/cod1_al_loaded_test.cpp']
flags=['/nologo','/W4','/O2','/MT','/EHsc','/std:c++17','/fp:precise','/DWIN32','/DEAXMANVERSION=3','/D_CRT_SECURE_NO_WARNINGS','/I'+str(root/'src/client'),'/I'+str(root/'tools/tests'),*(['/fsanitize=address','/Zi'] if a.asan else [])]
r=dict(status='running',asan=a.asan,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),openal=dict(bytes=a.openal.stat().st_size,sha256=hashlib.sha256(a.openal.read_bytes()).hexdigest()),inputs=[dict(path=x,sha256=hashlib.sha256((root/x).read_bytes()).hexdigest()) for x in paths],steps=[])
try:
    for label,cmd in [('compile',[str(cc),*flags,str(source),str(root/paths[4]),str(root/paths[5]),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','user32.lib','ole32.lib','uuid.lib',*(['/DEBUG'] if a.asan else [])]),('run',[str(d/'test.exe')])]:
        step=w.measure(cmd,d,label,w.windows_api(),120);r['steps'].append(step);assert not step['exit_code'] and not step['timed_out'] and step['owned_child_reaped']
    r['result']=(d/'run.stdout.log').read_text().strip();assert 'NATIVE_BACKEND groups=22 passed' in r['result'];assert not(d/'run.stderr.log').read_bytes();r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
