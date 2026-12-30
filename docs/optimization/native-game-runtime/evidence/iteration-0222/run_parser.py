from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description='Complete native StringEd line and grammar front end with recorded catalog mutation boundaries')
for n in ['root','build-dir','image','resources']:p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent;P=R/'build/native-game-runtime/iteration-0222/proposal';O=R/'build/native-game-runtime/iteration-0215/engine-v2-windows-x86/obj/wolf';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w;from run_actor_eye_query_test import function
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375';raw=a.image.read_bytes();desc=json.loads((E/'NATIVE_BINDINGS.json').read_text());starts={x['address']:x['name']for x in desc['functions']};loader=['static void load_original(const char*path){FILE*f;unsigned i;unsigned char*ptrs[9];const unsigned lengths[9]={'+','.join(str(x['bytes'])for x in desc['functions'])+'};','image=malloc(21393408);f=fopen(path,"rb");CHECK(f&&image&&fread(image,1,21393408,f)==21393408&&!fclose(f));']
for i,fn in enumerate(desc['functions']):
 va=int(fn['address'],16);assert hashlib.sha256(raw[va-0x400000:va-0x400000+fn['bytes']]).hexdigest()==fn['source_sha256'];n=fn['name'];loader.append(f'native_{n}=ptrs[{i}]=VirtualAlloc(NULL,{fn["bytes"]},MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(native_{n});memcpy(native_{n},image+{va-0x400000},{fn["bytes"]});')
for i,fn in enumerate(desc['functions']):
 for x in fn['absolute_operands']:
  off=x['offset'];val=int(x['expected'],16);dest='native_'+starts[hex(val)]if hex(val)in starts else f'(image+{val-0x400000})';loader.append(f'CHECK(get32(ptrs[{i}]+{off})=={val}u);put32(ptrs[{i}]+{off},(uintptr_t){dest});')
 for x in fn['direct_calls']:
  off=x['offset'];target=x['target'];dest='(uintptr_t)native_'+starts[target]if target in starts and target!='0x4a0880' else'external('+target+'u)';loader.append(f'put32(ptrs[{i}]+{off+1},{dest}-(uintptr_t)(ptrs[{i}]+{off+5}));')
loader+=['CHECK(FlushInstructionCache(GetCurrentProcess(),NULL,0));','for(i=0;i<9;i++){char name[32];snprintf(name,sizeof(name),"function-%u.private.bin",i);f=fopen(name,"wb");CHECK(f&&fwrite(ptrs[i],1,lengths[i],f)==lengths[i]&&!fclose(f));}}']
P=R/'build/native-game-runtime/iteration-0221/proposal'
ui=(P/'src/ui/ui_cod1_resources.h').read_text();uicode=function(ui,'static void CoD_UIReadLanguageValue(')
f=d/'test.c';f.write_text((E/'parser_test.c').read_text().replace('/* GENERATED_NATIVE_LOADER */','\n'.join(loader)).replace('/* GENERATED_UI_VALUE */',uicode));cc=Path(shutil.which('cl.exe'));objects=[R/'build/native-game-runtime/iteration-0215/engine-v2-windows-x86/obj/wolf/q_shared.obj'];steps=[];flags=['/nologo','/W3','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DWIN32','/I'+str(P/'src'),'/D_CRT_SECURE_NO_WARNINGS'];asan=['/fsanitize=address','/Zi']if a.asan else[]
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'parser_test.c'),generated_source_sha256=sha(f),descriptor_sha256=sha(E/'NATIVE_BINDINGS.json'),production_files_sha256=sha(P/'src/qcommon/files.c'),production_owner_sha256=sha(P/'src/qcommon/cod1_fs_localized_owner.inc'),original_image_sha256=sha(a.image),steps=steps)
try:
 for label,args in [('compile',[str(cc),*flags,*asan,str(f),*[str(o)for o in objects],'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']),('run',[str(d/'test.exe'),str(a.image.resolve()),str(a.resources.resolve())])]:
  x=w.measure(args,d,label,w.windows_api(),120);steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'authored_groups=14 file_admission_groups=7 original_files=57'in r['result'];r['status']='passed';print(r['result'].strip())
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
