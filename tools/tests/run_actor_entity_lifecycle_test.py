"""Pre-ready public entity lifecycle over provenance-verified complete GAME IR."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil

import run_actor_storage_closure_test as base
from run_native_game_runtime import measure,windows_api,require_x86,git_output,git_bytes

ROOT=base.ROOT
SOURCE=ROOT/'tools/tests/actor_entity_lifecycle_test.c'
REUSED=ROOT/'build/native-game-runtime/iteration-0031/final'
SRC='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'


def sha(path):return base.sha(path)
def require(ok,message):return base.require(ok,message)
def save(path,value):return base.save(path,value)
def digest(value):return base.digest(value)


def parent_inputs(directory,asan,check_current_sources=True):
    d=Path(directory).resolve();v=base.verify_inputs(d,check_current_sources=False);m=v['manifest'];i=m['identity']
    require(type(asan)is bool and i['asan']is asan and i['production_src_tree']==SRC,'Reused actual GAME configuration/tree')
    if check_current_sources:
        require(git_output('rev-parse','HEAD:src')==SRC and not git_output('diff','--name-only','HEAD','--','src')and not git_output('ls-files','--others','--exclude-standard','--','src'),'Current production differs from reused GAME tree')
        for r in i['sources']:require(sha(ROOT/r['path'])==r['sha256'],'Frozen E0033 source/recipe changed')
        for r in v['compiler_inputs']:
            if r.get('source_path'):require(sha(ROOT/r['source_path'])==r['source_sha256']==r['sha256'],'Current captured GAME/compat source changed')
    return v


def commands(d,parent,asan):
    old=parent['manifest']['identity'];recipe=json.loads((ROOT/'tools/windows-x86.json').read_text())['game'];cl=old['compiler']['path'];link=old['linker']['path']
    flags=[f for f in recipe['compile'][1]['flags']if f not in('/GL','/c')]
    flags=['/I'+str(ROOT/f[2:])if f.startswith('/I')else f for f in flags]
    if asan:flags+=['/fsanitize=address','/Zi']
    main=[cl,*flags,'/c','/I'+str(d),str(SOURCE),'/Fo:'+str(d/'actor_entity_lifecycle_test.obj'),'/sourceDependencies',str(d/'dependencies-main')]
    objects={r['source']:r['path']for r in old['objects']};flags=[]
    for f in recipe['link']:
        if f=='/DLL'or(asan and f=='/LTCG'):continue
        if f=='/SUBSYSTEM:WINDOWS':f='/SUBSYSTEM:CONSOLE'
        if f=='@objects':flags.extend(objects[s]for s in recipe['objects']);continue
        if f.startswith('/DEF:'):f='/DEF:'+str(ROOT/f[5:])
        if f=='winmm.lib':f=old['explicit_library']['path']
        flags.append(f)
    linked=[link,*flags,str(d/'actor_entity_lifecycle_test.obj'),'/OUT:'+str(d/'actor-entity-lifecycle.exe'),'/MAP:'+str(d/'actor-entity-lifecycle.map')]
    if asan:linked+=['/DEBUG','/INCREMENTAL:NO']
    return main,linked


def capture_main(d):
    records=[];inventory={}
    for path in sorted((d/'dependencies-main').glob('*.json')):
        data=json.loads(path.read_text(encoding='utf-8-sig'));source=Path(data['Data']['Source']).resolve();require(source==SOURCE,'Actual new main Source')
        rows=[]
        for p in(source,*[Path(q).resolve()for q in data['Data']['Includes']]):
            r={'path':str(p),'sha256':sha(p)}
            if p==d/'actor_entity_lifecycle_build.h':r['derived_build_id_header']=True
            elif p.is_relative_to(ROOT):r['source_path']=str(p.relative_to(ROOT))
            inventory[str(p)]=r;rows.append(r)
        records.append({'path':str(path),'sha256':sha(path),'data':data,'compiler_inputs':rows})
    require(len(records)==1,'Exactly one freshly compiled lifecycle main')
    return {'dependencies':records,'compiler_inputs':list(inventory.values())}


def build(directory,asan=False,report=None):
    d=Path(directory).resolve();parent_dir=REUSED/('asan'if asan else'plain');parent=parent_inputs(parent_dir,asan)
    steps=report.setdefault('steps',[])if report is not None else[];api=windows_api();(d/'dependencies-main').mkdir()
    main,link=commands(d,parent,asan);old=parent['manifest']['identity']
    identity={'schema':1,'asan':asan,'configuration':'asan'if asan else'plain','source_head':git_output('rev-parse','HEAD'),'production_src_tree':git_output('rev-parse','HEAD:src'),'production_changed':False,'performance_claim':False,'fresh_game_compilations':0,'reused_game_objects':60,'fresh_main_compilations':1,
              'parent_directory':str(parent_dir),'parent_manifest_sha256':parent['manifest_sha256'],'parent_build_id':parent['manifest']['build_id'],'parent_source_head':old['source_head'],'parent_source_tree':old['production_src_tree'],'parent_scope':'E0033 actual60 GAME object/capture provenance reused unchanged; old E0033 main object/binary is not linked or executed',
              'sources':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}for p in(SOURCE,Path(__file__),Path(base.__file__),ROOT/'tools/tests/actor_storage_closure_test.c',ROOT/'tools/windows-x86.json',ROOT/'tools/windows-headers.json',ROOT/'src/game/game.def')],
              'main_command':main,'link_command':link,'compiler':old['compiler'],'linker':old['linker'],'explicit_library':old['explicit_library'],'library_search_context':os.environ.get('LIB','').split(';'),'implicit_library_scope':old['implicit_library_scope'],
              'bootstrap_cut':['level.gentities=g_entities','level.clients=g_clients','level.num_entities=MAX_CLIENTS'],'bootstrap_scope':'one initial cold GAME-owned prefix fixture, not ENGINE initialization; no subsequent raw table reset/count rewrite',
              'scope':'actual pre-ready map/entity allocation identity only; strict two-import ENGINE adapter with empty server spatial/worldsector domain; no BSP59 map profile/ready admission, actor construction, Generic/animation/VM/full-game initialization'}
    m={'identity':identity,'build_id':digest(identity)};header=d/'actor_entity_lifecycle_build.h';header.write_text(base.header_text(identity,m['build_id']),encoding='utf-8',newline='\n');save(d/'actor-entity-lifecycle-manifest.json',m)
    step=measure(main,d,'compile-main',api);step['phase']='compile-main';steps.append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Lifecycle main compile failed')
    capture=capture_main(d)
    step=measure(link,d,'link',api);step['phase']='link';steps.append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Actual60 GAME/new main link failed')
    exe=d/'actor-entity-lifecycle.exe';require_x86(exe);m.update(main_capture=capture,main_object={'path':str(d/'actor_entity_lifecycle_test.obj'),'sha256':sha(d/'actor_entity_lifecycle_test.obj')},binary={'path':str(exe),'sha256':sha(exe),'bytes':exe.stat().st_size},link_map={'path':str(d/'actor-entity-lifecycle.map'),'sha256':sha(d/'actor-entity-lifecycle.map')});save(d/'actor-entity-lifecycle-manifest.json',m)
    return {'manifest':m,'steps':steps}


def verify_inputs(directory,check_current_sources=True):
    d=Path(directory).resolve();path=d/'actor-entity-lifecycle-manifest.json';m=json.loads(path.read_text());i=m['identity'];require(digest(i)==m['build_id']and type(i['schema'])is int and i['schema']==1 and type(i['asan'])is bool and i['configuration']==('asan'if i['asan']else'plain')and i['production_changed']is False and i['performance_claim']is False,'Lifecycle manifest identity/configuration')
    parent=parent_inputs(i['parent_directory'],i['asan'],check_current_sources)
    require(parent['manifest_sha256']==i['parent_manifest_sha256']and parent['manifest']['build_id']==i['parent_build_id']and parent['manifest']['identity']['source_head']==i['parent_source_head']and parent['manifest']['identity']['production_src_tree']==i['parent_source_tree']==i['production_src_tree']==SRC,'Immutable reused GAME bridge')
    require(all(type(i[k])is int for k in('fresh_game_compilations','reused_game_objects','fresh_main_compilations'))and i['fresh_game_compilations']==0 and i['reused_game_objects']==60 and i['fresh_main_compilations']==1,'Actual reused/fresh compilation scope')
    if check_current_sources:
        require(git_output('rev-parse','HEAD')==i['source_head'],'Source HEAD changed during lifecycle proof')
        for r in i['sources']:require(sha(ROOT/r['path'])==r['sha256'],'Lifecycle source changed')
    main,link=commands(d,parent,i['asan']);require(i['main_command']==main and i['link_command']==link,'Actual new-main/complete-object link command')
    require((d/'actor_entity_lifecycle_build.h').read_text()==base.header_text(i,m['build_id']),'Compiled lifecycle identity header')
    require(sha(i['compiler']['path'])==i['compiler']['sha256']and sha(i['linker']['path'])==i['linker']['sha256']and sha(i['explicit_library']['path'])==i['explicit_library']['sha256'],'Actual compiler/linker/winmm bytes')
    require(capture_main(d)==m['main_capture'],'Actual new-main compiler inputs/dependency readback')
    for r in(m['main_object'],m['binary'],m['link_map']):require(sha(r['path'])==r['sha256'],'Lifecycle object/linked output changed')
    text=Path(m['link_map']['path']).read_text();owners={}
    for name in('G_Cod1EntityMapBegin','G_Cod1EntityMapReady','G_Cod1EntityMapEnd','G_Cod1EntityBorn','G_Cod1EntityCapture','G_Cod1EntitySameAllocation','G_Cod1EntityFree','G_Cod1ActorReserve','G_Spawn','G_FreeEntity','G_InitGentity','dllEntry'):
        lines=[l for l in text.splitlines()if re.match(r'^\s*[0-9A-Fa-f]+:[0-9A-Fa-f]+\s+_'+re.escape(name)+r'\s',l)];owner='g_syscalls.obj'if name=='dllEntry'else'g_utils.obj'if name in('G_Spawn','G_FreeEntity','G_InitGentity')else'g_cod1_entity_host.obj'
        require(len(lines)==1 and owner in lines[0],'Actual public lifecycle symbol/object owner: '+name);owners[name]=lines[0]
    return {'manifest':m,'manifest_sha256':sha(path),'parent_manifest_sha256':parent['manifest_sha256'],'reused_game_objects':parent['manifest']['identity']['objects'],'reused_game_groups':parent['manifest']['identity']['groups'],'fresh_main_capture':m['main_capture'],'symbol_owners':owners}


def one(text,prefix):return base.one(text,prefix)


def validate_output(text,manifest):
    i=manifest['identity'];source=one(text,'LIFECYCLE_SOURCE ');abi=one(text,'LIFECYCLE_ABI ');result=one(text,'LIFECYCLE_RESULT ')
    expected={'schema':1,'build_id':manifest['build_id'],'configuration':i['configuration'],'source_head':i['source_head'],'production_src_tree':i['production_src_tree']};require(source==expected and all(type(source[k])is type(v)for k,v in expected.items()),'Typed lifecycle source/configuration')
    expected_abi={'entity_bytes':3128,'client_bytes':2248,'ref_bytes':16,'lease_bytes':40,'max_clients':128,'max_entities':1024}
    require(abi==expected_abi and all(type(v)is int for v in abi.values()),'Actual source-pinned cross-TU lifecycle ABI')
    expected={'schema':1,'cases':18,'map_epochs':3,'spawns':5,'frees':7,'locates':2,'unlinks':7,'game_prefix_assignments':3,'prefix_applied_once':True,'private_actor_generic_writes':False,'map_profile_ready':False,'actor_reserved':False,'warm_animation_executed':False,'game_init_called':False,'vm_main_called':False,'dll_entry_called':True,'all_test_entities_freed':True,'engine_empty_spatial_domain':True,'production_changed':False,'performance_claim':False};require(result==expected and all(type(result[k])is type(v)for k,v in expected.items()),'Typed finite lifecycle scope/counts')
    names=['inactive_capture','map_begin_prefix','pre_ready_refusal','first_spawn','second_spawn','actor_admission_refusal','copied_ref_refusals','actual_free','same_slot_reuse','stale_free_refusal','unlink_replacement_protected','replacement_normal_free','unlink_map_end_protected','inactive_physical_cleanup','second_epoch_begin','second_epoch_spawn','second_epoch_cleanup','third_epoch_cleanup']
    table=[(False,0,0,0,0,0),(False,1,0,128,0,0),(False,1,0,128,0,0),(True,1,1,129,1,0),(True,1,1,130,2,0),(True,1,1,130,2,0),(True,1,1,130,2,0),(False,1,1,130,2,1),(True,1,2,130,2,1),(True,1,2,130,2,1),(True,1,2,130,2,3),(False,1,2,130,2,4),(False,0,2,130,2,5),(False,0,0,130,2,6),(False,2,0,130,2,6),(True,2,1,130,2,6),(False,0,0,130,2,7),(False,0,0,130,2,7)]
    cases=[json.loads(l[len('LIFECYCLE_CASE '):])for l in text.splitlines()if l.startswith('LIFECYCLE_CASE ')];require(len(cases)==18,'Finite lifecycle case count')
    for n,(c,row)in enumerate(zip(cases,table)):
        expected={'case':n,'name':names[n],**dict(zip(('owner_current','epoch','generation','entity_count','locates','unlinks'),row))};require(c==expected and all(type(c[k])is type(v)for k,v in expected.items()),'Typed lifecycle order/identity/callback trace')
    require(len(text.splitlines())==21,'Unexpected lifecycle output')
    return {'source':source,'abi':abi,'result':result,'cases':cases}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');p.add_argument('--repeats',type=int,default=1);p.add_argument('--build-only',action='store_true');a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link'):p.error('Use MSVC x86 environment')
    if not 1<=a.repeats<=16:p.error('--repeats must be1..16')
    d=a.build_dir.resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or d==REUSED or d.is_relative_to(REUSED):p.error('Protected output')
    if d.exists()and(not d.is_dir()or any(d.iterdir())):p.error('Build directory must be new or empty')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'results':[]}
    try:
        built=build(d,a.asan,report);checked=verify_inputs(d);report['inputs']=checked
        if not a.build_only:
            api=windows_api();exe=d/'actor-entity-lifecycle.exe'
            for repeat in range(1,a.repeats+1):
                step=measure([str(exe)],d,f'functional-{repeat}',api);step.update(phase='functional',round=repeat);report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Actual entity lifecycle child failed')
                parsed=validate_output(Path(step['stdout']).read_text(),checked['manifest'])
                if report['results']:require(parsed==report['results'][0]['validation'],'Fresh lifecycle child differs')
                report['results'].append({'round':repeat,'validation':parsed})
        require(verify_inputs(d)==checked,'Lifecycle inputs changed during proof');report['status']='passed'
    except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));raise
    finally:save(d/'report.json',report)
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
