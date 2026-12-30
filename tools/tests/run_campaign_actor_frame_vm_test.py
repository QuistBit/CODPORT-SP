"""Differential checks against the real VM's ordinary command callbacks.

Use actual Task retirement, R243 time-root allocation, DropWeapon invocation,
R232 validation and command leases. GAME supplies controlled allocation,
map and Actor owners here. The companion Session tests exercise D3 and the
private Session selectors. COD1_VERIFY_ACTOR_FRAME applies the independent
check in a complete running campaign.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from gsc_unexpected_readers import NO_PLACED
from run_campaign_vehicle_event_test import ROOT, stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "gsc_fixture.c"
""" + NO_PLACED + r"""

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static GscRuntime v;
static GscProgram p;
static int generation,serial,enabled,allocated,reserved,external,mode,kind,effect;
static int owners,reads,maps,actors,controls,used[2],seen[2];
static unsigned compared,selected[3],reference[3];
static GscActorDropHost drop_binding;
enum { DROP,VALIDATE,ANIMATE };
enum { SAME,RETIRED,RECYCLED,ROOT_GONE,DISABLE,DIRTY,NEW_TASK,NEW_MAP,
       NEW_ALLOCATOR,NEW_ACTOR,NEW_PROGRAM,NEW_NAMESPACE,RESERVED,ALTERNATE,
       EMPTY_MAP,BROKEN_SERIAL,ACTOR_SLOT,GONE,DEPTH,FROZEN,FIRST_PC,ALIEN_FRAME,
       NEXT_GENERATION,FAULTS };
static int active(void){return 1;}
static int alien(void){++external;return 1;}
static int setting(uint64_t id){++controls;return id==3&&enabled;}
static int animation(uint64_t id){++maps;return id==5;}
static int developer_after(uint64_t id,uint64_t epoch,uint64_t session){
    return id==3&&epoch==5&&session==9;
}
static int cohort(uint64_t id){++owners;return id==13;}
static int lost_map(uint64_t id){(void)id;++external;return 0;}
static int allocation(void *u,const GscEntityRef *q){
    ++reads;
    return u==&v&&allocated&&q->epoch==5&&q->slot==4&&q->generation==generation;
}
static int foreign_allocation(void *u,const GscEntityRef *q){
    ++external;((GscEntityRef *)q)->slot++;return u==&v;
}
static int certificate(const GscEntityRef *q,uint64_t id){
    ++actors;
    return id==serial&&allocated&&q->epoch==5&&q->slot==4&&q->generation==generation;
}
static int lost_actor(const GscEntityRef *q,uint64_t id){
    ++external;v.executing_task->certificate.current=certificate;return 0;
}
int G_Cod1NativeAnimationFrame(const GscReadOnlyContext *c){return c->frame_active==active;}
int G_Cod1NativeActorReader(const GscEntityHost *h,const GscEntityRef *q,const GscReadOnlyContext *c){
    return h==&v.entities&&h->user==&v&&h->validate==allocation&&q->slot==4&&
        c->actor_current==certificate&&!reserved;
}
int gsc_session_actor_receiver_read(const GscRuntime *r,const GscReadOnlyContext *c,void *user,
    int (*validate)(void *,const GscEntityRef *),const GscEntityRef *owner){
    return r==&v&&user==&v&&validate==allocation&&G_Cod1NativeAnimationFrame(c)&&
        G_Cod1NativeActorReader(&v.entities,owner,c);
}
/* This fixture exercises neither classification nor stance. Fail on
 * accidental dispatch through either unrelated Session API. */
int gsc_session_actor_classification(const GscRuntime *r,const GscReadOnlyContext *c,
    const GscEntityFieldHost *fields,ActorQueryValidator validate,const GscEntityRef *q,const char *name){
    (void)r;(void)c;(void)fields;(void)validate;(void)q;(void)name;assert(0);return 0;
}
ActorQueryValidator gsc_session_actor_query_validation(const GscRuntime *r,
    const GscReadOnlyContext *c,void *u,ActorQueryValidator alloc,const GscEntityRef *q,
    ActorQueryValidator validate,int stance){
    (void)r;(void)c;(void)u;(void)alloc;(void)q;(void)validate;(void)stance;assert(0);return NULL;
}
static int resources(void){return animation(5)&&setting(3)&&cohort(13);}
static void alter(void *request,const GscEntityRef *input){
    Task *t=v.executing_task;
    switch(effect){
    case SAME:break;
    case RETIRED:++serial;break;
    case RECYCLED:++generation;break;
    case ROOT_GONE:v.r243_time_root->closing=1;break;
    case DISABLE:enabled=0;break;
    case DIRTY:
        if(kind==DROP)((GscActorDropRequest *)request)->name[1]^=1;
        if(kind==VALIDATE)((GscEntityRef *)input)->generation++;
        if(kind==ANIMATE)((GscActorAnimationRequest *)request)->notify[1]^=1;
        break;
    case NEW_TASK:++t->serial;break;
    case NEW_MAP:t->map_certificate.current=lost_map;break;
    case NEW_ALLOCATOR:v.entities.validate=foreign_allocation;break;
    case NEW_ACTOR:t->certificate.current=lost_actor;break;
    case NEW_PROGRAM:p.function_program_token++;break;
    case NEW_NAMESPACE:++v.animation_namespace.runtime_identity;break;
    case RESERVED:reserved=1;break;
    case ALTERNATE:t->map_certificate=v.anim_data;break;
    case EMPTY_MAP:memset(&t->map_certificate,0,sizeof(t->map_certificate));break;
    case BROKEN_SERIAL:++t->certificate.serial;break;
    case ACTOR_SLOT:t->certificate.owner.slot++;break;
    case GONE:allocated=0;break;
    case DEPTH:t->depth=0;break;
    case FROZEN:t->context_retired=1;break;
    case FIRST_PC:++t->frames[0].pc;break;
    case ALIEN_FRAME:v.readonly_context.frame_active=alien;break;
    case NEXT_GENERATION:
        if(kind==DROP)((GscActorDropRequest *)request)->entity.generation++;
        else ((GscEntityRef *)input)->generation++;
        break;
    default:assert(0);
    }
}
static int twice(void *q,const GscEntityRef *input,int (*current)(void *),void *ctx){
    int i,answer=0;
    for(i=0;i<2;++i){
        int (*frame)(void *)=NULL;
        int n,ok,admit=0;
        if(i&&kind==VALIDATE)mapValidationInput->serial=serial;
        if(i)alter(q,input);
        if(mode){
            if(kind==DROP)admit=gsc_runtime_actor_drop_reader(&v,&drop_binding,q,current,ctx,&frame);
            else admit=R232MapOrdinaryRead(&v,q,input,!i,current,ctx,&v.entities,&frame);
        }
        assert(admit==!!frame);
        if(!i)assert(!mode||admit);
        if(i&&(effect==NEW_ALLOCATOR||effect==NEW_ACTOR||effect==NEW_MAP||effect==ALIEN_FRAME||
               effect==RESERVED||effect==DIRTY||effect==FROZEN||effect==NEXT_GENERATION))assert(!admit);
        if(i&&kind!=DROP&&(effect==DEPTH||effect==FIRST_PC||effect==NEW_PROGRAM||
                          effect==ALTERNATE||effect==EMPTY_MAP))assert(!admit);
        if(!resources())return 0;
        n=actors;used[i]=admit;
        ok=admit?frame(ctx):current(ctx);
        seen[i]=actors-n;
        if(ok&&admit){
            assert(seen[i]==1);
            ++selected[kind];
            if(mode==2){assert(resources()&&current(ctx)==1);++reference[kind];}
        }
        if(!ok)return 0;
        answer++;
    }
    return answer==2;
}
static int drop_host(void *u,const GscActorDropRequest *q,char *e,size_t cap,
                     int (*current)(void *),void *ctx){
    (void)e;(void)cap;assert(u==&v&&q->entity.slot==4);
    return twice((void *)q,&q->entity,current,ctx);
}
static int run_drop(Task *t){
    Value self={0},name={0};
    self.kind=V_ENTITY;self.entity=t->certificate.owner;
    name.kind=V_STRING;strcpy(name.str,"none");
    return actor_drop_invoke(&v,&self,&name,1,16);
}
static int run_animation(Task *t){
    R232ActorAnimationLease l={0};
    GscActorAnimationRequest q={0},expected;
    GscEntityRef input=t->certificate.owner;
    MapValidationInput m={0};
    int ok;
    v.entity_method_busy=1;
    l.runtime=&v;l.task=t;l.serial=t->serial;l.instance=v.array_token;
    l.catalog=v.animation_namespace.identity;l.now=v.now_ms;l.entity=input;l.host=v.actor_animations;
    m.lease=&l;m.program=p.function_program_token;m.depth=t->depth;
    m.fn=t->frames[0].fn;m.pc=t->frames[0].pc;
    m.borrowed=&input;m.current=actor_animation_current;m.context=&l;
    if(kind==ANIMATE){
        q.entity=input;q.method=GSC_ACTOR_ANIMATION_SET;q.runtime_identity=l.instance;
        q.catalog_identity=l.catalog;q.now_ms=l.now;expected=q;
        m.borrowed=&q.entity;m.request=&q;m.expected=&expected;m.serial=serial;
    }
    mapValidationInput=&m;
    ok=twice((void *)m.request,m.borrowed,actor_animation_current,&l);
    mapValidationInput=NULL;
    v.entity_method_busy=0;assert(!l.checking);
    return ok;
}

typedef struct {int ok,status,retired,depth,foreign,phase[2];char error[512];} Outcome;
static Outcome run(int entry){
    Task *t=v.tasks;
    Outcome out={0};
    v.error[0]=0;
    memset(t,0,sizeof(*t));
    v.executing_task=t;v.task_count=1;v.started=1;
    v.r243_time_root->closing=0;
    v.state_enabled=v.entities_enabled=v.actor_drop_enabled=v.actor_animations_enabled=1;
    v.map_actor_animations_enabled=v.anim_data_enabled=v.animation_namespace_enabled=1;
    v.native_readonly_scan=1;v.array_token=17;
    v.animation_namespace.program=&p;
    v.animation_namespace.runtime_identity=v.array_token;v.animation_namespace.identity=51;
    v.anim_data.receipt=5;v.anim_data.current=animation;
    v.animation_namespace.map_certificate=v.anim_data;
    v.entities.user=v.readonly_entity_user=&v;
    v.entities.validate=v.readonly_entity_validate=allocation;
    p.animation_namespace_selected=p.developer_selected=p.map_developer_selected=1;
    p.function_program_token=83;
    p.developer.certificate.receipt=3;p.developer.certificate.current=setting;
    v.readonly_context.frame_active=active;v.readonly_context.actor_current=certificate;
    v.readonly_context.animation=v.readonly_context.developer_program=v.anim_data;
    v.readonly_context.developer=p.developer.certificate;
    v.readonly_context.developer_after_program=developer_after;
    v.readonly_context.map.receipt=13;v.readonly_context.map.current=cohort;
    v.actor_drop=drop_binding;
    generation=7;serial=19;enabled=allocated=1;reserved=external=0;
    owners=reads=maps=actors=controls=0;
    used[0]=used[1]=0;seen[0]=seen[1]=-1;
    t->serial=2;t->status=TASK_READY;t->depth=1;t->frames[0].pc=4;
    t->map_certificate=v.readonly_context.map;
    t->certificate.current=certificate;t->certificate.serial=serial;
    t->certificate.owner.epoch=5;t->certificate.owner.generation=generation;
    t->certificate.owner.slot=4;
    mode=entry;
    out.ok=kind==DROP?run_drop(t):run_animation(t);
    assert(!v.entity_method_busy&&!v.entity_certificate_busy&&!mapValidationInput);
    assert(used[0]==!!mode&&reads>0&&controls>0);
    if(effect==SAME){
        assert(out.ok&&used[1]==!!mode);
        assert(seen[0]==(kind==DROP&&!mode?3:1)&&seen[0]==seen[1]);
    }
    if(effect==RETIRED||effect==RECYCLED||effect==BROKEN_SERIAL||effect==GONE)
        assert(!out.ok&&t->status==TASK_DEAD&&t->context_retired);
    if(effect==ROOT_GONE)assert(!out.ok&&strstr(v.error,"time-root"));
    if(effect==NEW_ALLOCATOR)assert(!out.ok&&strstr(v.error,"mutated"));
    out.status=t->status;out.retired=t->context_retired;out.depth=t->depth;
    out.foreign=external;out.phase[0]=seen[0]>=0;out.phase[1]=seen[1]>=0;
    snprintf(out.error,sizeof(out.error),"%s",v.error);
    return out;
}
int main(void){
    v.program=&p;p.linked=1;
    v.r243_controller_enabled=v.r237_frame_buckets_enabled=v.advancing=v.entity_sequence_busy=1;
    assert(r243_time_root_construct(&v)&&v.r243_time_root);
    v.entity_sequence_busy=0;drop_binding=(GscActorDropHost){&v,drop_host};
    for(kind=DROP;kind<=ANIMATE;++kind){
        for(effect=SAME;effect<FAULTS;++effect){
            Outcome expected=run(0);
            for(int j=1;j<=2;++j){
                Outcome actual=run(j);
                if(memcmp(&actual,&expected,sizeof(actual))){
                    fprintf(stderr,"mismatch kind=%d case=%d mode=%d ok=%d/%d retired=%d/%d error=%s/%s\n",
                        kind,effect,j,expected.ok,actual.ok,expected.retired,actual.retired,expected.error,actual.error);
                    return 1;
                }
                ++compared;
            }
        }
        assert(selected[kind]&&reference[kind]&&selected[kind]==2*reference[kind]);
    }
    v.r243_time_root->closing=0;v.error[0]=0;
    v.executing_task=NULL;v.task_count=0;v.advancing=0;
    assert(r243_time_root_free_begin(&v));
    r243_time_root_release_mains(&v);
    r243_time_root_free_end(&v);
    assert(!v.r243_time_root&&!r243_time_root_find(&v));
    printf("Actor VM comparisons=%u verified drop=%u receiver=%u command=%u\n",
        compared,reference[0],reference[1],reference[2]);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "frame.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "/arch:SSE2",
                        "frame.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref",
                        "/incremental:no", "/stack:8388608"], check=True, cwd=path)
        subprocess.run([path / "frame.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
