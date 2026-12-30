"""Differential checks for Session animation and developer certificates.

Use the actual Session fence, VM selection and GAME callbacks with isolated
owners. The independent reference preserves the original two complete reads.
A valid native pair removes only the second P in the event sequence OPPMD.
O is the start origin, P the program, M the module and D the developer cvar.
Cases 0 to 79 change the binding, admission or ownership before entry.
Cases 100 to 131 change each owner or reenter during the program or cvar call.
"""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
LIVE = ROOT / "tools/source-revisions/campaign/src/game"
VM = LIVE / "cod1_gsc"
HOST = ROOT / "src/game/gsc_host"

REFERENCE = r'''static int session_animation_namespace_certificate(GscSession *s,
    const GscMapExecutionCertificate *input) {
    GscMapExecutionCertificate copy;GscRuntime *runtime;uint64_t id;
    int state,now,ok;
    if(!s||!s->busy||s->abort_requested||s->view.error[0]||!input)return 0;
    if(s->animation_namespace_map_busy) {
        s->abort_requested=1;session_terminal(s,"animation namespace certificate reentered");return 0;
    }
    copy=*input;if(!copy.receipt||!copy.current)return 0;
    runtime=s->runtime;id=s->view.session_id;state=s->view.state;now=s->view.logical_ms;
    s->animation_namespace_map_busy=1;
    ok=copy.current(copy.receipt);
    s->animation_namespace_map_busy=0;
    return ok==1&&s->busy&&!s->abort_requested&&!s->view.error[0]&&
        s->runtime==runtime&&s->view.session_id==id&&s->view.state==state&&
        s->view.logical_ms==now&&input->receipt==copy.receipt&&input->current==copy.current;
}
static int session_animation_namespace_map_current(GscSession *s) {
    int n;
    if(!s)return 0;
    if(!s->animation_namespace_enabled)return 1;
    if(s->required_declarations_enabled&&!s->map_animation_names.count)
        return !s->runtime&&s->view.state==GSC_SESSION_EMPTY&&
            session_animation_namespace_certificate(s,&s->animation_namespace_map);
    for(n=0;n<(s->map_animation_names.count?(int)s->map_animation_names.count:s->training_rigs?4:s->turret_animations_enabled?2:3);n++)if(!s->animation_namespace_catalogs[n])return 0;
    if(s->turret_program_enabled){
        if(!session_turret_program_current(s))return 0;
        if(!s->turret_program_admitted)return !s->runtime&&
            (s->view.state==GSC_SESSION_EMPTY||s->view.state==GSC_SESSION_COMPILED);
    }
    return session_animation_namespace_certificate(s,&s->animation_namespace_map);
}
/* Earlier selected scopes keep their original callback count/order. */
static int session_animation_resources_current(GscSession *s) {
    return session_start_origin_map_current(s)&&session_animation_namespace_map_current(s)&&
        (!s->developer_selected||(s->turret_program_enabled&&!s->turret_program_admitted)||session_animation_namespace_certificate(s,&s->developer.certificate));
}
'''

HEADER = r'''
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
typedef struct { uint64_t epoch; unsigned slot; } GscEntityRef;
'''
BINDINGS = r'''
typedef struct { GscMapExecutionCertificate certificate; } Selection;
typedef struct { int developer_value_only,developer_selected,map_developer_selected;Selection developer; } GscProgram;
typedef int (*Validate)(void*,const GscEntityRef*);
typedef struct { void*user;Validate validate; } Host;
typedef struct {
 GscProgram *program;
 GscReadOnlyContext readonly_context;
 int native_readonly_scan,entities_enabled,anim_data_enabled,animation_namespace_enabled,animation_refs_enabled;
 int map_actor_animations_enabled,developer_admitted;
 char error[80];Host entities;void *readonly_entity_user; Validate readonly_entity_validate;
 GscMapExecutionCertificate anim_data;Selection developer_admission;
} GscRuntime;
enum{ GSC_SESSION_EMPTY,GSC_SESSION_COMPILED,GSC_SESSION_PREPARED,GSC_SESSION_RUNNING };
typedef struct {
 int busy,abort_requested,animation_namespace_map_busy,animation_namespace_enabled,required_declarations_enabled;
 int training_rigs,turret_animations_enabled,turret_program_enabled,turret_program_admitted;
 int developer_selected,map_developer_selected,actor_program_enabled,map_actor_program_enabled;
 int actor_bootstrap_enabled,root_map_enabled,entities_enabled;
 struct { unsigned count; } map_animation_names;
 struct { char error[80];int state,logical_ms;uint64_t session_id; } view;
 GscRuntime *runtime;GscProgram *program;
 struct{ GscMapExecutionCertificate map_certificate; } actor_bootstrap;
 GscMapExecutionCertificate animation_namespace_map,root_map;
 void *animation_namespace_catalogs[4];Selection developer;
} GscSession;
static GscSession s,second,*gscTestSession;
static GscRuntime r,other;
static GscProgram p,p2;
static struct { uint64_t token,epoch;GscSession*session;int enabled; } gscMapDeveloper;
static struct {uint64_t epoch,id;GscSession *session;} gscNativeProgram;
static struct {int spawning,restarted;} level;
static uint64_t gscTestId;
static int gscVehicleFramesSelected,gscTestPreparingEarly,gscTestStopRequested;
static int mode,lane,module,dev,origin,mapok,which;
static char logbuf[128];static int n;
static int old_session_animation_resources_current(GscSession *);
static int session_animation_resources_current(GscSession *);
static void event(char c){
 assert(n<120);logbuf[n++]=c;logbuf[n]=0;
 if((c=='P'||c=='D')&&s.animation_namespace_map_busy!=1)abort();
}
static int GscCampaignLane47(void){return lane;}
static uint64_t G_Cod1EntityMapEpoch(void){return 21;}
static int gsc_session_is_running(GscSession*t,uint64_t id){
 return t&&id==t->view.session_id&&t->view.state==GSC_SESSION_RUNNING&&!t->view.error[0];
}
static int GscTestModuleReadCurrent(void){event('M');return module;}
static void mutate(int q){
 switch(q){
 case 0:s.busy=0;break;case 1:s.abort_requested=1;break;
 case 2:s.view.error[0]='x';break;case 3:s.runtime=&other;break;
 case 4:s.view.session_id++;break;case 5:s.view.state=GSC_SESSION_EMPTY;break;
 case 6:s.view.logical_ms++;break;case 7:s.developer.certificate.receipt++;break;
 case 8:s.developer.certificate.current=NULL;break;case 9:s.animation_namespace_map.receipt++;break;
 case 10:s.animation_namespace_map.current=NULL;break;
 case 11:assert(!(which?session_animation_resources_current(&s):old_session_animation_resources_current(&s)));break;
 case 12:r.readonly_context.developer_after_program=NULL;break;
 case 13:gscMapDeveloper.token++;break;case 14:gscMapDeveloper.epoch++;break;
 case 15:s.root_map.current=NULL;break;
 }}
static int trap_Cvar_VariableIntegerValue(const char*k){
 assert(!strcmp(k,"developer_script"));event('D');
 if(mode>=116&&mode<132)mutate(mode-116);
 return dev;
}
static int GscCampaignProgramCurrent(uint64_t epoch){
 event('P');
 if(mode>=100&&mode<116)mutate(mode-100);
 if(epoch!=21||!mapok){strcpy(s.view.error,"namespace failed");return 0;}
 return mapok;
}
static int offer,replyBytes,dropOffer,changedReader,saveValue,valueReads,postMutation;
int G_Cod1ProgramValuesActive(void){return offer;}
int G_Cod1ProgramControlsActive(void){return 1;}
static int GscNativeProgramControlsSelected(void){return !changedReader;}
static int GscTestModuleReadSave(const int *save){
 assert(save&&s.animation_namespace_map_busy==1);
 event('V');
 if(postMutation>=0)mutate(postMutation);
 return module&&!*save;
}
static int GscCampaignProgramRead(uint64_t epoch,cod1ProgramValues_t *values){
 int result=GscCampaignProgramCurrent(epoch);
 if(result==1&&offer){
  assert(values&&!values->bytes&&!values->save&&!values->developer);
  valueReads++;
  values->bytes=replyBytes;values->developer=dev;values->save=saveValue;
  if(dropOffer)offer=0;
 }
 return result;
}
static int alt_after(uint64_t t,uint64_t epoch,uint64_t id){
 assert(s.animation_namespace_map_busy&&t==7&&epoch==21&&id==6);
 event('F');return 1;
}
static int session_entity_validate(void*x,const GscEntityRef*y){abort();return 0;}
static int other_validate(void*x,const GscEntityRef*y){return -23;}
static int dummy_actor(const GscEntityRef*x,uint64_t y){abort();return 0;}
static int session_start_origin_map_current(GscSession*t){event('O');return t&&origin;}
static int session_turret_program_current(GscSession*t){event('T');return t!=NULL;}
static void session_terminal(GscSession*t,const char*e){strcpy(t->view.error,e);}
static int dummy_map(uint64_t t){event('X');return 1;}
static int alt_dev(uint64_t t){event('Y');return 1;}
'''
CASES = r'''
static int setup(int k){
 GscReadOnlyContext *c=&r.readonly_context;
 memset(&s,0,sizeof(s));memset(&r,0,sizeof(r));memset(&p,0,sizeof(p));memset(&level,0,sizeof(level));
 memset(logbuf,0,sizeof(logbuf));n=0;
 mode=k;lane=origin=mapok=module=dev=1;
 offer=dropOffer=changedReader=saveValue=valueReads=0;postMutation=-1;
 replyBytes=sizeof(cod1ProgramValues_t);
 gscMapDeveloper.token=7;gscNativeProgram.epoch=gscMapDeveloper.epoch=21;
 gscMapDeveloper.session=gscNativeProgram.session=gscTestSession=&s;
 gscMapDeveloper.enabled=gscVehicleFramesSelected=1;
 gscTestPreparingEarly=gscTestStopRequested=0;
 s.busy=1;s.view.state=GSC_SESSION_RUNNING;s.view.logical_ms=52;
 s.view.session_id=gscTestId=gscNativeProgram.id=6;s.runtime=&r;s.program=r.program=&p;
 s.animation_namespace_enabled=s.actor_program_enabled=s.map_actor_program_enabled=1;
 s.actor_bootstrap_enabled=s.developer_selected=s.map_developer_selected=1;
 s.root_map_enabled=s.entities_enabled=s.map_animation_names.count=1;s.animation_namespace_catalogs[0]=&s;
 c->developer.receipt=7;c->developer.current=GscMapDeveloperCurrent;
 c->map.receipt=13;c->map.current=dummy_map;c->animation.receipt=21;c->animation.current=GscCampaignProgramCurrent;
 c->actor_current=dummy_actor;c->frame_active=GscCampaignScanActive;
 c->developer_program=c->animation;c->developer_after_program=GscMapDeveloperAfterProgram;
 p.developer_selected=p.map_developer_selected=1;
 p.developer.certificate=s.developer.certificate=c->developer;
 s.actor_bootstrap.map_certificate=c->map;
 r.anim_data=s.root_map=s.animation_namespace_map=c->animation;
 r.entities_enabled=r.anim_data_enabled=r.animation_namespace_enabled=r.native_readonly_scan=r.map_actor_animations_enabled=1;
 r.entities.user=r.readonly_entity_user=&s;r.entities.validate=r.readonly_entity_validate=session_entity_validate;
 switch(k){
 case 0:return 1;case 1:dev=0;return 1;case 2:module=0;return 1;
 case 3:mapok=0;break;case 4:origin=0;break;
 case 5:mapok=0;gscMapDeveloper.token++;break;
 case 6:mapok=0;module=0;break;case 7:mapok=2;break;
 case 8:s.animation_namespace_catalogs[0]=NULL;break;
 case 9:gscTestId++;break;case 10:gscMapDeveloper.token++;break;
 case 11:gscMapDeveloper.session=&second;break;case 12:gscMapDeveloper.epoch++;break;
 case 13:level.spawning=1;break;case 14:level.restarted=1;break;
 case 15:lane=0;break;case 16:gscTestStopRequested=1;break;
 case 17:gscTestPreparingEarly=1;break;case 18:gscNativeProgram.id++;break;
 case 19:gscNativeProgram.session=&second;break;case 20:gscNativeProgram.epoch++;break;
 case 21:gscVehicleFramesSelected=0;break;
 case 22:s.view.state=GSC_SESSION_PREPARED;break;case 23:s.runtime=NULL;break;
 case 24:s.developer_selected=0;break;case 25:s.actor_program_enabled=0;break;
 case 26:s.map_actor_program_enabled=0;break;case 27:s.actor_bootstrap_enabled=0;break;
 case 28:s.map_developer_selected=0;break;case 29:s.animation_namespace_enabled=0;break;
 case 30:s.root_map_enabled=0;break;case 31:s.root_map.current=dummy_map;break;
 case 32:s.root_map.receipt++;break;case 33:s.entities_enabled=0;break;
 case 34:s.turret_program_enabled=s.turret_program_admitted=1;break;
 case 35:s.turret_program_enabled=1;break;case 36:s.busy=0;break;
 case 37:s.abort_requested=1;break;case 38:s.view.error[0]='e';break;
 case 39:s.animation_namespace_map_busy=1;break;
 case 40:c->developer_after_program=NULL;break;case 41:c->actor_current=NULL;break;
 case 42:c->frame_active=NULL;break;case 43:c->map.current=NULL;break;
 case 44:c->map.receipt++;break;case 45:c->animation.receipt++;break;
 case 46:c->animation.current=dummy_map;break;case 47:c->developer_program.receipt++;break;
 case 48:c->developer_program.current=dummy_map;break;
 case 49:c->developer.receipt++;break;case 50:c->developer.current=alt_dev;break;
 case 51:r.entities.user=&second;break;case 52:r.readonly_entity_user=&second;break;
 case 53:r.entities.validate=other_validate;break;case 54:r.readonly_entity_validate=other_validate;break;
 case 55:r.native_readonly_scan=0;break;case 56:r.native_readonly_scan=2;break;
 case 57:r.error[0]='x';break;case 58:r.program=&p2;break;
 case 59:r.entities_enabled=0;break;case 60:r.anim_data_enabled=0;break;
 case 61:r.animation_namespace_enabled=0;break;case 62:r.animation_refs_enabled=1;break;
 case 63:r.anim_data.receipt++;break;case 64:r.anim_data.current=dummy_map;break;
 case 65:p.developer_selected=0;break;case 66:p.map_developer_selected=0;break;
 case 67:r.map_actor_animations_enabled=0;break;case 68:r.developer_admitted=1;break;
 case 69:p.developer_value_only=1;r.developer_admitted=1;r.developer_admission=p.developer;break;
 case 70:p.developer.certificate.current=alt_dev;break;case 71:p.developer.certificate.receipt++;break;
 case 72:s.developer.certificate.current=alt_dev;break;case 73:s.developer.certificate.receipt++;break;
 case 74:s.animation_namespace_map.current=dummy_map;break;case 75:s.animation_namespace_map.receipt++;break;
 case 76:s.map_animation_names.count=0;s.required_declarations_enabled=1;break;
 case 77:s.map_animation_names.count=0;s.animation_namespace_catalogs[1]=s.animation_namespace_catalogs[2]=&s;break;
 case 78:s.developer.certificate.current=NULL;break;case 79:s.animation_namespace_map.current=NULL;break;
 default:assert(k>=100&&k<132);return k>=116;
 }
 return 0;
}
static int run(int k){
 GscSession ref;GscRuntime vm;int result,target,pair;char log[128];
 which=0;pair=setup(k);
 result=old_session_animation_resources_current(&s);
 memcpy(&ref,&s,sizeof(s));memcpy(&vm,&r,sizeof(r));strcpy(log,logbuf);
 if(pair&&strncmp(log,"OPPM",4)==0)memmove(log+1,log+2,strlen(log+2)+1);
 if((k==5||k==6)&&strcmp(ref.view.error,"namespace failed"))return 0;
 which=1;setup(k);target=session_animation_resources_current(&s);
 if(result!=target||memcmp(&ref,&s,sizeof(s))||memcmp(&vm,&r,sizeof(r))||strcmp(log,logbuf)){
  printf("case %d expected %s %d got %s %d\n",k,log,result,logbuf,target);return 0;
 }
 return 1;
}
static void values_cases(void){
 int count=0;
 for(int k=0;k<116;k++)if(k<80||k>=100){
  GscSession ref;GscRuntime vm;char expected[128];int old,now;
  which=1;setup(k);old=session_animation_resources_current(&s);
  memcpy(&ref,&s,sizeof(s));memcpy(&vm,&r,sizeof(r));strcpy(expected,logbuf);
  setup(k);offer=1;now=session_animation_resources_current(&s);
  /* A complete reply consumes the module and developer pair at V.
   * Keep the original result, program count and every other event. */
  if(strchr(logbuf,'V')){
   char *m=strchr(expected,'M');
   assert(m&&(!m[1]||!strcmp(m+1,"D")));m[0]='V';m[1]=0;
  }
  assert(old==now&&!memcmp(&s,&ref,sizeof(s))&&!memcmp(&r,&vm,sizeof(r)));
  assert(!strcmp(expected,logbuf));count++;
 }
 setup(0);offer=1;
 assert(session_animation_resources_current(&s)&&!strcmp(logbuf,"OPV")&&valueReads==1);
 dev=0;
 assert(!session_animation_resources_current(&s)&&!strcmp(logbuf,"OPVOPV")&&valueReads==2);
 dev=1;saveValue=2;
 assert(!session_animation_resources_current(&s)&&valueReads==3);
 saveValue=0;
 assert(session_animation_resources_current(&s)&&valueReads==4);
 /* A mismatched reply or withdrawn proof restores the independent reads. */
 for(int k=0;k<4;k++){
  setup(0);offer=1;
  if(k==0)replyBytes=0;
  if(k==1)--replyBytes;
  if(k==2)dropOffer=1;
  if(k==3)changedReader=1;
  assert(session_animation_resources_current(&s)&&!strcmp(logbuf,"OPMD")&&valueReads==1);
 }
 setup(0);offer=1;r.readonly_context.developer_after_program=alt_after;
 assert(session_animation_resources_current(&s)&&!strcmp(logbuf,"OPF"));
 setup(0);offer=1;s.developer.certificate.current=alt_dev;
 assert(session_animation_resources_current(&s)&&!strcmp(logbuf,"OPY")&&!valueReads);
 setup(0);offer=1;
 assert(session_animation_namespace_map_current(&s)&&!strcmp(logbuf,"P")&&!valueReads);
 for(int k=0;k<12;k++)if(k!=9&&k!=10){
  setup(0);offer=1;postMutation=k;
  assert(!session_animation_resources_current(&s)&&strchr(logbuf,'V'));
 }
 printf("namespace local V2 differential OK %d, live reads, fallback, reentry and post-call fences\n",count);
}
int main(void){
 int n=0;
 for(int k=0;k<132;k++)if(k<80||k>=100){if(!run(k))return 3;n++;}
 printf("namespace differential OK %d\n",n);values_cases();return 0;
}
'''

def function(source, name):
    pattern = r"(?m)^(?:static )?(?:int|GscDeveloperAfterProgram) +" + re.escape(name) + r"\s*\([^;{}]*\)\s*\{"
    match = re.search(pattern, source)
    assert match, name
    return source[match.start():source.index("\n}", match.end()) + 2] + "\n"


def fixture():
    header = (VM / "gsc_fixture.h").read_text(encoding="utf-8")
    state = (VM / "gsc_vm_state.inc").read_text(encoding="utf-8")
    namespace = (VM / "gsc_session_animation_namespace.inc").read_text(encoding="utf-8")
    developer = (HOST / "g_cod1_map_developer.inc").read_text(encoding="utf-8")
    game = (LIVE / "gsc_host/g_cod1_gsc_test.c").read_text(encoding="utf-8")
    types = header[header.index("typedef struct { uint64_t receipt;int (*current)(uint64_t); } GscMapExecutionCertificate;"):
                   header.index("} GscReadOnlyContext;") + len("} GscReadOnlyContext;")]
    controls = (ROOT / "src/qcommon/cod1_program_controls.h").read_text(encoding="utf-8")
    src = HEADER + "\n#define COD1_GSC_TEST_WIP 1\n" + controls + "\n" + types + "\n" + BINDINGS
    src += function(developer, "GscMapDeveloperControls")
    src += function(developer, "GscMapDeveloperRead")
    src += function(developer, "GscMapDeveloperCurrent")
    src += function(game, "GscCampaignScanActive") + function(game, "GscMapDeveloperAfterProgram")
    for name in ("G_Cod1NativeAnimationPair", "G_Cod1NamespaceProgramValues", "G_Cod1NamespaceDeveloperValues"):
        src += function(game, name)
    for name in ("readonly_certificate_matches", "readonly_developer_selected", "gsc_runtime_namespace_developer"):
        src += function(state, name)
    src += REFERENCE.replace("session_animation_", "old_session_animation_")
    src += namespace[namespace.index("static int session_animation_namespace_call("):
                     namespace.index("static void session_animation_namespace_destroy(")]
    return src + CASES


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as output:
        path = Path(output)
        (path / "namespace.c").write_text(fixture(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3",
                        "/D_CRT_SECURE_NO_WARNINGS", *flags, "namespace.c",
                        "/link", "/incremental:no", "/stack:8388608"], check=True, cwd=path)
        subprocess.run([path / "namespace.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
