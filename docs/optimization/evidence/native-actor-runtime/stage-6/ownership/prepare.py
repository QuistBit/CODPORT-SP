"""Expand the original GAME diagnostic's OWNER category without adding timed callsites.

Detailed ticks retain all original scopes. Interleaved outer-only ticks retain the
existing actor root and each outermost owner, bypassing the nested probes entirely.
"""
import argparse
import json
from pathlib import Path

def required(src,old,new):
    if src.count(old)!=1:raise ValueError(old)
    return src.replace(old,new)

def generate(base,scopes,out):
    data=json.loads(scopes.read_bytes())
    data=data.get('scope_functions',data)
    sites=sorted(key for key,value in data.items() if value['category']=='OWNER')
    if not sites:raise ValueError("No existing ownership callsites")
    out.mkdir(parents=True,exist_ok=True)
    source=(base/'build.py').read_text()
    source=required(source,'    names=\'|\'.join',"""    for name,category in list(groups.items()):
        if category=='OWNER': groups[name]='SITE_'+name
    names='|'.join""")
    source=required(source,"            code=f'if(!S6Active){fast}", """            if category.startswith('SITE_'):
                skip='!S6Active || (S6Active==2 && S6CoarseOwner)'
            elif name=='GscTestTurretFrame':
                skip='!S6Active'
            else:
                skip='S6Active!=1'
            code=f'if({skip}){fast}""")
    source=source.replace("if(!S6Active)return {fn}({expr})","if(S6Active!=1)return {fn}({expr})")
    source=required(source,"'{ if(!S6Active)return '+call","'{ if(S6Active!=1)return '+call")
    source=source.replace("int s6on=S6Active;","int s6on=(S6Active==1);")
    source=required(source,"code=f'if(!S6Active)return {call};{enter}","code=f'if(S6Active!=1)return {call};{enter}")
    (out/'build.py').write_text(source)
    header=(base/'s6_clock.h').read_text()
    header=required(header,'S6_ROOT_CACHE,S6_COUNT','S6_ROOT_CACHE,'+
                    ','.join('S6_SITE_'+x for x in sites)+',S6_COUNT')
    header=required(header,'extern int S6Active;','extern int S6CoarseOwner;\nextern int S6Active;')
    (out/'s6_clock.h').write_text(header)
    clock=(base/'s6_clock.inc').read_text()
    clock=required(clock,'"session_script_roots_cache_current"}','"session_script_roots_cache_current",'+
                   ','.join('"site_'+s+'"' for s in sites)+'}')
    clock=required(clock,'int S6Active;','int S6CoarseOwner;\nint S6Active;')
    clock=required(clock,'S6Request=NULL;S6Active=1;++S6Calls;',
                   'S6Request=NULL;{int block=(now/50)/8;S6Active=1+((block^(block>>3))&1);}S6CoarseOwner=0;++S6Calls;')
    clock=required(clock,' S6Kind=kind;s.entered=',
                   ' S6CoarseOwner=S6Active==2 && kind>S6_ROOT_CACHE;\n S6Kind=kind;s.entered=')
    clock=required(clock,' S6Kind=s.kind;S6Id=s.native;',
                   ' S6CoarseOwner=S6Active==2 && s.kind>S6_ROOT_CACHE;\n S6Kind=s.kind;S6Id=s.native;')
    clock=required(clock,'if(S6ControllerPath||S6Actor','if(S6CoarseOwner||S6ControllerPath||S6Actor')
    (out/'s6_clock.inc').write_text(clock)
    (out/'site-map.json').write_text(json.dumps(sites,indent=2)+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('base','scopes','out'):ap.add_argument(name,type=Path)
    generate(**vars(ap.parse_args()))
