"""Test the ActorControllerCurrent synchronous native read boundary.

Use the actual GAME hold, Session and VM eligibility gates. Provide observable
stand-ins at the graph, resource and VM invocation boundaries. A real mapped
run independently verifies eligibility against the full scope and GSC stream.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_actor_eye_query_test import function
from run_campaign_vehicle_event_test import ROOT, CAMPAIGN


INTRO = r"""
#include <stdint.h>
#include <stddef.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
#define C1_CONTROLLER_LOCAL_READ 1
#define R242ExactATRBytesEqual(p,q,n) (!memcmp(p,q,n))
typedef int(*Check)(void*);
typedef struct {unsigned slot;} GscEntityRef;
typedef struct {int (*current)(uint64_t);uint64_t receipt;} Map;
typedef struct {GscEntityRef entity;int now;} GscActorControllerRequest;
typedef struct {Map map;} GscReadOnlyContext;
typedef struct {
    int executing_task,advancing,native_readonly_scan,entity_certificate_busy,entity_prepare_busy,
        animation_namespace_busy,placed_cohort,r55_breakdown_scope,anim_data_enabled,
        animation_namespace_enabled,animation_refs_enabled;
    struct {void *user;int (*validate)(void*,const GscEntityRef*);} entities;
    struct {void *words;} stack_program;
    GscReadOnlyContext readonly_context;
} GscRuntime;
typedef struct {
    GscRuntime *runtime;
    struct {int (*current)(void*,uint64_t,uint64_t);void *user;} actor_program;
} GscSession;
typedef struct {Map map;GscActorControllerRequest q;} R243ControllerLease;
typedef struct {GscSession *s;GscRuntime *r;} Call;
typedef struct {
    int checking,taken,mapped;
    const GscActorControllerRequest *forwardedQ,*originalQ;
    size_t qBytes;
    void *originalApi,*forwardedApi;
    Call *map;
    struct {GscSession *session;GscRuntime *runtime;Check current;void *context;} base;
} SessionControllerLease;
typedef struct {struct {int mounted;}turretMount;struct{int serial;}avoidance77c;} Before;
typedef struct {unsigned char bytes[8];} C1ControllerNotes;
typedef struct {
    struct {struct {void *program;}bank;} map;
    int kind,checking,cancelled;
    const GscActorControllerRequest *input;
    size_t inputBytes;
    union {GscActorControllerRequest step;} q;
    Before *before;
    Check current;void *context;
    struct {size_t nonzero;} frameBefore;
} C1ControllerOperation;
typedef int (*GscActivationReader)(void*);
static GscRuntime vm;
static GscSession session;
static R243ControllerLease lease;
static Call call,*sessionMapControllerCall;
static SessionControllerLease sel,*sessionMapSelector,*sessionMapUpdate;
static uintptr_t sessionMapSelectorToken,sessionMapUpdateToken;
static C1ControllerOperation op;
static Before before;
static C1ControllerNotes cod1ControllerNotes;
static struct {void *base;} cod1TurretWatches[2];
enum {C1CTRL_SELECT=1,C1CTRL_UPDATE,C1CTRL_STEP};
static int action,calls,scopes,selected,entered;
static uint64_t packet;
static int live;
static uint64_t G_Cod1ProgramInputIdentity(void){return packet;}
static int exercise(void *arg){
    (void)arg;
    calls++;
    assert(op.checking);
    switch(action){
    case 1:++packet;break;
    case 2:packet=0;live=0;break;
    case 3:++cod1ControllerNotes.bytes[4];break;
    case 4:op.cancelled=1;break;
    case 5:return 0;
    case 6:return 2;
    }
    return 1;
}
static int r243_controller_current(void*arg){return exercise(arg);}
static int session_map_selector_current(void*arg){return exercise(arg);}
static int session_map_update_current(void*arg){return exercise(arg);}
static int native(void*u,uint64_t e,uint64_t p){(void)u;(void)e;(void)p;return 0;}
static int map_ok(uint64_t u){(void)u;return 1;}
static int G_Cod1NativeProgramReader(int(*provider)(void*,uint64_t,uint64_t),void*user){
    return provider==native&&!user;
}
static int gsc_runtime_r243_controller_request_input(const GscRuntime*r,const void*q,
    size_t size,Check current,void*context){
    return r==&vm&&q==&lease.q&&size==sizeof(lease.q)&&current==r243_controller_current&&context==&lease;
}
GscActivationReader gsc_session_actor_program_activation(const GscRuntime *r,
    const GscReadOnlyContext *c,void *s,int(*validator)(void*,const GscEntityRef*),const GscEntityRef*ref){
    assert(r==&vm&&c==&vm.readonly_context&&s==&session&&validator==NULL&&ref==&lease.q.entity);
    ++entered;return selected?exercise:NULL;
}
static int ActorControllerScope(const C1ControllerOperation *o){
    scopes++;return live&&o==&op&&!o->cancelled;
}
"""

TEST = r"""
static void ready(int kind){
    action=calls=scopes=entered=0;packet=29;live=selected=1;
    cod1TurretWatches[0].base=cod1TurretWatches[1].base=NULL;
    before=(Before){0};vm=(GscRuntime){0};lease=(R243ControllerLease){0};
    session=(GscSession){0};op=(C1ControllerOperation){0};sel=(SessionControllerLease){0};
    vm.advancing=vm.native_readonly_scan=vm.anim_data_enabled=vm.animation_namespace_enabled=1;
    vm.entities.user=&session;vm.readonly_context.map=lease.map=(Map){map_ok,23};
    session.runtime=&vm;session.actor_program.current=native;
    call=(Call){&session,&vm};sessionMapControllerCall=&call;
    sel.taken=sel.mapped=1;sel.originalQ=&lease.q;sel.forwardedQ=&op.q.step;
    sel.qBytes=sizeof(lease.q);sel.map=&call;
    sel.base.session=&session;sel.base.runtime=&vm;sel.base.context=&lease;
    sel.base.current=r243_controller_current;
    op.map.bank.program=&vm;op.before=&before;op.input=sel.forwardedQ;
    op.kind=kind;op.inputBytes=sel.qBytes;op.frameBefore.nonzero=5;
    sessionMapSelectorToken=1;sessionMapUpdateToken=2;
    sessionMapSelector=kind==C1CTRL_SELECT?&sel:NULL;
    sessionMapUpdate=kind==C1CTRL_UPDATE?&sel:NULL;
    op.current=kind==C1CTRL_SELECT?session_map_selector_current:session_map_update_current;
    op.context=(void *)(uintptr_t)kind;
}
static unsigned tests;
static void check(int ok,int count){
    int seen=calls,n=scopes;
    assert(ActorControllerCurrent(&op)==ok);
    assert(!op.checking&&calls-seen==1&&scopes-n==count);
    ++tests;
}
#define FOREIGN(change) do{ready(kind);change;check(1,2);}while(0)
int main(void){
    for(int kind=1;kind<=2;kind++){
        ready(kind);check(1,1);assert(entered==1);
        selected=0;check(1,2);assert(entered==2);
        selected=1;check(1,1);
        for(int i=1;i<=6;++i){ready(kind);action=i;check(i==1,2);}
        ready(kind);live=0;assert(!ActorControllerCurrent(&op)&&!calls&&scopes==1);
        ready(kind);op.checking=1;assert(!ActorControllerCurrent(&op)&&!calls&&op.cancelled);
        FOREIGN(op.map.bank.program=NULL);
        FOREIGN(op.kind=C1CTRL_STEP);
        FOREIGN(--op.inputBytes);
        FOREIGN(before.turretMount.mounted=1);
        FOREIGN(before.avoidance77c.serial=1);
        FOREIGN(cod1TurretWatches[0].base=&lease);
        FOREIGN(cod1TurretWatches[1].base=&lease);
        FOREIGN(packet=0);
        FOREIGN(op.context=NULL);
        FOREIGN(op.context=(void*)3);
        FOREIGN(op.input=&lease.q);
        FOREIGN(op.current=exercise);
        FOREIGN(sel.checking=1);
        FOREIGN(sel.taken=2);
        FOREIGN(sel.mapped=0);
        FOREIGN(sel.qBytes=0);
        FOREIGN(sel.originalApi=&sel);
        FOREIGN(sel.forwardedApi=&sel);
        FOREIGN(sessionMapControllerCall=NULL);
        FOREIGN(sel.base.runtime=NULL);
        FOREIGN(session.actor_program.user=&sel);
        FOREIGN(session.actor_program.current=NULL);
        FOREIGN(sel.base.current=exercise);
        FOREIGN(sel.base.context=&session);
        FOREIGN(sel.originalQ=&op.q.step);
        FOREIGN(vm.executing_task=1);
        FOREIGN(vm.advancing=0);
        FOREIGN(vm.native_readonly_scan=2);
        FOREIGN(vm.entities.user=NULL);
        FOREIGN(vm.entity_certificate_busy=1);
        FOREIGN(vm.entity_prepare_busy=1);
        FOREIGN(vm.animation_namespace_busy=1);
        FOREIGN(vm.placed_cohort=1);
        FOREIGN(vm.r55_breakdown_scope=1);
        FOREIGN(vm.stack_program.words=&vm);
        FOREIGN(vm.anim_data_enabled=0);
        FOREIGN(vm.animation_namespace_enabled=0);
        FOREIGN(vm.animation_refs_enabled=1);
        FOREIGN(++lease.map.receipt);
        FOREIGN(lease.map.current=NULL);
    }
    printf("Controller checks batch=%d transitions=%u\n",COD1_ACTOR_FACE_BATCH,tests);
    return 0;
}
"""


def body():
    base = CAMPAIGN / "src/game"
    host = (base / "gsc_host/g_cod1_actor_scripted_controller.inc").read_text(encoding="utf-8")
    session = (base / "cod1_gsc/gsc_session.c").read_text(encoding="utf-8")
    driver = (base / "cod1_gsc/gsc_vm_r243_controller_driver.inc").read_text(encoding="utf-8")
    code = INTRO
    code += function(driver, "int gsc_runtime_controller_local(")
    code += function(session, "int gsc_session_controller_local(")
    code += function(host, "static void ActorControllerHold(")
    code += function(host, "static int ActorControllerHoldSame(")
    code += function(host, "static uint64_t ActorControllerLocalInput(")
    code += function(host, "static int ActorControllerCurrent(")
    return code + TEST


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "local.c").write_text(body(), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/GL"]
        for batch in (0, 1):
            exe = f"local{batch}.exe"
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                            f"/DCOD1_ACTOR_FACE_BATCH={batch}", "/Fe:" + exe, "local.c",
                            "/link", "/opt:ref", "/incremental:no"], cwd=path, check=True)
            subprocess.run([path / exe], cwd=path, check=True)


if __name__ == "__main__":
    main()
