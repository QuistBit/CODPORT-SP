"""Original CSV/session and whole recommendation execution; resources private."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib,struct,csv,io,re
p=argparse.ArgumentParser(description=__doc__)
for name in ['root','image','csv','descriptor','build-dir']:p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'and sha(a.csv)=='12ec5e0786ba490c74cc715769a0a9db6fc8cda53c354f1d7747ca00fd64f673'
desc=json.loads(a.descriptor.read_text());raw=a.image.read_bytes();loader=['static void load_original(const char*image_path,const char*csv_path){FILE*f;unsigned i;unsigned char*ptrs[6];const unsigned lengths[6]={'+','.join(str(x['bytes'])for x in desc['functions'])+'};','image=malloc(21393408);f=fopen(image_path,"rb");CHECK(f&&image&&fread(image,1,21393408,f)==21393408&&!fclose(f));csv_bytes=5541;csv_input=malloc(csv_bytes);f=fopen(csv_path,"rb");CHECK(f&&csv_input&&fread(csv_input,1,csv_bytes,f)==csv_bytes&&!fclose(f));']
starts={x['address']:x['name']for x in desc['functions']}
for i,fn in enumerate(desc['functions']):
 va=int(fn['address'],16);assert hashlib.sha256(raw[va-0x400000:va-0x400000+fn['bytes']]).hexdigest()==fn['source_sha256'];n=fn['name'];loader.append(f'native_{n}=ptrs[{i}]=VirtualAlloc(NULL,{fn["bytes"]},MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(native_{n});memcpy(native_{n},image+{va-0x400000},{fn["bytes"]});')
for i,fn in enumerate(desc['functions']):
 for x in fn['absolute_operands']:
  off=x['offset'];val=int(x['expected'],16);loader.append(f'CHECK(get32(ptrs[{i}]+{off})=={val}u);put32(ptrs[{i}]+{off},(uintptr_t)(image+{val-0x400000}));')
 for x in fn['direct_calls']:
  off=x['offset'];target=x['target'];dest='(uintptr_t)native_'+starts[target]if target in starts else'external('+target+'u)';loader.append(f'put32(ptrs[{i}]+{off+1},{dest}-(uintptr_t)(ptrs[{i}]+{off+5}));')
loader+=['CHECK(FlushInstructionCache(GetCurrentProcess(),NULL,0));','for(i=0;i<6;i++){char name[32];snprintf(name,sizeof(name),"function-%u.private.bin",i);f=fopen(name,"wb");CHECK(f&&fwrite(ptrs[i],1,lengths[i],f)==lengths[i]&&!fclose(f));}}']
P=R/'build/native-game-runtime/iteration-0215/proposal';header=(P/'src/qcommon/cod1_recommended_hardware.h').read_text();consumer=(P/'src/qcommon/cod1_recommended_config.inc').read_text(encoding='utf-8-sig').replace('#include \"cod1_recommended_hardware.h\"','');cvar=(P/'src/qcommon/cvar.c').read_text(encoding='latin1');setter=cvar[cvar.index('void Cvar_C1SetRecommended('):];f=d/'test.c';f.write_text((E/'recommendation_test.c').read_text().replace('/* GENERATED_NATIVE_LOADER */','\n'.join(loader)).replace('/* GENERATED_PRIVATE_HEADER */',header).replace('/* GENERATED_ACTUAL_CVAR_SETTER */',setter).replace('/* GENERATED_ACTUAL_COMMON_CONSUMER */',consumer));cc=Path(shutil.which('cl.exe'))
rows=[x for x in csv.reader(io.StringIO(a.csv.read_text(encoding='latin1')))if x and x[0]and not x[0].startswith('#')];header=rows[0];table=rows[1:];profiles=[]
for cpu,sysmb,vidmb in [(0,64,0),(1000,256,64),(2000,512,128),(10000,4096,256)]:
 caps=(cpu*1.02,128 if sysmb<128 else sysmb+8,max(32,vidmb));selected=None;best=(-1.,0,0)
 for row in table:
  c,s,v=float(row[0]),int(row[1]),int(row[2]);eligible=c<=caps[0]and s<=caps[1]and v<=caps[2]
  if eligible and(best[0]<caps[0]or(best[0]==caps[0]and(best[2]<caps[2]or(best[2]==caps[2]and best[1]<caps[1])))):selected=row;best=(c,s,v)
 assert selected and len(selected)==len(header)
 h=1469598103934665603
 for name,value in zip(header[3:],selected[3:]):
  for b in (name+'='+value+'\n').encode('latin1'):h=((h^b)*1099511628211)&0xffffffffffffffff
 for restart in [0,1]:profiles.append(dict(cpu=cpu,sysmb=sysmb,vidmb=vidmb,restart=restart,pairs=len(header)-3,FNV64=f'{h:016x}'))
gold=d/'goldens.private.txt';gold.write_text(str(len(profiles))+'\n'+'\n'.join(f'{x["cpu"]} {x["sysmb"]} {x["vidmb"]} {x["restart"]} {x["pairs"]} {x["FNV64"]}'for x in profiles)+'\n')
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/W4','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[]),str(f),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'recommendation_test.c'),generated_source_sha256=sha(f),descriptor_sha256=sha(a.descriptor),original_ENGINE_sha256=sha(a.image),original_CSV_sha256=sha(a.csv),golden_profiles=profiles,goldens_sha256=sha(gold),steps=[],scope='Complete original CSV helper/wrapper CSV branch, parser begin/end and recommendation body with original stack probe. Recording malloc/FS/CRT/Cvar/config executor/profile-save/security-cookie leaves and authored profile globals. Native generic lexer mode forbidden, zone allocator unqualified, malformed unmatched quotes not executed. Native code not ASan instrumented; authored observers are.')
try:
 for label,args in [('compile',cmd),('run',[str(d/'test.exe'),str(a.image.resolve()),str(a.csv.resolve()),str(gold)])]:
  x=w.measure(args,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS CONNECTED_RECOMMENDATION'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
