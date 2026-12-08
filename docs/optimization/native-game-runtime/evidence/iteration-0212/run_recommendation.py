"""Qualify original recommendation checksum/decision and startup caller window."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__)
for name in ['root','image','csv','build-dir']:p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'and sha(a.csv)=='12ec5e0786ba490c74cc715769a0a9db6fc8cda53c354f1d7747ca00fd64f673'
f=d/'test.c';shutil.copyfile(E/'recommendation_test.c',f);cc=Path(shutil.which('cl.exe'))
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/W4','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[]),str(f),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'recommendation_test.c'),generated_source_sha256=sha(f),original_ENGINE_sha256=sha(a.image),original_CSV_sha256=sha(a.csv),steps=[],scope='Complete original42f560 checksum/file gate and4513f0 checksum acknowledgement/dialog decision plus42ff47..42ffab startup window. Recording FS/Cvar/localization/dialog/recommendation/hardware/override leaves. No actual CSV selection/recommendation body/hardware provider, OS dialog or full startup. Original instructions not ASan instrumented; authored observers are.')
try:
 for label,args in [('compile',cmd),('run',[str(d/'test.exe'),str(a.image.resolve()),str(a.csv.resolve())])]:
  x=w.measure(args,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS RECOMMENDATION'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
