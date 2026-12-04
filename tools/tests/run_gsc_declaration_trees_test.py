"""Actual GAME-private parser plus existing config/lane/owner/default header units.
All assertions enabled; no GAME initialization or resources. Root runs native jobs.
"""
import argparse,ast,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
import run_gsc_float32_randomfloat_test as w
ROOT=w.ROOT;need=w.require;pin=w.pin;sha=w.sha;save=w.save;same=w.same
PARENT='36b87b1aae11124c17909a903f05f91da68b670b'
TREE='abbb8e29e5068750709237c68cd8a3c802407233'
HEADER=ROOT/'src/game/gsc_host/g_cod1_declaration_trees.h'
PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0043/declaration-trees-case-plan.json'
SOURCE=ROOT/'tools/tests/gsc_declaration_trees_test.c'
UNITS={'parser':SOURCE,'config':ROOT/'tools/tests/opt_r47c_config_test.c','lane':ROOT/'tools/tests/opt_r47e_campaign_lane_test.c','owner':ROOT/'tools/tests/opt_r47d_campaign_owner_test.c','default':ROOT/'tools/tests/opt_r47i_campaign_default_test.c'}
MANIFEST='declaration-trees-manifest.json'
GROUPS=tuple(json.loads(PLAN.read_bytes())['cases'])
MARKERS={'config':'R47C configuration string gateway: 2320 cases PASS','lane':'R47E lane: 1902 cases PASS','owner':'R47D map owner: 10368 cases PASS','default':'R47I automatic campaign: 3584 cases PASS'}
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def toolsources():
 todo=[Path(__file__).resolve()];seen=set()
 while todo:
  p=todo.pop()
  if p in seen:continue
  seen.add(p)
  for node in ast.walk(ast.parse(p.read_bytes())):
   names=[x.name.split('.')[0]for x in node.names]if isinstance(node,ast.Import)else[node.module.split('.')[0]]if isinstance(node,ast.ImportFrom)and node.module and not node.level else[]
   for name in names:
    q=ROOT/'tools/tests'/(name+'.py')
    if q.is_file()and q not in seen:todo.append(q)
 return sorted(seen|set(UNITS.values())|{HEADER,PLAN,w.REFERENCE,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())
def boundary():
 need(w.git_output('branch','--show-current')=='optimization/native-game-runtime','Owned branch')
 need(subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0 and w.actual_src_tree()==TREE,'Exact accepted-parent/candidate source boundary')
def commands(d,compiler,linker,lib,asan):
 flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/UNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(ROOT/'src/game/gsc_host'),'/I'+str(d)]+(['/fsanitize=address','/Zi']if asan else['/GL'])
 return {name:{'compile':[compiler,*flags,str(source),'/Fo:'+str(d/(name+'.obj')),'/sourceDependencies',str(d/('deps-'+name+'.json'))],'link':[linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/INCREMENTAL:NO','/OPT:REF',str(d/(name+'.obj')),lib,'/OUT:'+str(d/(name+'.exe')),'/MAP:'+str(d/(name+'.map'))]+(['/DEBUG']if asan else['/LTCG'])}for name,source in UNITS.items()}
def captures(d):
 result={}
 for name,source in UNITS.items():
  p=d/('deps-'+name+'.json');v=load(p);need(Path(v['Data']['Source']).resolve()==source,'Actual complete unit Source')
  result[name]={'record':pin(p),'data':v,'inputs':[pin(x)for x in[source,*v['Data']['Includes']]]}
 need(str(HEADER.resolve())in{x['path']for x in result['parser']['inputs']}and str((ROOT/'src/game/cod1_gsc/gsc_fixture.h').resolve())in{x['path']for x in result['parser']['inputs']},'Actual production parser/public typed header Includes')
 return result
def build(d,asan,report):
 boundary();need(not os.environ.get('CL')and not os.environ.get('_CL_'),'No implicit compiler flags');compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());ref=load(w.REFERENCE);need(sha(compiler)==ref['compiler']['sha256']and sha(linker)==ref['linker']['sha256'],'Exact accepted MSVC toolchain');lib=next((Path(p)/'kernel32.lib'for p in os.environ['LIB'].split(';')if(Path(p)/'kernel32.lib').is_file()),None);need(lib is not None,'Explicit SDK library');recipe=commands(d,compiler,linker,str(lib.resolve()),asan)
 identity={'schema':1,'source_parent':PARENT,'production_src_tree':TREE,'asan':asan,'configuration':'asan'if asan else'plain','assertions_enabled':True,'test_sources':[pin(x)for x in toolsources()],'compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(lib),'commands':recipe,'environment':{n:os.environ.get(n,'')for n in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH','CL','_CL_')},'scope':'Actual parser/config header code in five fresh mains; no GAME/VM/world/resource or full GAME ASan claim'};bid=w.digest(identity);(d/'gsc_declaration_trees_build.h').write_bytes(('#define DT_BUILD_ID "'+bid+'"\n#define DT_CONFIGURATION "'+identity['configuration']+'"\n').encode());save(d/MANIFEST,{'identity':identity,'build_id':bid})
 for name,recipe in recipe.items():
  for phase,command in recipe.items():
   step=w.measure(command,d,name+'-'+phase,w.windows_api(),timeout=180);step.update(phase=phase,unit=name);report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Actual unit compile/link exit/stderr')
  w.require_x86(d/(name+'.exe'))
 runtime=None
 if asan:
  path=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(path);shutil.copy2(path,d/path.name);need(sha(d/path.name)==runtime['sha256'],'ASan runtime copy')
 save(d/MANIFEST,{'identity':identity,'build_id':bid,'capture':captures(d),'artifacts':[pin(d/(name+suffix))for name in UNITS for suffix in('.obj','.exe','.map')],'asan_runtime':runtime})
def verify_inputs(directory):
 d=Path(directory).resolve();m=load(d/MANIFEST);i=m['identity'];boundary();need(type(i['asan'])is bool and i['configuration']==('asan'if i['asan']else'plain')and i['source_parent']==PARENT and i['production_src_tree']==TREE and i['assertions_enabled']is True and w.digest(i)==m['build_id'],'Typed source/config identity')
 for row in i['test_sources']+[i['compiler'],i['linker'],i['explicit_library'],*m['artifacts']]:need(pin(row['path'])==row,'Pinned test/input/tool/artifact changed')
 need([x['path']for x in i['test_sources']]==[str(x.resolve())for x in toolsources()]and same(i['commands'],commands(d,i['compiler']['path'],i['linker']['path'],i['explicit_library']['path'],i['asan']))and same(captures(d),m['capture']),'Actual transitive inputs/commands/Source/Include readback')
 need((d/'gsc_declaration_trees_build.h').read_bytes()==('#define DT_BUILD_ID "'+m['build_id']+'"\n#define DT_CONFIGURATION "'+i['configuration']+'"\n').encode(),'Exact generated main identity')
 if m['asan_runtime']:need(pin(m['asan_runtime']['path'])==m['asan_runtime']and sha(d/Path(m['asan_runtime']['path']).name)==m['asan_runtime']['sha256'],'ASan runtime identity')
 return {'manifest':m,'manifest_pin':pin(d/MANIFEST)}
def typed(row,fields):need(type(row)is dict and set(row)==set(fields)and all(type(row[k])is typ for k,typ in fields.items()),'Exact JSON field types')
def validate_output(text,m):
 def unique(pairs):
  result={}
  for k,v in pairs:need(k not in result,'Duplicate JSON key');result[k]=v
  return result
 lines=text.splitlines();need([x.split(' ',1)[0]for x in lines]==['DT_SOURCE']+['DT_CASE']*32+['DT_RESULT'],'Exact32 marker order/count');rows=[json.loads(x.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for x in lines]
 expected={'schema':1,'build_id':m['build_id'],'configuration':m['identity']['configuration'],'pointer_bytes':4,'MAX_RAW':511,'READ_CAPACITY':514,'GameInit_calls':0,'Game_or_Actor_authority':False};typed(rows[0],{k:type(v)for k,v in expected.items()});need(rows[0]==expected,'Actual source/no-world scope')
 fields={'schema':int,'case':int,'name':str,'capacity':int,'accepted':int,'output_checked':bool,'output_unchanged':bool,'input_checked':bool,'input_unchanged':bool,'all_zero':bool,'zero_tail':bool,'count':int,'names':list}
 for k,row in enumerate(rows[1:-1]):
  typed(row,fields);accepted=k in(0,1,2,3,4,6,7,8,9);names=[]
  if k==2:names=['generic_human']
  if k==3:names=['7']
  if k==4:names=['a'*63]
  if k==6:names=['generic_human','mg42']
  if k==7:names=list('abcdefgh')
  if k in(8,9):names=[c*63 for c in'abcdefgh']
  cap={0:1,8:512,23:0,24:515,28:511,31:64}.get(k,514)
  expected={'schema':1,'case':k,'name':GROUPS[k],'capacity':cap,'accepted':int(accepted),'output_checked':k!=26,'output_unchanged':not accepted,'input_checked':k!=25,'input_unchanged':True,'all_zero':k in(0,1),'zero_tail':accepted,'count':len(names)if accepted else-1,'names':names};need(row==expected,'Independent exact32 parser/atomic/default-only oracle')
 expected={'schema':1,'status':'passed','groups':32,'GAME_world_claim':False,'production_speed_claim':False};typed(rows[-1],{k:type(v)for k,v in expected.items()});need(rows[-1]==expected,'Bounded parser completion');return {'source':rows[0],'cases':rows[1:-1],'result':rows[-1]}
def main():
 p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--build-dir',type=Path);g.add_argument('--reuse-build',type=Path);p.add_argument('--output',type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args()
 if os.name!='nt':p.error('Windows only')
 if a.reuse_build and(a.asan or not a.output):p.error('Reuse requires fresh output and no build options')
 if a.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):p.error('Initialize MSVC x86')
 d=(a.output if a.reuse_build else a.build_dir).resolve()
 if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or(a.reuse_build and(d==a.reuse_build.resolve()or d.is_relative_to(a.reuse_build.resolve())))or(d.exists()and(not d.is_dir()or any(d.iterdir()))):p.error('Fresh disjoint safe output required')
 d.mkdir(parents=True,exist_ok=True);report={'schema':1,'status':'running','steps':[],'GameInit_calls':0,'original_resource_access':False,'regressions':[]}
 try:
  b=a.reuse_build.resolve()if a.reuse_build else d
  if not a.reuse_build:build(b,a.asan,report)
  before=verify_inputs(b);report['inputs']=before
  for name in UNITS:
   step=w.measure([str(b/(name+'.exe'))]+(['run']if name=='parser'else[]),d,name+'-native',w.windows_api(),timeout=60);step.update(phase='native',unit=name);report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Actual standalone unit exit/stderr');text=Path(step['stdout']).read_text()
   if name=='parser':report['validation']=validate_output(text,before['manifest'])
   else:need(text.strip()==MARKERS[name],'Existing asserted regression completion');report['regressions'].append({'unit':name,'completion':text.strip()})
  need(same(verify_inputs(b),before),'Frozen inputs after five units');report['status']='passed'
 except BaseException as ex:report.update(status='failed',error=type(ex).__name__+': '+str(ex));raise
 finally:save(d/'report.json',report)
 print('PASS '+str(d/'report.json'))
if __name__=='__main__':main()
