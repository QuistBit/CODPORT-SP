"""Fresh complete GAME-object storage-membership proof, without ENGINE or VM init."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil

from run_native_game_runtime import measure,windows_api,require_x86,git_output,git_bytes

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'tools/tests/actor_storage_closure_test.c'
RECIPE=ROOT/'tools/windows-x86.json'
HEADERS=ROOT/'tools/windows-headers.json'


def sha(path):
    with Path(path).open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()


def require(ok,message):
    if not ok:raise ValueError(message)


def save(path,value):Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8',newline='\n')


def capture_dependencies(directory,dependency_directory,inputs,header_map,label,expected_sources):
    """Capture actual bytes now: later recipe groups overwrite compatibility headers."""
    snapshots=directory/'captured'/label;records=[];inventory={};seen=set()
    for path in sorted(dependency_directory.glob('*.json')):
        data=json.loads(path.read_text(encoding='utf-8-sig'));source=Path(data['Data']['Source']).resolve();seen.add(source)
        rows=[]
        for p in(source,*[Path(q).resolve()for q in data['Data']['Includes']]):
            key=str(p).casefold()
            if key not in inventory:
                row={'path':str(p),'sha256':sha(p)}
                if p.is_relative_to(inputs):
                    relative=p.relative_to(inputs);original=ROOT/header_map.get(relative.as_posix(),relative.as_posix())
                    require(original.is_file()and sha(original)==row['sha256'],'Copied/compat compiler input differs: '+str(p))
                    captured=snapshots/relative;captured.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,captured)
                    row.update(captured_path=str(captured),source_path=str(original.relative_to(ROOT)),source_sha256=sha(original))
                elif p==directory/'actor_storage_build.h':
                    row['derived_build_id_header']=True
                elif p.is_relative_to(ROOT):
                    row.update(source_path=str(p.relative_to(ROOT)),source_sha256=row['sha256'])
                inventory[key]=row
            rows.append(inventory[key])
        records.append({'path':str(path),'sha256':sha(path),'data':data,'compiler_inputs':rows})
    require(seen=={Path(p).resolve()for p in expected_sources},'Missing/foreign actual compiler Source list: '+label)
    return {'label':label,'dependencies':records,'compiler_inputs':list(inventory.values())}


def activate(inputs,active,wanted):
    for relative in sorted(set(active)|set(wanted)):
        previous=active.get(relative,relative);revision=wanted.get(relative,relative)
        if revision!=previous:shutil.copy2(ROOT/revision,inputs/relative)


def commands(d,asan,recipe,cl,link,winmm):
    inputs=d/'inputs';objects=d/'objects';groups=[]
    for index,g in enumerate(recipe['compile']):
        flags=[]
        for f in g['flags']:
            if asan and f=='/GL':continue
            flags.append('/I'+str(inputs/f[2:])if f.startswith('/I')else f)
        if asan:flags+=['/fsanitize=address','/Zi']
        groups.append([str(cl),*flags,'/MP2','/sourceDependencies',str(objects/f'dependencies-{index}'),*[str(inputs/s)for s in g['sources']]])
    flags=[f for f in recipe['compile'][1]['flags']if f not in('/GL','/c')]
    flags=['/I'+str(inputs/f[2:])if f.startswith('/I')else f for f in flags]
    if asan:flags+=['/fsanitize=address','/Zi']
    main=[str(cl),*flags,'/c','/I'+str(d),str(SOURCE),'/Fo:'+str(objects/'actor_storage_closure_test.obj'),'/sourceDependencies',str(objects/'dependencies-main')]
    flags=[]
    for f in recipe['link']:
        if f=='/DLL'or(asan and f=='/LTCG'):continue
        if f=='/SUBSYSTEM:WINDOWS':f='/SUBSYSTEM:CONSOLE'
        if f=='@objects':flags.extend(str(objects/(Path(s).stem+'.obj'))for s in recipe['objects']);continue
        if f.startswith('/DEF:'):f='/DEF:'+str(ROOT/f[5:])
        if f=='winmm.lib':f=str(winmm)
        flags.append(f)
    linked=[str(link),*flags,str(objects/'actor_storage_closure_test.obj'),'/OUT:'+str(d/'actor-storage-closure.exe'),'/MAP:'+str(d/'actor-storage-closure.map')]
    if asan:linked+=['/DEBUG','/INCREMENTAL:NO']
    return groups,main,linked


def build(directory,asan=False,report=None):
    d=Path(directory).resolve();require(type(asan)is bool,'Typed ASan flag')
    source_head=git_output('rev-parse','HEAD');source_tree=git_output('rev-parse','HEAD:src');source_diff=hashlib.sha256(git_bytes('diff','--binary','HEAD','--','src')).hexdigest()
    require(source_diff==hashlib.sha256(b'').hexdigest()and not git_output('ls-files','--others','--exclude-standard','--','src'),'Clean unchanged production required before copying')
    recipe=json.loads(RECIPE.read_text())['game'];sets=json.loads(HEADERS.read_text());inputs=d/'inputs';objects=d/'objects';objects.mkdir();shutil.copytree(ROOT/'src',inputs/'src');(inputs/'main/ui').mkdir(parents=True);shutil.copy2(ROOT/'main/ui/menudef.h',inputs/'main/ui/menudef.h')
    require(len(recipe['objects'])==60 and len(set(recipe['objects']))==60,'Expected complete60 GAME objects')
    require(sum(len(g['sources'])for g in recipe['compile'])==60 and len(recipe['compile'])==3,'Expected actual GAME groups')
    cl=Path(shutil.which('cl'));link=Path(shutil.which('link'));api=windows_api();steps=report.setdefault('steps',[])if report is not None else[];groups=[];active={};object_rows=[]
    search=os.environ.get('LIB','').split(';');winmm=next((Path(p)/'winmm.lib'for p in search if(Path(p)/'winmm.lib').is_file()),None);require(winmm is not None,'Cannot resolve explicit winmm.lib')
    group_commands,main_command,link_command=commands(d,asan,recipe,cl,link,winmm)
    for index,group in enumerate(recipe['compile']):
        wanted=sets[group['headers']]if group.get('headers')else{};activate(inputs,active,wanted);active=dict(wanted)
        dep=objects/f'dependencies-{index}';dep.mkdir()
        sources=[inputs/s for s in group['sources']];command=group_commands[index]
        step=measure(command,objects,f'compile-game-{index}',api);step.update(phase='compile-game',group=index);steps.append(step)
        require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'GAME compile failed: '+str(index))
        captured=capture_dependencies(d,dep,inputs,wanted,f'game-{index}',sources)
        emitted=[]
        for relative in group['sources']:
            obj=objects/(Path(relative).stem+'.obj');require(obj.is_file(),'Missing fresh GAME object');row={'source':relative,'source_sha256':sha(inputs/relative),'path':str(obj),'sha256':sha(obj),'bytes':obj.stat().st_size,'group':index};emitted.append(row);object_rows.append(row)
        groups.append({'index':index,'header_set':group.get('headers'),'active_headers':wanted,'command':command,'capture':captured,'objects':emitted})
        print(f'Compiled actual GAME group{index}: {len(sources)} sources; inputs captured before header transition',flush=True)
    require({r['source']for r in object_rows}==set(recipe['objects'])and len({r['path']for r in object_rows})==60,'Fresh object/source inventory')
    activate(inputs,active,{});main_dep=objects/'dependencies-main';main_dep.mkdir()
    main_obj=objects/'actor_storage_closure_test.obj';exe=d/'actor-storage-closure.exe'
    identity={'schema':1,'configuration':'asan'if asan else'plain','asan':asan,'source_head':source_head,'production_src_tree':source_tree,'production_diff_sha256':source_diff,'production_changed':False,'performance_claim':False,'object_count':60,'groups':groups,'objects':object_rows,'main_command':main_command,'link_command':link_command,
              'compiler':{'path':str(cl),'sha256':sha(cl)},'linker':{'path':str(link),'sha256':sha(link)},'explicit_library':{'path':str(winmm),'sha256':sha(winmm),'bytes':winmm.stat().st_size},'library_search_context':search,'implicit_library_scope':'Default CRT dependencies follow actual compiler/linker and recorded LIB context; their bytes are not individually claimed pinned.','sources':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}for p in(SOURCE,Path(__file__),RECIPE,HEADERS,ROOT/'src/game/game.def',ROOT/'main/ui/menudef.h')],
              'scope':'complete actual GAME60 objects, original recipe/header contexts; inactive actual storage-membership root, no VM/dllEntry/map/resources/actor initialization, no warm actor cost/fullGAME/headless equivalence','recipe_changes':['console subsystem; retain original exports; append testmain/map output','main uses default headers and no /GL']+(['all GAME /GL and link /LTCG removed; ASan added']if asan else[])}
    build_id=digest(identity);header=d/'actor_storage_build.h';header.write_text(header_text(identity,build_id),encoding='utf-8',newline='\n')
    manifest={'identity':identity,'build_id':build_id}
    save(d/'actor-storage-manifest.json',manifest)
    step=measure(main_command,objects,'compile-main',api);step['phase']='compile-main';steps.append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Test main compile failed')
    main_capture=capture_dependencies(d,main_dep,inputs,{},'main',[SOURCE])
    step=measure(link_command,objects,'link',api);step['phase']='link';steps.append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Standalone complete GAME link failed')
    require_x86(exe);manifest.update(main_capture=main_capture,main_object={'path':str(main_obj),'sha256':sha(main_obj)},binary={'path':str(exe),'sha256':sha(exe),'bytes':exe.stat().st_size},link_map={'path':str(d/'actor-storage-closure.map'),'sha256':sha(d/'actor-storage-closure.map')})
    save(d/'actor-storage-manifest.json',manifest)
    return {'manifest':manifest,'steps':steps}


def header_text(identity,build_id):
    return f'#define STORAGE_BUILD_ID "{build_id}"\n#define STORAGE_CONFIGURATION "{identity["configuration"]}"\n#define STORAGE_HEAD "{identity["source_head"]}"\n#define STORAGE_SRC_TREE "{identity["production_src_tree"]}"\n'


def verify_inputs(directory,check_current_sources=True):
    d=Path(directory).resolve();path=d/'actor-storage-manifest.json';m=json.loads(path.read_text());i=m['identity']
    require(digest(i)==m['build_id']and i['schema']==1 and type(i['asan'])is bool and i['configuration']==('asan'if i['asan']else'plain')and i['production_changed']is False and i['performance_claim']is False,'Storage identity/configuration')
    require(i['object_count']==60 and len(i['objects'])==60 and len(i['groups'])==3,'Actual complete GAME inventory')
    require((d/'actor_storage_build.h').read_text()==header_text(i,m['build_id']),'Compiled main build identity')
    require(sha(i['compiler']['path'])==i['compiler']['sha256']and sha(i['linker']['path'])==i['linker']['sha256'],'Compiler/linker changed')
    if check_current_sources:
        require(git_output('rev-parse','HEAD')==i['source_head']and git_output('rev-parse','HEAD:src')==i['production_src_tree'],'Source HEAD/tree changed during proof')
        require(hashlib.sha256(git_bytes('diff','--binary','HEAD','--','src')).hexdigest()==i['production_diff_sha256']==hashlib.sha256(b'').hexdigest()and not git_output('ls-files','--others','--exclude-standard','--','src'),'Production changes during proof')
    for r in i['sources']:
        if check_current_sources:require(sha(ROOT/r['path'])==r['sha256'],'Storage source/recipe changed')
    recipe=json.loads(RECIPE.read_text())['game'];sets=json.loads(HEADERS.read_text());all_inputs={};dep_records=[]
    library=i['explicit_library'];require(sha(library['path'])==library['sha256']and Path(library['path']).stat().st_size==library['bytes'],'Explicit winmm library bytes changed')
    expected_groups,expected_main,expected_link=commands(d,i['asan'],recipe,Path(i['compiler']['path']),Path(i['linker']['path']),Path(library['path']))
    require([g['command']for g in i['groups']]==expected_groups and i['main_command']==expected_main and i['link_command']==expected_link,'Full compile/main/link commands differ from actual recipe and declared changes')
    require([g['active_headers']for g in i['groups']]==[sets['609A'],{},sets['713A']],'Actual compile-group header recipe')
    for g in i['groups']:
        require(g['header_set']==recipe['compile'][g['index']].get('headers')and{r['source']for r in g['objects']}==set(recipe['compile'][g['index']]['sources']),'Actual source group recipe')
        require(('/GL'in g['command'])is not i['asan']and('/fsanitize=address'in g['command'])is i['asan'],'Actual GAME configuration flags')
    require([g['index']for g in i['groups']]==[0,1,2]and i['objects']==[r for g in i['groups']for r in g['objects']]and{r['source']for r in i['objects']}==set(recipe['objects'])and len({r['path']for r in i['objects']})==60,'Flat/group object bijection')
    captures=[(g['capture'],g['active_headers'],[d/'inputs'/s for s in recipe['compile'][g['index']]['sources']])for g in i['groups']]+[(m['main_capture'],{},[SOURCE])]
    for capture,header_map,expected_sources in captures:
        inventory={r['path']:r for r in capture['compiler_inputs']}
        require(len(inventory)==len(capture['compiler_inputs']),'Duplicate captured compiler input')
        observed_sources=[str(Path(dep['data']['Data']['Source']).resolve())for dep in capture['dependencies']]
        require(sorted(observed_sources)==sorted(str(p.resolve())for p in expected_sources),'Exact compiler Data.Source multiset')
        for r in capture['compiler_inputs']:
            actual=Path(r.get('captured_path',r['path']));require(sha(actual)==r['sha256'],'Captured actual compiler bytes changed')
            original=Path(r['path'])
            if original.is_relative_to(d/'inputs'):
                relative=original.relative_to(d/'inputs');provider=header_map.get(relative.as_posix(),relative.as_posix())
                require(Path(r['source_path'])==Path(provider)and Path(r['captured_path'])==d/'captured'/capture['label']/relative,'Actual compatibility header/source provider mapping')
            if check_current_sources and r.get('source_path'):require(sha(ROOT/r['source_path'])==r['source_sha256']==r['sha256'],'Actual copied/compat source changed')
            all_inputs[(capture['label'],r['path'])]=r
        for dep in capture['dependencies']:
            require(sha(dep['path'])==dep['sha256']and json.loads(Path(dep['path']).read_text(encoding='utf-8-sig'))==dep['data'],'Actual sourceDependencies changed')
            expected=[dep['data']['Data']['Source'],*dep['data']['Data']['Includes']]
            require([str(Path(p).resolve())for p in expected]==[r['path']for r in dep['compiler_inputs']],'Dependency input order/list differs')
            require(all(r==inventory[r['path']]for r in dep['compiler_inputs']),'Per-TU dependency rows differ from captured inventory')
            dep_records.append(dep)
        if capture['label']!='main':
            group=next(g for g in i['groups']if g['capture']['label']==capture['label'])
            for r in group['objects']:
                require(r['group']==group['index']and Path(r['path'])==d/'objects'/(Path(r['source']).stem+'.obj')and r['source_sha256']==inventory[str((d/'inputs'/r['source']).resolve())]['sha256'],'Fresh object/source/context binding')
    for r in i['objects']+[m['main_object']]:require(sha(r['path'])==r['sha256'],'Fresh compiled object changed')
    for r in(m['binary'],m['link_map']):require(sha(r['path'])==r['sha256'],'Linked actual GAME artifact changed')
    roots=[line for line in Path(m['link_map']['path']).read_text().splitlines()if re.match(r'^\s*[0-9A-Fa-f]+:[0-9A-Fa-f]+\s+_G_Cod1EntityStorageProtected\s',line)]
    require(len(roots)==1 and'g_cod1_entity_host.obj'in roots[0],'Actual root link-map object owner missing')
    require('/GL'not in i['main_command']and'/SUBSYSTEM:CONSOLE'in i['link_command']and'/DLL'not in i['link_command']and'/DEF:'+str(ROOT/'src/game/game.def')in i['link_command']and('/LTCG'in i['link_command'])is not i['asan'],'Actual console link/default-main boundary')
    return {'manifest':m,'manifest_sha256':sha(path),'compiler_inputs':list(all_inputs.values()),'dependencies':dep_records,'root_symbol_map_line':roots[0]}


def one(text,prefix):
    rows=[json.loads(line[len(prefix):])for line in text.splitlines()if line.startswith(prefix)]
    require(len(rows)==1 and type(rows[0])is dict,'Missing/duplicate '+prefix);return rows[0]


def validate_output(text,manifest):
    i=manifest['identity'];source=one(text,'STORAGE_SOURCE ');abi=one(text,'STORAGE_ABI ');result=one(text,'STORAGE_RESULT ')
    expected={'schema':1,'build_id':manifest['build_id'],'configuration':i['configuration'],'source_head':i['source_head'],'production_src_tree':i['production_src_tree']}
    require(source==expected and all(type(source[k])is type(v)for k,v in expected.items()),'Storage typed source/configuration receipt')
    targets=['entity_host','entity_access','entity_control','actor_thread','script_thread','grenade_player','gametype']
    expected_abi={'pointer_bytes':4,'entity_host':24,'entity_access':20,'entity_control':16,'actor_thread':8,'script_thread':8,'grenade_player':8,'gametype':272,'goal_host':8}
    require(abi==expected_abi and all(type(v)is int for v in abi.values()),'Actual source-derived MSVC x86 API ABI receipt')
    expected={'schema':1,'cases':47,'positive':35,'negative':12,'targets':7,'inactive_profile_unchanged':True,'target_extents_unchanged':True,'goal_host_extent_unchanged':True,'external_buffers_unchanged':True,'game_init_called':False,'vm_main_called':False,'dll_entry_called':False,'inactive_profile_only':True,'production_changed':False,'performance_claim':False}
    require(result==expected and all(type(result[k])is type(v)for k,v in expected.items()),'Storage finite/result scope')
    cases=[json.loads(l[len('STORAGE_CASE '):])for l in text.splitlines()if l.startswith('STORAGE_CASE ')]
    require(len(cases)==47,'Storage finite case count')
    expected_cases=[]
    for target in targets:
        for kind,n,protected in(('full',abi[target],True),('first',1,True),('last',1,True),('right_cross',2,True),('left_cross',2,True),('size_zero',0,False)):
            expected_cases.append({'case':len(expected_cases),'target':target,'kind':kind,'bytes':n,'protected':protected})
    for target in('external_stack','external_heap','external_static','null'):expected_cases.append({'case':len(expected_cases),'target':target,'kind':'size_zero'if target=='null'else'disjoint','bytes':0 if target=='null'else 64,'protected':False})
    expected_cases.append({'case':46,'target':'goal_host','kind':'upstream_only','bytes':abi['goal_host'],'protected':False})
    require(cases==expected_cases and all(type(c)is dict and set(c)==set(e)and all(type(c[k])is type(v)for k,v in e.items())for c,e in zip(cases,expected_cases)),'Storage strict ordered membership cases')
    require(len(text.splitlines())==50,'Unexpected storage protocol output')
    return {'source':source,'abi':abi,'result':result,'cases':cases}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');p.add_argument('--repeats',type=int,default=1);p.add_argument('--build-only',action='store_true');a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link'):p.error('Use MSVC x86 environment')
    if not 1<=a.repeats<=16:p.error('--repeats must be1..16')
    d=a.build_dir.resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git'):p.error('Protected output')
    if d.exists()and(not d.is_dir()or any(d.iterdir())):p.error('Build directory must be new or empty')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'results':[]}
    try:
        require(not git_output('diff','--name-only','HEAD','--','src'),'Production must be unchanged')
        built=build(d,a.asan,report);report['steps']=built['steps'];checked=verify_inputs(d);report['inputs']=checked
        if not a.build_only:
            api=windows_api();exe=d/'actor-storage-closure.exe'
            for repeat in range(1,a.repeats+1):
                step=measure([str(exe)],d,f'functional-{repeat}',api);step.update(phase='functional',round=repeat);report['steps'].append(step)
                require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Storage functional failure')
                parsed=validate_output(Path(step['stdout']).read_text(),checked['manifest'])
                if report['results']:require(parsed==report['results'][0]['validation'],'Fresh-child receipt mismatch')
                report['results'].append({'round':repeat,'validation':parsed})
        require(verify_inputs(d)==checked,'Storage inputs changed during proof');report['status']='passed'
    except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));raise
    finally:save(d/'report.json',report)
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
