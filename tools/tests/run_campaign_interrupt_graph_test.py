"""Only the active animation interrupt may borrow its Actor graph."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum {GSC_ACTOR_INTERRUPT_POINT=15};
typedef struct {unsigned epoch,slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;int method,now_ms;} GscActorAnimationRequest;
typedef struct {
 int actor_graph_query,actor_graph_check_busy,actor_graph_cancelled,actor_bootstrap_running;
 int actor_construct_running,actor_graph_host,node_scripts_enabled,node_script_phase,busy;
 GscEntityRef actor_graph_row;
 uint64_t actor_graph_serial,actor_graph_program,node_graph_pin,node_graph_pin_id;
 uint64_t node_graph_receipt,node_graph_id,program,runtime;
 void (*node_graph_retire)(uint64_t);
 int node_script_map_busy,node_program_busy,node_program_enabled,node_program_admitted;
 void*actor_method_active;
} GscSession;
typedef struct {
 GscSession*s;uint64_t id;
 uintptr_t nonce;
 int checking,borrowed,taken,initialSetTaken,hostNow;
 GscActorAnimationRequest q;
} SessionMapActorAnimationLease;
static SessionMapActorAnimationLease*sessionMapValidation;
static int session_map_validation_current(void*p){return 1;}
static int session_map_actor_animation_scope(const SessionMapActorAnimationLease*l){return l&&l->s&&l->s->busy;}
static uint64_t gsc_runtime_program_identity(uint64_t r){return r*5;}
static int session_actor_ref_same(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
/* host validation */
enum { GSC_ACTOR_CANT_ATTACK_FROM_COVER=72 };
typedef struct {GscEntityRef entity;int method,now_ms,initializing,invalid_operands;} GscActorMethodRequest;
typedef struct {GscSession*session;uint64_t session_id;int checking,host_now,retired;GscActorMethodRequest forwarded;} SessionActorMethodLease;
static void retire(uint64_t a){}
static int session_actor_method_scope(const SessionActorMethodLease*m){
 return !m->retired&&m->session->busy&&m->host_now==m->forwarded.now_ms;
}
/* method graph */
/* actor graph */
int main(void){
 GscSession s={0},before,opened;
 SessionMapActorAnimationLease l={0};
 GscActorAnimationRequest copy;
 GscEntityRef out={0},stale={1,17,3};
 int count=0;
 l.nonce=55;l.s=&s;l.id=7;l.borrowed=l.initialSetTaken=1;l.taken=2;l.hostNow=34500;
 l.q.entity=(GscEntityRef){1,17,4};l.q.method=15;l.q.now_ms=34500;
 s.busy=1;s.program=3;s.runtime=7;s.node_script_phase=3;s.node_scripts_enabled=1;s.node_graph_retire=retire;
 s.node_graph_id=7;s.node_graph_receipt=6;sessionMapValidation=&l;copy=l.q;
 before=s;
#define BEGIN MapSessionInterruptGraphBegin(&s,7,6,&l.q,session_map_validation_current,(void*)55)
#define LIVE MapSessionInterruptGraphRow(&s,7,6,34500,&out)
#define CHANGE(x,val,expr) do {unsigned char saved[sizeof(x)];memcpy(saved,&(x),sizeof(x)); \
 (x)=val;assert(!(expr));memcpy(&(x),saved,sizeof(x));count++;} while(0)
 assert(!MapSessionInterruptGraphBegin(&s,7,6,&copy,session_map_validation_current,(void*)55));
 CHANGE(s.actor_graph_query,1,BEGIN);CHANGE(s.actor_graph_check_busy,1,BEGIN);
 CHANGE(s.actor_graph_cancelled,1,BEGIN);CHANGE(s.actor_construct_running,1,BEGIN);
 CHANGE(s.actor_bootstrap_running,1,BEGIN);CHANGE(s.node_graph_pin,6,BEGIN);
 CHANGE(s.node_graph_pin_id,7,BEGIN);CHANGE(s.busy,0,BEGIN);CHANGE(l.q.method,6,BEGIN);
 CHANGE(l.borrowed,0,BEGIN);CHANGE(l.checking,1,BEGIN);CHANGE(l.initialSetTaken,0,BEGIN);
 CHANGE(l.taken,1,BEGIN);CHANGE(l.nonce,5,BEGIN);CHANGE(l.hostNow,34550,BEGIN);
 CHANGE(s.node_script_phase,2,BEGIN);CHANGE(s.node_scripts_enabled,0,BEGIN);
 CHANGE(s.node_graph_receipt,4,BEGIN);CHANGE(s.node_graph_id,8,BEGIN);
 CHANGE(s.program,0,BEGIN);CHANGE(s.runtime,0,BEGIN);CHANGE(s.node_graph_retire,0,BEGIN);
 assert(!memcmp(&s,&before,sizeof(s)));
 assert(BEGIN&&s.busy&&LIVE&&session_actor_ref_same(&out,&l.q.entity));opened=s;
 assert(!BEGIN&&!memcmp(&s,&opened,sizeof(s)));
 CHANGE(s.actor_graph_host,34550,LIVE);CHANGE(s.actor_graph_query,2,LIVE);
 CHANGE(s.actor_graph_cancelled,1,LIVE);CHANGE(s.actor_graph_program,8,LIVE);
 CHANGE(s.node_graph_id,8,LIVE);CHANGE(s.node_graph_pin,0,LIVE);CHANGE(s.node_graph_receipt,10,LIVE);
 CHANGE(s.node_graph_pin_id,8,LIVE);CHANGE(s.busy,0,LIVE);CHANGE(l.taken,1,LIVE);
 CHANGE(l.q.entity.generation,3,LIVE);CHANGE(l.q.entity.slot,18,LIVE);CHANGE(l.nonce,6,LIVE);
 CHANGE(l.hostNow,34450,LIVE);CHANGE(l.borrowed,0,LIVE);CHANGE(sessionMapValidation,NULL,LIVE);
 assert(LIVE&&!MapSessionInterruptGraphEnd(&s,7,8,&l.q.entity)&&LIVE);
 assert(MapSessionInterruptGraphEnd(&s,7,6,&l.q.entity)&&!LIVE&&!memcmp(&s,&before,sizeof(s)));
 assert(BEGIN&&!MapSessionInterruptGraphEnd(&s,7,6,&stale));
 assert(!memcmp(&s,&before,sizeof(s))&&s.busy);
 {
  SessionActorMethodLease m={&s,7,0,34500,0,{l.q.entity,GSC_ACTOR_CANT_ATTACK_FROM_COVER,34500,0,0}};
  GscActorMethodRequest other=m.forwarded;
  s.actor_method_active=&m;before=s;
#define COVER MapSessionCoverGraphBegin(&s,7,6,&m.forwarded)
  assert(!MapSessionCoverGraphBegin(&s,7,6,&other));
  CHANGE(m.forwarded.method,0,COVER);CHANGE(m.forwarded.invalid_operands,1,COVER);
  CHANGE(m.forwarded.initializing,1,COVER);CHANGE(m.retired,1,COVER);CHANGE(m.checking,1,COVER);
  CHANGE(s.node_program_busy,1,COVER);CHANGE(s.actor_graph_query,3,COVER);
  assert(COVER&&LIVE&&!BEGIN&&!COVER);
  CHANGE(m.checking,1,LIVE);CHANGE(m.retired,1,LIVE);CHANGE(s.node_script_map_busy,1,LIVE);
  CHANGE(s.actor_graph_serial,0,LIVE);CHANGE(m.forwarded.now_ms,0,LIVE);
  CHANGE(m.forwarded.entity.slot,19,LIVE);CHANGE(m.forwarded.method,0,LIVE);
  CHANGE(s.actor_method_active,NULL,LIVE);CHANGE(s.actor_graph_query,3,LIVE);
  assert(LIVE&&MapSessionInterruptGraphEnd(&s,7,6,&m.forwarded.entity)&&!LIVE&&!memcmp(&s,&before,sizeof(s)));
  assert(COVER);m.retired=1;
  assert(!MapSessionInterruptGraphEnd(&s,7,6,&m.forwarded.entity)&&!memcmp(&s,&before,sizeof(s)));
  s.actor_method_active=NULL;
 }
 printf("PASS interrupt and cover graph, borrowed request, paired release and %d changes\n",count);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    main_code = (ROOT / "src/game/cod1_gsc/gsc_session_map_main.inc").read_text(encoding="utf-8")
    a = main_code.index("GscSession*MapSessionInterruptOwner(")
    b = main_code.index("\n}", a) + 2
    code = FIXTURE.replace("/* host validation */", main_code[a:b])
    method = (ROOT / "src/game/cod1_gsc/gsc_session_actor_methods.inc").read_text(encoding="utf-8")
    a = method.index("static int session_method_graph_bound(")
    code = code.replace("/* method graph */", method[a:method.index("\n}", a) + 2])
    source = (GAME / "cod1_gsc/gsc_session_actor_graph.inc").read_text(encoding="utf-8")
    a = source.index("static int session_interrupt_route_owner(")
    b = source.index("\n}", source.index("int MapSessionInterruptGraphEnd(", a)) + 2
    code = code.replace("/* actor graph */", source[a:b])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "graph.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"), *flags, "graph.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "graph.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
