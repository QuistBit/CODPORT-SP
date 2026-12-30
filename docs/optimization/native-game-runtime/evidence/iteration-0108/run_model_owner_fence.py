"""Bounded actual registration-admission diagnostic; not GAME acceptance."""
import argparse,hashlib,json,os,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT/'tools/tests'))
import run_gsc_float32_randomfloat_test as w
import run_weapon_registry_cost_test as fragments

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');p.add_argument('--proposal-root',type=Path,required=True);p.add_argument('--control-current',type=Path);a=p.parse_args();d=a.build_dir.resolve();e=Path(__file__).parent;o=a.proposal_root.resolve()
 if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and any(d.iterdir())):p.error('Fresh private build directory and MSVC x86 required')
 d.mkdir(parents=True,exist_ok=True);(d/'dependencies').mkdir();pins=[]
 item=o/'src/game/gsc_host/g_cod1_item_precache_host.inc';text=item.read_text();i=text.index('typedef struct {');j=text.index('} GscTestItemScene;',i)+len('} GscTestItemScene;');(d/'item_scene.inc').write_text(text[i:j]+'\n')
 reg=o/'src/game/gsc_host/g_cod1_weapon_registration.inc';text=reg.read_text();i=text.index('static struct {');j=text.index('static int WeaponRegistrationPrivate(',i);(d/'registration_state.inc').write_text(text[i:j]+'\n')
 mapping=[('map_owner.inc',o/'src/game/gsc_host/g_cod1_map_items.inc',['GscMapItemOwner']),('item_identity.inc',item,['GscTestItemIdentityChecked','GscTestItemIdentity','GscTestItemCurrentClockChecked','GscTestItemCurrentChecked','GscTestItemCurrent','GscTestItemTime','GscTestItemAdmission','GscTestItemMarker','GscTestItemResetCurrent','GscTestItemReset','GscTestItemBegin','GscTestItemTransactionCurrent','GscTestItemModel','GscTestItemPublish','GscTestRegisterPlacedWeapons']),('registration_admission.inc',reg,['WeaponRegistrationBuffers','WeaponRegistrationScope','WeaponRegistrationGet','WeaponRegistrationMarker','WeaponRegistrationFindModelSlot','WeaponRegistrationModel','WeaponRegistrationProject','WeaponRegistrationBegin','WeaponRegistrationEnd','G_Cod1ReadWeaponRegistration','G_Cod1WeaponRegistrationCurrent'])]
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
 match=re.search(r'^static void GscMapItemReset\(void\)\{[^\n]*\}',maptext,re.M);w.require(match is not None,'Exact reset');bodies.insert(0,match[0]);(d/'map_binding.inc').write_text('\n'.join(bodies)+'\n')

 factory=o/'src/game/gsc_host/g_cod1_turret_factory.inc';ft=factory.read_text();i=ft.index('typedef struct {');j=ft.index('} GscTurretFactoryRow;',i)+len('} GscTurretFactoryRow;');parts=[ft[i:j],'static int gscFactoryTurretBusy,gscFactoryTurretCancelled;']
 for name in ['GscTurretFactoryJournalBody','GscTurretFactoryModelBody','GscTurretFactoryOperationBody']:
  i,j=fragments.function_span(ft,name);parts.append(ft[i:j]);pins.append({'source':w.pin(factory),'function':name,'body_sha256':hashlib.sha256(ft[i:j].encode()).hexdigest()})
 for name in ['GscModelRegistrationIdentity','GscModelRegistrationViewCurrent','GscModelRegistrationCurrent','GscModelRegistrationBegin','GscModelRegistrationEnd','GscModelRegistrationRead']:
  i,j=fragments.function_span(maptext,name);parts.append(maptext[i:j]);pins.append({'source':w.pin(o/'src/game/gsc_host/g_cod1_map_items.inc'),'function':name,'body_sha256':hashlib.sha256(maptext[i:j].encode()).hexdigest()})
 match=re.search(r'^static void GscModelRegistrationCancel\(void\)\{[^\n]*\}',maptext,re.M);w.require(match is not None,'Exact scope cancel');parts.append(match[0])
 model=a.control_current or o/'src/game/gsc_host/g_cod1_turret_factory_model.inc';mt=model.read_text();i=mt.index('typedef struct {');j=mt.index('} GscTurretFactoryModelLease;',i)+len('} GscTurretFactoryModelLease;');parts.append(mt[i:j]);i,j=fragments.function_span(mt,'GscTurretFactoryModelCurrent');parts.append(mt[i:j]);pins.append({'source':w.pin(model),'function':'GscTurretFactoryModelCurrent','body_sha256':hashlib.sha256(mt[i:j].encode()).hexdigest()})
 (d/'model_current.inc').write_text('\n'.join(parts)+'\n')
 cc=Path(shutil.which('cl'));ld=Path(shutil.which('link'));ref=json.loads(w.REFERENCE.read_text());w.require(w.sha(cc)==ref['compiler']['sha256']and w.sha(ld)==ref['linker']['sha256'],'Accepted exact tools')
 lib=next(Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file());source=e/'model_owner_fence_test.c'
 flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DCOD1_GSC_R216_GAMEPLAY_WIP=1','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(o/'src/game'),'/I'+str(o/'src/game/gsc_host'),'/I'+str(d)]+(['/fsanitize=address','/Zi']if a.asan else['/GL'])
 flags+=['/DC1_EXPECT_OLD_FENCE']if a.control_current else[]
 commands=[[str(cc),*flags,str(source),'/Fo:'+str(d/'admission.obj'),'/sourceDependencies',str(d/'dependencies')],[str(ld),'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO',str(d/'admission.obj'),str(lib),'/OUT:'+str(d/'admission.exe'),'/OPT:REF',*(['/DEBUG']if a.asan else['/LTCG'])],[str(d/'admission.exe')]]
 report={'status':'running','source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':w.actual_src_tree(),'source':w.pin(source),'runner':w.pin(__file__),'actual_functions':pins,'compiler':w.pin(cc),'linker':w.pin(ld),'commands':commands,'steps':[],'production_changed':False,'genuine_GAME':False,'actual_dynamic_public_projection':False,'actual_model_current_and_map_owner':True,'authored_leaves':['Session snapshot/clock','map/module liveness','CAR metadata admission only','valid public-buffer privacy boundary','engine model/resource traps and one authored weapon metadata table']}
 try:
  if a.asan:shutil.copy2(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  for k,cmd in enumerate(commands):
   step=w.measure(cmd,d,'step-'+str(k),w.windows_api(),180);report['steps'].append(step);w.require(step['exit_code']==0 and not step['timed_out'],'Compile/link/admission probe')
  output=Path(report['steps'][-1]['stdout']).read_text();w.require(re.fullmatch(r'MODEL_OWNER_FENCE_RESULT cases='+str(1 if a.control_current else 35)+r' passed control='+str(int(bool(a.control_current)))+r' actual_journal=1 genuine_GAME=0\s*',output),'Exact bounded result')
  w.require(not Path(report['steps'][-1]['stderr']).read_bytes(),'No unexpected output/ASan')
  w.require('C4013'not in Path(report['steps'][0]['stdout']).read_text(errors='replace'),'No missing prototype')
  deps=[json.loads(q.read_text(encoding='utf-8-sig'))for q in(d/'dependencies').glob('*.json')];w.require(len(deps)==1,'Actual dependency record');report.update(status='passed',cases=1 if a.control_current else 35,control=bool(a.control_current),output=output,binary=w.pin(d/'admission.exe'),dependencies=deps,inputs=[w.pin(q)for q in deps[0]['Data']['Includes']]);w.require(w.actual_src_tree()==report['production_src_tree'],'Production source unchanged');print(output,end='')
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
