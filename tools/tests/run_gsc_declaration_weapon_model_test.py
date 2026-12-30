"""Independent Session profile through original CW data and actual GAME lookup."""
import argparse,json,os,shutil,re
from pathlib import Path
import run_gsc_game_declaration_provider_test as support
import run_weapon_registry_cost_test as assets
ROOT=support.ROOT
SOURCE=ROOT/'tools/tests/gsc_declaration_weapon_model_test.c'
w=support.w
need,pin,save=support.need,support.pin,support.save

def actor_fragments():
 parts=[];rows=[]
 for name,file in [('ActorOverlap','g_cod1_actor_registry.inc'),('ActorArguments','g_cod1_actor_registry.inc'),('ActorMapAvailable','g_cod1_actor_registry.inc'),('ActorWeaponTextEqual','g_cod1_actor_weapon_fields.inc')]:
  p=ROOT/'src/game/gsc_host'/file;text=p.read_text()
  if name=='ActorOverlap':
   matches=list(re.finditer(r'^static inline int ActorOverlap\s*\(',text,re.M));need(len(matches)==1,'Exact inline production helper');start=matches[0].start();opened=text.index('{',start);depth=0
   for end in range(opened,len(text)):
    if text[end]=='{':depth+=1
    elif text[end]=='}':
     depth-=1
     if not depth:end+=1;break
   need(depth==0,'Closed production inline helper')
  else:start,end=assets.function_span(text,name)
  body=text[start:end].encode();parts.append(body);rows.append({'name':name,'source':pin(p),'body_sha256':__import__('hashlib').sha256(body).hexdigest()})
 return b'\n'.join(parts)+b'\n',rows

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');p.add_argument('--main',type=Path,default=Path(r'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main'));a=p.parse_args();d=a.build_dir.resolve()
 if os.name!='nt' or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not shutil.which('cl'):p.error('Initialized Windows/MSVC x86 required')
 if not d.is_relative_to(ROOT/'build/native-game-runtime') or (d.exists() and any(d.iterdir())):p.error('Fresh private build directory required')
 d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'genuine_GAME_authority':False,'original_payload_published':False}
 try:
  cc=str(Path(shutil.which('cl')).resolve());ld=str(Path(shutil.which('link')).resolve());ref=support.base.load(w.REFERENCE);need(w.sha(cc)==ref['compiler']['sha256'] and w.sha(ld)==ref['linker']['sha256'],'Accepted exact toolchain');lib=next((Path(q)/'kernel32.lib' for q in os.environ['LIB'].split(';') if (Path(q)/'kernel32.lib').is_file()),None);need(lib is not None,'Explicit SDK library')
  scope=support.base.shared();scope.update(SOURCE=SOURCE,EXE='gsc-declaration-weapon-model.exe');commands,link=scope['commands'](d,cc,ld,str(lib.resolve()),a.asan,False);factory,origin=support.base.support.factory(False);fragment,origins=actor_fragments();(d/'weapon_model_actor_support.inc').write_bytes(fragment);q,qorigins=assets.support_fragments();(d/'q_stricmpn_actual.inc').write_bytes(q)
  identity={'production_src_tree':w.actual_src_tree(),'source_HEAD':w.git_output('rev-parse','HEAD'),'configuration':'asan' if a.asan else 'plain','compiler':pin(cc),'linker':pin(ld),'compile_commands':commands,'link_command':link,'factory':origin,'actor_support':origins,'q_support':qorigins,'tool_sources':[pin(q) for q in sorted({Path(__file__).resolve(),SOURCE,Path(support.__file__).resolve(),Path(assets.__file__).resolve(),*support.base.tools()},key=str)]};bid=w.digest(identity)
  (d/'gsc_declaration_namespace_build.h').write_text('#define NS_BUILD_ID "'+bid+'"\n#define NS_CONFIGURATION "'+identity['configuration']+'"\n#define NS_AVAILABLE 1\n');(d/'gsc_declaration_namespace_factory.inc').write_bytes(factory);(d/'dependencies').mkdir()
  for i,command in enumerate([*commands,link]):
   step=w.measure(command,d,'build-'+str(i),w.windows_api(),180);report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out'],'Actual whole production compile/link')
  capture=scope['capture'](d,False);report['inputs']={'identity':identity,'capture':capture,'binary':pin(d/'gsc-declaration-weapon-model.exe')}
  if a.asan:shutil.copy2(Path(cc).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  with assets.prepare_assets(a.main,d,report) as cwd:
   step=w.measure([str(d/'gsc-declaration-weapon-model.exe')],cwd,'native',w.windows_api(),90);report['steps'].append(step);stdout=Path(step['stdout']).read_text();stderr=Path(step['stderr']).read_bytes();(d/'native.stdout.log').write_text(stdout);(d/'native.stderr.log').write_bytes(stderr);step['stdout']=str(d/'native.stdout.log');step['stderr']=str(d/'native.stderr.log');need(step['exit_code']==0 and not step['timed_out'] and not stderr,'Actual native completion/ASan')
  lines=stdout.splitlines();need([v.split(' ',1)[0] for v in lines]==['WEAPON_CASE']*36+['WEAPON_RESULT'],'Exact finite marker count/order');rows=[json.loads(v.split(' ',1)[1]) for v in lines]
  for i,row in enumerate(rows[:-1]):
   k=i%18;good=k<6 or 12<=k<16;need(row['backend']==('control' if i<18 else 'stack') and row['case']==k and row['selected']==(k!=15) and row['success']==good and row['outputs']==(2 if k==13 else 1 if good else 0),'Exact case/backend/completion');need(row['queries']==(0 if k>=15 else 2 if k==13 else 1),'Actual query call count')
  need(rows[-1]=={'status':'passed','cases':36,'actual_CW_GAME_query':True,'genuine_GAME_authority':False},'Bounded native result');need(w.actual_src_tree()==identity['production_src_tree'],'Frozen production source')
  for item in [*identity['tool_sources'],identity['compiler'],identity['linker'],report['inputs']['binary']]:need(pin(item['path'])==item,'Frozen tools and binary')
  for record in capture:
   for item in record['inputs']:need(pin(item['path'])==item,'Frozen Source/Includes')
  report['validation']={'cases':rows[:-1],'result':rows[-1]};report['status']='passed'
 except BaseException:report['status']='failed';raise
 finally:save(d/'report.json',report)
 print(json.dumps({'status':report['status'],'cases':36,'configuration':identity['configuration'],'source':identity['production_src_tree']}))
if __name__=='__main__':main()
