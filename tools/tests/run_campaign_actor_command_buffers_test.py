"""Verify the map command's two GAME admissions up to the receiver callback.

Use actual GAME predicates and the Session selector. Replace the receiver
itself to count handoffs and change the protected ranges between calls.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_actor_pose_buffers_test as pose


def source():
    read = pose.storage.campaign
    fn = pose.storage.fixture.function
    turret = fn(read("g_cod1_turret_host.inc"), "static int TurretStoragePrivate(")
    if "ActorImmediatePrivate(p,n)||ActorGenericPrivate(p,n)" not in "".join(turret.split()):
        raise ValueError("the turret storage coverage has changed")
    session = read("../cod1_gsc/gsc_session_map_actor_animations.inc")
    selector = fn(session, "int MapSessionValidationCaller(")
    if "returncurrent==session_map_validation_current||sessionMapValidation!=NULL;" not in "".join(selector.split()):
        raise ValueError("the Session selector has changed")
    generic = fn(read("g_cod1_actor_generic_host.inc"), "static int ActorGenericValidate(")
    immediate = fn(read("g_cod1_actor_immediate_host.inc"), "static int ActorImmediateInvoke(")
    # Stop when the real code would proceed to resource mutation.
    validate = generic[:generic.index(" if(!ActorGenericBuild())")] + " return -1;\n}\n"
    command = immediate[:immediate.index("  mapCommand=&scope;")] + "  return 1;\n }\n return -1;\n}\n"
    shared = pose.source().split("static int ScriptSentientProtected(", 1)[0]
    return "\n".join((shared, HOSTS, selector, validate, command, CHECKS))


HOSTS = r"""
typedef struct {int unused;} C1ActorMapCommand;
static int *sessionMapValidation;
static unsigned begun,handed,immediateCalls,commandCases;
static int refuse,renew;
static int session_map_validation_current(void *p){return p!=NULL;}
/* Distinct code so MSVC /OPT:ICF cannot fold this identity into the map callback. */
static int alternate(void *p){return p==&sessionMapValidation;}
static int MapSessionBeginCommand(const GscActorAnimationRequest *q,int(*current)(void*),void *ctx){
    CHECK(q&&current&&ctx);begun++;return !refuse;
}
static int ActorMapReceiverValidate(const GscEntityRef *q,uint64_t runtime,int now,int(*current)(void*),
                                    void *ctx,const GscActorAnimationRequest *input,C1ActorMapCommand *out){
    CHECK(q&&runtime==3&&now==level.time&&current&&ctx&&!!input==!!out);handed++;
    if(renew){
        resourceLeaves[RF_FACE].p=q;resourceLeaves[RF_FACE].n=sizeof(*q);
    }
    return current(ctx);
}
static int CountedImmediate(const void *p,size_t n){
    ++immediateCalls;return ActorImmediatePrivate(p,n);
}
#define ActorImmediatePrivate CountedImmediate
"""


CHECKS = r"""
static void Call(int command,const GscActorAnimationRequest *q,char *e,size_t bytes,
                 int(*current)(void*),int expected,int claims,int callbacks){
    int ctx=4,ok;
    unsigned repeats=0;
    batchGeneric=batchStorage=resourceCounts.genericPrivate=0;
    begun=handed=immediateCalls=0;
    ok=command?ActorImmediateInvoke(NULL,q,e,bytes,current,&ctx):
        ActorGenericValidate(NULL,&q->entity,q->runtime_identity,q->now_ms,e,bytes,current,&ctx);
    if(ok!=expected||begun!=(unsigned)claims||handed!=(unsigned)callbacks)
        fprintf(stderr,"case=%u command=%d bytes=%zu outcome=%d/%d claims=%u/%d handoffs=%u/%d selector=%d\n",
            commandCases,command,bytes,ok,expected,begun,claims,handed,callbacks,MapSessionValidationCaller(current));
    CHECK(ok==expected&&begun==(unsigned)claims&&handed==(unsigned)callbacks);
    if(expected==1){
        unsigned normal=bytes?2:1;
        CHECK(resourceCounts.genericPrivate-batchGeneric==(command?2+repeats*(bytes?2:1):normal+repeats));
        CHECK(immediateCalls==(command?(repeats?2:!bytes):0));
    }
    ++commandCases;
}
int main(void){
    int c,i;
    char err[128]={0};
    GscActorAnimationRequest q={0};
    Setup(COD1_ACTOR_CAPACITY,0,R243_ACTOR_FLOAT_PATH);
    ResourceSetup(COD1_ACTOR_CAPACITY,1,1);
    resourceObserve=0;cod1MapTrees.ready=1;cod1GenericMapOwner.program=4;
    q.runtime_identity=3;q.now_ms=level.time;
    for(c=0;c<=1;++c)for(i=0;i<COD1_ACTOR_CAPACITY;++i){
        C1GARecord *r=cod1GenericActors+i;
        q.entity=cod1Actors[i].owner;
#define TRY(buf,size,want) Call(c,&q,buf,size,session_map_validation_current,want,(want)&&c,want)
        TRY(err,sizeof(err),1);
        TRY(NULL,0,1);
        TRY((char*)r->notify,0,1);
        TRY((char*)r->nodes,1,0);
        TRY((char*)r->notify,1,0);
        TRY((char*)r->names,1,0);
        TRY((char*)cod1ActorXAnim[i].tree.slots,1,0);
        TRY((char*)cod1ActorXAnim[i].tree.rows,1,0);
        TRY((char*)&q.entity,1,0);
        TRY((char*)&cod1ActorGoalBusy,1,0);
        TRY((char*)UINTPTR_MAX,3,0);
        TRY(NULL,1,0);
        cod1GenericOperation.busy=1;TRY(err,sizeof(err),0);cod1GenericOperation.busy=0;
        cod1GenericMapOwner.program=0;TRY(err,sizeof(err),0);cod1GenericMapOwner.program=4;
        ++q.now_ms;TRY(err,sizeof(err),0);--q.now_ms;
        resourceLeaves[RF_IMMEDIATE].p=&q.entity;resourceLeaves[RF_IMMEDIATE].n=1;
        TRY(err,sizeof(err),0);resourceLeaves[RF_IMMEDIATE].p=err;
        TRY(err,sizeof(err),0);resourceLeaves[RF_IMMEDIATE].p=NULL;
        renew=1;TRY(err,sizeof(err),1);renew=0;
        TRY(err,sizeof(err),0);resourceLeaves[RF_FACE].p=NULL;
        if(c){
            resourceLeaves[RF_FACE].p=(char*)&q+sizeof(q)-1;resourceLeaves[RF_FACE].n=1;
            TRY(err,sizeof(err),0);resourceLeaves[RF_FACE].p=NULL;
            refuse=1;Call(c,&q,err,sizeof(err),session_map_validation_current,0,1,0);refuse=0;
        }
        Call(c,&q,err,sizeof(err),alternate,-1,0,0);
        Call(c,&q,err,sizeof(err),NULL,0,0,0);
        CHECK(!err[0]);
    }
    memset(&cod1MapTrees,0,sizeof(cod1MapTrees));
    ResourceCleanup();
    printf("PASS %u validation and command prefix cases with revised storage at handoff\n",commandCases);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        command = pose.storage.build(path, args.asan)
        dest = path / "campaign-storage.c"
        base = dest.read_text("utf-8").split(pose.storage.CHECKS, 1)
        if len(base) != 2 or base[1].strip():
            raise ValueError("unexpected storage fixture")
        dest.write_text(base[0] + source(), encoding="utf-8")
        subprocess.run(command, cwd=path, check=True)
        subprocess.run([path / "actor-resource-storage.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
