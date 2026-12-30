"""Run the bounded original WORLD class-cache lifecycle component; no game bytes published."""
from pathlib import Path
import argparse,sys,json,shutil,hashlib,struct
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--image',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args()
R=a.root.resolve();E=Path(__file__).parent;d=a.build_dir.resolve();image=a.image.resolve();sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert image.stat().st_size==21393408 and sha(image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
d.mkdir(parents=True,exist_ok=False);cc=Path(shutil.which('cl.exe'));steps=[]
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/std:c11','/O2','/MT','/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[]),str(E/'native_world_object_test.c'),'/Fo'+str(d)+'/', '/Fe:'+str(d/'native.exe'),'/link','/BASE:0x10000000','/DYNAMICBASE:NO','/STACK:8388608']
r=dict(status='RUNNING',asan=a.asan,fixture_sha256=sha(E/'native_world_object_test.c'),relocations_sha256=sha(E/'../iteration-0253/native_object_relocations.inc'),runner_sha256=sha(__file__),original_image_sha256=sha(image),original_bytes_published=False,native_code_ASan_instrumented=False,steps=steps)
try:
 for name,c,timeout in [('build',cmd,120),('run',[str(d/'native.exe'),str(image)],30)]:
  x=w.measure(c,d,name,w.windows_api(),timeout);steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes()and 'warning C'not in Path(x['stdout']).read_text(errors='replace'),x
 out=Path(steps[-1]['stdout']).read_text();assert 'PASS native_world_object cases=1'in out
 r.update(status='PASS',result=out,exe_sha256=sha(d/'native.exe'));print(out)
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
