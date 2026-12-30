"""Record the run branch's descendant selection and exercise normal setup."""
import runpy
import sys
import types

import runanim_sources as cold

ROOT=cold.ROOT
DOCS=cold.DOCS
LOCO=cold.HOST+"g_cod1_actor_locomotion_resources.inc"
KERNEL="src/qcommon/cod1_actor_generic_flagged14.h"


def all_sources():
    files=cold.all_sources()

    def update(name,old,new):
        text=files.get(name)
        if text is None:
            text=(ROOT/name).read_text(encoding="utf-8")
        assert text.count(old)==1,(name,old[:120],text.count(old))
        files[name]=text.replace(old,new)

    update(cold.GENERIC,'return trap_Cvar_VariableIntegerValue("g_cod1DiagRunanim")==1;',
        'int mode=trap_Cvar_VariableIntegerValue("g_cod1DiagRunanim");return mode==1||mode==2?mode:0;')
    update(cold.SESSION,
        r'''        if(G_Cod1DiagRunanimEnabled()&&
           !gsc_module_compile(s->program,"diag/runanim",probe,why,sizeof(why)))''',
        r'''        static const char prepared[] =
            "#using_animtree(\"generic_human\"); "
            "probe(){ wait 0.05; "
            "self setanim(%combatrun_forward_1, 1, 0.20, 1); "
            "self setanim(%combatrun_forward, 1, 0.20, 1); "
            "self setflaggedanimknoball(\"runanim\", %combatrun, %body, 1, 0.20, 1); "
            "self waittill(\"runanim\", payload); return payload; }";
        const int runanimMode=G_Cod1DiagRunanimEnabled();
        if(runanimMode&&
           !gsc_module_compile(s->program,"diag/runanim",runanimMode==2?prepared:probe,why,sizeof(why)))''')
    update(cold.ANIM,
        r'''    if(kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL&&q.animation[0].ordinal==164&&q.now_ms==7000&&
       !strcmp(q.notify,"runanim")&&find_module(r->program,"diag/runanim")>=0&&l.task&&l.task->depth){''',
        r'''    if(q.now_ms==7000&&find_module(r->program,"diag/runanim")>=0&&l.task&&l.task->depth&&
       ((kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL&&q.animation[0].ordinal==164&&!strcmp(q.notify,"runanim"))||
        (kind==GSC_ACTOR_ANIMATION_SET&&(q.animation[0].ordinal==165||q.animation[0].ordinal==166)))){''')
    update(cold.ANIM,'        fprintf(stderr,"[E0329 VM] slot=%u',
        '        fprintf(stderr,"[E0329 %s] slot=%u')
    update(cold.ANIM,'          q.entity.slot,q.entity.generation,(unsigned long long)l.serial,q.now_ms,r237_bucket(r),',
        '          kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL?"VM":"DIRECTION",q.entity.slot,q.entity.generation,(unsigned long long)l.serial,q.now_ms,r237_bucket(r),')
    update(KERNEL,'   if(!flags[p].descendant)goto done;',
        r'''   if(!flags[p].descendant){
    if(target==164&&root==5&&token==165&&G_Cod1DiagRunanimEnabled())
     G_Printf("[E0329 NO_DESCENDANT] ordinal=%u root=%u token=%u\n",target,root,token);
    goto done;
   }''')
    update(KERNEL,
        '#include "cod1_actor_generic_metadata14.h"',
        '#include "cod1_actor_generic_metadata14.h"\nint G_Cod1DiagRunanimEnabled(void);')
    update(LOCO,
        '  ok=C1AGFL14_Select(cod1GenericDefinitions,r->nodes,r->notify->flags,&cod1GenericTopology,cod1LocoResources.metadata,n,stop,token,f[0],f[1],f[2],cmd.restart);',
        r'''  unsigned prior=ActorDiagRunanimCommand(q)?C1AGFL14_Descendant(&cod1GenericTopology,r->nodes,n):0;
  ok=C1AGFL14_Select(cod1GenericDefinitions,r->nodes,r->notify->flags,&cod1GenericTopology,cod1LocoResources.metadata,n,stop,token,f[0],f[1],f[2],cmd.restart);
  if(ActorDiagRunanimCommand(q))
   G_Printf("[E0329 KERNEL] slot=%u host=%d prior_leaf=%u staged_leaf=%u result=%d\n",
     r->lease.entity.slot,q->now_ms,prior,r->notify->flags[n].descendant,ok);''')
    update(cold.EVENT,
        r'''        if(owner&&!strcmp(event,"runanim")&&task->depth>0){
            const Func *fn=r->program->funcs+task->frames[0].fn;
            if(!strcmp(r->program->modules[fn->module],"diag/runanim")){
                fprintf(stderr,"[E0329 WAKE] slot=%u birth=%u task=%llu logical=%d frame=%llu\n",
                  owner->slot,owner->generation,(unsigned long long)task->serial,r->now_ms,
                  (unsigned long long)r->r237_frame_generation);
                fflush(stderr);
            }
        }''',
        r'''        if(owner&&!strcmp(event,"runanim")&&find_module(r->program,"diag/runanim")>=0){
            fprintf(stderr,"[E0329 WAKE] slot=%u birth=%u task=%llu logical=%d frame=%llu\n",
              owner->slot,owner->generation,(unsigned long long)task->serial,r->now_ms,
              (unsigned long long)r->r237_frame_generation);
            fflush(stderr);
        }''')
    return files


if __name__=="__main__":
    selected=all_sources()
    if sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
