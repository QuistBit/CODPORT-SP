"""Check the campaign facial pose admission against actual storage predicates.

The shared fixture owns the record layout, real address predicates, XAnim
storage and map directory. Only the unrelated storage classes, facial frame
header, vehicle-free identity and death admission are fixture inputs.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_actor_map_storage_test as storage


def source():
    read = storage.campaign
    fn = storage.fixture.function
    registry = read("g_cod1_actor_registry.inc")
    face = read("g_cod1_actor_face_frame.inc")
    goal = read("g_cod1_actor_goal.inc")
    field = read("g_cod1_actor_script_fields.inc")
    # Keep the reduced table faithful to the two links on which the predicate relies.
    protected = fn(read("g_cod1_entity_host.c"), "int G_Cod1EntityStorageProtected(")
    turret = fn(read("g_cod1_turret_host.inc"), "static int TurretStoragePrivate(")
    for body, child in ((protected, "TurretStoragePrivate(pointer,size)"),
                        (turret, "ActorGenericPrivate(p,n)"),
                        (fn(goal, "static int ActorGoalPrivate("), "G_Cod1EntityStorageProtected(p,n)")):
        if child not in "".join(body.split()):
            raise ValueError(f"storage coverage changed for {child}")
    first = protected.index("TurretStoragePrivate(")
    if [v.strip() for v in protected[:first].splitlines() if "return 0" in v] != ["if (!size) return 0;"]:
        raise ValueError("unrecognized storage bypass")
    return "\n".join((HOSTS, fn(registry, "static int ActorArguments("),
                      goal[goal.index("static int cod1ActorGoalBusy"):goal.index("static int ActorGoalLease(")],
                      ADMISSION, fn(field, "static int ScriptSentientProtected("),
                      fn(face, "static int ActorFacePoseRead("),
                      fn(field, "static int ActorPoseReadSelected("),
                      fn(field, "int G_Cod1ActorReadMapPoseField("), CHECKS))


ADMISSION = r"""
/* Preserve the logical member-count assertions even when stack layout
 * permits the production query to cover several members at once. */
static uint64_t batchGeneric;
static unsigned batchStorage;
static int CheckedAdmission(const void *p,size_t n,void *q,size_t m,char *r,size_t k){
    uint64_t from=resourceCounts.genericPrivate;
    unsigned start=storageCount;
    int actual=ActorGoalBuffers(p,n,q,m,r,k);
    uint64_t group=resourceCounts.genericPrivate-from;
    unsigned calls=storageCount-start;
    batchGeneric+=group;batchStorage+=calls;
    from=resourceCounts.genericPrivate;start=storageCount;
    int exact=!ActorGoalPrivate(p,n)&&!ActorGoalPrivate(q,m)&&!ActorGoalPrivate(r,k)&&
        !ActorOverlap(p,n,q,m)&&ActorArguments(p,n,q,m,r,k);
    CHECK(actual==exact);
    CHECK(group<=resourceCounts.genericPrivate-from+1&&calls<=storageCount-start+1);
    return actual;
}
#define ActorGoalBuffers CheckedAdmission
"""


HOSTS = r"""
typedef struct {
    int selected;
    uint64_t runtime,catalog,identity;
    cod1ActorLease_t lease;
} C1FaceFrame;
static C1FaceFrame cod1FaceFrames[COD1_ACTOR_CAPACITY];
static unsigned retained,poseCases,storageCount,fallback;
static uint64_t cod1ActorEngineSceneBusyEpoch;
static const void *extra;
static int ActorDeathLifetime(const cod1ActorRecord_t *actor){return retained&&!actor->alive;}
static int ActorPoseLease(const GscEntityRef *q,cod1ActorLease_t *lease){
    (void)q;(void)lease;fallback++;return 0;
}
static int EntityValidate(void *u,const GscEntityRef *q){
    (void)u;return cod1EntityReady&&G_Cod1EntitySameAllocation(q);
}
int G_Cod1EntityStorageProtected(const void *p,size_t n){
    if(!n)return 0;
    ++storageCount;
    return TurretStoragePrivate(p,n)||ActorOverlap(p,n,extra,1);
}
const GscActorGoalHost *G_Cod1ActorGoalHost(void){
    static const GscActorGoalHost host={0};
    return &host;
}
#define Q_stricmp _stricmp
"""


CHECKS = r"""
static void ReadPose(const GscEntityRef *ref,GscStringCastValue *out,char *err,size_t n,
                     int expected,int generic,int storage){
    int ok;
    batchGeneric=batchStorage=resourceCounts.genericPrivate=0;
    storageCount=0;fallback=0;
    ok=G_Cod1ActorReadMapPoseField(ref,out,err,n);
    CHECK(ok==expected);
    if(generic>=0)CHECK(resourceCounts.genericPrivate-batchGeneric==(unsigned)generic);
    if(storage>=0)CHECK(storageCount-batchStorage==(unsigned)storage);
    ++poseCases;
}

int main(void){
    GscStringCastValue value,empty={0},before;
    char err[256]={0};
    unsigned i;
    Setup(COD1_ACTOR_CAPACITY,0,R243_ACTOR_FLOAT_PATH);
    ResourceSetup(COD1_ACTOR_CAPACITY,1,1);
    resourceObserve=0;cod1MapTrees.ready=1;
    for(i=0;i<COD1_ACTOR_CAPACITY;i++){
        C1FaceFrame *f=cod1FaceFrames+i;
        C1GARecord *r=cod1GenericActors+i;
        cod1ActorRecord_t *a=cod1Actors+i;
        GscEntityRef ref=a->owner;
        CHECK(ActorClockLease(&ref,&f->lease));
        f->selected=1;f->runtime=r->runtime=31;f->catalog=r->catalog=32;
        f->identity=r->notify->ownerIdentity;r->lease=f->lease;
        ReadPose(&ref,&value,err,sizeof(err),1,5,5);
        CHECK(!memcmp(&empty,&value,sizeof(value))&&!fallback);
        a->scriptStrings.posePresent=1;strcpy(a->scriptStrings.pose,"prone");
        ReadPose(&ref,&value,err,sizeof(err),1,5,5);
        CHECK(value.type==1&&!strcmp(value.string,"prone"));
        ReadPose(&ref,&value,NULL,0,1,4,3);
        ReadPose(&ref,&value,(char*)r->notify,0,1,4,3);
        ReadPose(&ref,&value,(char*)UINTPTR_MAX,0,1,4,3);
        a->alive=0;retained=1;
        ReadPose(&ref,&value,err,sizeof(err),1,5,5);
        CHECK(!fallback&&value.type==1&&!strcmp(value.string,"prone"));
        retained=0;
        ReadPose(&ref,&value,err,sizeof(err),0,2,2);
        CHECK(fallback==1);a->alive=1;
        memset(&value,0xa5,sizeof(value));before=value;
        ReadPose(&ref,&value,NULL,1,0,-1,-1);
        ReadPose(&ref,&value,(char*)UINTPTR_MAX,3,0,-1,-1);
        ReadPose(&ref,&value,(char*)r->nodes,1,0,-1,-1);
        ReadPose(&ref,&value,(char*)r->names,1,0,-1,-1);
        ReadPose(&ref,&value,(char*)r->notify,1,0,-1,-1);
        ReadPose(&ref,&value,(char*)cod1ActorXAnim[i].tree.slots,1,0,-1,-1);
        ReadPose(&ref,&value,(char*)cod1ActorXAnim[i].tree.rows,1,0,-1,-1);
        ReadPose(&ref,&value,(char*)cod1Actors,1,0,-1,-1);
        ReadPose(&ref,&value,(char*)&cod1ActorGoalBusy,1,0,-1,-1);
        ReadPose(&ref,&value,(char*)G_Cod1ActorGoalHost(),1,0,-1,-1);
        ReadPose(&ref,&value,(char*)&ref+sizeof(ref)-1,1,0,-1,-1);
        ReadPose(&ref,&value,(char*)&value+sizeof(value)-1,1,0,-1,-1);
        ReadPose(&ref,(GscStringCastValue*)&ref,err,sizeof(err),0,-1,-1);
        ReadPose(&ref,(GscStringCastValue*)r->notify,err,sizeof(err),0,-1,-1);
        ReadPose(&ref,(GscStringCastValue*)(UINTPTR_MAX-3),err,sizeof(err),0,-1,-1);
        extra=(char*)&ref+sizeof(ref)-1;
        ReadPose(&ref,&value,err,sizeof(err),0,-1,-1);extra=NULL;
        resourceLeaves[RF_FACE].p=&ref;resourceLeaves[RF_FACE].n=sizeof(ref);
        ReadPose(&ref,&value,err,sizeof(err),0,-1,-1);
        resourceLeaves[RF_FACE].p=NULL;
        f->identity++;
        ReadPose(&ref,&value,err,sizeof(err),0,5,5);f->identity--;
        cod1ActorEngineSceneBusyEpoch=ref.epoch;
        ReadPose(&ref,&value,err,sizeof(err),0,5,5);cod1ActorEngineSceneBusyEpoch=0;
        f->selected=0;
        ReadPose(&ref,&value,err,sizeof(err),0,2,2);
        CHECK(fallback==1);f->selected=1;
        ++ref.generation;
        ReadPose(&ref,&value,err,sizeof(err),0,2,2);
        CHECK(fallback==1&&!memcmp(&before,&value,sizeof(value))&&!err[0]);
    }
    memset(&cod1MapTrees,0,sizeof(cod1MapTrees));
    ResourceCleanup();
    printf("PASS %u campaign pose checks, storage, protected intervals, owner and retention\n",poseCases);
    return 0;
}
"""


def build(directory, asan):
    command = storage.build(directory, asan)
    main = directory / "campaign-storage.c"
    code = main.read_text("utf-8").split(storage.CHECKS, 1)
    if len(code) != 2 or code[1].strip():
        raise ValueError("unrecognized campaign storage fixture")
    main.write_text(code[0] + source(), encoding="utf-8")
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary)
        subprocess.run(build(directory, args.asan), cwd=directory, check=True)
        subprocess.run([directory / "actor-resource-storage.exe"], cwd=directory, check=True)


if __name__ == "__main__":
    main()
