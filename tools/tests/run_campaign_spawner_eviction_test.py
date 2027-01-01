"""Verify the single post-copy retirement in the actual GSC spawn expression."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_fixture.h"

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int readvec(void*u,const GscEntityRef*e,float p[3],char*err,size_t n){abort();return 0;}

enum { OK, OMIT_NOTIFICATION, KEEP_OWNER, DENY };
static GscRuntime *vm;
static const GscActorSpawnRequest *request;
static const GscEntityFieldInheritance *window;
static GscEntityRef source={47,15,2}, victim={47,20,7}, dest={47,21,3};
static int fault,live,deletes,deaths,entries,commits,events;
static int same(const GscEntityRef *a,const GscEntityRef *b){
    return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
static int alive(void *u,const GscEntityRef *e){
    return same(e,&source)||same(e,&dest)||(live&&same(e,&victim));
}
static int lookup(void*u,const char*name,const char*key,GscEntityRef*out,int*found,char*err,size_t cap){
    assert(!strcmp(key,"targetname")&&(!strcmp(name,"source")||!strcmp(name,"victim")));
    *out=!strcmp(name,"source")?source:victim;
    *found=alive(NULL,out);return 1;
}
static int record(void*u,const GscEntityRef*e,const float p[3],char*err,size_t cap){
    assert(!fault&&!live&&p[1]==0&&p[2]==0);
    if(p[0]==1){assert(same(e,&dest)&&!entries&&!commits);entries++;}
    else if(p[0]==2){assert(same(e,&dest)&&entries==1&&commits==1);events|=1;}
    else {assert(p[0]==3&&same(e,&source)&&commits==1&&!(events&2));events|=2;}
    return 1;
}
static int fog(void*u,const GscFogEvent*v){abort();return 0;}
static int ordinary(void*u,const GscEntityRef*e,int now,char*err,size_t n,int(*cur)(void*),void*c){
    abort();return 0;
}
static int erase(void*u,const GscDeleteTransactionRequest *q,const GscDeleteTransactionServices *api,
                 char *error,size_t cap){
    assert(same(&q->entity,&victim)&&live&&q->now_ms==100&&!deletes);
    ++deletes;
    assert(api->current(api->context));
    assert(!gsc_actor_spawn_retire(vm,request,window,&victim,100));
    if(fault==DENY)return 0;
    if(fault!=OMIT_NOTIFICATION){
        assert(api->notify_death(api->context,error,cap));
        ++deaths;
    }
    assert(api->current(api->context)&&!events&&!commits&&!entries);
    if(fault!=KEEP_OWNER)live=0;
    return 1;
}

static int projections(void*u,const GscEntityFieldInheritance *q){
    return same(&source,&q->source)&&same(&dest,&q->destination);
}
static int before(void*u,const GscEntityFieldInheritance *q,char *e,size_t n){
    assert(!gsc_actor_spawn_retire(vm,request,q,&victim,100)&&!deletes);
    return projections(u,q);
}
static int current(const GscEntityRef*e,uint64_t serial){return same(e,&dest)&&serial==85;}
static int prepare(void *u,const GscEntityFieldInheritance *q,GscEntityExecutionCertificate *out,
                   char *e,size_t n){
    GscEntityFieldInheritance copy=*q;
    GscEntityRef foreign=victim;
    GscEntityRef reused=victim;
    GscActorSpawnRequest other=*request;
    int ok;
    foreign.epoch++;other.spawner.generation++;
    assert(gsc_actor_spawn_unissued_current(vm,request,100,1));
    ++reused.generation;
    assert(gsc_actor_spawn_level_ref(vm,request,&victim,100)==1);
    assert(gsc_actor_spawn_level_ref(vm,request,&reused,100)==0);
    assert(gsc_actor_spawn_level_ref(vm,request,&foreign,100)==-1);
    assert(gsc_actor_spawn_level_ref(vm,request,&source,100)==-1);
    assert(gsc_actor_spawn_level_ref(vm,&other,&victim,100)==-1);
    assert(gsc_actor_spawn_level_ref(vm,request,&victim,150)==-1);
    assert(gsc_actor_spawn_level_ref(vm,request,NULL,100)==-1);
    assert(!gsc_actor_spawn_retire(vm,request,&copy,&victim,100));
    assert(!gsc_actor_spawn_retire(vm,request,q,&source,100));
    assert(!gsc_actor_spawn_retire(vm,request,q,&dest,100));
    assert(!gsc_actor_spawn_retire(vm,request,q,&foreign,100));
    assert(!gsc_actor_spawn_retire(vm,&other,q,&victim,100));
    assert(!gsc_actor_spawn_retire(vm,request,q,&victim,150));
    assert(!deletes);
    window=q;
    ok=gsc_actor_spawn_retire(vm,request,q,&victim,100);
    window=NULL;
    assert(!gsc_actor_spawn_retire(vm,request,q,&victim,100));
    if(!ok)return 0;
    assert(!fault&&!live&&deletes==1&&deaths==1&&!events&&!commits);
    out->owner=dest;out->serial=85;out->current=current;return 1;
}
static int spawn(void *u,const GscActorSpawnRequest *r,GscActorSpawnTicket *ticket,
                 int *created,char *error,size_t cap){
    GscProjectedEntityEntryHost h={{NULL,projections,prepare},before};
    GscProjectedEntityEntryRun run;
    GscInheritedEntityEntry q={0};
    int ok;
    assert(same(&source,&r->spawner)&&!request);
    q.inheritance.source=source;q.inheritance.destination=q.entry.entity=dest;
    strcpy(q.entry.module,"maps/room");strcpy(q.entry.function,"born");
    assert(!gsc_actor_spawn_retire(vm,r,&q.inheritance,&victim,100));
    request=r;
    assert(gsc_actor_spawn_level_ref(vm,r,&victim,100)==-1);
    ok=gsc_execute_projected_spawn_entry(vm,&q,&h,&run,error,cap);
    request=NULL;
    assert(gsc_actor_spawn_level_ref(vm,r,&victim,100)==-1);
    assert(!gsc_actor_spawn_retire(vm,r,&q.inheritance,&victim,100));
    if(!ok)return 0;
    assert(run.projected&&run.inherited.stage==GSC_INHERITED_ENTRY_ENTERED&&entries==1);
    ticket->spawner=source;ticket->actor=dest;ticket->operation=137;
    *created=1;return 1;
}
static int finish(void*u,const GscActorSpawnTicket*t,int published,char*err,size_t n){
    assert(!fault&&!live&&published&&t->operation==137&&entries==1&&!commits&&!events);
    ++commits;return 1;
}
static void check(int ok,const char *s){
    if(!ok){fprintf(stderr,"unexpected refusal %s / %s\n",s,vm?gsc_runtime_error(vm):"");abort();}
}
static void trial(int stack,int mode){
    GscEntityHost entities={NULL,lookup,record,alive};
    GscEntityAccessHost access={0};
    GscEntityControlHost controls={0};
    GscActorSpawnHost spawns={NULL,spawn,finish};
    GscEntityDeleteHost del={NULL,ordinary};
    GscDeleteTransactionHost tx={NULL,erase};
    GscProgram*g=gsc_program_create_with_structs();
    char err[512]={0};
    int ok;
    live=1;fault=mode;events=commits=entries=deletes=deaths=0;
    access.getorigin=access.getangles=readvec;access.setangles=record;
    controls.setorigin=record;
    assert(g&&gsc_program_select_endon(g)&&gsc_program_select_entity_operations(g));
    assert(gsc_program_select_delete_transactions(g));
    check(gsc_module_compile(g,"maps/room",
        "main(){ s=getent(\"source\",\"targetname\"); a=getent(\"victim\",\"targetname\");"
        " level.officer=a; thread observe(a,s); thread cancel(a,s); wait 0.1;"
        " b=s dospawn(); b setorigin((2,0,0)); }"
        "observe(a,s){ a waittill(\"death\"); s setorigin((3,0,0)); }"
        "cancel(a,s){ a endon(\"death\"); wait 0.5; s setorigin((9,0,0)); }"
        "born(){ self setorigin((1,0,0)); }",err,sizeof(err))&&
        gsc_program_link_with_structs(g,"maps/room",err,sizeof(err)),err);
    vm=gsc_runtime_new_with_structs(g,fog,NULL,&entities,&access,&controls,
        NULL,NULL,&spawns,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,err,sizeof(err));
    check(vm!=NULL,err);
    assert(gsc_runtime_select_endon(vm)&&gsc_runtime_select_entity_operations(vm,&del));
    assert(gsc_runtime_select_delete_transactions(vm,&tx));
    if(stack)check(gsc_runtime_select_stack_vm(vm,err,sizeof(err)),err);
    check(gsc_start(vm),err);
    assert(!deletes);
    ok=gsc_advance(vm,100);
    if(!fault){
        check(ok&&gsc_advance(vm,200)&&gsc_advance(vm,600),err);
        assert(deletes==1&&deaths==1&&events==3&&commits==1&&!live);
    }else{
        assert(!ok&&gsc_runtime_error(vm)[0]&&deletes==1&&!events&&!commits&&!entries);
        assert(deaths==(mode==KEEP_OWNER));
    }
    gsc_runtime_free(vm);vm=NULL;gsc_program_free(g);
}
int main(void){
    int mode,stack;
    for(stack=0;stack<2;++stack)for(mode=OK;mode<=DENY;++mode)trial(stack,mode);
    puts("PASS spawned Actor retirement, one-shot scope, transaction failures, death wait and endon, Results and Stack");
    return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "retire.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "retire.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "retire.exe"], cwd=path, check=True)

if __name__ == "__main__":
    main()
