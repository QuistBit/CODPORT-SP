"""Link a synthetic prediction, notetrack handoff and playback across GSC modules.

Run the production VM and Actor method dispatcher, sparse clock and journal.
A test host supplies a private frame, DObj and marker clip, with no physics
or graph request. The independent controller/session test covers admission.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_prediction_reserve_test import actor, source as fixture
from run_campaign_script_chain_test import CAMPAIGN, HOST, CHECK, stage

DRIVER = r"""
static int command(void*u,const GscDamageRequest*q,GscDamageGate g,uintptr_t token){abort();return 0;}
static int shot_request(void*u,const GscShotRequest*q,GscShotGate g,uintptr_t token,char*e,size_t n){abort();return 0;}
static void exercise(int stack,int composed){
 Trial t;
 start(&t,stack,composed,
  "main(){e=getent(\"actor\",\"targetname\");"
  "level thread shared\\listener::capture(e);e BeginPrediction();"
  "shared\\helper::sample(e);"
  "pause=e PredictAnim(1);if(pause)shared\\record::emit(11);"
  "level waittill(\"forwarded\",k);if(k==\"test_marker\")shared\\record::emit(13);"
  "done=e PredictAnim(1);if(!done)shared\\record::emit(14);"
  "e EndPrediction();wait .05;shared\\helper::play(e);}",
  "capture(e){e waittill(\"saved\",name);shared\\record::emit(12);level notify(\"forwarded\",name);}",
  "sample(e){if(e getGroundEntType()==\"none\")shared\\record::emit(1);"
  "if(e getHitEntType()==\"world\")shared\\record::emit(2);"
  "if(e getHitYaw()==90)shared\\record::emit(3);if(e isDeflected())shared\\record::emit(4);}"
  "play(e){v=e PredictAnim(0);if(!v)shared\\record::emit(15);}");
 bucket(&t,50);bucket(&t,100);
 int expected[]={1,2,3,4,11,12,13,14,15};
 for(int i=0;i<9;i++)expect(&t,i,expected[i]);
 prediction_finish();
 finish(&t,9);
}
int main(void){
 for(int stack=0;stack<=1;stack++)for(int composed=0;composed<=1;composed++)exercise(stack,composed);
 puts("PASS prediction chain: two interpreters, two bootstrap paths, contacts, note, waittill relay, rollback and silent playback");
 return 0;
}
"""

BRIDGE = r"""
static GscRuntime *machine;
static int (*witness)(void*);
static void *token;
static const GscActorMethodRequest*active;
static unsigned notes,checks;
static unsigned char cod1ActorByEntity[MAX_GENTITIES];
static int ActorLocomotionReady(uint64_t epoch){return epoch==77;}
static int ActorDObjSummaryValid(const cod1DObjSummary_t*m,uint32_t count){
 return m->topologySerial==321&&m->modelCount==1&&count==1;
}
static int ActorPredictionPublish(C1GARecord*r,const GscActorMethodRequest*q,uint64_t fr,void*context){
 abort();return 0;
}
int G_Cod1GamePredictionCurrent(const GscActorMethodRequest*q,uint64_t fr,void*context){
 assert(q==active&&fr==frame&&context==token&&!checks);
 ++checks;
 return witness(token);
}
int G_Cod1GamePredictionNote(const GscActorMethodRequest*q,uint64_t fr,void*context,
 unsigned count,const char*event,const char*payload){
 assert(active==q&&fr==frame&&context==token&&checks==1&&count==1);
 assert(!strcmp(event,"saved")&&!strcmp(payload,"test_marker"));
 ++notes;
 return gsc_runtime_actor_method_note(machine,q,witness,token,count,event,payload);
}
int G_Cod1ActorPathRead(const GscEntityRef*e,cod1ActorPathView_t*out){
 if(!ActorRefEqual(e,&r->lease.entity))return 0;
 memset(out,0,sizeof(*out));out->lease=r->lease;return 1;
}
static int ActorContactCurrent(unsigned n,const C1ContactOwner*o){abort();return 0;}
int G_Cod1ContactFlags(const GscEntityRef*e,uint32_t*flags){abort();return 0;}
"""
GAME = r"""
void prediction_start(GscRuntime*vm){
 static c1ar14Root_t root;
 static c1ab14Clip_t body;
 cod1ActorRecord_t*a=cod1Actors;
 machine=vm;notes=0;
 memset(r,0,sizeof(*r));memset(nodes,0,sizeof(nodes));memset(&notify,0,sizeof(notify));
 memset(names,0,sizeof(names));memset(a,0,sizeof(*a));memset(&supplied,0,sizeof(supplied));
 supplied.epoch=77;supplied.generation=frame;supplied.session=9;
 a->nativeDataInitialized=a->dataInitialized=a->dobj.present=1;
 a->dobj.summary.topologySerial=321;a->dobj.summary.modelCount=1;
 a->defaults.lifeWords[6]=2047;a->defaults.lifeWords[0xf0/4]=2046;
 a->defaults.lifeWords[0x100/4]=0xbf800000;
 ((unsigned char*)a->defaults.lifeWords)[0x105]=1;
 cod1ActorByEntity[46]=1;
 SetUp(1);
 r->runtime=cod1FaceFrames->runtime=bridge_runtime=gsc_runtime_instance_identity(vm);
 root.magic=C1AR14_MAGIC;body.magic=C1AB14_MAGIC;root.bones=body.bones=1;
 cod1LocoResources.revision=41;
 cod1LocoResources.leaf[1].root=&root;cod1LocoResources.leaf[1].body=&body;
 cod1LocoResources.leaf[1].metadata=&metadata;cod1LocoResources.frequency[1]=frequency[1];
}
int prediction_call(void*u,const GscActorMethodRequest*q,GscActorMethodReply*reply,
 char*error,size_t n,int(*current)(void*),void*ctx){
 assert(!active&&q&&q->runtime_identity==r->runtime&&!q->invalid_operands);
 assert(ActorRefEqual(&q->entity,&r->lease.entity));
 active=q;token=ctx;witness=current;checks=0;
 level.time=q->now_ms;
 if(q->method==GSC_ACTOR_PREDICT_ANIM&&!q->operand.notify){
  assert(G_Cod1ActorReserveSettled()&&nodes[1].phase==.125f&&notify.flags[1].cursor==0);
  assert(q->now_ms>=50&&notes==1);
 }
 reply->kind=q->method==GSC_ACTOR_PREDICT_ANIM?GSC_ACTOR_METHOD_RESULT_INTEGER:GSC_ACTOR_METHOD_RESULT_VOID;
 const char*why=G_Cod1ActorPredictionInvoke(q,frame,ctx,reply);
 active=NULL;witness=NULL;token=NULL;
 if(why){snprintf(error,n,"%s",why);return 0;}
 assert(checks==1);return 1;
}
void prediction_finish(void){
 assert(notes==1&&!active&&G_Cod1ActorReserveSettled()&&nodes[1].phase==.375f);
 verify_owner(1);
 ActorXAnimRetire(0);ActorReserveClear();machine=NULL;
}
"""

def driver():
    text = CHECK[:CHECK.index("static void lifecycle(")]
    text = text.replace("{44, 541, 7}", "{77, 46, 3}").replace("{44,", "{77,")
    text = text.replace("void __cdecl G_Printf(const char *fmt,...) { (void)fmt; }", """
void prediction_start(GscRuntime*);
void prediction_finish(void);
int prediction_call(void*,const GscActorMethodRequest*,GscActorMethodReply*,char*,size_t,int(*)(void*),void*);
""")
    text = text.replace("    GscProgram*g=t->program;", """
    GscProgram*g=t->program;
    check(t,gsc_program_select_actor_method(g),"actor method profile");
""")
    text = text.replace("    if(composed){", """
    GscActorMethodHost host={NULL,prediction_call};
    check(t,gsc_runtime_select_actor_method(r,&host),"actor method host");
    prediction_start(r);
    if(composed){""")
    return text + DRIVER


def physical():
    text = fixture().split("static void register_event(void)")[0]
    start = text.index("static int interrupted;")
    end = text.index("static const c1XAnimTree_t*ActorMapTreeForLease(", start)
    text = text[:start]+text[end:]
    text = text.replace("static int cod1EntityReady=1,stale;", """
static int cod1EntityReady=1,stale;
static uint64_t bridge_runtime;
""").replace("if(runtime!=18||", "if(runtime!=bridge_runtime||")
    text = text.replace("static struct {const c1anm14Metadata_t*metadata[C1GA_COUNT];}cod1LocoResources;",
                        '#include "../qcommon/cod1_actor_bone14.h"\n'
                        '#include "../qcommon/cod1_actor_clock_ranges46.h"\n'
                        'typedef struct {uintptr_t lo,hi;} TurretClipExtent;\n' +
                        actor("locomotion_resources", "", "static void ActorLocomotionFree("))
    return "\n".join((
        text, BRIDGE,
        actor("locomotion_resources", "static uint64_t ActorPredictionResources(", "static int ActorLocomotionKernel46("),
        actor("reserve", "static int ActorContactType(", "static void ActorReserveRetire("),
        GAME,
    ))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "chain.c").write_text(driver(), encoding="utf-8")
        (path / "prediction.c").write_text(physical(), encoding="utf-8")
        includes = [flag for src in (CAMPAIGN / "src/game", HOST.parent)
                    for sub in ("", "gsc_host", "cod1_gsc") for flag in ("/I", src / sub)]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/DWIN32", "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        *includes, "chain.c", "prediction.c", "src/game/cod1_gsc/gsc_fixture.c",
                        "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "chain.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
