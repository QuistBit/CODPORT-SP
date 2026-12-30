"""Build a test-only vmMain export alias over verified actual complete GAME IR."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct

import run_actor_entity_lifecycle_test as ancestry
from run_native_game_runtime import measure,windows_api,require_x86,git_output

ROOT=ancestry.ROOT
SOURCE=ROOT/'tools/tests/actor_engine_observer.c'
FORWARD=ROOT/'tools/tests/actor_engine_observer_forwarding_test.c'
PARENT=ROOT/'build/native-game-runtime/iteration-0031/final/plain'
DEFINITION='EXPORTS\n dllEntry\n vmMain=ObserverVmMain\n'


def sha(path):return ancestry.sha(path)
def require(ok,message):return ancestry.require(ok,message)
def save(path,value):return ancestry.save(path,value)
def digest(value):return ancestry.digest(value)


def commands(d,parent,test=False):
    old=parent['manifest']['identity'];asan=old['asan'];recipe=json.loads((ROOT/'tools/windows-x86.json').read_text())['game'];flags=[f for f in recipe['compile'][1]['flags']if f not in('/GL','/c')];flags=['/I'+str(ROOT/f[2:])if f.startswith('/I')else f for f in flags]
    if asan:flags+=['/fsanitize=address','/Zi']
    obj=d/('observer-forward.obj'if test else'actor_engine_observer.obj');deps=d/('dependencies-forward'if test else'dependencies-observer')
    compile=[old['compiler']['path'],*flags,'/c','/I'+str(d),str(SOURCE),'/Fo:'+str(obj),'/sourceDependencies',str(deps)]
    if test:compile.insert(1,'/DvmMain=ObserverForwardSpy')
    objects={r['source']:r['path']for r in old['objects']};link=[]
    for f in recipe['link']:
        if asan and f=='/LTCG':continue
        if test and f=='/DLL':continue
        if test and f=='/SUBSYSTEM:WINDOWS':f='/SUBSYSTEM:CONSOLE'
        if f=='@objects':link.extend(objects[s]for s in recipe['objects']);continue
        if f.startswith('/DEF:'):f='/DEF:'+str(ROOT/'src/game/game.def')if test else'/DEF:'+str(d/'observer.def')
        if f=='winmm.lib':f=old['explicit_library']['path']
        link.append(f)
    product=d/('observer-forwarding.exe'if test else'qagamex86.dll');mapfile=d/('observer-forwarding.map'if test else'observer.map')
    linked=[old['linker']['path'],*link,str(obj)]
    if test:linked.append(str(d/'observer-forward-main.obj'))
    linked+=['/OUT:'+str(product),'/MAP:'+str(mapfile)]
    if asan:linked+=['/DEBUG','/INCREMENTAL:NO']
    return compile,linked


def capture(d,dep,source):
    records=[];rows={}
    for p in sorted(dep.glob('*.json')):
        data=json.loads(p.read_text(encoding='utf-8-sig'));require(Path(data['Data']['Source']).resolve()==source,'Observer actual compiler Source')
        values=[]
        for q in[source,*[Path(x).resolve()for x in data['Data']['Includes']]]:
            r={'path':str(q),'sha256':sha(q)};rows[str(q)]=r;values.append(r)
        records.append({'path':str(p),'sha256':sha(p),'data':data,'compiler_inputs':values})
    require(len(records)==1,'Exactly one observer compiler Source required');return {'dependencies':records,'compiler_inputs':list(rows.values())}


def exports(path):
    b=Path(path).read_bytes();pe=struct.unpack_from('<I',b,60)[0];n=struct.unpack_from('<H',b,pe+6)[0];opt=pe+24;size=struct.unpack_from('<H',b,pe+20)[0];require(struct.unpack_from('<H',b,opt)[0]==0x10b,'PE32 observer required');base=struct.unpack_from('<I',b,opt+28)[0];sections=[]
    for k in range(n):
        p=opt+size+40*k;virtual,va,raw,rp=struct.unpack_from('<4I',b,p+8);sections.append((va,max(virtual,raw),rp))
    def offset(rva):
        for va,size,rp in sections:
            if va<=rva<va+size:return rp+rva-va
        raise ValueError('Observer PE RVA outside sections')
    er=offset(struct.unpack_from('<I',b,opt+96)[0]);count=struct.unpack_from('<I',b,er+24)[0];func,names,ordinals=struct.unpack_from('<3I',b,er+28);result={}
    for k in range(count):
        no=offset(struct.unpack_from('<I',b,offset(names)+4*k)[0]);name=b[no:b.index(0,no)].decode('ascii');ordinal=struct.unpack_from('<H',b,offset(ordinals)+2*k)[0];result[name]=struct.unpack_from('<I',b,offset(func)+4*ordinal)[0]
    return {'image_base':base,'exports':result}


def build(d,report,asan=False):
    parent_dir=PARENT.parent/('asan'if asan else'plain');parent=ancestry.parent_inputs(parent_dir,asan);main,link=commands(d,parent);old=parent['manifest']['identity'];(d/'dependencies-observer').mkdir();(d/'observer.def').write_text(DEFINITION,encoding='ascii',newline='\n')
    identity={'schema':1,'asan':asan,'configuration':'asan'if asan else'plain','source_head':git_output('rev-parse','HEAD'),'production_src_tree':git_output('rev-parse','HEAD:src'),'production_changed':False,'performance_claim':False,'reused_game_objects':60,'fresh_observer_compilations':1,'parent_directory':str(parent_dir),'parent_manifest_sha256':parent['manifest_sha256'],'parent_build_id':parent['manifest']['build_id'],'parent_source_head':old['source_head'],
              'sources':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}for p in(SOURCE,Path(__file__),Path(ancestry.__file__),ROOT/'src/game/g_main.c',ROOT/'src/game/g_public.h',ROOT/'src/game/game.def')],
              'compiler':old['compiler'],'linker':old['linker'],'explicit_library':old['explicit_library'],'compile_command':main,'link_command':link,'export_definition':DEFINITION,'export_definition_sha256':hashlib.sha256(DEFINITION.encode('ascii')).hexdigest(),'export_definition_bytes':len(DEFINITION.encode('ascii')),'abi':'Win32 C/default cdecl int vmMain(int command,int arg0,int arg1,int arg2,int arg3,int arg4,int arg5,int arg6)','normal_forwarding_scope':'all eight arguments and int return unchanged; console recognition adds pure Argv read, not identical trap trace','observer_command':'ngr_observer_state','label_pattern':'[A-Za-z0-9_-]{1,32}','read_only_scope':'public lease/pool/reservation/ref/validation output extent only; no GetEye/init/Reserve/model/VM action','print_boundary':'all queries finish before <=3000B print chunks, newline only final; complete JSON assembled first'}
    m={'identity':identity,'build_id':digest(identity)};(d/'actor_engine_observer_build.h').write_text('#define OBSERVER_BUILD_ID "'+m['build_id']+'"\n',encoding='ascii',newline='\n');save(d/'actor-engine-observer-manifest.json',m)
    api=windows_api();s=measure(main,d,'compile-observer',api);s['phase']='compile-observer';report['steps'].append(s);require(s['exit_code']==0 and not Path(s['stderr']).read_bytes(),'Observer compile failed');compiled=capture(d,d/'dependencies-observer',SOURCE)
    s=measure(link,d,'link-observer',api);s['phase']='link-observer';report['steps'].append(s);require(s['exit_code']==0 and not Path(s['stderr']).read_bytes(),'Actual GAME/observer DLL link failed')
    dll=d/'qagamex86.dll';require_x86(dll);m.update(observer_capture=compiled,object={'path':str(d/'actor_engine_observer.obj'),'sha256':sha(d/'actor_engine_observer.obj')},binary={'path':str(dll),'sha256':sha(dll),'bytes':dll.stat().st_size},link_map={'path':str(d/'observer.map'),'sha256':sha(d/'observer.map')},pe=exports(dll));save(d/'actor-engine-observer-manifest.json',m);return m


def verify_inputs(directory,check_current_sources=True):
    d=Path(directory).resolve();p=d/'actor-engine-observer-manifest.json';m=json.loads(p.read_text());i=m['identity'];require(digest(i)==m['build_id']and type(i['schema'])is int and i['schema']==1 and type(i['asan'])is bool and i['configuration']==('asan'if i['asan']else'plain')and i['production_changed']is False and i['performance_claim']is False,'Observer source identity')
    require(type(i['reused_game_objects'])is int and i['reused_game_objects']==60 and type(i['fresh_observer_compilations'])is int and i['fresh_observer_compilations']==1,'Observer exact object/compiler scope')
    parent=ancestry.parent_inputs(i['parent_directory'],i['asan'],check_current_sources);require(parent['manifest_sha256']==i['parent_manifest_sha256']and parent['manifest']['build_id']==i['parent_build_id']and parent['manifest']['identity']['source_head']==i['parent_source_head']and parent['manifest']['identity']['production_src_tree']==i['production_src_tree'],'Actual reused complete GAME bridge')
    if check_current_sources:
        require(git_output('rev-parse','HEAD')==i['source_head'],'Observer source head changed')
        for r in i['sources']:require(sha(ROOT/r['path'])==r['sha256'],'Observer source changed')
    main,link=commands(d,parent);require(i['compile_command']==main and i['link_command']==link,'Observer actual command recipe');require((d/'observer.def').read_text()==i['export_definition']==DEFINITION,'Original export names/observer alias definition');require((d/'actor_engine_observer_build.h').read_text()=='#define OBSERVER_BUILD_ID "'+m['build_id']+'"\n','Compiled observer identity')
    require(sha(d/'observer.def')==i['export_definition_sha256']==hashlib.sha256(DEFINITION.encode('ascii')).hexdigest()and(d/'observer.def').stat().st_size==i['export_definition_bytes']==len(DEFINITION.encode('ascii')),'Exact raw export definition bytes')
    require(capture(d,d/'dependencies-observer',SOURCE)==m['observer_capture'],'Observer actual compiler input readback')
    for r in(m['object'],m['binary'],m['link_map']):require(sha(r['path'])==r['sha256'],'Observer compiled artifact changed')
    pe=exports(d/'qagamex86.dll');require(pe==m['pe']and set(pe['exports'])=={'dllEntry','vmMain'},'Original exact two exports')
    text=Path(m['link_map']['path']).read_text();symbols={}
    for symbol,owner in(('ObserverVmMain','actor_engine_observer.obj'),('vmMain','g_main.obj'),('dllEntry','g_syscalls.obj')):
        rows=[l for l in text.splitlines()if re.match(r'^\s*[0-9a-fA-F]+:[0-9a-fA-F]+\s+_'+symbol+r'\s',l)];require(len(rows)==1 and owner in rows[0],'Observer/original vmMain actual symbol owner');symbols[symbol]=int(rows[0].split()[2],16)-pe['image_base']
    require(pe['exports']['vmMain']==symbols['ObserverVmMain']!=symbols['vmMain']and pe['exports']['dllEntry']==symbols['dllEntry'],'PE export addresses do not bind intended wrapper/original ABI')
    return {'manifest':m,'manifest_sha256':sha(p),'reused_game_objects':parent['manifest']['identity']['objects'],'reused_game_groups':parent['manifest']['identity']['groups'],'fresh_observer_capture':m['observer_capture'],'export_symbol_rvas':symbols}


def validate_state(row,manifest=None):
    fields={'schema','label','build_id','mapname','map_epoch','map_available','collection_ready','entity_count','captured_entities','validated_entities','collect_status','lease_count','lease_current_count','lease_read_count','pool_read_status','pool_actors','pool_sentients','snapshots_unchanged','read_only_scope','actors'}
    require(type(row)is dict and set(row)==fields and type(row['schema'])is int and row['schema']==1,'Typed observer state fields');require(type(row['label'])is str and re.fullmatch('[A-Za-z0-9_-]{1,32}',row['label'])and type(row['build_id'])is str and re.fullmatch('[0-9a-f]{64}',row['build_id'])and type(row['mapname'])is str and len(row['mapname'].encode())<=63,'Observer state labels/identity')
    if manifest:require(row['build_id']==manifest['build_id'],'Observer state/DLL identity')
    for k in('map_available','collection_ready','collect_status','pool_read_status','snapshots_unchanged'):require(type(row[k])is bool,'Observer state boolean')
    for k in('map_epoch','entity_count','captured_entities','validated_entities','lease_count','lease_current_count','lease_read_count','pool_actors','pool_sentients'):require(type(row[k])is int,'Observer state integer')
    require(0<=row['map_epoch']<1<<64 and 0<=row['validated_entities']<=row['captured_entities']<=row['entity_count']<=1024 and row['snapshots_unchanged']is True and row['read_only_scope']=='public-lease-pool-snapshots'and type(row['actors'])is list,'Observer finite/read-only bounds')
    require((row['collect_status']and 0<=row['lease_count']<=32 and len(row['actors'])==row['lease_count'])or(not row['collect_status']and row['lease_count']==-1 and not row['actors']),'Reservation refusal/count scope')
    require((row['pool_read_status']and 0<=row['pool_actors']<=32 and 0<=row['pool_sentients']<=36)or(not row['pool_read_status']and row['pool_actors']==row['pool_sentients']==-1),'Pool refusal/count scope')
    if row['pool_read_status']:require(row['pool_actors']<=row['pool_sentients'],'Actor/sentient pool relationship')
    if row['collect_status']:require(row['pool_read_status']and row['lease_count']==row['pool_actors'],'Reservation/pool count equality')
    keys={'slot','generation','actor_index','lease_serial','lease_current','lease_read','alive','initialized','native_data_initialized','dobj_present','dobj_busy','dobj_models','dobj_topology','generic_present'};previous=-1
    slots=set()
    for a in row['actors']:
        require(type(a)is dict and set(a)==keys and all(type(a[k])is bool for k in('lease_current','lease_read'))and all(type(a[k])is int for k in keys-{'lease_current','lease_read'}),'Typed public actor snapshot')
        require(previous<a['actor_index']<32 and 0<=a['slot']<row['entity_count']and a['slot']not in slots and 0<a['generation']<1<<32 and 0<a['lease_serial']<1<<64 and all(a[k]in(0,1)for k in('alive','initialized','native_data_initialized'))and a['generic_present']in(-1,0,1),'Public lease/raw flag bounds');previous=a['actor_index'];slots.add(a['slot']);require(not a['lease_read']or a['lease_current'],'Read lease must be current')
        require((a['lease_read']and a['dobj_present']in(0,1)and 0<=a['dobj_busy']<1<<64 and 0<=a['dobj_models']<=8 and 0<=a['dobj_topology']<1<<64)or(not a['lease_read']and all(a[k]==-1 for k in('dobj_present','dobj_busy','dobj_models','dobj_topology'))),'Raw DObj read/refusal scope')
    require(row['lease_current_count']==sum(a['lease_current']for a in row['actors'])and row['lease_read_count']==sum(a['lease_read']for a in row['actors']),'Observer lease count reconciliation');return row


def validate_refusal(row,manifest=None):
    require(type(row)is dict and set(row)=={'schema','build_id','reason'}and type(row['schema'])is int and row['schema']==1 and type(row['build_id'])is str and re.fullmatch('[0-9a-f]{64}',row['build_id'])and row['reason']in('argc','label','reentry','state_bounds','output_capacity'),'Typed observer refusal')
    if manifest:require(row['build_id']==manifest['build_id'],'Observer refusal/DLL identity')
    return row


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link'):p.error('Use MSVC x86 environment')
    d=a.build_dir.resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or d==PARENT or d.is_relative_to(PARENT):p.error('Protected output')
    if d.exists()and(not d.is_dir()or any(d.iterdir())):p.error('New/empty build directory required')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[]}
    try:build(d,report,a.asan);report['inputs']=verify_inputs(d);report['status']='passed'
    except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));raise
    finally:save(d/'report.json',report)
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
