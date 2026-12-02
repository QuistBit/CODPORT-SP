"""Build an optional Stage 5 x86 VM profiler from a frozen stock GAME and route host.

Run in the x86 Native Tools prompt. Only gsc_fixture.obj is replaced; compile
and link flags and per-group historical headers come from the stock build.
The public route driver supplies CODPORT_STAGE5_PROFILE (an empty/new CSV).
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
UNIT='src/game/cod1_gsc/gsc_fixture.c'
GROUPS={
    'RUN':'run_task_stack',
    'CALL':'stack_call stack_global_value stack_method_values',
    'NATIVE':'invoke_builtin_statement hud_method_invoke',
    'EVENT':'stack_event_values stack_deliver_event',
    'GC':'array_collect_at_boundary',
    'COW':'r238_array_cow_commit',
    'INTERN':'stack_string_intern stack_string_release',
    'FRAME':'push_frame_core frame_release',
    'LOCAL':'stack_local_slot stack_assign_cell frame_local_read frame_local_store',
    'VALUE':'stack_value_read stack_value_pack stack_value_copy',
    'PHASE':'r237_frame_phase_slice53',
}

def once(text,needle,replacement):
    if text.count(needle)!=1:raise ValueError(f'expected one site: {needle[:65]}')
    return text.replace(needle,replacement)

def instrument(root):
    folder=root/'src/game/cod1_gsc'
    groups={name:k for k,names in GROUPS.items() for name in names.split()}
    hit={}
    signature=re.compile(r'^(static\s+)?(int|uint32_t|void)\s+('+'|'.join(groups)+r')\s*\(([^;{}]*)\)\s*\{',re.M)
    def wrap(m):
        prefix,typ,name,params=m.groups()
        simple=re.sub(r'/\*.*?\*/','',params,flags=re.S)
        args=[]
        for decl in re.split(r',(?![^()]*\))',simple):
            ptr=re.search(r'\(\s*\*\s*(\w+)\s*\)',decl)
            args.append(ptr[1] if ptr else re.search(r'(\w+)\s*(?:\[[^\]]*\])?\s*$',decl)[1])
        body='p5body_'+name
        call=f'{body}({",".join(args)})'
        hit[name]=hit.get(name,0)+1
        fast=f'{{{call};return;}}' if typ=='void' else f'return {call};'
        active=f'{call};p5leave(p5previous);' if typ=='void' else f'{typ} p5retcode={call};p5leave(p5previous);return p5retcode;'
        return (f'static {typ} {body}({params});\n{prefix or ""}{typ} {name}({params}){{ '
                f'if(!P5Current){fast} P5Scope p5previous=p5enter(P5_{groups[name]});{active}' +
                f'}}\nstatic {typ} {body}({params}){{')
    for path in folder.iterdir():
        if path.suffix not in ('.c','.h','.inc'):continue
        initial=path.read_bytes().decode('latin1');text=initial
        if path.name=='gsc_fixture.c':
            text=once(text,'#include <string.h>','#include <string.h>\n#include "stage5_profile.inc"')
        if path.name=='gsc_stack_host.inc':
            # Number only actual runtime call bodies. The descriptor lookup
            # and adapter work stay in CALL. Refusal paths remain untouched.
            pos=text.index('static int stack_global_value(')
            native=re.compile(r'\breturn (?!rfail\b)(\w+\([^;{}]*\));')
            def actual(m):
                call=m[1]
                return ('{ if(!P5Current)return '+call+'; P5Scope s=p5enter(P5_NATIVE); '
                        'int v='+call+';p5leave(s);return v; }')
            text=text[:pos]+native.sub(actual,text[pos:])
        if path.name=='gsc_stack_exec.inc':
            text=once(text,'op = SB_OP(word);','op = SB_OP(word);\n        if(P5Current){P5Current->ops++;'
                      'P5Current->reads+=op==SB_LOCAL;P5Current->writes+=op==SB_SET_LOCAL;}')
            anchor='    for (n = 0; n < actuals; ++n)\n        stack_value_read(s->strings, &s->values[first + actuals - 1 - n], &argv[n]);'
            text=once(text,anchor,'    {P5Scope s5;int on=P5Current!=NULL;if(on)s5=p5enter(P5_ADAPT);\n'+anchor+'\n    if(on)p5leave(s5);}')
        if path.name=='gsc_vm_r237_frame_buckets.inc':
            anchor='*out_generation=r->r237_frame_generation;return 1;'
            memory='''*out_generation=r->r237_frame_generation;
 p5begin((unsigned)*out_generation,host_now);
 if(P5Current){
  int n,k;for(n=0;n<r->task_count;n++){Task *t=task_at(r,n);
   int depth=t->retired_depth>t->depth?t->retired_depth:t->depth;
   if(t->stack)P5Current->operand_bytes+=(unsigned)(t->stack->capacity*sizeof(*t->stack->values));
   for(k=0;k<depth;k++){Frame *f=t->frames+k;P5Current->compact_bytes+=(unsigned)stack_local_frame_bytes(f);
    if(f->classic)P5Current->classic_bytes+=(unsigned)sizeof(*f->classic);}
  }
  P5Current->distinct=r->stack_strings.live;
  P5Current->atom_bytes=r->stack_strings.capacity*(sizeof(*r->stack_strings.atoms)+sizeof(*r->stack_strings.buckets));
 }
 return 1;'''
            text=once(text,anchor,memory)
        text=signature.sub(wrap,text)
        if text!=initial:path.write_bytes(text.encode('latin1'))
    if hit!={n:1 for n in groups}:raise ValueError(f'wrong or missing wrapper: {hit}')
    shutil.copyfile(HERE/'stage5_profile.inc',folder/'stage5_profile.inc')

def args(path):
    return [s.replace('"','') for s in re.findall(r'(?:[^"\s]+|"[^"]*")+',path.read_text(encoding='utf-16'))]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def invoke(tool,options,out,label):
    rsp=out/(label+'.rsp')
    rsp.write_text(subprocess.list2cmdline(options),encoding='utf-16')
    with (out/(label+'.log')).open('wb') as log:
        subprocess.run([tool,'@'+str(rsp)],cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True)

def build(repo,stock,host,out):
    out.mkdir(parents=True,exist_ok=False);src=out/'sources'
    includes=stock/'obj/inputs';obj=stock/'obj/game'
    target=json.loads((repo/'tools/windows-x86.json').read_bytes())['game']['compile']
    idx,group=next((i,g) for i,g in enumerate(target) if UNIT in g['sources'])
    headers=json.loads((repo/'tools/windows-headers.json').read_bytes())
    overrides=headers.get(group.get('headers'),{})
    keys=set().union(*map(set,headers.values()))
    deps=json.loads((obj/'dependencies/gsc_fixture.c.json').read_text(encoding='utf-8-sig'))['Data']['Includes']
    for inc in [*deps,str(includes/UNIT)]:
        path=Path(inc)
        if not path.is_relative_to(includes):continue
        rel=path.relative_to(includes).as_posix()
        source=repo/overrides.get(rel,rel) if rel in keys else path
        dest=src/rel;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(source,dest)
    instrument(src)
    flags=args(obj/f'compile-{idx}.rsp')
    flags=flags[:flags.index('/sourceDependencies')]
    invoke('cl',flags+['/Fo'+str(out/'gsc_fixture.obj'),str(src/UNIT)],out,'compile')
    private=out/'input';private.mkdir()
    for name in ('WolfSP.exe','cgamex86.dll','uix86.dll'):shutil.copyfile(host/'input'/name,private/name)
    shutil.copytree(host/'training-r57-accept',out/'training-r57-accept')
    state=out/'training-r57-accept/state'
    links=[s for s in args(obj/'link.rsp') if not s.lower().startswith(('/out:','/pdb:','/implib:','/map:'))]
    original=str(obj/'gsc_fixture.obj')
    if links.count(original)!=1:raise ValueError('stock link does not contain the expected GAME object')
    links[links.index(original)]=str(out/'gsc_fixture.obj')
    invoke('link',links+['/OUT:'+str(private/'qagamex86.dll'),'/MAP:'+str(state/'game.map'),'/IMPLIB:'+str(out/'game.lib')],out,'link')
    maptext=(state/'game.map').read_text()
    addr=int(re.search(r'^\s*\S+\s+_g_clients\s+([0-9a-f]+)',maptext,re.I|re.M)[1],16)
    base=int(re.search(r'Preferred load address is (\w+)',maptext)[1],16)
    data=json.loads((state/'state.json').read_bytes());data['base']=addr-base
    (state/'state.json').write_text(json.dumps(data))
    receipt=json.loads((host/'receipt.json').read_bytes())
    receipt['modules']={p.name:sha(p) for p in private.iterdir()}
    receipt['profile']={'replacement':UNIT,'stock_obj':sha(obj/'gsc_fixture.obj'),
                        'diagnostic_obj':sha(out/'gsc_fixture.obj'),'sampling':'generation % 8 == 0',
                        'scope_groups':GROUPS,'profiler_source':sha(HERE/'stage5_profile.inc'),
                        'generator':sha(Path(__file__)),'stock_game':sha(stock/'bin/qagamex86.dll')}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('frozen_source','stock_build','host','output'):parser.add_argument(key,type=Path)
    a=parser.parse_args();build(*(p.resolve() for p in vars(a).values()))
