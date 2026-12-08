from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description='Actual native directory constructor/wrapper versus exact changed production body, with bounded downstream leaves')
for n in ['root','build-dir','image']:p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent;P=R/'build/native-game-runtime/iteration-0220/proposal';O=R/'build/native-game-runtime/iteration-0215/engine-v2-windows-x86/obj/wolf';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w;from run_actor_eye_query_test import function
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375';raw=a.image.read_bytes();desc=json.loads((E/'NATIVE_BINDINGS.json').read_text());starts={x['address']:x['name']for x in desc['functions']};loader=['static void load_original(const char*path){FILE*f;unsigned i;unsigned char*ptrs[3];const unsigned lengths[3]={'+','.join(str(x['bytes'])for x in desc['functions'])+'};','image=malloc(21393408);f=fopen(path,"rb");CHECK(f&&image&&fread(image,1,21393408,f)==21393408&&!fclose(f));']
for i,fn in enumerate(desc['functions']):
 va=int(fn['address'],16);assert hashlib.sha256(raw[va-0x400000:va-0x400000+fn['bytes']]).hexdigest()==fn['source_sha256'];n=fn['name'];loader.append(f'native_{n}=ptrs[{i}]=VirtualAlloc(NULL,{fn["bytes"]},MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(native_{n});memcpy(native_{n},image+{va-0x400000},{fn["bytes"]});')
for i,fn in enumerate(desc['functions']):
 for x in fn['absolute_operands']:
  off=x['offset'];val=int(x['expected'],16);dest='native_'+starts[hex(val)]if hex(val)in starts else f'(image+{val-0x400000})';loader.append(f'CHECK(get32(ptrs[{i}]+{off})=={val}u);put32(ptrs[{i}]+{off},(uintptr_t){dest});')
 for x in fn['direct_calls']:
  off=x['offset'];target=x['target'];dest='(uintptr_t)native_'+starts[target]if target in starts else'external('+target+'u)';loader.append(f'put32(ptrs[{i}]+{off+1},{dest}-(uintptr_t)(ptrs[{i}]+{off+5}));')
loader+=['for(i=0;i<14;i++){unsigned p=get32(image+0x164b08+i*8);CHECK(p>=0x400000&&p<0x1863000);put32(image+0x164b08+i*8,(uintptr_t)(image+p-0x400000));}','CHECK(FlushInstructionCache(GetCurrentProcess(),NULL,0));','for(i=0;i<3;i++){char name[32];snprintf(name,sizeof(name),"function-%u.private.bin",i);f=fopen(name,"wb");CHECK(f&&fwrite(ptrs[i],1,lengths[i],f)==lengths[i]&&!fclose(f));}}']
win=(P/'src/win32/win_main.c').read_text(encoding='latin1');names=['void Sys_Mkdir(','void Sys_ListFilteredFiles(','static qboolean strgtr(','char **Sys_ListFiles(','void    Sys_FreeFileList('];oscode='#define MAX_FOUND_FILES 0x1000\n'+'\n'.join(function(win[win.rindex(n):],n)for n in names)
files=(P/'src/qcommon/files.c').read_text(encoding='latin1');constructor='\n'.join(function(files[files.rindex(n):],n)for n in ['static void FS_AddDirectoryOwner(','static void FS_AddGameDirectory(']);constructor='#define FS_LoadPakDirectory record_paks\n#define FS_AddDirectoryOwner TestDirectoryOwner\n#define FS_AddGameDirectory TestAddGameDirectory\n'+constructor+'\n#undef FS_LoadPakDirectory\n#undef FS_AddDirectoryOwner\n#undef FS_AddGameDirectory\n'
f=d/'test.c';f.write_text((E/'constructor_test.c').read_text().replace('/* GENERATED_OS_LIST */',oscode).replace('/* GENERATED_NATIVE_LOADER */','\n'.join(loader)).replace('/* GENERATED_TEST_CONSTRUCTORS */',constructor));cc=Path(shutil.which('cl.exe'));objects=[R/'build/native-game-runtime/iteration-0216/engine-windows-x86/obj/wolf/cvar.obj',O/'cmd.obj',O/'q_shared.obj',O/'md4.obj',O/'unzip.obj'];steps=[];flags=['/nologo','/W3','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DWIN32','/I'+str(P/'src'),'/D_CRT_SECURE_NO_WARNINGS'];asan=['/fsanitize=address','/Zi']if a.asan else[]
if a.asan:
 shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll');objects[0]=R/'build/native-game-runtime/iteration-0220/vfs-v1-asan/cvar-asan.obj';objects[3]=R/'build/native-game-runtime/iteration-0220/vfs-v1-asan/md4-asan.obj';objects[4]=R/'build/native-game-runtime/iteration-0220/vfs-v1-asan/unzip-asan.obj'
root=d/'owned-root'
for game in ['main','main_english','main_french','main_german','main_polish/CVS','main_italian/child','main_spanish']:(root/game).mkdir(parents=True)
for game in ['main_english','main_french']:(root/game/'marker.cfg').write_bytes(b'authored\n')
(root/'main_spanish/CVS').write_bytes(b'regular-file\n')
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'constructor_test.c'),generated_source_sha256=sha(f),descriptor_sha256=sha(E/'NATIVE_BINDINGS.json'),production_files_sha256=sha(P/'src/qcommon/files.c'),production_owner_sha256=sha(P/'src/qcommon/cod1_fs_localized_owner.inc'),original_image_sha256=sha(a.image),steps=steps)
try:
 for label,args in [('compile',[str(cc),*flags,*asan,str(f),*[str(o)for o in objects],'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']),('run',[str(d/'test.exe'),str(a.image.resolve()),str(root)])]:
  x=w.measure(args,d,label,w.windows_api(),120);steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'groups=11'in r['result'];r['status']='passed';print(r['result'].strip())
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
