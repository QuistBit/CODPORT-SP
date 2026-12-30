"""Actual turret Prepare/Finish/frame and shared-owner component; not GAME acceptance."""
import argparse,hashlib,json,os,re,shutil,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT/'tools/tests'))
import run_gsc_float32_randomfloat_test as w
import run_weapon_registry_cost_test as fragments

def prepare(d,o,control_source=None):
 pins=[]
 item=o/'src/game/gsc_host/g_cod1_item_precache_host.inc';text=item.read_text();i=text.index('typedef struct {');j=text.index('} GscTestItemScene;',i)+len('} GscTestItemScene;');(d/'item_scene.inc').write_text(text[i:j]+'\n')
 reg=o/'src/game/gsc_host/g_cod1_weapon_registration.inc';text=reg.read_text();i=text.index('static struct {');j=text.index('static int WeaponRegistrationPrivate(',i);(d/'registration_state.inc').write_text(text[i:j]+'\n')
 mapping=[('map_owner.inc',o/'src/game/gsc_host/g_cod1_map_items.inc',['GscMapItemOwner','GscMapItemCurrent']),('item_identity.inc',item,['GscTestItemIdentityChecked','GscTestItemIdentity','GscTestItemCurrentClockChecked','GscTestItemCurrentChecked','GscTestItemCurrent','GscTestItemTime','GscTestItemAdmission','GscTestItemMarker','GscTestItemResetCurrent','GscTestItemReset','GscTestItemBegin','GscTestItemTransactionCurrent','GscTestItemModel','GscTestItemPublish','GscTestRegisterPlacedWeapons']),('registration_admission.inc',reg,['WeaponRegistrationBuffers','WeaponRegistrationScope','WeaponRegistrationGet','WeaponRegistrationMarker','WeaponRegistrationFindModelSlot','WeaponRegistrationModel','WeaponRegistrationProject','WeaponRegistrationBegin','WeaponRegistrationEnd','G_Cod1ReadWeaponRegistration','G_Cod1WeaponRegistrationCurrent'])]
 for name,path,names in mapping:
  text=path.read_text();parts=[]
  if name=='map_owner.inc':i=text.index('static struct {');j=text.index('\n',i);parts.append(text[i:j])
  for function in names:
   if function in ['WeaponRegistrationEnd','GscTestItemReset']:
    matches=list(re.finditer(r'^static void '+function+r'\(void\) \{',text,re.M));w.require(len(matches)==1,'Exact void cleanup helper');i=matches[0].start();opened=text.index('{',i);depth=0
    for pos in range(opened,len(text)):
     if text[pos]=='{':depth+=1
     elif text[pos]=='}':
      depth-=1
      if not depth:j=pos+1;break
   else:i,j=fragments.function_span(text,function)
   body=text[i:j];parts.append(body);pins.append({'source':w.pin(path),'function':function,'line':text[:i].count('\n')+1,'normalized_body_sha256':hashlib.sha256(body.encode()).hexdigest()})
  (d/name).write_text('\n'.join(parts)+'\n')
 text=item.read_text();i=text.index('typedef struct {',text.index('static int GscTestItemBegin('));j=text.index('} GscTestItemTransaction;',i)+len('} GscTestItemTransaction;');(d/'item_transaction.inc').write_text(text[i:j]+'\n')
 maptext=(o/'src/game/gsc_host/g_cod1_map_items.inc').read_text();i=maptext.index('/* Same Session')if '/* Same Session'in maptext else -1
 start=maptext.index('/* Initial registration belongs');stop=maptext.index('static int GscMapItemStorageProtected(',start);i,j=fragments.function_span(maptext,'GscMapItemStorageProtected');(d/'map_storage.inc').write_text(maptext[start:stop]+'\n'+maptext[i:j]+'\n')
 bodies=[]
 for name in ['GscItemMapBindingCurrent','GscItemMapBindingAdopt','GscItemMapStartupSame','GscItemMapStartupState','GscItemMapStartupToken','GscItemMapStartupEnterVm','GscItemMapStartupHost','GscItemMapStartupInitial','GscItemMapStartupClose']:
  i,j=fragments.function_span(maptext,name);bodies.append(maptext[i:j]);pins.append({'source':w.pin(o/'src/game/gsc_host/g_cod1_map_items.inc'),'function':name,'normalized_body_sha256':hashlib.sha256(maptext[i:j].encode()).hexdigest()})
 match=re.search(r'^static void GscMapItemReset\(void\)\{[^\n]*\}',maptext,re.M);w.require(match is not None,'Exact reset');bodies.insert(0,match[0]);bodies.insert(0,'#include "g_cod1_map_sound_registry.inc"');(d/'map_binding.inc').write_text('\n'.join(bodies)+'\n')

 weapon=o/'src/game/bg_cod1_weapondef.h';wt=weapon.read_text();i,j=fragments.function_span(wt,'CW_NameValid');parts=[wt[i:j]];i=wt.index('static void CW_LowerName(');j=wt.index('\nint CW_Find(',i);parts.append(wt[i:j]);tail=wt[j+1:];i,j=fragments.function_span(tail,'CW_Find');parts.append(tail[i:j]);(d/'weapon_find.inc').write_text('\n'.join(parts)+'\n');pins.append({'source':w.pin(weapon),'function':'actual CW_NameValid/CW_LowerName/CW_Find'})
 factory=control_source or o/'src/game/gsc_host/g_cod1_turret_factory.inc';ft=factory.read_text();needle='#include "g_cod1_turret_factory_model.inc"';w.require(ft.count(needle)==1,'Exact separate model include');body=ft.replace(needle,'/* Separate model builder is not part of this constructor/frame component. */');(d/'factory_production.inc').write_text(body);pins.append({'source':w.pin(factory),'whole_except_model_include_sha256':hashlib.sha256(body.encode()).hexdigest()})
 parts=[]
 for name in ['G_SetOrigin','G_SetAngle','G_NewString','GscVehicleCreateEntity']:
  path=o/('src/game/g_spawn.c'if name=='G_NewString'else 'src/game/gsc_host/g_cod1_vehicle_host.inc'if name=='GscVehicleCreateEntity'else 'src/game/g_utils.c');t=path.read_text();matches=list(re.finditer(r'^(?:static )?(?:void|int|char\s*\*)\s*'+name+r'\s*\([^;{}\n]*\)\s*\{',t,re.M));w.require(len(matches)==1,'Exact helper implementation '+name);i=matches[0].start();opened=t.index('{',i);depth=0
  for j in range(opened,len(t)):
   if t[j]=='{':depth+=1
   elif t[j]=='}':
    depth-=1
    if not depth:break
  part=t[i:j+1];parts.append(part);pins.append({'source':w.pin(path),'function':name,'body_sha256':hashlib.sha256(part.encode()).hexdigest()})
 (d/'entity_helpers.inc').write_text('\n'.join(parts)+'\n')

 from run_frame_pair import fragment
 main=o/'src/game/g_main.c';mt=main.read_text();match=re.search(r'enum\s*\{[^}]*G_FRAME_CLOSED[^}]*\};',mt);w.require(match is not None,'Actual entity scheduler enum')
 (d/'entity_phase_enum.inc').write_text(match[0]+'\n');pins.append({'source':w.pin(main),'fragment':'actual entity phase enum'})
 for output,signature in [('entity_phase_production.inc','int G_Cod1EntityFrameRead('),('entity_router_production.inc','static void G_RunFrameEntity('),('donor_think_production.inc','void G_RunThink(')]:
  body=fragment(mt,signature);(d/output).write_text(body);pins.append({'source':w.pin(main),'signature':signature,'normalized_body_sha256':hashlib.sha256(body.encode()).hexdigest()})
 host=o/'src/game/gsc_host/g_cod1_gsc_test.c';ht=host.read_text();parts=[fragment(ht,'static int GscTestEnter( void ) {'),fragment(ht,'static void GscTestLeave( void ) {')];(d/'enter_leave_production.inc').write_text('\n'.join(parts));pins.append({'source':w.pin(host),'fragment':'actual GscTestEnter/Leave','normalized_body_sha256':hashlib.sha256('\n'.join(parts).encode()).hexdigest()})
 return pins

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');p.add_argument('--proposal-root',type=Path,required=True);p.add_argument('--control-source',type=Path);p.add_argument('--entity-check',action='store_true');p.add_argument('--steady-check',action='store_true');p.add_argument('--namespace-check',action='store_true');p.add_argument('--game-main',type=Path,default=Path(r'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main'));a=p.parse_args();d=a.build_dir.resolve();e=Path(__file__).parent;o=a.proposal_root.resolve()
 if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and any(d.iterdir())):p.error('Fresh private build directory and MSVC x86 required')
 d.mkdir(parents=True,exist_ok=True);(d/'dependencies').mkdir();pins=[]
 pins=prepare(d,o,a.control_source)
 witnesses=[]
 if a.namespace_check:
  rows={}
  for pk in sorted(a.game_main.glob('*.pk3')):
   with zipfile.ZipFile(pk)as z:
    for name in z.namelist():
     if name.lower().startswith('weapons/sp/')and not name.endswith('/'):
      data=z.read(name);words=data.decode('latin1').split(chr(92));fields=dict(zip(words[1::2],words[2::2]))
      if fields.get('weaponClass','').lower()=='turret':rows[name.lower()]={'entry':name,'archive':pk,'bytes':data,'loop':fields.get('loopFireSound',''),'stop':fields.get('stopFireSound','')}
  w.require(len(rows)==10,'Pinned ten installed original SP turret weapon definitions')
  table=[];archivePins={}
  for name,row in sorted(rows.items()):
   for key in ['loop','stop']:w.require(re.fullmatch(r'[A-Za-z0-9_]{0,127}',row[key])is not None,'Native alias metadata token or native zero')
   table.append('{'+json.dumps(row['loop'])+','+json.dumps(row['stop'])+'}')
   archivePins.setdefault(str(row['archive']),w.pin(row['archive']))
   witnesses.append({'entry':row['entry'],'archive':archivePins[str(row['archive'])],'bytes':len(row['bytes']),'sha256':hashlib.sha256(row['bytes']).hexdigest(),'fields':['loopFireSound','stopFireSound'],'PCM_or_native_weapon_loader':False})
  (d/'native_alias_metadata.inc').write_text('static const struct {char loop[128],stop[128];}nativeWeaponAliases[]={'+','.join(table)+'};'+chr(10)+'static const unsigned nativeWeaponAliasCount=sizeof(nativeWeaponAliases)/sizeof(nativeWeaponAliases[0]);'+chr(10)+'')
 cc=Path(shutil.which('cl'));ld=Path(shutil.which('link'));ref=json.loads(w.REFERENCE.read_text());w.require(w.sha(cc)==ref['compiler']['sha256']and w.sha(ld)==ref['linker']['sha256'],'Accepted exact tools')
 lib=next(Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file());source=e/('map_sound_registry_test.c'if a.namespace_check else'model_steady_test.c'if a.steady_check else'entity_frame_test.c'if a.entity_check else'factory_frame_test.c')
 flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DCOD1_GSC_TEST_WIP=1','/DCOD1_GSC_R216_GAMEPLAY_WIP=1','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(o/'src/game'),'/I'+str(o/'src/game/gsc_host'),'/I'+str(d)]+(['/fsanitize=address','/Zi']if a.asan else['/GL'])
 flags+=['/DC1_EXPECT_OLD_FACTORY']if a.control_source else[]
 commands=[[str(cc),*flags,str(source),'/Fo:'+str(d/'admission.obj'),'/sourceDependencies',str(d/'dependencies')],[str(ld),'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO',str(d/'admission.obj'),str(lib),'/OUT:'+str(d/'admission.exe'),'/OPT:REF',*(['/DEBUG']if a.asan else['/LTCG'])],[str(d/'admission.exe')]]
 report={'original_weapon_metadata':witnesses,'actual_namespace_adoption':a.namespace_check,'status':'running','source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':w.actual_src_tree(),'source':w.pin(source),'runner':w.pin(__file__),'actual_functions':pins,'compiler':w.pin(cc),'linker':w.pin(ld),'commands':commands,'steps':[],'production_changed':False,'genuine_GAME':False,'actual_dynamic_public_projection':False,'actual_constructor_frame_and_producer':True,'actual_entity_entry':a.entity_check or a.steady_check,'actual_quiet_model_steady':a.steady_check,'authored_leaves':['Session snapshot/clock','map/module liveness','CAR metadata admission only','valid public-buffer privacy boundary','engine model/resource traps and one authored weapon metadata table']}
 try:
  if a.asan:shutil.copy2(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  for k,cmd in enumerate(commands):
   step=w.measure(cmd,d,'step-'+str(k),w.windows_api(),180);report['steps'].append(step);w.require(step['exit_code']==0 and not step['timed_out'],'Compile/link/admission probe')
  output=Path(report['steps'][-1]['stdout']).read_text();outcome=re.fullmatch((r'MAP_SOUND_RESULT cases='if a.namespace_check else r'MODEL_STEADY_RESULT cases='if a.steady_check else r'ENTITY_FRAME_RESULT cases='if a.entity_check else r'FACTORY_OWNER_RESULT cases=')+r'(\d+) passed '+(r'original_weapons=10'if a.namespace_check else 'control='+str(int(bool(a.control_source))))+r' actual_constructor=1 genuine_GAME=0\s*',output);w.require(outcome and (int(outcome[1])==1 if a.control_source else (10<=int(outcome[1])<=96 if a.steady_check or a.namespace_check else 40<=int(outcome[1])<=256)),'Complete finite actual constructor result')
  w.require(not Path(report['steps'][-1]['stderr']).read_bytes(),'No unexpected output/ASan')
  w.require('C4013'not in Path(report['steps'][0]['stdout']).read_text(errors='replace'),'No missing prototype')
  deps=[json.loads(q.read_text(encoding='utf-8-sig'))for q in(d/'dependencies').glob('*.json')];w.require(len(deps)==1,'Actual dependency record');report.update(status='passed',cases=int(outcome[1]),control=bool(a.control_source),output=output,binary=w.pin(d/'admission.exe'),dependencies=deps,inputs=[w.pin(q)for q in deps[0]['Data']['Includes']]);w.require(w.actual_src_tree()==report['production_src_tree'],'Production source unchanged');print(output,end='')
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
