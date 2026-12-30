from pathlib import Path
import argparse,sys,hashlib,json,shutil,zipfile
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--image',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent;P=R/'build/native-game-runtime/iteration-0236/proposal';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w;from run_actor_eye_query_test import function
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375';raw=a.image.read_bytes();desc=json.loads((E/'NATIVE_BINDINGS.json').read_text());starts={x['address']:x['name']for x in desc['functions']};loader=['static void load_original(const char*path){FILE*f;unsigned i;unsigned char*ptrs[2];const unsigned lengths[2]={'+','.join(str(x['bytes'])for x in desc['functions'])+'};','image=malloc(21393408);f=fopen(path,"rb");CHECK(f&&image&&fread(image,1,21393408,f)==21393408&&!fclose(f));']
for i,fn in enumerate(desc['functions']):
 va0=int(fn['address'],16);assert hashlib.sha256(raw[va0-0x400000:va0-0x400000+fn['bytes']]).hexdigest()==fn['source_sha256'];n=fn['name'];loader.append(f'native_{n}=ptrs[{i}]=VirtualAlloc(NULL,{fn["bytes"]},MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(native_{n});memcpy(native_{n},image+{va0-0x400000},{fn["bytes"]});')
for i,fn in enumerate(desc['functions']):
 for x in fn['absolute_operands']:
  off=x['offset'];val=int(x['expected'],16);loader.append(f'CHECK(get32(ptrs[{i}]+{off})=={val}u);put32(ptrs[{i}]+{off},(uintptr_t)(image+{val-0x400000}));')
 for x in fn['direct_calls']:
  off=x['offset'];dest='(uintptr_t)native_'+starts[x['target']]if x['target']in starts else 'external('+x['target']+'u)';loader.append(f'put32(ptrs[{i}]+{off+1},{dest}-(uintptr_t)(ptrs[{i}]+{off+5}));')
loader+=['CHECK(FlushInstructionCache(GetCurrentProcess(),NULL,0));','for(i=0;i<2;i++){char name[32];snprintf(name,sizeof(name),"function-%u.private.bin",i);f=fopen(name,"wb");CHECK(f&&fwrite(ptrs[i],1,lengths[i],f)==lengths[i]&&!fclose(f));}}']
f=d/'test.c';f.write_text((E/'current_open_test.c').read_text().replace('/* GENERATED_NATIVE_LOADER */','\n'.join(loader)));cc=Path(shutil.which('cl.exe'));objects=[R/'build/native-game-runtime/iteration-0215/engine-v2-windows-x86/obj/wolf/q_shared.obj'];steps=[];flags=['/nologo','/W3','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DUNZ_BUFSIZE=16384','/DWIN32','/I'+str(P/'src'),'/D_CRT_SECURE_NO_WARNINGS'];asan=['/fsanitize=address','/Zi']if a.asan else[]
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
with zipfile.ZipFile(d/'fixture.pk3','w')as z:
 for i in [0,1]:z.writestr('entry'+str(i)+'.dat',bytes(65+(j%23)for j in range(22000+i*10000)),compress_type=zipfile.ZIP_STORED if not i else zipfile.ZIP_DEFLATED)
provider=d/'provider.c';provider.write_text('#include "'+(P/'src/qcommon/unzip.c').as_posix()+'"\nint FixtureInflateInit2_(z_streamp s,int w,const char*v,int n){return inflateInit2_(s,w,v,n); }\n')
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'current_open_test.c'),generated_source_sha256=sha(f),generated_provider_sha256=sha(provider),descriptor_sha256=sha(E/'NATIVE_BINDINGS.json'),contract_buffer_override=16384,production_files_sha256=sha(P/'src/qcommon/files.c'),production_unzip_sha256=sha(P/'src/qcommon/unzip.c'),production_unzip_header_sha256=sha(P/'src/qcommon/unzip.h'),original_image_sha256=sha(a.image),steps=steps)
try:
 for label,args in [('compile',[str(cc),*flags,*asan,str(f),str(provider),*[str(o)for o in objects],'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']),('run',[str(d/'test.exe'),str(a.image.resolve()),str(d/'fixture.pk3')])]:
  x=w.measure(args,d,label,w.windows_api(),120);steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'current_open_groups=20'in r['result']and 'live=0'in r['result'];r['status']='passed';print(r['result'].strip())
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
