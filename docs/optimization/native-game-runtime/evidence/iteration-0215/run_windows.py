"""Bounded native hardware/profile execution with private original instructions."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib,struct
p=argparse.ArgumentParser(description=__doc__)
for name in ['root','image','descriptor','build-dir']:p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
desc=json.loads(a.descriptor.read_text());raw=a.image.read_bytes();loader=['static void load_original(const char*path){FILE*f;unsigned i;unsigned char*ptrs[15];const unsigned lengths[15]={'+','.join(str(x['bytes'])for x in desc['functions'])+'};','image=malloc(21393408);f=fopen(path,"rb");CHECK(f&&image&&fread(image,1,21393408,f)==21393408&&!fclose(f));']
starts={x['address']:x['name']for x in desc['functions']}
for i,fn in enumerate(desc['functions']):
 va=int(fn['address'],16);assert hashlib.sha256(raw[va-0x400000:va-0x400000+fn['bytes']]).hexdigest()==fn['source_sha256'];n=fn['name'];loader.append(f'native_{n}=ptrs[{i}]=VirtualAlloc(NULL,{fn["bytes"]},MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(native_{n});memcpy(native_{n},image+{va-0x400000},{fn["bytes"]});')
for i,fn in enumerate(desc['functions']):
 for x in fn['absolute_operands']:
  off=x['offset'];val=int(x['expected'],16);dest='native_'+starts[hex(val)]if hex(val)in starts else f'(image+{val-0x400000})';loader.append(f'CHECK(get32(ptrs[{i}]+{off})=={val}u);put32(ptrs[{i}]+{off},(uintptr_t){dest});')
 for x in fn['direct_calls']:
  off=x['offset'];target=x['target'];dest='(uintptr_t)native_'+starts[target]if target in starts else'external('+target+'u)';loader.append(f'put32(ptrs[{i}]+{off+1},{dest}-(uintptr_t)(ptrs[{i}]+{off+5}));')
loader+=['CHECK(FlushInstructionCache(GetCurrentProcess(),NULL,0));','for(i=0;i<15;i++){char name[32];snprintf(name,sizeof(name),"function-%u.private.bin",i);f=fopen(name,"wb");CHECK(f&&fwrite(ptrs[i],1,lengths[i],f)==lengths[i]&&!fclose(f));}}']
for va,name in [(0x53318c,'sleep_leaf'),(0x533194,'frequency_leaf'),(0x533188,'counter_leaf'),(0x533190,'module_leaf'),(0x53317c,'proc_leaf'),(0x533184,'memory_legacy_leaf'),(0x5332d4,'dialog_leaf'),(0x533200,'delete_leaf'),(0x5332d8,'window_leaf'),(0x5332cc,'destroy_window_leaf'),(0x5332d0,'dc_leaf'),(0x533178,'free_library_leaf'),(0x533180,'load_library_leaf'),(0x533030,'delete_dc_leaf'),(0x533028,'choose_leaf'),(0x533020,'describe_leaf'),(0x533040,'set_pixel_leaf')]:loader.insert(-3,f'put32(image+{va-0x400000},(uintptr_t){name});')

P=R/'build/native-game-runtime/iteration-0215/proposal';producer=(P/'src/win32/win_cod1_recommended_hardware.inc').read_text().replace('#include \"../qcommon/cod1_recommended_hardware.h\"',(P/'src/qcommon/cod1_recommended_hardware.h').read_text());f=d/'test.c';f.write_text((E/'windows_test.c').read_text(encoding='utf-8-sig').replace('/* GENERATED_NATIVE_LOADER */','\n'.join(loader)).replace('/* GENERATED_ACTUAL_WINDOWS_PRODUCER */',producer));cc=Path(shutil.which('cl.exe'))
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/W4','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[]),str(f),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'windows_test.c'),generated_source_sha256=sha(f),descriptor_sha256=sha(a.descriptor),original_ENGINE_sha256=sha(a.image),steps=[],scope='Actual CPU TSC/QPC/Sleep250 and native mul, actual system memory/collector/profile register/change/save, video outer fallback/rounding. Recording memory/COM/video/Cvar/dialog/error leaves; real QPC/TSC result checked against callback timestamp brackets, no hardware benchmark. Native instructions not ASan instrumented; authored observers are.')
try:
 for label,args in [('compile',cmd),('run',[str(d/'test.exe'),str(a.image.resolve())])]:
  x=w.measure(args,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS CONNECTED_WINDOWS'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
