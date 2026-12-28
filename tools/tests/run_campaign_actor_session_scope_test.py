"""Check every byte of the Actor plan and both animation request copies.

The reference uses the prior memcmp checks. Each script callback can mutate
its borrowed data or trigger a nested validation. Both paths must reject on
the same boundary. The independent SSE2 path exercises the fallback used
on x86 hosts without AVX2.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
LIVE = ROOT / "tools/source-revisions/campaign/src"
VM = LIVE / "game/cod1_gsc"

HEADER = r"""
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
#include "gsc_session.h"
#include "qcommon/cod1_exact_bytes_r242.h"
struct GscRuntime { uint64_t identity; };
struct GscSession {
 int busy,abort_requested,map_actor_animations_enabled,actor_animations_enabled,map_actor_program_enabled;
 int actor_program_enabled,actor_bootstrap_enabled,root_map_enabled,actor_program_busy;
 GscRuntime *runtime;
 struct { int state,logical_ms,last_host_ms;int64_t origin_host_ms;uint64_t session_id;char error[80]; } view;
 GscMapExecutionCertificate root_map;
 GscActorAnimationHost actor_animations;
 GscSessionActorProgramPlan actor_program;
};
uint64_t gsc_runtime_instance_identity(const GscRuntime *r){return r?r->identity:0;}
static void session_terminal(GscSession*s,const char *msg){(void)msg;s->view.state=0;}
static int session_r237_frame_resources_current(GscSession *s);
"""

HOST = r"""
static GscSession s;
static GscRuntime r;
static SessionMapActorAnimationLease *running;
static GscActorAnimationRequest req;
static GscEntityRef owner;
static unsigned action,where,idx,next,reentry; static volatile unsigned dispatched;
static int (*current_ref)(void *);
static int pulse(void){
 if(++next==where){
  SessionMapActorAnimationLease *l=running;
  switch(action){
    case 1:((unsigned char*)&s.actor_program)[idx]^=1;break;
    case 2:((unsigned char*)&l->q)[idx]^=1;break;
    case 3:((unsigned char*)&l->expected)[idx]^=1;break;
    case 4:((unsigned char*)&l->original)[idx]^=1;break;
    case 5:((unsigned char*)&req)[idx]^=1;break;
    case 6:s.abort_requested=1;break;
    case 7:s.view.logical_ms++;break;
    case 8:l->cancelled=1;break;
    case 9:r.identity++;break;
    case 10:++owner.generation;break;
    case 11:l->hostNow++;break;
    case 12:l->forwardedOwner.slot++;break;
    case 13:s.root_map.receipt++;break;
    case 14:s.view.session_id++;break;
    case 15:s.actor_program_busy=1;break;
    case 16:return 0;
    case 17:reentry++;assert(!current_ref(l));break;
    case 18:s.view.error[0]='e';break;
  }
 }
 return 1;
}
__declspec(noinline) static int session_r237_frame_resources_current(GscSession *v){
 ++dispatched;return v==&s&&pulse();
}
__declspec(noinline) static int actor_current(void *p,uint64_t epoch,uint64_t receipt){
 ++dispatched;return !p&&epoch==83&&receipt==405&&s.actor_program_busy&&pulse();
}
__declspec(noinline) static int command_current(void *p){
 ++dispatched;return p==&s&&running->checking&&pulse();
}
"""

TEST = r"""
typedef int (*Proc)(void *);
static Proc procs[]={old_current,new_current,sse_current};
static void init(SessionMapActorAnimationLease *l,int active){
 memset(&s,0,sizeof(s));memset(l,0,sizeof(*l));memset(&owner,0,sizeof(owner));memset(&req,0x39,sizeof(req));
 s.busy=s.map_actor_animations_enabled=s.actor_animations_enabled=s.map_actor_program_enabled=1;
 s.actor_program_enabled=s.actor_bootstrap_enabled=s.root_map_enabled=1;
 s.runtime=&r;s.view.state=GSC_SESSION_RUNNING;s.view.logical_ms=128;s.view.origin_host_ms=2084;
 s.view.last_host_ms=2212;s.view.session_id=41;s.root_map.receipt=83;
 owner.epoch=83;owner.slot=4;owner.generation=3;
 s.actor_program.epoch=83;s.actor_program.receipt=405;s.actor_program.current=actor_current;
 s.actor_program.module_count=2;s.actor_program.module_roots[0][0]='a';s.actor_program.module_roots[1][0]='b';
 r.identity=55;
 l->s=&s;l->r=&r;l->instance=55;l->map=s.root_map;l->host=s.actor_animations;
 l->id=41;l->now=128;l->origin=2084;l->hostNow=2212;
 l->input=&owner;l->owner=l->forwardedOwner=owner;l->current=command_current;l->context=&s;
 l->original=l->q=l->expected=req;
 if(active)l->borrowed=&req;
 running=l;next=reentry=0;
}
static void check(unsigned a,unsigned stage,unsigned byte){
 SessionMapActorAnimationLease l;
 int observed=-1;
 action=a;where=stage;idx=byte;
 for(unsigned k=0;k<sizeof(procs)/sizeof(procs[0]);k++){
  int ok,packed;
  init(&l,1);current_ref=procs[k];ok=procs[k](&l);
  packed=ok+2*next+32*l.cancelled+64*l.checking+128*s.abort_requested+256*s.actor_program_busy+512*reentry;
  if(!a)assert(ok&&next==7);
  if(!k)observed=packed;
  if(packed!=observed){printf("bad %u %u %u %u %d %d\n",a,stage,byte,k,packed,observed);abort();}
  if(stage&&a>=1&&a<=5)assert(!ok);
 }
}
static void verify(void){
 unsigned count=0;
 SessionMapActorAnimationLease l;
 for(unsigned k=0;k<sizeof(procs)/sizeof(procs[0]);k++) {
  init(&l,0);current_ref=procs[k];
  assert(procs[k](&l)&&next==7);
 }
 check(0,0,0);
 /* Four frame checks surround two plan checks and the command.
  * Each of the four request images may change at any boundary. */
 for(unsigned stage=1;stage<=7;stage++) {
  for(unsigned action=6;action<=18;action++){check(action,stage,0);count++;}
  if(stage==2||stage==6)for(unsigned i=0;i<sizeof(s.actor_program);i++){check(1,stage,i);count++;}
  for(unsigned a=2;a<=5;a++)for(unsigned i=0;i<sizeof(req);i++){check(a,stage,i);count++;}
 }
 printf("PASS program/request mutation and callback order %u\n",count);
}
int main(void){verify();return 0;}
"""


def functions():
    source = (VM / "gsc_session_actor_bootstrap.inc").read_text(encoding="utf-8")
    first = source.index("static int session_actor_program_current(")
    program = source[first:source.index("\n}", first) + 2]
    source = (VM / "gsc_session_map_actor_animations.inc").read_text(encoding="utf-8")
    start = source.index("static int session_map_actor_animation_scope(")
    first = source.rindex("typedef struct {", 0, start)
    end = source.index("static int session_map_actor_animation_begin(", start)
    ns = (VM / "gsc_session_animation_namespace.inc").read_text(encoding="utf-8")
    begin = ns.index("static int session_animation_namespace_overlap(")
    overlap = ns[begin:ns.index("\n}", begin) + 2] + "\n"
    return overlap + source[first:start], program + "\n" + source[start:end]


def variant(code, prefix, comparison):
    exact = "R242ExactATRBytesEqual("
    if code.count(exact) != 3:
        raise ValueError("the three full-width comparisons must be present")
    code = code.replace(exact, comparison)
    for name in ("scope", "resources", "current"):
        code = code.replace("session_map_actor_animation_" + name, prefix + name)
    return code.replace("session_actor_program_current", prefix + "program")


def fixture():
    lease, code = functions()
    return HEADER + lease + HOST + "\n".join((
        variant(code, "old_", "!memcmp("),
        variant(code, "new_", "R242ExactATRBytesEqual("),
        variant(code, "sse_", "R242ExactSSEBytesEqual("),
        TEST,
    ))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "compare.c").write_text(fixture(), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        includes = (VM, ROOT / "src/game/cod1_gsc", LIVE, ROOT / "src")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", *[f"/I{d}" for d in includes],
                        "compare.c", "/link", "/incremental:no", "/stack:8388608"],
                       cwd=path, check=True)
        subprocess.run([path / "compare.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
