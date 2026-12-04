"""Genuine public GAME RNG owner + diagnostic typed Session adapter, no world init.
Run from an initialized MSVC x86 environment. Reuse accepted E0041 GAME objects;
only the fresh test main is compiled/instrumented. Optional --game-build reuses
a strictly verified fresh production build instead. No original resources used.
"""
import argparse,ast,hashlib,json,os,re,shutil,struct,subprocess,sys
from pathlib import Path
import run_gsc_float32_randomfloat_test as w
ROOT=w.ROOT
PARENT='ac7b9d0a6a82ebc449d5b745267b75c85d546305'
SRC_TREE='73dc8ae6befdfcec9b1cdab81f223295b60dd173'
SOURCE=ROOT/'tools/tests/gsc_game_rng_owner_test.c'
E41=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0039'
GAME=ROOT/'build/native-game-runtime/iteration-0039/windows-x86/obj/game'
MANIFEST='gsc-game-rng-owner-manifest.json'
EXE='gsc-game-rng-owner.exe'
OWNER_NAMES=('cold_refusal','first_epoch_begin','shared15_pair15','aliased_pair_no_consume','same_epoch_begin_no_import','end_no_revive','new_epoch_seed_highbit','restart1_seed','save_loading_legacy','save_loading_retry_latched','save_second_refused','save_second_retry_latched','invalid_restart_legacy','clock_map_end_retirement','new_epoch_after_reentry')
SESSION_NAMES=('success_float','mixed_interleave_wait','late_bad_bound','late_unload','pre_draw_refusal','session_replacement','int_bad_operation')
need=w.require
pin=w.pin
same=w.same
save=w.save
sha=w.sha

def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def key(p):return os.path.normcase(str(Path(p).resolve()))
def source_boundary(expected_tree=SRC_TREE,parent=PARENT):
 need(git('branch','--show-current').decode().strip()=='optimization/native-game-runtime','Owned branch')
 need(subprocess.run(['git','merge-base','--is-ancestor',parent,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0,'Accepted parent ancestry')
 need(w.actual_src_tree()==expected_tree,'Current production source tree must equal compiled GAME inputs')
 return {'parent':parent,'production_src_tree':expected_tree,'source_HEAD':git('rev-parse','HEAD').decode().strip()}

def committed(p):
 p=Path(p).resolve();rel=p.relative_to(ROOT).as_posix();raw=p.read_bytes();need(raw==git('show',PARENT+':'+rel),'Accepted published metadata changed '+rel);return pin(p)

def parent_proof():
 summary=load(E41/'build-summary.json');anchors=[committed(E41/'build-summary.json'),committed(E41/'packed/raw-index.json')]
 mpath=Path(summary['full_manifest']['path']);need(pin(mpath)==summary['full_manifest'],'Accepted full build receipt bytes');m=load(mpath)
 need(m['status']=='passed'and m['production_src_tree']==SRC_TREE and [len(c['dependencies'])for c in m['compile_contexts']]==[54,5,1],'Actual accepted sixty-TU GAME provenance')
 rows=[];idx=load(E41/'packed/raw-index.json')
 for part in idx['opaque_inventory_parts']:
  path=E41/'packed'/part['file'];anchors.append(committed(path));need(pin(path)=={k:part[k]for k in('path','bytes','sha256')},'Published opaque inventory part');rows+=load(path)['records']
 recipe=load(ROOT/'tools/windows-x86.json')['game'];objects=[(GAME/(Path(p).stem+'.obj')).resolve()for p in recipe['objects']];accepted={key(row['path']):row for row in rows if key(row['path'])in{key(x)for x in objects}}
 need(len(objects)==len(set(objects))==len(accepted)==60,'Exact accepted sixty-object set')
 pins=[]
 for p in objects:
  row=accepted[key(p)];current=pin(p);need(current['bytes']==row['bytes']and current['sha256']==row['sha256'],'Read-only accepted GAME object bytes');pins.append(current)
 for row in m['configuration']+m['compiler_tools']:need(pin(row['path'])=={k:row[k]for k in('path','bytes','sha256')},'Accepted recipe/toolchain bytes')
 for group in recipe['compile']:need('/MT'in group['flags']and'/GL'in group['flags']and not any('sanitize'in f.lower()for f in group['flags']),'Actual GAME reused object flags')
 return {'full_build':pin(mpath),'published_anchors':anchors,'objects':pins,'configuration':m['configuration'],'compiler_tools':m['compiler_tools'],'GAME_source_ASan_recompile':False,'whole_GAME_ASan_coverage':False,'GAME_compile_groups':[54,5,1]}

def exact_pin(row):
 return {k:row[k]for k in('path','bytes','sha256')}

def fresh_game_proof(path):
 """Verify actual cl->object->GAME-link provenance without executing a driver."""
 path=Path(path).resolve();m=load(path)
 need(m['schema']==1 and m['status']=='passed'and m['recipe_driver_unmodified']is True,'Passed unchanged-recipe production build required')
 parent=m['source_parent'];tree=m['production_src_tree'];need(re.fullmatch('[0-9a-f]{40}',parent)and re.fullmatch('[0-9a-f]{40}',tree),'Full source identities')
 source_boundary(tree,parent);need(git('rev-parse',parent+':src').decode().strip()==m['control_src_tree'],'Actual production parent source identity')
 current=set(git('diff','--name-only',parent,'--','src').decode().splitlines())|set(git('ls-files','--others','--exclude-standard','--','src').decode().splitlines())
 rows=m['production_inputs'];need(len(rows)==len({r['file']for r in rows})and current=={r['file']for r in rows}and all(p.startswith('src/game/')for p in current),'Exact changed GAME paths relative to build parent, including post-publication reuse')
 for row in rows:
  need(pin(ROOT/row['file'])==exact_pin(row),'Current changed production input bytes')
  if 'git_blob'in row:need(git('hash-object','--path',row['file'],row['file']).decode().strip()==row['git_blob'],'Current changed production Git blob')
 for row in m['configuration']+m['compiler_tools']+[m['build_driver'],m['candidate_source_receipt']]:need(pin(row['path'])==exact_pin(row),'Fresh build driver/config/tool/source receipt bytes')
 receipt=load(m['candidate_source_receipt']['path']);need(receipt['source_parent']==parent and receipt['candidate_src_tree']==tree and same(receipt['production_inputs'],rows),'Production build/source receipt agreement')
 recipe=load(ROOT/'tools/windows-x86.json')['game'];contexts=m['compile_contexts'];need([c['group_index']for c in contexts]==[0,1,2]and[len(c['dependencies'])for c in contexts]==[54,5,1],'Actual sixty-TU GAME compile split')
 inv={r['id']:r for r in m['compiler_input_inventory']};need(len(inv)==len(m['compiler_input_inventory']),'Unique compiler input IDs');base=Path(m['build_dir']).resolve();inputs=base/'obj/inputs';expected_objects=[(base/'obj/game'/(Path(p).stem+'.obj')).resolve()for p in recipe['objects']]
 objects=m['GAME_objects'];need(len(expected_objects)==len(set(expected_objects))==len(objects)==m['GAME_object_count']==60 and [key(r['path'])for r in objects]==[key(p)for p in expected_objects],'Exact recipe sixty-object paths')
 need(same(objects,m['GAME_objects_before_link'])and same(objects,m['GAME_objects_after_link']),'Unchanged objects across actual GAME link')
 compiled={};readset={}
 for c,g in zip(contexts,recipe['compile']):
  need(same(c['flags'],g['flags'])and'/MT'in g['flags']and'/GL'in g['flags']and not any('sanitize'in f.lower()for f in g['flags']),'Actual plain GAME /MT /GL compiler recipe')
  need([r['file']for r in c['dependencies']]==g['sources']and[r['source_file']for r in c['objects_after_compile']]==g['sources'],'Actual compiler source/object correspondence')
  for h in c['header_generations']:
   need(h['before_id']==h['after_id']and inv[h['before_id']]['sha256']==h['expected_source_sha256']==sha(h['revision_source']),'Unchanged actual compile-time header generation')
  for dep,obj in zip(c['dependencies'],c['objects_after_compile']):
   need(pin(dep['dependency_file']['path'])==exact_pin(dep['dependency_file']),'Actual emitted compiler dependency bytes');data=load(dep['dependency_file']['path'])['Data'];src=inv[dep['Source_id']]
   need(key(data['Source'])==key(inputs/dep['file'])==key(src['path'])and pin(ROOT/dep['file'])['sha256']==src['sha256'],'Actual copied source bytes and compiler Source')
   need({key(x)for x in data['Includes']}=={key(inv[n]['path'])for n in dep['Include_ids']},'Actual compiler Includes record')
   for n in[dep['Source_id'],*dep['Include_ids']]:readset[(key(inv[n]['path']),inv[n]['sha256'])]=True
   expected=base/'obj/game'/(Path(dep['file']).stem+'.obj');need(key(obj['path'])==key(expected)and key(obj['path'])not in compiled,'Actual new compile object path');compiled[key(obj['path'])]=exact_pin(obj)
 for row in rows:need((key(inputs/row['file']),row['sha256'])in readset,'Changed production input actually read by compiler')
 need(len(compiled)==60 and all(compiled.get(key(r['path']))==r and pin(r['path'])==r for r in objects),'Exact actual cl outputs remain unchanged before component reuse')
 for event in m['build_events']:
  if event['target']=='game':
   for label in('response','log'):need(pin(event[label]['path'])==exact_pin(event[label]),'Actual GAME compiler/link command/log retained')
 need(len(m['binaries'])==4 and {r['name']for r in m['binaries']}=={'WolfSP.exe','qagamex86.dll','cgamex86.dll','uix86.dll'}and all(pin(r['path'])==exact_pin(r)for r in m['binaries']),'Four actual production outputs unchanged')
 return {'mode':'fresh_verified_build','full_build':pin(path),'objects':objects,'configuration':m['configuration'],'compiler_tools':m['compiler_tools'],'production_source_parent':parent,'production_src_tree':tree,'build_driver':m['build_driver'],'candidate_source_receipt':m['candidate_source_receipt'],'GAME_source_ASan_recompile':False,'whole_GAME_ASan_coverage':False,'GAME_compile_groups':[54,5,1],'production_build_precedes_component':True,'component_GAME_source_recompile':False}

def game_proof(path=None):return fresh_game_proof(path)if path is not None else parent_proof()

def toolsources():
 todo=[Path(__file__).resolve()];seen=set();folder=ROOT/'tools/tests'
 while todo:
  p=todo.pop()
  if p in seen:continue
  seen.add(p)
  for n in ast.walk(ast.parse(p.read_bytes())):
   names=[x.name.split('.')[0]for x in n.names]if isinstance(n,ast.Import)else[n.module.split('.')[0]]if isinstance(n,ast.ImportFrom)and n.module and not n.level else[]
   for name in names:
    q=folder/(name+'.py')
    if q.is_file()and q not in seen:todo.append(q)
 return sorted(seen|{SOURCE,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())

def factory():
 p=ROOT/'src/game/cod1_gsc/gsc_session.c';s=p.read_text();m=re.search(r'^GscSession\s*\*gsc_session_create_with_dynamic_randomfloat\((.*?)\)\s*\{',s,re.M|re.S);need(m is not None,'Actual public Session constructor signature');names=[re.search(r'([A-Za-z_]\w*)\s*$',v).group(1)for v in m.group(1).split(',')]
 supplied={'host':'&host','entities':'&entities','access':'&access','controls':'&controls','native_queries':'&native','randomint':'&randomint','randomfloat':'&randomfloat','err':'t->error','cap':'sizeof(t->error)'};args=[supplied.get(n,'NULL')for n in names]
 value=('static GscSession*makeSession(Trial*t){\n GscEntityHost entities={t,lookup,record,validate};GscEntityAccessHost access={0};GscEntityControlHost controls={0};controls.user=t;controls.setorigin=record;\n GscSessionHost host={1,t,readSource,releaseSource,sessionFog};GscSessionNativeQueryHost native={t,sessionQuery};GscSessionRandomIntHost randomint={t,sessionInt};GscSessionRandomFloatHost randomfloat={t,sessionFloat};\n return gsc_session_create_with_dynamic_randomfloat('+','.join(args)+');\n}\n').encode()
 return value,{'source':pin(p),'function':'gsc_session_create_with_dynamic_randomfloat','signature':m.group(0)[:-1],'parameters':names,'arguments':args}

def commands(d,compiler,linker,lib,asan,parent):
 # Match actual current GAME public-header flags, retaining /MT and all defines.
 group=load(ROOT/'tools/windows-x86.json')['game']['compile'][1];flags=[f for f in group['flags']if f!='/GL'and not f.startswith('/I')];flags+=['/I'+str(ROOT/'src/game'),'/I'+str(d)]
 flags+=['/fsanitize=address','/Zi']if asan else['/GL']
 compile=[compiler,*flags,str(SOURCE),'/Fo:'+str(d/'main.obj'),'/sourceDependencies',str(d/'main-includes.json')]
 link=[linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO','/OPT:REF','/LTCG','/STACK:8388608',str(d/'main.obj'),*[r['path']for r in parent['objects']],lib,'/OUT:'+str(d/EXE),'/MAP:'+str(d/'gsc-game-rng-owner.map')]+(['/DEBUG']if asan else[])
 return compile,link

def capture(d):
 p=d/'main-includes.json';v=load(p);need(Path(v['Data']['Source']).resolve()==SOURCE,'Actual new main compiler Source');return {'record':pin(p),'data':v,'inputs':[pin(x)for x in[v['Data']['Source'],*v['Data']['Includes']]]}

def build(d,asan,report,game_build=None):
 parent=game_proof(game_build);boundary=source_boundary(parent.get('production_src_tree',SRC_TREE),parent.get('production_source_parent',PARENT));compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());need(any(r['name']=='cl.exe'and r['sha256']==sha(compiler)for r in parent['compiler_tools'])and any(r['name']=='link.exe'and r['sha256']==sha(linker)for r in parent['compiler_tools']),'Exact accepted compiler/linker')
 library=next((Path(x)/'winmm.lib'for x in os.environ['LIB'].split(';')if(Path(x)/'winmm.lib').is_file()),None);need(library is not None,'Explicit accepted winmm.lib');compile,link=commands(d,compiler,linker,str(library.resolve()),asan,parent);fact,origin=factory()
 identity={'schema':1,'asan':asan,'configuration':'asan'if asan else'plain',**boundary,'production_recompile':False,'GAME_reuse':parent,'test_sources':[pin(p)for p in toolsources()],'factory':origin,'factory_sha256':hashlib.sha256(fact).hexdigest(),'compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(library),'compile_command':compile,'link_command':link,'environment':{n:os.environ.get(n,'')for n in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')},'instrumentation_scope':'Fresh test main only; all sixty accepted /MT /GL GAME objects reused unchanged; link /LTCG. No whole-GAME ASan coverage.','implicit_libraries':'MSVC/SDK CRT context, not exhaustively byte-pinned'}
 bid=w.digest(identity);header=('#define RNG_BUILD_ID "'+bid+'"\n#define RNG_CONFIGURATION "'+identity['configuration']+'"\n#define RNG_HARNESS_SANITIZED '+str(int(asan))+'\n').encode();(d/'gsc_game_rng_owner_build.h').write_bytes(header);(d/'gsc_game_rng_owner_factory.inc').write_bytes(fact);save(d/MANIFEST,{'identity':identity,'build_id':bid})
 for phase,command in [('compile',compile),('link',link)]:
  step=w.measure(command,d,phase,w.windows_api(),timeout=180);step['phase']=phase;report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Actual new main compile/link exit/stderr')
 w.require_x86(d/EXE);runtime=None
 if asan:
  original=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(original);shutil.copy2(original,d/original.name);need(sha(d/original.name)==runtime['sha256'],'Matching ASan runtime copy')
 result={'identity':identity,'build_id':bid,'capture':capture(d),'binary':pin(d/EXE),'main_object':pin(d/'main.obj'),'map':pin(d/'gsc-game-rng-owner.map'),'asan_runtime':runtime};save(d/MANIFEST,result);return result

def verify_inputs(directory):
 d=Path(directory).resolve();m=load(d/MANIFEST);i=m['identity'];need(type(i['asan'])is bool and i['configuration']==('asan'if i['asan']else'plain')and w.digest(i)==m['build_id'],'Typed source/config build identity');reuse=i['GAME_reuse'];fresh=reuse.get('mode')=='fresh_verified_build';need(not reuse.get('mode')or fresh,'Known GAME provenance mode');source_boundary(reuse.get('production_src_tree',SRC_TREE),reuse.get('production_source_parent',PARENT));need(i['parent']==reuse.get('production_source_parent',PARENT)and i['production_src_tree']==reuse.get('production_src_tree',SRC_TREE),'Stored source/build identity agreement');need(same(game_proof(reuse['full_build']['path']if fresh else None),reuse),'Exact accepted GAME object/source/header reuse')
 for row in i['test_sources']+[i['compiler'],i['linker'],i['explicit_library'],m['binary'],m['main_object'],m['map']]:need(pin(row['path'])==row,'Pinned test source/tool/artifact changed')
 need([r['path']for r in i['test_sources']]==[str(p.resolve())for p in toolsources()],'Complete owned transitive tool sources');need(commands(d,i['compiler']['path'],i['linker']['path'],i['explicit_library']['path'],i['asan'],i['GAME_reuse'])==(i['compile_command'],i['link_command']),'Exact accepted command recipe')
 fact,origin=factory();need(same(origin,i['factory'])and hashlib.sha256(fact).hexdigest()==i['factory_sha256']and(d/'gsc_game_rng_owner_factory.inc').read_bytes()==fact,'Exact generated public constructor wiring')
 header=('#define RNG_BUILD_ID "'+m['build_id']+'"\n#define RNG_CONFIGURATION "'+i['configuration']+'"\n#define RNG_HARNESS_SANITIZED '+str(int(i['asan']))+'\n').encode();need((d/'gsc_game_rng_owner_build.h').read_bytes()==header,'Exact generated build identity')
 need(same(capture(d),m['capture']),'Actual new main Source/Include readback');includes={r['path']:r for r in m['capture']['inputs']}
 for p in [ROOT/'src/game/g_local.h',ROOT/'src/game/g_public.h',ROOT/'src/game/q_shared.h',ROOT/'src/game/g_cod1_entity_host.h',ROOT/'src/game/cod1_gsc/gsc_float32_randomfloat.h',d/'gsc_game_rng_owner_build.h',d/'gsc_game_rng_owner_factory.inc']:need(str(p.resolve())in includes,'Required actual public/generated Include')
 # Compare byte-identical shared public type headers to the actual g_main context.
 g=load(Path(i['GAME_reuse']['full_build']['path']));inv={r['id']:r for r in g['compiler_input_inventory']};row=next(r for c in g['compile_contexts']for r in c['dependencies']if r['file']=='src/game/g_main.c')
 for name in ('g_local.h','q_shared.h','bg_public.h'):
  actual=pin(ROOT/'src/game'/name);old=[inv[n]for n in row['Include_ids']if Path(inv[n]['path']).name==name];need(len(old)==1 and actual['sha256']==old[0]['sha256'],'New main shared public type bytes match actual GAME g_main')
 if m['asan_runtime']:need(pin(m['asan_runtime']['path'])==m['asan_runtime']and sha(d/Path(m['asan_runtime']['path']).name)==m['asan_runtime']['sha256'],'Exact ASan runtime')
 return {'manifest':m,'manifest_pin':pin(d/MANIFEST)}

def typed(row,expected):need(type(row)is dict and set(row)==set(expected)and all(type(row[k])is t for k,t in expected.items()),'Strict native field names/types')
def intbits(v):return struct.unpack('<I',struct.pack('<f',float(v)))[0]
def validate_output(text,manifest):
 def unique(pairs):
  r={}
  for k,v in pairs:need(k not in r,'Duplicate native JSON key');r[k]=v
  return r
 lines=text.splitlines();need([l.split(' ',1)[0]for l in lines]==['RNG_SOURCE']+['RNG_CASE']*29+['RNG_RESULT'],'Exact finite native marker order/count');rows=[json.loads(l.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for l in lines]
 expected={'schema':1,'build_id':manifest['build_id'],'configuration':manifest['identity']['configuration'],'harness_sanitized':manifest['identity']['asan'],'GAME_objects':60,'GAME_source_ASan_recompile':False,'whole_GAME_ASan_coverage':False,'GAME_recompiled':False,'public_cvar_bytes':272,'pointer_bytes':4,'private_owner_access':False,'MapReady_or_Actor_authority':False,'live_GscTestRandomFloatSame':False,'GameInit_calls':0,'original_asset_access':False};typed(rows[0],{k:type(v)for k,v in expected.items()});need(rows[0]==expected,'Exact source/build/authority classification')
 fields={k:int for k in('schema','case','epoch','policy','seed','model_before','model_after','callbacks','commits','refusals','reads','releases','start','advance','reentry','GAME_time','GAME_restarted')};fields.update({k:str for k in('name','backend','imports')});fields.update({k:bool for k in('ready','seed_published','GAME_MapEntities')});fields.update({k:list for k in('draws','outputs','requests')})
 primitive_seeds=(0,0x01234567,0x01234567,0x01234567,0x01234567,0x01234567,0xf1234567,0x81234567,31,31,43,43,47,0xfedcba98,0x8abcdef1);epochs=(0,1,1,1,1,1,2,3,4,4,5,5,6,0,8);policies=(0,1,1,1,1,1,1,1,0,0,1,1,0,1,1);ready=(False,True,True,True,True,False,True,True,False,False,False,False,False,False,True);published={1,6,7,14};imports=('','RCMC','','','','','CMC','CMC','C','','CMC','','','CM','CMC');draw_counts=(0,0,4,1,1,0,1,1,0,0,0,0,0,0,1);refusals=(2,0,0,1,0,4,0,0,2,2,2,2,2,2,0);model=0;total_draws=commits=api_refusals=callbacks=0
 for n,row in enumerate(rows[1:-1]):
  typed(row,fields);session=n>=15;k=(n-15)%7 if session else None;name=SESSION_NAMES[k]if session else OWNER_NAMES[n];backend=('legacy'if n<22 else'stack')if session else'owner';need(row['schema']==1 and row['case']==n and row['name']==name and row['backend']==backend,'Exact finite case identity')
  seed=0x9abc0000+n*0x1021 if session else primitive_seeds[n];pub=session or n in published
  need(row['seed']==seed and row['seed_published']==pub and row['epoch']==(n-6 if session else epochs[n])and row['policy']==(1 if session else policies[n])and row['ready']==(True if session else ready[n]),'Independent public epoch/policy/seed facts')
  if pub:model=seed
  need(row['model_before']==model,'Fixture model start is independently derived; no private owner observation')
  nd=(2,5,2,2,1,3,2)[k]if session else draw_counts[n];need(len(row['draws'])==nd and all(type(v)is int and 0<=v<=32767 for v in row['draws']),'Exact actual public owner transition count/domain')
  for value in row['draws']:model=(model*214013+2531011)&0xffffffff;need(value==model>>17,'Independent shared LCG transition/full DWORD seed')
  need(row['model_after']==model,'Independent fixture final model');need(row['imports']==('CMC'if session else imports[n])and row['GAME_time']==row['GAME_restarted']==0 and row['GAME_MapEntities']is False,'Exact bounded imports and cold actual Game context')
  req=[];out=[];nr=0;nc=0
  if session:
   kinds=['i','f']if k==1 else['f','f']if k==5 else['i']if k==6 else['f'];req=[{'kind':v,'bound':17 if v=='i'else 0x3f800000,'operation':1,'now':50 if k==1 and j==1 else 0}for j,v in enumerate(kinds)];nc=(1,2,1,1,0,2,1)[k]
   if k==0:out=[w.projection(0x3e4ccccd,row['draws'][0],0)]
   if k==1:out=[intbits((row['draws'][0]*17)>>15),w.projection(0x3e4ccccd,row['draws'][3],0)]
   if k==5:out=[w.projection(0x3e4ccccd,row['draws'][0],0),w.projection(0x3e4ccccd,row['draws'][1],0)]
   need(row['start']==int(k in(0,1,5))and row['advance']==(1 if k==1 else-1)and row['reentry']==(0 if k==3 else-1)and row['reads']==row['releases']==(2 if k==5 else 1),'Actual Session success/failure/lifetime and logical wait outcomes')
  else:
   nr=refusals[n];need(row['start']==row['advance']==row['reentry']==-1 and row['reads']==row['releases']==0,'Owner-only row has no Session claims')
  for q in row['requests']:typed(q,{'kind':str,'bound':int,'operation':int,'now':int})
  need(row['requests']==req and row['callbacks']==len(req)and row['commits']==nc and row['refusals']==nr and row['outputs']==out and all(type(v)is int for v in row['outputs']),'Independent typed intents, committed owner draws, reply/refusal and numerical results')
  total_draws+=nd;commits+=nc;api_refusals+=nr;callbacks+=len(req)
 expected={'schema':1,'status':'passed','cases':29,'owner_rows':15,'Session_rows':14,'full_GAME_tick_claim':False,'production_speed_claim':False};typed(rows[-1],{k:type(v)for k,v in expected.items()});need(rows[-1]==expected,'Exact bounded completion scope');need((total_draws,commits,api_refusals,callbacks)==(43,16,19,18),'Exact public/adapter accounting');return {'source':rows[0],'cases':rows[1:-1],'result':rows[-1],'totals':{'owner_transitions':43,'adapter_commits':16,'public_API_refusals':19,'adapter_callbacks':18}}

def main():
 p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--build-dir',type=Path);g.add_argument('--reuse-build',type=Path);p.add_argument('--output',type=Path);p.add_argument('--asan',action='store_true');p.add_argument('--build-only',action='store_true');p.add_argument('--game-build',type=Path,help='Strict fresh four-module build manifest; defaults to accepted E0041 object proof');a=p.parse_args()
 if os.name!='nt':p.error('Windows only')
 if a.reuse_build and(a.asan or a.build_only or a.game_build or not a.output):p.error('Reuse requires output and no build options')
 if a.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):p.error('Use initialized MSVC x86 environment')
 d=(a.output if a.reuse_build else a.build_dir).resolve()
 if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or(a.reuse_build and(d==a.reuse_build.resolve()or d.is_relative_to(a.reuse_build.resolve())))or(d.exists()and(not d.is_dir()or any(d.iterdir()))):p.error('Fresh safe output directory required')
 d.mkdir(parents=True,exist_ok=True);report={'schema':1,'status':'running','steps':[]}
 try:
  b=a.reuse_build.resolve()if a.reuse_build else d
  if not a.reuse_build:build(b,a.asan,report,a.game_build)
  verified=verify_inputs(b);report['inputs']=verified
  if not a.build_only:
   step=w.measure([str(b/EXE)],d,'native',w.windows_api(),timeout=60);step['phase']='native';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Actual bounded genuine-owner component exit/stderr');report['validation']=validate_output(Path(step['stdout']).read_text(),verified['manifest'])
  need(same(verify_inputs(b),verified),'Frozen inputs changed during actual component');report['status']='passed'
 except BaseException as ex:report.update(status='failed',error=type(ex).__name__+': '+str(ex));raise
 finally:save(d/'report.json',report)
 print('PASS '+str(d/'report.json'))
if __name__=='__main__':main()
