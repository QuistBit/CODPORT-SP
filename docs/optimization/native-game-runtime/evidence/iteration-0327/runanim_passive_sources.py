"""Observe ordinary runanim with no diagnostic VM task or actor setup."""
import runpy
import sys
import types

import runanim_child_sources as prepared

ROOT=prepared.ROOT
DOCS=prepared.DOCS
base=prepared.cold


def all_sources():
    files=prepared.all_sources()
    for path in (base.SESSION,base.SESSION_ENTRY,base.NATIVE):
        del files[path]

    def update(name,old,new):
        text=files[name]
        assert text.count(old)==1,(name,old[:120],text.count(old))
        files[name]=text.replace(old,new)

    update(base.GENERIC,
        'int mode=trap_Cvar_VariableIntegerValue("g_cod1DiagRunanim");return mode==1||mode==2?mode:0;',
        'return trap_Cvar_VariableIntegerValue("g_cod1DiagRunanim")==3;')
    for name in (base.ANIM,base.EVENT):
        update(name,'find_module(r->program,"diag/runanim")>=0','G_Cod1DiagRunanimEnabled()')
        files[name]='int G_Cod1DiagRunanimEnabled(void);\n'+files[name]
    frame=files[base.FRAME]
    a=frame.index("static int ActorLocomotionReady(uint64_t);\nstatic int ActorDiagRunanimReady")
    b=frame.index("static void ActorDiagRunanimClock(",a)
    files[base.FRAME]=frame[:a]+frame[b:]
    update(base.FRAME,'if(c->now==d->host||f->count){','if(c->now==d->host||c->now-d->host==50||f->count){')
    return files


if __name__=="__main__":
    selected=all_sources()
    if sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
