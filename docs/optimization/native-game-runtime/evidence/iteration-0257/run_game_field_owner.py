"""One addressed GAME collection/free + Session/root owner qualification.
Run in an x86 MSVC developer environment. No private GAME readiness writes.
"""
import argparse,hashlib,json,re,shutil,sys,tempfile,zipfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--reuse-wrappers',type=Path);a=p.parse_args()
R=a.root.resolve();E=Path(__file__).parent;d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);(d/'dependencies').mkdir()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
old=json.loads((R/'docs/optimization/native-game-runtime/evidence/iteration-0255/validation-summary.json').read_text());build=old['GAME_build'];assert w.actual_src_tree()==build['source_src_tree']=='3ea2cbe8305ece13f1f2662cb49d0b81723f1c43'
assert sha(build['output'])==build['module_sha256']
cc=Path(shutil.which('cl.exe'));link=Path(shutil.which('link.exe'));assert cc.is_file() and link.is_file()
wrappers={
 'g_spawn':'#include "'+(R/'src/game/g_spawn.c').as_posix()+'"\nvoid component_map_prefix(void){char name[MAX_QPATH];G_Cod1MapSpawnBegin(name);}\n',
 'gsc_session':'#include "'+(R/'src/game/cod1_gsc/gsc_session.c').as_posix()+'"\nGscRuntime*component_session_runtime(GscSession*s){return s->runtime;}\n',
 'gsc_fixture':'#include "'+(R/'src/game/cod1_gsc/gsc_fixture.c').as_posix()+'''"
int component_fields(GscRuntime*r,const GscEntityRef*e){int n,count=0;for(n=0;n<state_fields_scan_end(r);n++){StateField*f=r->state_fields+n;if(f->used&&f->owner_kind==V_ENTITY&&state_ref_equal(&f->owner,e))count++;}return count;}
int component_roots(GscRuntime*r,const GscEntityRef*e,int*orphan,int*shared){int n,oi=0,si=0,refs[GSC_ARRAY_CONTAINER_CAPACITY];ArrayCollection c;memset(&c,0,sizeof(c));for(n=0;n<state_fields_scan_end(r);n++){StateField*f=r->state_fields+n;if(f->used&&f->owner_kind==V_ENTITY&&state_ref_equal(&f->owner,e)&&f->value.kind==V_ARRAY){if(!strcmp(f->name,"orphan"))oi=f->value.array;if(!strcmp(f->name,"shared"))si=f->value.array;}}if(!oi||!si||!r238_cow_references(r,NULL,refs,0))return 0;array_collect_roots(r,&c);array_collect_mark_graph(r,&c);if(c.failed||!c.marked[oi-1]||!c.marked[si-1])return 0;*orphan=refs[oi-1];*shared=refs[si-1];return 1;}
'''}
steps=[];r=dict(status='RUNNING',source_src_tree=build['source_src_tree'],production_changed=False,steps=steps,runner_sha256=sha(__file__),fixture_sha256=sha(E/'game_field_owner_test.c'),reused_GAME=build['module_sha256'],GAME_IR_instrumented=False,private_readiness_writes=False,scope='actual GAME map-header prefix/allocation/collection/free plus public Session; authored sound_blend bodies, not vehicle constructor/DObj, full BSP/world or ENGINE initialization')
def flags(group):
 oldcmd=build['steps'][group]['command'];out=[];i=1
 while i<len(oldcmd):
  x=oldcmd[i]
  if x.endswith('.c'):break
  if x=='/sourceDependencies':i+=2;continue
  if x.startswith(('/Fo','/MP')):i+=1;continue
  out.append(x);i+=1
 return out
try:
 for name,text in wrappers.items():(d/(name+'_bridge.c')).write_text(text)
 units=[(name,d/(name+'_bridge.c'),2 if name=='g_spawn' else 1)for name in wrappers]+[('owner_main',E/'game_field_owner_test.c',0)]
 for name,source,group in units:
  if a.reuse_wrappers and name in wrappers and (a.reuse_wrappers/(name+'_bridge.c')).read_text()==source.read_text():
   previous=a.reuse_wrappers.resolve();receipt=json.loads((previous/'receipt.json').read_text())
   assert receipt['source_src_tree']==r['source_src_tree'] and (previous/source.name).read_text()==source.read_text()
   completed=[x.get('reused_compile',x) for x in receipt['steps'] if any(Path(z).name==source.name for z in x.get('reused_compile',x).get('command',[]))]
   assert len(completed)==1 and not completed[0]['exit_code'] and not completed[0]['timed_out'] and completed[0]['owned_child_reaped']
   shutil.copyfile(previous/(name+'.obj'),d/(name+'.obj'))
   steps.append(dict(reused_compile=completed[0],source=str(source),source_sha256=sha(source),object=str(d/(name+'.obj')),object_sha256=sha(d/(name+'.obj')),reason='Only fixture main changed; same production tree and byte-identical wrapper, verified successful compiler receipt'))
   continue
  cmd=[str(cc),*flags(group),'/I'+str(R/'src/game'),'/I'+str(R/'src/game/cod1_gsc'),'/Fo'+str(d/(name+'.obj')),'/sourceDependencies',str(d/'dependencies'),str(source)]
  st=w.measure(cmd,d,'compile-'+name,w.windows_api(),240);steps.append(st);assert not st['exit_code'] and not st['timed_out'] and st['owned_child_reaped'],st
 cmd=[]
 for x in build['steps'][-1]['command']:
  if x.lower().endswith('link.exe'):cmd.append(str(link))
  elif x=='/DLL' or x.startswith(('/DEF:','/OUT:')):continue
  elif x=='/SUBSYSTEM:WINDOWS':cmd.append('/SUBSYSTEM:CONSOLE')
  elif x.endswith('.obj') and Path(x).stem in wrappers:cmd.append(str(d/Path(x).name))
  else:cmd.append(x)
 cmd +=[str(d/'owner_main.obj'),'/OUT:'+str(d/'game-field-owner.exe'),'/MAP:'+str(d/'game-field-owner.map'),'/STACK:8388608']
 st=w.measure(cmd,d,'link',w.windows_api(),240);steps.append(st);assert not st['exit_code'] and not st['timed_out'] and st['owned_child_reaped'],st
 # Serve only the eight-byte original map prefix actually consumed by the
 # production classifier. No fake map/BSP parser and no commercial export.
 main=Path('C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main');resource=None
 with tempfile.TemporaryDirectory(prefix='codport-map-prefix-')as tmp:
  tmp=Path(tmp)
  for pak in sorted(main.glob('*.pk3'),reverse=True):
   with zipfile.ZipFile(pak)as z:
    names={n.lower():n for n in z.namelist()}
    if 'maps/training.bsp' not in names:continue
    name=names['maps/training.bsp']
    with z.open(name)as f:header=f.read(8)
    assert header==b'IBSP\x3b\0\0\0';(tmp/'prefix.bin').write_bytes(header)
    resource=dict(pk3=pak.name,pk3_sha256=sha(pak),entry=name,entry_bytes=z.getinfo(name).file_size,prefix_bytes=8,prefix_sha256=hashlib.sha256(header).hexdigest());break
  assert resource
  r['resource']=resource;r['results']=[]
  for action in (0,1,2):
   st=w.measure([str(d/'game-field-owner.exe'),str(tmp/'prefix.bin'),str(action)],d,'run-'+str(action),w.windows_api(),60);steps.append(st)
   assert not st['exit_code'] and not st['timed_out'] and st['owned_child_reaped'] and not Path(st['stderr']).read_bytes(),st
   text=Path(st['stdout']).read_text();assert 'PASS GAME_FIELD_OWNER' in text;r['results'].append(dict(action=action,output=text))
 r['temporary_assets_removed']=not tmp.exists();r['commercial_bytes_published']=False;r['status']='PASS';r['exe_sha256']=sha(d/'game-field-owner.exe')
 r['dependencies']=[dict(path=str(p),sha256=sha(p),data=json.loads(p.read_text(encoding='utf-8-sig')))for p in(d/'dependencies').glob('*.json')]
 r['wrappers']=[dict(name=n,path=str(d/(n+'_bridge.c')),sha256=sha(d/(n+'_bridge.c')))for n in wrappers]
 print(json.dumps(dict(status=r['status'],actions=len(r['results']),source=r['source_src_tree'],scope=r['scope'])))
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
