"""Prepare one private GAME with a single crossing clock for all marked subsystems."""
import argparse
import collections
import json
from pathlib import Path
import re
import runpy
import shutil
import sys

HERE=Path(__file__).resolve().parent
ANCHOR='src/game/cod1_gsc/gsc_fixture.c'
# A MAIN nested in the prefix belongs to MAIN. The previous path is restored
# upon return, even if the same named path is entered recursively.
CONTROLLER_MAIN = {
    'gsc_session_locomotion_main', 'gsc_runtime_locomotion_main',
    'gsc_session_initial_stop_main', 'gsc_runtime_initial_stop_main', 'r243_replace_main'
}
CONTROLLER_PREFIX = {'gsc_session_r243_controller_prefix','gsc_runtime_r243_controller_prefix'}
def required(s,a,b):
    if s.count(a)!=1:raise ValueError(a[:64])
    return s.replace(a,b)

def signatures(repo,source):
    audit=runpy.run_path(str(repo/'tools/tests/prepare_actor_audit.py'))
    stages=audit['scopes_for'](source)
    groups={n:{'dobj_tags':'DOBJ','notes':'NOTES','ownership':'OWNER','natives':'NATIVE_BODY'}.get(k,k.upper())
            for k,v in stages.items() for n in v.split() if k not in ('vm','natives')}
    vm=runpy.run_path(str(repo/'tools/tests/actor_owner_observer/stage5_profile.py'))
    for key,names in vm['GROUPS'].items():
        for n in names.split():groups[n]='NATIVE_BODY' if key=='NATIVE' else key
    groups.update({s:'DOBJ' for s in ('C1DObjPlanBone','C1DObjBuildBones','C1DObjWorldTag','C1DObjBonesReset','C1AST14_SampleBones')})
    groups.update({'GscTestTurretFrame':'OTHER','G_OpenFrame':'ROOT','G_RunFrameSlice':'ROOT'})
    groups['session_script_roots_cache_current']='ROOT_CACHE'
    groups['gsc_runtime_r243_controller_storage_separate']='GUARD'
    for n in CONTROLLER_MAIN|CONTROLLER_PREFIX:
        groups.setdefault(n,'FLOW')
    names='|'.join(sorted(groups,key=len,reverse=True))
    sig=re.compile(r'^(?P<scope>(?:static\s+)?(?:C1AR14_NOINLINE\s+)?)'
                   r'(?P<typ>int|void|uint32_t|unsigned|qboolean|C1ActorXAnim\s*\*)\s*(?P<name>'+names+r')'
                   r'\s*\((?P<params>[^;{}]*?)\)\s*\{',re.M)
    return audit,vm,groups,sig

def patch(folder,unit,groups,sig,seen):
    def wrap(m):
        prefix,typ,name,params=m['scope'],m['typ'],m['name'],m['params']
        args=[]
        for decl in re.split(r',(?![^()]*\))',re.sub(r'/\*.*?\*/','',params,flags=re.S)):
            if not decl.strip() or decl.strip()=='void':continue
            ptr=re.search(r'\(\s*\*\s*(\w+)\s*\)',decl)
            args.append(ptr[1] if ptr else re.search(r'(\w+)\s*(?:\[[^\]]*\])*\s*$',decl)[1])
        category=groups[name];flags='0';label='NULL';desc='-1';body='NULL'
        seen[name].add(unit)
        if name=='GscTestTurretFrame':flags='S6_ACTOR'
        if name=='run_task_stack':flags='S6_VM'
        if name=='stack_call':flags='S6_REQUEST';label='(e?e->name:i->name)'
        if name in ('invoke_builtin_statement','hud_method_invoke'):
            flags='S6_NATIVE';desc='id' if name.startswith('invoke') else 'method';body='"'+name+'"'
        impl='s6body_'+name
        call=f'{impl}({",".join(args)})'
        if category=='ROOT':code=f'S6RootBegin(levelTime);int s6ret={call};S6RootEnd();return s6ret;'
        else:
            fast=f'{{{call};return;}}' if typ=='void' else f'return {call};'
            slow=f'{call};S6Leave(s6saved);' if typ=='void' else f'{typ} s6ret={call};S6Leave(s6saved);return s6ret;'
            code=f'if(!S6Active){fast} S6Scope s6saved=S6Enter(S6_{category},{flags},{label},{desc},{body});{slow}'
        if name in CONTROLLER_MAIN|CONTROLLER_PREFIX:
            path='S6_PATH_MAIN' if name in CONTROLLER_MAIN else 'S6_PATH_PREFIX'
            enter=f'int oldpath=S6ControllerPath;if(S6ControllerPath!=S6_PATH_MAIN)S6ControllerPath={path};'
            # This marker identifies the caller of the storage guard. It owns
            # no self time or QPC event of its own unless already in the audit.
            if category=='FLOW':
                code=f'if(!S6Active)return {call};{enter}{typ} s6pathret={call};S6ControllerPath=oldpath;return s6pathret;'
            else:
                code=required(code,'S6Scope s6saved=',enter+'S6Scope s6saved=')
                code=required(code,'S6Leave(s6saved);','S6Leave(s6saved);S6ControllerPath=oldpath;')
        return f'static {typ} {impl}({params});\n{prefix}{typ} {name}({params}){{{code}}}\nstatic {typ} {impl}({params}){{'
    for path in (folder/'src').rglob('*'):
        if path.suffix not in ('.c','.inc','.h'):continue
        s=path.read_bytes().decode('latin1').replace('\r\n','\n')
        initial=s
        if path.name=='gsc_vm_r243_controller_driver.inc':
            start=s.index('int gsc_runtime_r243_controller_storage_separate(')
            end=s.index('/* Fixed selected controller prefix.',start)
            header,guard,rest=s[:start],s[start:end],s[end:]
            # Mark these three direct calls only at this entry; per-bank
            # range comparisons and the two loops remain the guard's own work.
            for fn,args,expr,category in (
                ('r243_source_private','const GscRuntime*r,const void*p,size_t n','r,p,n','CTL_SOURCE'),
                ('gsc_runtime_storage_separate','const GscRuntime*r,const void*p,size_t n','r,p,n','CTL_RUNTIME'),
                ('gsc_native_registry_storage_separate','const GscRuntime*r,const void*p,size_t n','r->native_registry,p,n','CTL_REGISTRY')):
                mark='s6guard_'+fn
                guard=required(guard,fn+'('+expr+')',mark+'(r,p,n)')
                header+=f'static int {mark}({args}){{if(!S6Active)return {fn}({expr});S6Scope s=S6Enter(S6_{category},0,NULL,-1,NULL);int ok={fn}({expr});S6Leave(s);return ok;}}\n'
            s=header+guard+rest
        if path.name=='gsc_stack_host.inc':
            before,after=s.split('static int stack_global_value(',1)
            global_body,method_body=after.split('static int stack_method_values(',1)
            # Keep the selected script name, bound descriptor and actual C
            # implementation as the three parts of the native identity.
            def bodies(text,idexpr):
                def native(m):
                    target=m.group(1);call=m.group(0)[7:-1]
                    return ('{ if(!S6Active)return '+call+';S6Scope s6n=S6Enter(S6_NATIVE_BODY,S6_NATIVE,NULL,'+
                          idexpr+',"'+target+'");int s6result='+call+';S6Leave(s6n);return s6result; }')
                return re.sub(r'\breturn (?!rfail\b)(\w+)\([^;{}]*\);',native,text)
            s=before+'static int stack_global_value('+bodies(global_body,'e->target')+'static int stack_method_values('+bodies(method_body,'id')
        if path.name=='gsc_stack_exec.inc':
            anchor='    for (n = 0; n < actuals; ++n)\n        stack_value_read(s->strings, &s->values[first + actuals - 1 - n], &argv[n]);'
            s=required(s,anchor,'    {S6Scope s6v;int s6on=S6Active;if(s6on)s6v=S6Enter(S6_ARGV,0,NULL,-1,NULL);\n'+anchor+'\nif(s6on)S6Leave(s6v);}')
        s=sig.sub(wrap,s)
        if path.name=='g_main.c':
            i=s.index('void QDECL G_Printf(');j=s.index('void QDECL G_DPrintf(',i)
            body=s[i:j];body=required(body,'va_list argptr;','S6Scope s6p;int s6on=S6Active;if(s6on)s6p=S6Enter(S6_LOG,0,NULL,-1,NULL);\nva_list argptr;')
            body=required(body,'trap_Printf( text );','trap_Printf( text );\nif(s6on)S6Leave(s6p);')
            s=s[:i]+body+s[j:]+'\n#include "s6_clock.inc"\n'
        if s!=initial:path.write_bytes(s.encode('latin1'))
    target=folder/unit
    target.write_bytes(b'#include "s6_clock.h"\n'+target.read_bytes())

def build(repo,source,stock,host,out,prepare,compile_only):
    audit,vm,groups,sig=signatures(repo,source)
    units=['src/'+p for p in audit['AUDIT_UNITS']]
    seen=collections.defaultdict(set)
    original=stock/'obj/inputs';obj=stock/'obj/game'
    target=json.loads((source/'tools/windows-x86.json').read_bytes())['game']['compile']
    hist=json.loads((source/'tools/windows-headers.json').read_bytes());keys=set().union(*map(set,hist.values()))
    if not compile_only:out.mkdir(parents=True,exist_ok=False)
    for unit in units:
        file=Path(unit).name;stem=Path(unit).stem;folder=out/stem
        idx,group=next((idx,g) for idx,g in enumerate(target) if unit in g['sources'])
        if not compile_only:
            overrides=hist.get(group.get('headers'),{})
            deps=json.loads((obj/'dependencies'/(file+'.json')).read_text(encoding='utf-8-sig'))['Data']['Includes']
            for inp in [*deps,str(original/unit)]:
                inp=Path(inp)
                if not inp.is_relative_to(original):continue
                rel=inp.relative_to(original).as_posix()
                src=source/overrides.get(rel,rel) if rel in keys else inp
                dst=folder/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
            patch(folder,unit,groups,sig,seen)
        if not prepare:
            flags=vm['args'](obj/f'compile-{idx}.rsp');flags=flags[:flags.index('/sourceDependencies')]
            vm['invoke']('cl',flags+['/I'+str(HERE),'/Fo'+str(out/(stem+'.obj')),str(folder/unit)],out,'cl-'+stem)
    if not compile_only:
        missing=set(groups)-set(seen)
        if missing:raise ValueError(f'missing marked functions {sorted(missing)}')
        (out/'scopes.json').write_text(json.dumps({k:{'category':groups[k],'units':sorted(v)} for k,v in sorted(seen.items())},indent=2))
    if prepare:return
    dst=out/'input';dst.mkdir()
    for name in ('WolfSP.exe','cgamex86.dll','uix86.dll'):shutil.copyfile(host/'input'/name,dst/name)
    shutil.copytree(host/'training-r57-accept',out/'training-r57-accept')
    state=out/'training-r57-accept/state'
    links=[s for s in vm['args'](obj/'link.rsp') if not s.lower().startswith(('/out:','/pdb:','/implib:','/map:'))]
    for unit in units:
        name=Path(unit).stem+'.obj';old=str(obj/name);assert links.count(old)==1
        links[links.index(old)]=str(out/name)
    vm['invoke']('link',links+['/OUT:'+str(dst/'qagamex86.dll'),'/MAP:'+str(state/'game.map'),'/IMPLIB:'+str(out/'game.lib')],out,'game')
    text=(state/'game.map').read_text();addr=int(re.search(r'^\s*\S+\s+_g_clients\s+([0-9a-f]+)',text,re.I|re.M)[1],16)
    base=int(re.search(r'Preferred load address is (\w+)',text)[1],16)
    record=json.loads((state/'state.json').read_bytes());record['base']=addr-base;(state/'state.json').write_text(json.dumps(record))
    receipt=json.loads((host/'receipt.json').read_bytes())
    receipt.update(modules={p.name:vm['sha'](p) for p in dst.iterdir()},deep_units=units,
                   deep_stock_game=vm['sha'](stock/'bin/qagamex86.dll'),
                   profiler_sha256={p.name:vm['sha'](p) for p in [Path(__file__),HERE/'s6_clock.inc',HERE/'s6_clock.h']})
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('repo','source','stock','host','out'):parser.add_argument(arg,type=Path)
    parser.add_argument('--prepare',action='store_true');parser.add_argument('--compile',action='store_true')
    a=parser.parse_args();build(*(getattr(a,k).resolve() for k in ('repo','source','stock','host','out')),a.prepare,a.compile)
