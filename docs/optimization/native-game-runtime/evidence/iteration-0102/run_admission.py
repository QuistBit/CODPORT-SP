"""Bounded actual registration-admission diagnostic; not GAME acceptance."""
import argparse,hashlib,json,os,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT/'tools/tests'))
import run_gsc_float32_randomfloat_test as w
import run_weapon_registry_cost_test as fragments

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve();e=Path(__file__).parent
 if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and any(d.iterdir())):p.error('Fresh private build directory and MSVC x86 required')
 d.mkdir(parents=True,exist_ok=True);(d/'dependencies').mkdir();pins=[]
 item=ROOT/'src/game/gsc_host/g_cod1_item_precache_host.inc';text=item.read_text();i=text.index('typedef struct {');j=text.index('} GscTestItemScene;',i)+len('} GscTestItemScene;');(d/'item_scene.inc').write_text(text[i:j]+'\n')
 reg=ROOT/'src/game/gsc_host/g_cod1_weapon_registration.inc';text=reg.read_text();i=text.index('static struct {');j=text.index('static int WeaponRegistrationPrivate(',i);(d/'registration_state.inc').write_text(text[i:j]+'\n')
 mapping=[('map_owner.inc',ROOT/'src/game/gsc_host/g_cod1_map_items.inc',['GscMapItemOwner']),('item_identity.inc',item,['GscTestItemIdentityChecked','GscTestItemCurrentClockChecked']),('registration_admission.inc',reg,['WeaponRegistrationBuffers','WeaponRegistrationScope','WeaponRegistrationBegin','WeaponRegistrationEnd','G_Cod1ReadWeaponRegistration'])]
 for name,path,names in mapping:
  text=path.read_text();parts=[]
  if name=='map_owner.inc':i=text.index('static struct {');j=text.index('\n',i);parts.append(text[i:j])
  for function in names:
   if function=='WeaponRegistrationEnd':
    matches=list(re.finditer(r'^static void WeaponRegistrationEnd\(void\) \{[^\n]*\}',text,re.M));w.require(len(matches)==1,'Exact void cleanup helper');i,j=matches[0].span()
   else:i,j=fragments.function_span(text,function)
   body=text[i:j];parts.append(body);pins.append({'source':w.pin(path),'function':function,'line':text[:i].count('\n')+1,'normalized_body_sha256':hashlib.sha256(body.encode()).hexdigest()})
  (d/name).write_text('\n'.join(parts)+'\n')
 cc=Path(shutil.which('cl'));ld=Path(shutil.which('link'));ref=json.loads(w.REFERENCE.read_text());w.require(w.sha(cc)==ref['compiler']['sha256']and w.sha(ld)==ref['linker']['sha256'],'Accepted exact tools')
 lib=next(Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file());source=e/'registration_admission_test.c'
 flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(ROOT/'src/game'),'/I'+str(ROOT/'src/game/gsc_host'),'/I'+str(d)]+(['/fsanitize=address','/Zi']if a.asan else['/GL'])
 commands=[[str(cc),*flags,str(source),'/Fo:'+str(d/'admission.obj'),'/sourceDependencies',str(d/'dependencies')],[str(ld),'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO',str(d/'admission.obj'),str(lib),'/OUT:'+str(d/'admission.exe'),'/OPT:REF',*(['/DEBUG']if a.asan else['/LTCG'])],[str(d/'admission.exe')]]
 report={'status':'running','source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':w.actual_src_tree(),'source':w.pin(source),'runner':w.pin(__file__),'actual_functions':pins,'compiler':w.pin(cc),'linker':w.pin(ld),'commands':commands,'steps':[],'production_changed':False,'genuine_GAME':False,'projection_implemented_or_accepted':False,'authored_leaves':['Session snapshot/clock','map/module liveness','CAR metadata admission only','valid public-buffer privacy boundary','post-admission projection aborts if reached']}
 try:
  if a.asan:shutil.copy2(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  for k,cmd in enumerate(commands):
   step=w.measure(cmd,d,'step-'+str(k),w.windows_api(),180);report['steps'].append(step);w.require(step['exit_code']==0 and not step['timed_out'],'Compile/link/admission probe')
  output=Path(report['steps'][-1]['stdout']).read_text();w.require(re.fullmatch(r'REGISTRATION_ADMISSION_RESULT cases=9 passed independent_map_positive=1 reader_refuses=1 projection_calls=0 genuine_GAME=0\s*',output),'Exact bounded result')
  w.require(not Path(report['steps'][-1]['stderr']).read_bytes(),'No unexpected output/ASan')
  w.require('C4013'not in Path(report['steps'][0]['stdout']).read_text(errors='replace'),'No missing prototype')
  deps=[json.loads(q.read_text(encoding='utf-8-sig'))for q in(d/'dependencies').glob('*.json')];w.require(len(deps)==1,'Actual dependency record');report.update(status='passed',cases=9,output=output,binary=w.pin(d/'admission.exe'),dependencies=deps,inputs=[w.pin(q)for q in deps[0]['Data']['Includes']]);w.require(w.actual_src_tree()==report['production_src_tree'],'Production source unchanged');print(output,end='')
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
