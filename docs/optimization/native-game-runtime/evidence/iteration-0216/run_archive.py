"""Bounded native hardware/profile execution with private original instructions."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib,struct
p=argparse.ArgumentParser(description=__doc__)
for name in ['root','image','descriptor','build-dir','cfg']:p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--asan',action='store_true');p.add_argument('--control',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
desc=json.loads(a.descriptor.read_text());raw=a.image.read_bytes();loader=['static void load_original(const char*path){FILE*f;unsigned i;unsigned char*ptrs[9];const unsigned lengths[9]={'+','.join(str(x['bytes'])for x in desc['functions'])+'};','image=malloc(21393408);f=fopen(path,"rb");CHECK(f&&image&&fread(image,1,21393408,f)==21393408&&!fclose(f));']
starts={x['address']:x['name']for x in desc['functions']}
for i,fn in enumerate(desc['functions']):
 va=int(fn['address'],16);assert hashlib.sha256(raw[va-0x400000:va-0x400000+fn['bytes']]).hexdigest()==fn['source_sha256'];n=fn['name'];loader.append(f'native_{n}=ptrs[{i}]=VirtualAlloc(NULL,{fn["bytes"]},MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(native_{n});memcpy(native_{n},image+{va-0x400000},{fn["bytes"]});')
for i,fn in enumerate(desc['functions']):
 for x in fn['absolute_operands']:
  off=x['offset'];val=int(x['expected'],16);dest='native_'+starts[hex(val)]if hex(val)in starts else f'(image+{val-0x400000})';loader.append(f'CHECK(get32(ptrs[{i}]+{off})=={val}u);put32(ptrs[{i}]+{off},(uintptr_t){dest});')
 for x in fn['direct_calls']:
  off=x['offset'];target=x['target'];dest='(uintptr_t)native_'+starts[target]if target in starts else'external('+target+'u)';loader.append(f'put32(ptrs[{i}]+{off+1},{dest}-(uintptr_t)(ptrs[{i}]+{off+5}));')
loader+=['CHECK(FlushInstructionCache(GetCurrentProcess(),NULL,0));','for(i=0;i<9;i++){char name[32];snprintf(name,sizeof(name),"function-%u.private.bin",i);f=fopen(name,"wb");CHECK(f&&fwrite(ptrs[i],1,lengths[i],f)==lengths[i]&&!fclose(f));}}']
P=R/'build/native-game-runtime/iteration-0216/proposal';sys.path.insert(0,str(R/'tools/tests'));from run_actor_eye_query_test import function;common=(P/'src/qcommon/common.c').read_text(encoding='latin1');cvar=(P/'src/qcommon/cvar.c').read_text(encoding='latin1');writers='\n'.join(function(common[common.rindex(n):],n)for n in ['void Com_WriteConfigToFile(','void Com_WriteConfiguration(']);setter=function(cvar[cvar.rindex('void Cvar_Set_f('):],'void Cvar_Set_f(');f=d/'test.c';f.write_text((E/'archive_test.c').read_text(encoding='utf-8-sig').replace('/* GENERATED_NATIVE_LOADER */','\n'.join(loader)).replace('/* GENERATED_ACTUAL_WRITERS */',writers).replace('/* GENERATED_ACTUAL_SET_COMMAND */',setter));cc=Path(shutil.which('cl.exe'))
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cvar_object=R/'build/native-game-runtime/iteration-0215/engine-v2-windows-x86/obj/wolf/cvar.obj'if a.control else R/'build/native-game-runtime/iteration-0216/engine-windows-x86/obj/wolf/cvar.obj'
cvar_compile=None
if a.asan:
 cvar_object=d/'cvar-asan.obj';cvar_source=R/'build/native-game-runtime/iteration-0216/engine-windows-x86/inputs/src/qcommon/cvar.c';cvar_compile=[str(cc),'/nologo','/W4','/WX','/O2','/MT','/Gy','/Oy-','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/fsanitize=address','/Zi','/c',str(cvar_source),'/Fo:'+str(cvar_object)]
cmd=[str(cc),'/nologo','/W4','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DWIN32','/DDEDICATED','/I'+str(P/'src'),'/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[]),str(f),str(cvar_object),str(R/'build/native-game-runtime/iteration-0215/engine-v2-windows-x86/obj/wolf/cmd.obj'),str(R/'build/native-game-runtime/iteration-0215/engine-v2-windows-x86/obj/wolf/q_shared.obj'),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'archive_test.c'),generated_source_sha256=sha(f),descriptor_sha256=sha(a.descriptor),original_ENGINE_sha256=sha(a.image),production_cvar_object=str(cvar_object),production_cvar_source_sha256=sha((R/'build/native-game-runtime/iteration-0215/proposal/src/qcommon/cvar.c')if a.control else(P/'src/qcommon/cvar.c')),cfg_sha256=sha(a.cfg),control=a.control,steps=[],scope='Nine actual original Cvar hash/find/get/set/copy/compare/archive gate/file/serializer functions plus complete production Cvar/command/q_shared objects and extracted actual common writer. Original private configure.cfg through actual command buffer; recording allocation/diagnostic/FS leaf file sandbox, not full VFS, renderer initialization or whole startup. Candidate Cvar and host ASan; original machine code and unchanged command/q_shared objects uninstrumented.')
try:
 for label,args in ([('compile-cvar-asan',cvar_compile)]if cvar_compile else[])+[('compile',cmd),('run',[str(d/'test.exe'),str(a.image.resolve()),str(a.cfg.resolve()),str(int(a.control))])]:
  x=w.measure(args,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS CVAR_ARCHIVE'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
