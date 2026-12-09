"""Run from an x86 MSVC developer environment; original image remains private."""
from pathlib import Path
import argparse,sys,json,hashlib,shutil,struct
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--image',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args()
R=a.root.resolve();E=Path(__file__).parent;d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);(d/'dependencies').mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
raw=a.image.read_bytes();desc=json.loads((E/'NATIVE_BINDINGS.json').read_text());offsets={'float':0,'int':32,'push':64};starts={x['address']:x['name'] for x in desc['functions']}
loader=['static void load_original(const char*path){FILE*f;unsigned i;unsigned char*ptrs[3];void*unreachable;','image=malloc(21393408);f=fopen(path,"rb");CHECK(image&&f&&fread(image,1,21393408,f)==21393408&&!fclose(f));','native_code=VirtualAlloc(NULL,4096,MEM_RESERVE|MEM_COMMIT,PAGE_EXECUTE_READWRITE);CHECK(native_code);','unreachable=VirtualAlloc(NULL,4096,MEM_RESERVE|MEM_COMMIT,PAGE_NOACCESS);CHECK(unreachable);']
for i,fn in enumerate(desc['functions']):
 va=int(fn['address'],16);assert hashlib.sha256(raw[va-0x400000:va-0x400000+fn['bytes']]).hexdigest()==fn['source_sha256']
 loader.append(f'ptrs[{i}]=native_code+{offsets[fn["name"]]};memcpy(ptrs[{i}],image+{va-0x400000},{fn["bytes"]});')
for i,fn in enumerate(desc['functions']):
 for x in fn['absolute_operands']:
  off=x['offset'];val=int(x['expected'],16);loader.append(f'{{uint32_t v;memcpy(&v,ptrs[{i}]+{off},4);CHECK(v=={val}u);v=(uint32_t)(uintptr_t)(image+{val-0x400000});memcpy(ptrs[{i}]+{off},&v,4);}}')
 for x in fn['direct_calls']:
  off=x['offset'];target='native_code+'+str(offsets[starts[x['target']]]) if x['target'] in starts else 'unreachable'
  loader.append(f'{{uint32_t v=(uint32_t)((uintptr_t)({target})-(uintptr_t)(ptrs[{i}]+{off+5}));memcpy(ptrs[{i}]+{off+1},&v,4);}}')
table=struct.unpack_from('<7I',raw,0x6908c)
assert table[3]==table[4]==0x469035 and all(0x468f50<=x<0x46908c for x in table)
for i,target in enumerate(table):loader.append(f'{{uint32_t v=(uint32_t)(uintptr_t)(native_code+64+{target-0x468f50});memcpy(image+{0x6908c+i*4},&v,4);}}')
loader+=['native_float=(NativePush)(native_code+0);native_int=(NativePush)(native_code+32);CHECK(FlushInstructionCache(GetCurrentProcess(),native_code,4096));', 'for(i=0;i<3;i++){static const unsigned n[3]={24,24,316};char name[40];snprintf(name,sizeof(name),"function-%u.private.bin",i);f=fopen(name,"wb");CHECK(f&&fwrite(ptrs[i],1,n[i],f)==n[i]&&!fclose(f));}', 'foreign_guard=unreachable;}']
# Keep foreign-call guard inaccessible through all cases; cleanup owns it.
test=d/'test.c';test.write_text((E/'native_numeric_test.c').read_text().replace('/* GENERATED_NATIVE_LOADER */','\n'.join(loader)))
cc=Path(shutil.which('cl.exe'));steps=[]
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/std:c11','/O2','/Gy','/MT','/fp:precise','/D_CRT_SECURE_NO_WARNINGS','/I'+str(R/'src/game/cod1_gsc'),'/Fo'+str(d)+'/',*(['/fsanitize=address','/Zi']if a.asan else[]),str(test),str(R/'src/game/cod1_gsc/gsc_native_imports.c'),str(R/'src/game/cod1_gsc/gsc_session.c'),'/sourceDependencies',str(d/'dependencies')+'/', '/Fe:'+str(d/'numeric.exe'),'/link','/OPT:REF','/STACK:8388608']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'native_numeric_test.c'),generated_source_sha256=sha(test),descriptor_sha256=sha(E/'NATIVE_BINDINGS.json'),private_original_image_sha256=sha(a.image),steps=steps)
try:
 for name,c in [('build',cmd),('run',[str(d/'numeric.exe'),str(a.image.resolve())])]:
  step=w.measure(c,d,name,w.windows_api(),180);steps.append(step);assert not step['exit_code'] and not step['timed_out'] and step['owned_child_reaped'] and not Path(step['stderr']).read_bytes(),step
 r.update(status='PASS',result=Path(steps[-1]['stdout']).read_text(),exe_sha256=sha(d/'numeric.exe'),dependencies=[dict(path=str(p),sha256=sha(p))for p in (d/'dependencies').glob('*.json')],native_bytes_not_instrumented=True,scope='numeric input counts0/1/3 and valid stack only; complete original functions, permitted address/call relocation only; host production bridge instrumented in ASan variant')
 assert 'PASS numeric_publication_cases=297936' in r['result'];print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
