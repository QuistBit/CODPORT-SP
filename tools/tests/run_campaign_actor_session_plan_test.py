"""Verify every placed-map read and the order of Actor program callbacks."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

import run_campaign_actor_session_scope_test as scope

ROOT = scope.ROOT
LIVE = scope.LIVE


def read(path):
    candidate = LIVE / path
    if not candidate.is_file():
        candidate = ROOT / "src" / path
    return candidate.read_text(encoding="utf-8")


def function(text, name):
    match = re.search(r"(?m)^(?:static )?int " + name + r"\([^;{}]*\)\s*\{", text)
    if not match:
        raise ValueError(name)
    return text[match.start():text.index("\n}", match.end()) + 2] + "\n"


STUBS = r'''
static GscSession s;
static GscRuntime r;
static SessionMapActorAnimationLease *running;
static GscActorAnimationRequest req;
static GscEntityRef owner;
static struct { int enabled,declarationsReady,prepassReady,closed,invalid,placedRows,runComplete;
 uint64_t epoch,receipt; } cod1ActorPrefix;
static int scenario,phase,indexByte,actorLive,foreignStep,foreignAction;
static int remembered;
static int (*entry)(void*);
typedef struct {
 int ok,frames,headers,plans,spawners,slow,refresh,actors,foreign,command,aborted,state,cancelled;
 int actorBusy,bootstrapBusy,checking,reentered;
 char order[128];
} Observation;
static Observation actual;
static int planChecks,requestChecks,readerChecks;
static void event(char c){
 size_t n=strlen(actual.order);
 assert(n<sizeof(actual.order)-1);
 actual.order[n]=c;
}
static int checkedBytes(const void *a,const void *b,size_t n){
 if(n==sizeof(s.actor_program))++planChecks;
 if(n==sizeof(req))++requestChecks;
 return R242ExactATRBytesEqual(a,b,n);
}
static int controls,liveKeys,activeFrame,pairedOwner,pairedProgram;
static GscSession *gscTestSession=&s;
static uint64_t gscTestId=41;
static struct { uint64_t epoch; } gscNativeProgram;
static struct { uint64_t token; } gscMapDeveloper;
static int GscCampaignProgramCurrent(uint64_t epoch){return epoch==83;}
static int GscMapDeveloperCurrent(uint64_t token){return token==28;}
static int GscMapDeveloperAfterProgram(uint64_t token,uint64_t epoch,uint64_t id){
 return token==28&&epoch==83&&id==41;
}
static int otherAfterProgram(uint64_t token,uint64_t epoch,uint64_t id){return 0;}
static int G_Cod1ProgramControlsActive(void){return controls;}
static int GscNativeProgramControlsSelected(void){return liveKeys;}
static int GscCampaignScanActive(void){return activeFrame;}
static int session_entity_validate(void *user,const GscEntityRef *q){return 1;}
static GscDeveloperAfterProgram gsc_runtime_namespace_developer(const GscRuntime *r,const GscProgram *p,
 const void *session,int(*validate)(void*,const GscEntityRef*),const GscMapExecutionCertificate *map,
 const GscMapExecutionCertificate *anim,const GscMapExecutionCertificate *developer){
 assert(r==s.runtime&&session==&s&&validate==session_entity_validate);
 assert(map==&s.actor_bootstrap.map_certificate&&anim==&s.animation_namespace_map);
 assert(developer==&s.developer.certificate);
 if(!pairedOwner)return NULL;
 return pairedProgram?GscMapDeveloperAfterProgram:otherAfterProgram;
}
static int Cod1ActorPrefixOwner(void){
 assert(s.actor_program_busy);++actual.actors;event('A');return actorLive;
}
static int Cod1CohortHeader(uint64_t receipt){
 assert(s.actor_map_busy);++actual.headers;event('B');
 return receipt==405&&!(scenario==11&&actual.headers==phase);
}
static int Cod1BspSpawnerCohort(uint64_t receipt,uint64_t program){
 ++actual.spawners;return receipt==405&&!program;
}
static int Cod1CohortPlanCurrent(uint64_t receipt){
 ++actual.plans;
 return receipt==405&&(remembered||scenario==1);
}
static int Cod1CohortRowsFull(uint64_t receipt){
 event('F');++actual.slow;
 return receipt==405&&!(scenario==12&&actual.slow==phase);
}
static void Cod1RememberCohort(uint64_t receipt){
 assert(receipt==405);event('S');++actual.refresh;
 if(scenario!=2&&scenario!=12)remembered=1;
}
static int foreign(void *user,uint64_t epoch,uint64_t receipt){
 assert(s.actor_program_busy);++actual.foreign;event('X');
 if(foreignStep==actual.foreign){
  if(foreignAction==1)((unsigned char*)&s.actor_program)[indexByte]^=1;
  if(foreignAction==2){++actual.reentered;assert(!entry(running));}
  if(foreignAction==3)s.abort_requested=1;
  if(foreignAction==4)return 0;
  if(foreignAction==5)++running->forwardedOwner.generation;
  if(foreignAction==6)((unsigned char*)&running->q)[indexByte]^=1;
  if(foreignAction==7)((unsigned char*)&req)[indexByte]^=1;
 }
 return !user&&epoch==83&&receipt==405;
}
static int session_animation_resources_current(GscSession *v){
 assert(v==&s);++actual.frames;event('R');
 if(scenario==10&&actual.frames==phase)return 0;
 if(scenario==13&&actual.frames==phase)s.actor_program.current=foreign;
 if(scenario==14&&actual.frames==phase)s.actor_program.user=&s;
 if(scenario==15&&actual.frames==phase)++owner.generation;
 if(scenario==16&&actual.frames==phase)s.actor_program_busy=1;
 if(scenario==17&&actual.frames==phase)((unsigned char*)&req)[0]^=1;
 if(scenario==18&&actual.frames==phase)s.abort_requested=1;
 if(scenario==19&&actual.frames==phase)remembered=0;
 return 1;
}
static int command(void *ctx){
 assert(ctx==&s&&running->checking);++actual.command;event('C');
 switch(scenario){
 case 38:controls=0;break;
 case 39:liveKeys=0;break;
 case 40:activeFrame=0;break;
 case 41:pairedOwner=0;break;
 case 42:pairedProgram=0;break;
 case 43:cod1ActorPrefix.runComplete=0;break;
 case 44:cod1ActorPrefix.closed=1;break;
 case 45:++s.animation_namespace_map.receipt;break;
 case 20:s.actor_program.current=foreign;break;
 case 21:s.actor_program.user=&s;break;
 case 22:actorLive=0;break;
 case 23:++s.actor_program.epoch;break;
 case 24:++s.actor_program.receipt;break;
 case 25:s.actor_program_busy=1;break;
 case 26:++owner.generation;break;
 case 27:++actual.reentered;assert(!entry(running));break;
 case 28:s.abort_requested=1;break;
 case 29:remembered=0;break;
 case 30:((unsigned char*)&req)[indexByte]^=1;break;
 case 31:((unsigned char*)&running->q)[indexByte]^=1;break;
 case 32:((unsigned char*)&running->original)[indexByte]^=1;break;
 case 33:((unsigned char*)&running->expected)[indexByte]^=1;break;
 }
 return 1;
}
'''

REFERENCE = r'''static int prior_program(GscSession*s){
 GscSessionActorProgramPlan copy;int ok;
 if(!s||s->abort_requested)return 0;if(!s->actor_program_enabled)return 1;
 if(s->actor_program_busy){s->abort_requested=1;session_terminal(s,"actor program declaration reentered");return 0;}
 copy=s->actor_program;s->actor_program_busy=1;ok=copy.current(copy.user,copy.epoch,copy.receipt);s->actor_program_busy=0;
 return ok==1&&!s->abort_requested&&R242ExactATRBytesEqual(&copy,&s->actor_program,sizeof(copy));
}
'''

CASES = r'''
static void init(SessionMapActorAnimationLease *l){
 memset(&s,0,sizeof(s));memset(l,0,sizeof(*l));memset(&owner,0,sizeof(owner));
 memset(&req,0x39,sizeof(req));memset(&actual,0,sizeof(actual));
 memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));
 remembered=planChecks=requestChecks=readerChecks=0;actorLive=1;
 cod1ActorPrefix.epoch=83;cod1ActorPrefix.receipt=405;
 cod1ActorPrefix.enabled=cod1ActorPrefix.declarationsReady=cod1ActorPrefix.prepassReady=1;
 s.busy=s.map_actor_animations_enabled=s.actor_animations_enabled=s.map_actor_program_enabled=1;
 s.actor_program_enabled=s.actor_bootstrap_enabled=s.root_map_enabled=1;
 s.runtime=&r;s.view.state=GSC_SESSION_RUNNING;s.view.logical_ms=128;s.view.origin_host_ms=2084;
 s.view.last_host_ms=2212;s.view.session_id=41;s.root_map.receipt=83;
 owner.epoch=83;owner.slot=4;owner.generation=3;
 s.actor_program.epoch=83;s.actor_program.receipt=405;s.actor_program.current=Cod1ActorProgramCurrent;
 s.actor_program.module_count=2;s.actor_program.module_roots[0][0]='a';s.actor_program.module_roots[1][0]='b';
 s.actor_bootstrap.map_certificate=(GscMapExecutionCertificate){405,Cod1ActorBspCohortCurrent};
 s.actor_bootstrap.placed_count=cod1ActorPrefix.placedRows=scenario==3?0:12;
 r.identity=55;
 l->s=&s;l->r=&r;l->instance=55;l->map=s.root_map;l->host=s.actor_animations;
 l->id=41;l->now=128;l->origin=2084;l->hostNow=2212;
 l->input=&owner;l->owner=l->forwardedOwner=owner;l->current=command;l->context=&s;
 l->original=l->q=l->expected=req;l->borrowed=&req;running=l;
 switch(scenario){
 case 4:s.actor_program.current=foreign;break;
 case 5:s.actor_program.user=&s;break;
 case 6:s.actor_program_busy=1;break;
 case 7:s.actor_map_busy=1;break;
 case 8:cod1ActorPrefix.closed=1;break;
 case 9:++s.root_map.receipt;l->map=s.root_map;break;
 /* The entry image matches until checking is set. Both old and new
  * paths must refuse these aliases before the first frame callback. */
 case 34:
  l->input=(const GscEntityRef*)(const void*)&l->now;
  memcpy(&l->owner,l->input,sizeof(l->owner));
  memcpy(&l->forwardedOwner,&l->owner,sizeof(l->owner));
  break;
 case 35:
  l->borrowed=(const GscActorAnimationRequest*)(const void*)l;
  memcpy(&l->original,l,sizeof(l->original));break;
 case 36:++l->forwardedOwner.slot;l->checking=1;break;
 case 37:l->checking=1;break;
 }
}
static void run(Observation*out,int current){
 SessionMapActorAnimationLease l;
 init(&l);entry=current?session_map_actor_animation_current:prior_current;
 actual.ok=entry(&l);actual.aborted=s.abort_requested;actual.state=s.view.state;
 actual.cancelled=l.cancelled;actual.actorBusy=s.actor_program_busy;
 actual.bootstrapBusy=s.actor_map_busy;actual.checking=l.checking;
 *out=actual;
}
static unsigned total;
static void check(int test){
 Observation original,changed;int originalBytes;
 scenario=test;
 run(&original,0);originalBytes=planChecks;
 if(test<=3)assert(requestChecks==18);
 run(&changed,1);
 if(memcmp(&original,&changed,sizeof(changed))){
  printf("test=%d phase=%d offset=%d old='%s' new='%s'\n",test,phase,indexByte,original.order,changed.order);
  fflush(stdout);abort();
 }
 if(test<=3){
  assert(original.ok&&original.frames==4&&original.headers==4&&original.command==1&&original.actors==2);
  assert(originalBytes==2&&!planChecks&&requestChecks==12&&readerChecks==2);
  if(test==0)assert(original.plans==4&&original.slow==1&&original.refresh==1);
  if(test==1)assert(original.plans==4&&!original.slow&&!original.refresh);
  if(test==2)assert(original.plans==4&&original.slow==4&&original.refresh==4);
  if(test==3)assert(original.spawners==4&&!original.plans&&!original.slow);
 }
 if(test==4||test==5||test==9)assert(planChecks==originalBytes);
 if(test==20||test==21)assert(changed.ok&&planChecks==1&&originalBytes==2);
 if(test==12)assert(!changed.ok&&changed.slow==phase&&changed.refresh==phase-1);
 if(test==29)assert(changed.ok&&changed.slow==2&&changed.refresh==2);
 if(foreignAction||test>=30)assert(!changed.ok);
 if(test==34||test==35)assert(!changed.frames&&!changed.checking&&!changed.cancelled);
 if(test==36||test==37)assert(!changed.frames&&changed.checking&&changed.cancelled==(test==37));
 ++total;
}
static void native_pair_checks(void){
 SessionMapActorAnimationLease l;
 for(int n=0;n<31;n++){
  scenario=1;
  if(n>=11&&n<=18)scenario=38+n-11;
  if(n==19)scenario=0;
  if(n==20)scenario=2;
  if(n==21)scenario=3;
  if(n==22)scenario=20;
  if(n==23)scenario=29;
  if(n==24)scenario=4;
  if(n==25)scenario=27;
  if(n==26)scenario=11;
  if(n==27)scenario=28;
  init(&l);entry=session_map_actor_animation_current;
  phase=2;foreignAction=foreignStep=0;
  controls=liveKeys=activeFrame=pairedOwner=pairedProgram=1;
  cod1ActorPrefix.runComplete=1;
  s.actor_bootstrap.spawner_count=12;
  if(n!=19&&n!=20&&n!=23)cod1ActorPrefix.placedRows=s.actor_bootstrap.placed_count=0;
  s.entities_enabled=s.developer_selected=s.map_developer_selected=s.animation_namespace_enabled=1;
  s.map_animation_names.count=1;s.root_map.current=GscCampaignProgramCurrent;
  s.animation_namespace_map=l.map=s.root_map;
  s.developer.certificate=(GscMapExecutionCertificate){28,GscMapDeveloperCurrent};
  gscNativeProgram.epoch=83;gscMapDeveloper.token=28;
  remembered=n!=19&&n!=20;
  switch(n){
  case 1:controls=0;break;
  case 2:liveKeys=0;break;
  case 3:activeFrame=0;break;
  case 4:pairedOwner=0;break;
  case 5:pairedProgram=0;break;
  case 6:s.start_origin_enabled=1;break;
  case 7:s.developer.certificate.receipt++;break;
  case 8:s.animation_namespace_map.receipt++;break;
  case 9:cod1ActorPrefix.runComplete=0;break;
  case 10:s.turret_program_enabled=1;break;
  case 28:s.actor_bootstrap.placed_count=1;break;
  case 29:s.actor_bootstrap.spawner_count=0;break;
  case 30:cod1ActorPrefix.placedRows=1;break;
  }
  int ok=entry(&l);
  assert(!l.checking&&!s.actor_program_busy&&!s.actor_map_busy);
  if(n==17){assert(!ok&&actual.frames==2&&actual.headers==3&&actual.actors==2);continue;}
  if(n==25||n==27){assert(!ok&&actual.frames==1&&actual.headers==2);continue;}
  if(n==26){assert(!ok&&actual.frames==1&&actual.headers==2&&!actual.command);continue;}
  assert(ok&&actual.headers==4&&actual.command==1&&actual.actors+actual.foreign==2);
  if(!n||n==21)assert(actual.frames==2&&!strcmp(actual.order,"RBABCRBAB"));
  else if((n>=11&&n<=18)||n==22)assert(actual.frames==3);
  else assert(actual.frames==4);
  if(n==19||n==23)assert(actual.refresh==1&&actual.slow==1);
  if(n==20)assert(actual.refresh==4&&actual.slow==4);
  if(n==21)assert(actual.spawners==4);
 }
 puts("PASS native paired animation reads, fallback, callback replacement, reentry and map failures");
}
int main(void){
 for(int i=0;i<10;i++)check(i);
 for(phase=1;phase<=4;phase++)for(int i=10;i<20;i++)check(i);
 for(int i=20;i<30;i++)check(i);
 for(int i=30;i<=33;i++)for(indexByte=0;indexByte<(int)sizeof(req);indexByte++)check(i);
 for(int i=34;i<=37;i++)check(i);
 for(foreignStep=1;foreignStep<=2;foreignStep++){
  foreignAction=1;
  for(indexByte=0;indexByte<(int)sizeof(s.actor_program);indexByte++)check(4);
  for(foreignAction=2;foreignAction<=5;foreignAction++)check(4);
  for(foreignAction=6;foreignAction<=7;foreignAction++)
   for(indexByte=0;indexByte<(int)sizeof(req);indexByte++)check(4);
 }
 native_pair_checks();
 printf("PASS %u ordered pairs. Four map reads on hits, repeated misses and refresh. Plan=%u request=%u\n",
        total,(unsigned)sizeof(s.actor_program),(unsigned)sizeof(req));
 return 0;
}
'''


def fixture():
    vm = "game/cod1_gsc/"
    resources = read(vm + "gsc_session_map_actor_animations.inc")
    boot = read(vm + "gsc_session_actor_bootstrap.inc")
    frame = read(vm + "gsc_session_r237_frame_buckets.inc")
    game = read("game/gsc_host/g_cod1_actor_bootstrap_host.inc")
    lease = resources[resources.index("typedef struct {"):resources.index("static int session_map_actor_animation_scope(")]
    header = scope.HEADER.replace(" GscSessionActorProgramPlan actor_program;", """
 int actor_map_busy,start_origin_enabled,turret_program_enabled,entities_enabled;
 int developer_selected,map_developer_selected,animation_namespace_enabled,animation_namespace_map_busy;
 struct {int count;} map_animation_names;
 GscMapExecutionCertificate animation_namespace_map;
 struct { GscMapExecutionCertificate certificate; }developer;
 const GscProgram *program;
 struct {GscMapExecutionCertificate map_certificate;unsigned placed_count,spawner_count;}actor_bootstrap;
 GscSessionActorProgramPlan actor_program;""")
    src = header + lease + STUBS
    src += function(read(vm + "gsc_session_animation_namespace.inc"), "session_animation_namespace_overlap")
    for name in ("Cod1ActorProgramCurrent", "G_Cod1NativeProgramReader", "Cod1ActorBspCohortCurrent"):
        src += function(game, name)
    src += function(game, "G_Cod1NativeAnimationCohort")
    src += function(read("game/gsc_host/g_cod1_gsc_test.c"), "G_Cod1NativeAnimationPair")
    src += function(boot, "session_actor_native_pair")
    src += function(boot, "session_actor_map_current")
    src += function(frame, "session_r237_frame_resources_current")
    src += "#define R242ExactATRBytesEqual checkedBytes\n" + REFERENCE
    src += r"""
static int observe_reader(int (*reader)(void *,uint64_t,uint64_t),void *user){
 ++readerChecks;
 return G_Cod1NativeProgramReader(reader,user);
}
#define G_Cod1NativeProgramReader observe_reader
#define COD1_GSC_TEST_WIP 1
"""
    src += function(boot, "session_actor_program_native_read")
    src += function(boot, "session_actor_program_current")
    src += function(resources, "session_map_actor_animation_scope")
    pair = function(resources, "session_map_actor_animation_resources")
    current = function(resources, "session_map_actor_animation_current")
    # The separate owner is not a VM command or an active validation lease.
    # Reject receiver-only queries and fail if a command is offered.
    src += "int G_Cod1ProgramValuesActive(void){assert(0);return 0;}\n"
    src += "static int session_map_ordinary_invoke(const SessionMapActorAnimationLease *l,int (**frame)(void *)){assert(!l->borrowed&&frame);return 0;}\n"
    src += pair + current
    src += "#undef COD1_GSC_TEST_WIP\n" + r"""
static int prior_resources(const SessionMapActorAnimationLease*l){
 return session_map_actor_animation_scope(l)&&session_r237_frame_resources_current(l->s)&&
  session_map_actor_animation_scope(l)&&prior_program(l->s)&&
  session_map_actor_animation_scope(l)&&session_r237_frame_resources_current(l->s)&&session_map_actor_animation_scope(l);
}
static int prior_current(void*u){
 SessionMapActorAnimationLease*l=u;int ok;
 if(!session_map_actor_animation_scope(l))return 0;
 if(l->checking){l->cancelled=1;return 0;}l->checking=1;
 ok=prior_resources(l)&&l->current(l->context)==1&&prior_resources(l);
 l->checking=0;return ok;
}
"""
    return src + CASES


def run(path, content, asan):
    (path / "placed.c").write_text(content, encoding="utf-8")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
    includes = (scope.VM, ROOT / "src/game/cod1_gsc", LIVE, ROOT / "src")
    subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/D_CRT_SECURE_NO_WARNINGS",
                    *[f"/I{d}" for d in includes], "placed.c", "/link", "/incremental:no", "/stack:8388608"],
                   cwd=path, check=True)
    subprocess.run([path / "placed.exe"], check=True, cwd=path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as output:
        run(Path(output), fixture(), args.asan)


if __name__ == "__main__":
    main()
