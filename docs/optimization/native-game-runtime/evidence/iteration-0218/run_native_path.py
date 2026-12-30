from pathlib import Path
import argparse,sys,shutil,json,hashlib,struct
p=argparse.ArgumentParser(description='Complete original localized searchpath insertion, private input only')
for n in ['root','build-dir','image']:p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375';cc=Path(shutil.which('cl.exe'));raw=a.image.read_bytes()[0x248b0:0x248e7]
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/W4','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[]),str(E/'native_path_test.c'),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF'];r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'native_path_test.c'),original_image_sha256=sha(a.image),original_function_sha256=hashlib.sha256(raw).hexdigest(),steps=[])
try:
 for label,args in [('compile',cmd),('run',[str(d/'test.exe'),str(a.image.resolve())])]:
  x=w.measure(args,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 loaded=(d/'insert-loaded.private.bin').read_bytes();allowed=set(range(6,10))|set(range(50,54));assert len(loaded)==55 and all(x==y for i,(x,y)in enumerate(zip(raw,loaded))if i not in allowed)
 for off in [10,14,19,29,36]:assert loaded[off:off+2]==raw[off:off+2]
 pred=a.image.read_bytes()[0x21910:0x21941];loaded_pred=(d/'predicate-loaded.private.bin').read_bytes();allowed_pred=set(range(9,13))|set(range(31,35));assert len(loaded_pred)==49 and all(x==y for i,(x,y)in enumerate(zip(pred,loaded_pred))if i not in allowed_pred)
 for off in [5,20,24,38]:assert loaded_pred[off:off+2]==pred[off:off+2]
 r['original_predicate_sha256']=hashlib.sha256(pred).hexdigest();r['result']=(d/'run.stdout.log').read_text();assert 'groups=18'in r['result'];r['all_nonoperand_bytes_unchanged']=True;r['conditional_instructions']=9;r['status']='passed';print(r['result'].strip())
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
