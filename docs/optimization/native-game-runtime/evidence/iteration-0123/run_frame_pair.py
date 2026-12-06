"""Bounded real factory/VM/pool/pose/trap composition; authored loader/map/CM leaves."""
import argparse,hashlib,json,os,re,shutil,sys
from pathlib import Path
import run_factory_frame as factory
ROOT=factory.ROOT
w=factory.w

def fragment(text,signature):
 i=text.index(signature);start=text.index('{',i);depth=0
 for j in range(start,len(text)):
  if text[j]=='{':depth+=1
  elif text[j]=='}':
   depth-=1
   if not depth:return text[i:j+1]+'\n'
 raise ValueError(signature)

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');p.add_argument('--entity',action='store_true');a=p.parse_args()
 d=a.build_dir.resolve();o=a.proposal_root.resolve();e=Path(__file__).parent
 if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and any(d.iterdir())):p.error('Fresh private build directory and MSVC x86 required')
 d.mkdir(parents=True,exist_ok=True);(d/'dependencies').mkdir();pins=factory.prepare(d,o)
 def emit(name,path,signatures):
  t=path.read_text();bodies=[fragment(t,s)for s in signatures];(d/name).write_text('\n'.join(bodies));pins.append({'source':w.pin(path),'signatures':signatures,'normalized_bodies_sha256':hashlib.sha256('\n'.join(bodies).encode()).hexdigest()})
 vm=o/'src/qcommon/vm.c'
 emit('vm_call_production.inc',vm,['int QDECL VM_Call(']);emit('vm_before_free_production.inc',vm,['static void VM_BeforeFree(']);emit('vm_argptr_production.inc',vm,['void *VM_ArgPtr('])
 spatial=o/'src/server/sv_cod1_spatial.inc';t=spatial.read_text();body=t[:t.index('static void SV_Cod1SpatialClearScene')]+'\n'.join(fragment(t,s)for s in ['static int CS_TableReady(','static int CS_KeyEqual(','static int CS_KeyValid(']);(d/'spatial_production.inc').write_text(body);pins.append({'source':w.pin(spatial),'normalized_spatial_prefix_sha256':hashlib.sha256(body.encode()).hexdigest()})
 dobj=o/'src/server/sv_cod1_dobj.inc';t=dobj.read_text();body=t[:t.index('static int CD_OwnedHull(')];(d/'dobj_helpers_production.inc').write_text(body);pins.append({'source':w.pin(dobj),'normalized_dobj_prefix_sha256':hashlib.sha256(body.encode()).hexdigest()})
 emit('free_production.inc',dobj,['int SV_Cod1DObjFree(']);emit('point_production.inc',spatial,['int SV_Cod1SpatialPointTrace(']);emit('spatial_finite_production.inc',spatial,['static int CS_Finite('])
 query=o/'src/server/sv_cod1_dobj_query.inc';t=query.read_text();body=fragment(t,'static int CD_QueryResourcesValid(')+'\n#include "sv_cod1_dobj_pose.inc"\n'+fragment(t,'int SV_Cod1DObjQuery(');(d/'query_production.inc').write_text(body);pins.append({'source':w.pin(query),'normalized_query_bodies_sha256':hashlib.sha256(body.encode()).hexdigest()})
 emit('game_traps_production.inc',o/'src/game/g_syscalls.c',['int trap_Cod1DObjPose(','int trap_Cod1SpatialPointTrace(','int trap_Cod1DObjFree('])
 server=o/'src/server/sv_game.c';emit('sv_gentity_production.inc',server,['sharedEntity_t *SV_GentityNum(']);t=server.read_text();parts=[]
 for name in ['G_COD1_DOBJ_QUERY','G_COD1_DOBJ_FREE','G_COD1_SPATIAL_POINT_TRACE']:
  i=t.index('\tcase '+name+':');j=t.index('\n\tcase ',i+1);parts.append(t[i:j]);pins.append({'source':w.pin(server),'case':name,'normalized_body_sha256':hashlib.sha256(t[i:j].encode()).hexdigest()})
 (d/'dispatch_production.inc').write_text('\n'.join(parts)+'\n')
 cc=Path(shutil.which('cl'));ld=Path(shutil.which('link'));ref=json.loads(w.REFERENCE.read_text());w.require(w.sha(cc)==ref['compiler']['sha256']and w.sha(ld)==ref['linker']['sha256'],'Accepted exact tools')
 lib=next(Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file())
 sources=[e/'frame_pair_game.c',e/'frame_pair_engine.c'];objs=[d/'game.obj',d/'engine.obj']
 flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DCOD1_GSC_TEST_WIP=1','/DCOD1_GSC_R216_GAMEPLAY_WIP=1','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS',*['/I'+str(o/q)for q in ['src/game','src/game/gsc_host','src/server','src/qcommon']],'/I'+str(d)]+(['/fsanitize=address','/Zi']if a.asan else['/GL'])
 flags+=['/DC1_PAIR_ENTITY_ROUTING=1']if a.entity else[]
 commands=[[str(cc),*flags,str(source),'/Fo:'+str(obj),'/sourceDependencies',str(d/'dependencies')]for source,obj in zip(sources,objs)]
 commands+=[[str(ld),'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO',*map(str,objs),str(lib),'/OUT:'+str(d/'pair.exe'),'/OPT:REF',*(['/DEBUG']if a.asan else['/LTCG'])],[str(d/'pair.exe')]]
 report={'status':'running','source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':w.actual_src_tree(),'sources':[w.pin(q)for q in sources],'runner':w.pin(__file__),'actual_functions':pins,'compiler':w.pin(cc),'linker':w.pin(ld),'commands':commands,'steps':[],'actual_factory_VM_pool_pose_traps':True,'real_module_loader':False,'terminal_CM_authored':True,'full_GAME':False,'ASan':a.asan,'entry_route':'actual_G_RunFrameEntity'if a.entity else'legacy_bulk'}
 try:
  if a.asan:shutil.copy2(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  for k,cmd in enumerate(commands):
   step=w.measure(cmd,d,'step-'+str(k),w.windows_api(),180);report['steps'].append(step);w.require(step['exit_code']==0 and not step['timed_out'],'Compile/link/pair probe')
  out=Path(report['steps'][-1]['stdout']).read_text();m=re.fullmatch(r'FRAME_PAIR_RESULT cases=(\d+) actual_vm_calls=(\d+) actual_engine_pose_and_point_wrappers=1 authored_loader_map_CM=1 passed\s*',out);w.require(m and int(m[1])==15 and int(m[2])==16,'Finite paired execution result')
  w.require(not Path(report['steps'][-1]['stderr']).read_bytes(),'No unexpected output/ASan')
  w.require(all('C4013'not in Path(q['stdout']).read_text(errors='replace')for q in report['steps'][:2]),'No missing prototypes')
  deps=[json.loads(q.read_text(encoding='utf-8-sig'))for q in(d/'dependencies').glob('*.json')];w.require(len(deps)==2,'Two actual dependency records')
  report.update(status='passed',cases=int(m[1]),actual_vm_calls=int(m[2]),output=out,binary=w.pin(d/'pair.exe'),dependencies=deps,inputs=[w.pin(q)for q in sorted({i for dep in deps for i in dep['Data']['Includes']})]);w.require(w.actual_src_tree()==report['production_src_tree'],'Production source unchanged');print(out,end='')
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
