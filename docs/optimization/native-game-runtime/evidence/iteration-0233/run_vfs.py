from pathlib import Path
import argparse,sys,shutil,json,hashlib,zipfile
p=argparse.ArgumentParser(description='Bounded complete production files.c ZIP/disk config boundary; original assets stay private')
for n in ['root','build-dir','steam','resources']:p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent;P=R/'build/native-game-runtime/iteration-0233/proposal';O=R/'build/native-game-runtime/iteration-0215/engine-v2-windows-x86/obj/wolf';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w;from run_actor_eye_query_test import function
win=(P/'src/win32/win_main.c').read_text(encoding='latin1');names=['void Sys_Mkdir(','void Sys_ListFilteredFiles(','static qboolean strgtr(','char **Sys_ListFiles(','void    Sys_FreeFileList('];oscode='#define MAX_FOUND_FILES 0x1000\n'+'\n'.join(function(win[win.rindex(n):],n)for n in names)
ui=(P/'src/ui/ui_shared.c').read_text(encoding='latin1');gate='#define Rectangle UiRectangle\n#include "ui/ui_shared.h"\n#undef Rectangle\nstatic displayContextDef_t gateContext;static displayContextDef_t*DC=&gateContext;\n#define String_Alloc CopyString\n'+function(ui[ui.rindex('qboolean String_Parse('):],'qboolean String_Parse(')+'\n#undef String_Alloc\n'+function(ui[ui.rindex('qboolean Item_EnableShowViaCvar('):],'qboolean Item_EnableShowViaCvar(')+'\nstatic qboolean language_gate(void){itemDef_t item;memset(&item,0,sizeof(item));item.cvarTest="cl_languagesavailable";item.enableCvar="1";item.cvarFlags=CVAR_HIDE;gateContext.getCVarString=Cvar_VariableStringBuffer;return Item_EnableShowViaCvar(&item,CVAR_SHOW);}'
control=function((P.parent.parent/'iteration-0232/proposal/src/qcommon/files.c').read_text(),'int FS_FOpenFileRead(').replace('FS_FOpenFileRead(','Control_FOpenFileRead(');f=d/'test.c';f.write_text((E/'vfs_test.c').read_text(encoding='utf-8-sig').replace('/* GENERATED_CONTROL_READ */',control).replace('/* GENERATED_OS_LIST */',oscode).replace('/* GENERATED_UI_GATE */',gate))
cc=Path(shutil.which('cl.exe'));objects=[R/'build/native-game-runtime/iteration-0216/engine-windows-x86/obj/wolf/cvar.obj',O/'cmd.obj',O/'q_shared.obj',O/'md4.obj',O/'unzip.obj'];steps=[]
flags=['/nologo','/W3','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DWIN32','/I'+str(P/'src'),'/D_CRT_SECURE_NO_WARNINGS'];asan=['/fsanitize=address','/Zi']if a.asan else[]
if a.asan:
 shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
 for index,source in [(0,'src/qcommon/cvar.c'),(3,'src/qcommon/md4.c'),(4,'src/qcommon/unzip.c')]:
  obj=d/(Path(source).stem+'-asan.obj');x=w.measure([str(cc),*flags,*asan,'/c',str(P/source),'/Fo:'+str(obj)],d,'compile-'+Path(source).stem,w.windows_api(),120);steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped'];objects[index]=obj
for root in ['base/main','base/mod','home/main','home/mod','base/locale']:(d/root).mkdir(parents=True)
(d/'base/main/priority.cfg').write_bytes(b'loose\n');(d/'home/main/priority.cfg').write_bytes(b'home\n');(d/'base/mod/priority.cfg').write_bytes(b'mod\n');(d/'home/main/wolfconfig.cfg').write_bytes(b'seta vfs_owner "legacy"\n')
for i in [0,1]:
 with zipfile.ZipFile(d/f'base/main/pak{i}.pk3','w',compression=zipfile.ZIP_DEFLATED)as z:z.writestr('priority.cfg',f'pak{i}\n');z.writestr('ref_probe.gsc','gsc\n');z.writestr('vm/ui.qvm','module\n');z.writestr('vm/cgame.qvm','module\n');z.writestr('vm/qagame.qvm','module\n');z.writestr('a','short\n')
with zipfile.ZipFile(d/'home/mod/collision.pk3','w',compression=zipfile.ZIP_DEFLATED)as z:z.writestr('collision.txt','fixture\n')
for language in ['english','french']:
 with zipfile.ZipFile(d/f'base/locale/localized_{language}_pak0.pk3','w',compression=zipfile.ZIP_DEFLATED)as z:
  z.writestr('locale.cfg',language+'\n')
  if language=='french':z.writestr('french_only.cfg','foreign\n')
for game in ['main_english','main_french','main_german','main_polish/CVS','main_italian/child']:(d/'base'/game).mkdir(parents=True)
(d/'base/main_english/directory_only.cfg').write_bytes(b'english-directory\n');(d/'base/main_french/directory_only.cfg').write_bytes(b'french-directory\n')
with zipfile.ZipFile(d/'base/main_french/pak0.pk3','w',compression=zipfile.ZIP_DEFLATED)as z:z.writestr('parent_independent.cfg','plain-pak\n')
for lang in ['english','french']:(d/'base/main/localizedstrings'/lang).mkdir(parents=True)
(d/'base/main/localizedstrings/english/probe.str').write_text('VERSION 1\nREFERENCE LINE\nLANG_ENGLISH "one\\ntwo"\nREFERENCE TEXT\nLANG_ENGLISH "base"\nENDMARKER\n')
(d/'base/main/localizedstrings/english/probe.ste').write_text('REFERENCE TEXT\nLANG_ENGLISH "overlaid"\nENDMARKER\n')
(d/'base/main/localizedstrings/french/probe.str').write_text('VERSION 1\nREFERENCE LINE\nLANG_ENGLISH "fallback"\nLANG_FRENCH "traduit"\nENDMARKER\n')
legacy_sha=sha(d/'home/main/wolfconfig.cfg');r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'vfs_test.c'),generated_source_sha256=sha(f),source_files=[dict(path=n,sha256=sha(P/n))for n in ['src/qcommon/files.c','src/qcommon/cod1_fs_language_availability.h','src/qcommon/cod1_stringed_catalog.inc','src/qcommon/cod1_stringed_catalog.h','src/ui/ui_shared.c','src/qcommon/cod1_fs_localized_owner.inc','src/win32/win_main.c','src/qcommon/cod1_log_win.inc','src/qcommon/cod1_user_config_owner.h','src/qcommon/cvar.c','src/qcommon/unzip.c']],steps=steps,scope='Actual complete production files.c + native ZIP/CRT and exact OS list functions; authored mount initialization/temp-memory adapter, no whole Com_Init/Windows/original VFS equivalence')
try:
 cmd=[str(cc),*flags,*asan,str(f),*[str(o)for o in objects],'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF'];x=w.measure(cmd,d,'compile',w.windows_api(),120);steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped'],x
 x=w.measure([str(d/'test.exe'),str(a.steam.resolve()),str(a.resources.resolve()),str(d)],d,'run',w.windows_api(),120);steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x;r['result']=Path(x['stdout']).read_text();assert 'PASS VFS'in r['result'];assert sha(d/'home/main/wolfconfig.cfg')==legacy_sha and not(d/'base/main/config.cfg').exists()and not(d/'base/mod/config.cfg').exists()and (d/'home/main/config.cfg').is_file()and(d/'home/mod/config.cfg').is_file();assert 'groups=44'in r['result']and 'native_PK3_localization=PASS'in r['result'];r['native_PK3_localization_equivalent']=True;r['scope_remaining']='full startup/client integration and allow-list/download qualification remain pending';r['legacy_unchanged']=True;r['status']='passed';print(r['result'].strip())
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
