from pathlib import Path
import argparse,sys,hashlib,json,shutil
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--image',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent;P=R/'build/native-game-runtime/iteration-0227/proposal';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w;from run_actor_eye_query_test import function
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375';raw=a.image.read_bytes();desc=json.loads((E/'NATIVE_BINDINGS.json').read_text());loader=['static void load_original(const char*path){FILE*f;unsigned i;unsigned char*ptrs[8];const unsigned lengths[8]={'+','.join(str(x['bytes'])for x in desc['functions'])+'};','image=malloc(21393408);f=fopen(path,"rb");CHECK(f&&image&&fread(image,1,21393408,f)==21393408&&!fclose(f));']
for i,fn in enumerate(desc['functions']):
 va0=int(fn['address'],16);assert hashlib.sha256(raw[va0-0x400000:va0-0x400000+fn['bytes']]).hexdigest()==fn['source_sha256'];n=fn['name'];loader.append(f'native_{n}=ptrs[{i}]=VirtualAlloc(NULL,{fn["bytes"]+1},MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(native_{n});memcpy(native_{n},image+{va0-0x400000},{fn["bytes"]});')
 if fn.get('kind')=='unchanged_marking_region_with_appended_return':loader.append(f'ptrs[{i}][{fn["bytes"]}]=0xc3;')
for i,fn in enumerate(desc['functions']):
 for x in fn['absolute_operands']:
  off=x['offset'];val=int(x['expected'],16);loader.append(f'CHECK(get32(ptrs[{i}]+{off})=={val}u);put32(ptrs[{i}]+{off},(uintptr_t)(image+{val-0x400000}));')
 for x in fn['direct_calls']:
  off=x['offset'];loader.append(f'put32(ptrs[{i}]+{off+1},external({x["target"]}u)-(uintptr_t)(ptrs[{i}]+{off+5}));')
loader+=['CHECK(FlushInstructionCache(GetCurrentProcess(),NULL,0));','for(i=0;i<8;i++){char name[32];snprintf(name,sizeof(name),"function-%u.private.bin",i);f=fopen(name,"wb");CHECK(f&&fwrite(ptrs[i],1,lengths[i],f)==lengths[i]&&!fclose(f));}}']
files=(P/'src/qcommon/files.c').read_text();types=files[files.index('typedef struct fileInPack_s'):files.index('static char fs_gamedir')];names=['FS_LoadedPakChecksums','FS_LoadedPakNames','FS_LoadedPakPureChecksums','FS_ReferencedPakChecksums','FS_ReferencedPakNames','FS_ReferencedPakPureChecksums'];queries='\n'.join(function(files,'const char *'+x+'(')for x in names);queries+='\n'+function(files,'void FS_ClearPakReferences(')+'\n'+function(files,'static void FS_MarkPakReference(');f=d/'test.c';f.write_text((E/'reference_test.c').read_text().replace('/* GENERATED_OWNER_TYPES */',types).replace('/* GENERATED_PRODUCTION_QUERIES */',queries).replace('/* GENERATED_NATIVE_LOADER */','\n'.join(loader)));cc=Path(shutil.which('cl.exe'));objects=[R/'build/native-game-runtime/iteration-0215/engine-v2-windows-x86/obj/wolf/q_shared.obj'];steps=[];flags=['/nologo','/W3','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DWIN32','/I'+str(P/'src'),'/D_CRT_SECURE_NO_WARNINGS'];asan=['/fsanitize=address','/Zi']if a.asan else[]
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'reference_test.c'),generated_source_sha256=sha(f),descriptor_sha256=sha(E/'NATIVE_BINDINGS.json'),production_files_sha256=sha(P/'src/qcommon/files.c'),original_image_sha256=sha(a.image),steps=steps)
try:
 for label,args in [('compile',[str(cc),*flags,*asan,str(f),*[str(o)for o in objects],'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']),('run',[str(d/'test.exe'),str(a.image.resolve())])]:
  x=w.measure(args,d,label,w.windows_api(),120);steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'candidate_mismatches=0'in r['result'];r['status']='passed';print(r['result'].strip())
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
