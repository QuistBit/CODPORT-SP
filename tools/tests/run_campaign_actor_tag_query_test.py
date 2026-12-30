"""Exercise GAME tag aliases and cancellation on each side of the pose provider."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools/source-revisions/campaign/src"


def read(host):
    key = "game/gsc_host/g_cod1_" + host
    path = PROFILE / key
    return (path if path.exists() else ROOT / "src" / key).read_text(encoding="utf-8")


def block(code, start, end):
    return code[code.index(start):code.index(end, code.index(start))]


def source():
    # Keep the fixture's reduced storage closure tied to the real owner chain.
    for path, entry, child in (
        ("entity_host.c", "G_Cod1EntityStorageProtected", "TurretStoragePrivate(pointer,size)"),
        ("turret_host.inc", "TurretStoragePrivate", "ActorGenericPrivate(p,n)"),
        ("actor_generic_host.inc", "ActorGenericPrivate", "ActorFacePrivate(p,n)"),
        ("actor_face_host.inc", "ActorFacePrivate", "ActorFaceTagPrivate(p,n)"),
    ):
        body = block(read(path), "int " + entry + "(const void", "\n}")
        if child not in "".join(body.split()):
            raise RuntimeError(entry + " no longer covers " + child)
    tags = read("actor_face_tags.inc")
    clips = read("turret_animation_bank.inc")
    if "ActorFaceTagPublish(slot);c->stageResource=NULL;" not in tags:
        raise RuntimeError("tag publication no longer covered")
    segments = {
        "@EXTENT@": block(clips, "typedef struct {uintptr_t lo,hi;} TurretClipExtent;",
                           "static TurretClipExtent cod1TurretExtent;"),
        "@BUILD@": block(clips, "static int TurretClipRange(", "static void TurretBankReset("),
        "@RANGE@": block(read("actor_registry.inc"), "static inline int ActorOverlap(",
                         '#include "g_cod1_actor_scripted_lifecycle.inc"'),
        "@STORAGE@": block(tags, "static C1FActorTagResource *cod1FaceTagResources;",
                           "static void ActorFaceTagReset("),
        "@BUFFERS@": block(read("actor_goal.inc"), "static int cod1ActorGoalBusy",
                           "static int ActorClockLease("),
        "@TAGBUFFERS@": block(tags, "static int ActorFaceTagBuffers(", "static int ActorFaceTagMatrixRead("),
        "@QUERY@": tags[tags.index("static int ActorFaceTagMatrixRead("):],
    }
    text = CHECKS
    for name, body in segments.items():
        text = text.replace(name, body)
    return text


CHECKS = r"""
#include "g_local.h"
#include "g_cod1_actor.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

/* Only the storage classes and the pose provider are represented by fixtures. */
typedef struct { unsigned char *assembly,*raw[8]; } c1ad14Resource_t;
@EXTENT@
typedef struct Row {
    struct Row *next;
    c1ad14Resource_t *full;
    TurretClipExtent storage;
} C1FActorTagResource;
typedef struct {
    unsigned serial,sourcePose,jumper;
    char copiedName[128];
    int (*current)(void *);
    void *context,*readBuffer,*models[8],*parts[8];
    size_t readBytes,modelBytes[8],partBytes[8];
    c1ad14Resource_t *stageFull;
    C1FActorTagResource *stageResource;
} C1FActorTagCall;
typedef int c1aw14Pose_t;
typedef int C1ActorPoseRead;
static char cod1Actors[8],cod1Sentients[8],cod1ActorServerBones[8];
static int cod1NativeDObjEnabled;
static C1FActorTagResource row;
static C1FActorTagCall call;
gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
level_locals_t level;
vmCvar_t g_debugMove;
@RANGE@
@BUILD@
@STORAGE@
static const void *extra;
static unsigned inspections,acquires,releases,checks;
int G_Cod1EntityStorageProtected(const void *p,size_t n){
    if(!n)return 0;
    inspections++;
    return ActorOverlap(p,n,extra,1)||ActorFaceTagPrivate(p,n);
}
const GscActorGoalHost *G_Cod1ActorGoalHost(void){
    static const GscActorGoalHost host={0};
    return &host;
}
@BUFFERS@
/* Check both implementations on the same live owners, including changes
 * made by the provider. Count the independent reference walk separately. */
static unsigned batchVisits;
static int CheckBuffers(const void *p,size_t n,void *q,size_t m,char *r,size_t k){
    unsigned before=inspections;
    int actual=ActorGoalBuffers(p,n,q,m,r,k);
    unsigned visits=inspections-before;
    batchVisits+=visits;
    before=inspections;
    int exact=!ActorGoalPrivate(p,n)&&!ActorGoalPrivate(q,m)&&!ActorGoalPrivate(r,k)&&
        !ActorOverlap(p,n,q,m)&&ActorArguments(p,n,q,m,r,k);
    assert(actual==exact&&visits<=inspections-before+1);
    return actual;
}
@TAGBUFFERS@
static unsigned currentVisits;
static int CheckTagBuffers(const GscEntityRef*a,const char*name,size_t n,float*out){
    unsigned before=inspections;
    int actual=ActorFaceTagBuffers(a,name,n,out);
    currentVisits=inspections-before;
    batchVisits+=currentVisits;
    int exact=!ActorGoalPrivate(a,sizeof(*a))&&!ActorGoalPrivate(out,64)&&
        !ActorGoalPrivate(name,n)&&!ActorOverlap(a,sizeof(*a),out,64)&&
        !ActorOverlap(name,n,out,64);
    assert(actual==exact&&currentVisits<=4);
    return actual;
}
#define ActorGoalBuffers CheckBuffers
#define ActorFaceTagBuffers CheckTagBuffers
static C1FActorTagCall *ActorFaceTagAcquire(const GscEntityRef *a,const char *name,int now,
    int (*current)(void *),void *ctx,const C1ActorPoseRead *read){
    assert(!cod1FaceTagOperation);
    memset(&call,0,sizeof(call));
    acquires++;
    strcpy(call.copiedName,name);
    call.current=current;call.context=ctx;call.serial=cod1FaceTagSerial;
    return cod1FaceTagOperation=&call;
}
static void ActorFaceTagRelease(C1FActorTagCall *c){
    assert(c==cod1FaceTagOperation);
    releases++;
    cod1FaceTagOperation=NULL;
}
static int ActorFaceTagFence(C1FActorTagCall *c){
    return c==cod1FaceTagOperation && c->serial==cod1FaceTagSerial &&
           c->current(c->context)==1 && c==cod1FaceTagOperation && c->serial==cod1FaceTagSerial;
}
static int sample(float *m){
    int i;for(i=0;i<16;i++)m[i]=(float)(i+1);
    return 1;
}
#define C1DT_String(n) (strlen(n)<sizeof(call.copiedName))
/* The fixture has a provider and never enters a local sight UPDATE. */
#define ActorFaceTagStartHeld(c) 0
#define ActorFaceTagLookupFence ActorFaceTagFence
#define ActorFaceTagInputsHeld(c,a,n,f,ctx,prior) 0
#define ActorFaceTagStart(c,f) 1
#define ActorFaceTagResource(c) (&row)
#define C1AT14_Find(a,n) 5
#define ActorFaceQueryBones(c,r,b,f,m) sample(m)
#define ActorFaceModelPose(c,r,f,p) 1
#define C1AW584_TagMatrix(p,o,a,b,m) sample(m)
#define C1AT14_MatrixAngles(m,a) (memcpy(a,m,12),1)
#define G_Printf(...) ((void)0)
@QUERY@
static struct {
    GscEntityRef actor;
    char name[16];
    float origin[16],angles[3];
} data,expected;
static unsigned when,mode,cases;
static c1ad14Resource_t installed;
static int exactList(const void *p,size_t n){
    C1FActorTagResource *s;
    for(s=cod1FaceTagResources;s;s=s->next){
        unsigned j;
        const c1ad14Resource_t *r=s->full;
        if(ActorOverlap(p,n,s,sizeof(*s)))return 1;
        if(!r)continue;
        if(ActorOverlap(p,n,r,sizeof(*r))||ActorOverlap(p,n,r->assembly,sizeof(*r->assembly)))return 1;
        for(j=0;j<8;j++)if(ActorOverlap(p,n,r->raw[j],sizeof(*r->raw[j])))return 1;
    }
    return 0;
}
static void publishedRanges(void){
    struct {
        unsigned char before[16];
        C1FActorTagResource slots[11];
        c1ad14Resource_t info[11];
        unsigned char contents[11][17],after[19];
        C1FActorTagResource stage;
        c1ad14Resource_t pending;
    } a;
    unsigned i,k,n;
    unsigned char *start=(unsigned char*)&a;
    memset(&a,0,sizeof(a));
    for(i=0;i<11;i++){
        a.slots[i].full=a.info+i;
        a.info[i].assembly=a.contents[i]+8;
        a.info[i].raw[0]=a.contents[i];
        a.info[i].raw[7]=a.contents[i]+16;
        ActorFaceTagPublish(a.slots+i);
        assert(cod1FaceTagResources==a.slots+i);
        assert(!ActorFaceTagListMayOverlap(a.slots+i,a.before,sizeof(a.before)));
        assert(!ActorFaceTagListMayOverlap(a.slots+i,a.after,1));
        assert(ActorFaceTagListMayOverlap(a.slots+i,a.before,sizeof(a.before)+1));
        assert(ActorFaceTagListMayOverlap(a.slots+i,(void*)(UINTPTR_MAX-3),8));
        for(k=0;k<sizeof(a);k++)for(n=0;n<4;n++)
            assert(ActorFaceTagPrivate(start+k,n)==exactList(start+k,n));
        assert(!ActorFaceTagPrivate(a.contents[i]+10,4));
        assert(ActorFaceTagPrivate(a.contents[i]+15,2));
        assert(ActorFaceTagPrivate(a.contents[0]+16,1));
    }
    /* A newly borrowed span outside the committed list must still fail. */
    memset(&call,0,sizeof(call));cod1FaceTagOperation=&call;
    call.stageResource=&a.stage;call.stageFull=&a.pending;
    a.pending.raw[7]=a.after+3;call.readBuffer=a.after+9;call.readBytes=4;
    call.models[7]=a.after+1;call.modelBytes[7]=1;
    call.parts[7]=a.after+16;call.partBytes[7]=2;
    assert(ActorFaceTagPrivate(&a.stage,1)&&ActorFaceTagPrivate(&a.pending,1));
    assert(ActorFaceTagPrivate(a.after+3,1)&&ActorFaceTagPrivate(a.after+1,1));
    assert(ActorFaceTagPrivate(a.after+12,1)&&ActorFaceTagPrivate(a.after+17,1));
    assert(!ActorFaceTagPrivate(a.after+13,3));
    cod1FaceTagResources=NULL;
    assert(!ActorFaceTagPrivate(a.contents[0],1)&&ActorFaceTagPrivate(a.after+3,1));
    cod1FaceTagOperation=NULL;
    assert(!ActorFaceTagPrivate(a.after+3,1));
    /* A provider without a complete prefix forces exact inspection. */
    a.slots[0].storage.lo=a.slots[0].storage.hi=0;
    cod1FaceTagResources=a.slots;
    ActorFaceTagPublish(a.slots+1);
    assert(ActorFaceTagListMayOverlap(a.slots+1,a.before,1));
    assert(ActorFaceTagPrivate(a.contents[0],1));cod1FaceTagResources=NULL;
}
static const char *target;

static int provider(void *ctx){
    float out[16];
    assert(ctx==&data);
    if(++checks==when){
        switch(mode){
        case 1:return 0;
        case 2:cod1FaceTagSerial++;break;
        case 3:extra=target;break;
        case 4:call.parts[7]=(void *)target;call.partBytes[7]=1;break;
        case 6:
            memset(&installed,0,sizeof(installed));installed.raw[7]=(unsigned char*)target;
            row.full=&installed;ActorFaceTagPublish(&row);break;
        case 5:assert(!G_Cod1ActorFaceTagMatrix(&data.actor,data.name,level.time,out,provider,ctx));break;
        }
    }
    return 1;
}

static void test(int world,float *origin,float *angles,int valid,int started){
    unsigned i;
    memset(&data,0x21,sizeof(data));strcpy(data.name,"tag");
    memcpy(&expected,&data,sizeof(data));
    if(valid){
        for(i=0;i<(world?3:16);i++)expected.origin[i]=(float)((world?13:1)+i);
        if(world)for(i=0;i<3;i++)expected.angles[i]=(float)(1+i);
    }
    batchVisits=inspections=acquires=releases=checks=0;
    cod1FaceTagResources=NULL;memset(&row,0,sizeof(row));
    extra=NULL;cod1FaceTagSerial=7;
    int ok=world?G_Cod1ActorFaceTagWorld(&data.actor,data.name,level.time,origin,angles,provider,&data)
                :G_Cod1ActorFaceTagMatrix(&data.actor,data.name,level.time,origin,provider,&data);
    assert(ok==valid && !memcmp(&data,&expected,sizeof(data)));
    assert(acquires==started && releases==acquires && cod1FaceTagOperation==NULL);
    if(valid)assert(checks==2 && batchVisits>0 && inspections-batchVisits==(world?14:6));
    cases++;
}

/* Pure address checks, no dereference. Cover all bytes, padding, a
 * private gap, a split block, wraparound and the two-input alias rule. */
static void grouped(void){
    static unsigned char backing[3*65536];
    unsigned char *p=(unsigned char*)(((uintptr_t)backing+65535u)&~(uintptr_t)65535u);
    const GscEntityRef*a=(const GscEntityRef*)p;
    const char*name=(const char*)(p+64);
    float*out=(float*)(p+128);
    extra=NULL;
    assert(CheckTagBuffers(a,name,11,out)&&currentVisits==1);
    assert(CheckTagBuffers(a,(const char*)a+1,8,out)&&currentVisits==1);
    assert(!CheckTagBuffers(a,(const char*)out+63,1,out));
    assert(!CheckTagBuffers(a,name,11,(float*)p));
    assert(!CheckTagBuffers(a,name,11,(float*)(UINTPTR_MAX-3)));
    assert(!CheckTagBuffers(a,(const char*)(UINTPTR_MAX-2),11,out));
    assert(CheckTagBuffers(a,(const char*)(p+65536),11,out)&&currentVisits==2);
    assert(CheckTagBuffers(a,(const char*)(p+65530),11,out));
    for(unsigned i=0;i<192;i++){
        int hidden=i<sizeof(*a)||(i>=64&&i<75)||i>=128;
        extra=p+i;
        assert(CheckTagBuffers(a,name,11,out)==!hidden);
        if(!hidden)assert(currentVisits==4);
    }
    extra=NULL;
}
int main(void){
    float *out=data.origin,*angles=data.angles;
    const char *ranges[]={(char *)&data.actor,data.name,(char *)out,(char *)angles};
    int world,i,j;
    grouped();publishedRanges();
    for(cod1NativeDObjEnabled=0;cod1NativeDObjEnabled<2;cod1NativeDObjEnabled++){
        for(world=0;world<2;world++){
            int sizes[]={sizeof(data.actor),4,world?12:64,12};
            when=mode=0;
            test(world,out,angles,1,1);
            test(world,(float *)&data.actor,angles,0,0);
            test(world,(float *)data.name,angles,0,0);
            test(world,(float *)&cod1FaceTagSerial,angles,0,0);
            test(world,(float *)(UINTPTR_MAX-3),angles,0,0);
            if(world){
                test(world,out,out+2,0,0);
                test(world,out,(float *)&data.actor,0,0);
                test(world,out,(float *)data.name,0,0);
                test(world,out,(float *)&cod1FaceTagSerial,0,0);
            }
            for(when=1;when<=2;when++){
                for(mode=1;mode<=6;mode++){
                    for(i=0;i<(world?4:3);i++)for(j=0;j<sizes[i];j++){
                        target=ranges[i]+j;
                        /* Temporary pose buffers retire before world publication. */
                        int valid=mode==5 || (world && mode==4 && i>=2);
                        test(world,out,angles,valid,1);
                    }
                }
            }
        }
    }
    printf("PASS %u tag range, publication and provider cases\n",cases);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2", "/Ob2"]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/DGAMEDLL", "/DCOD1_GSC_TEST_WIP=1", "/DCOD1_GSC_R216_GAMEPLAY_WIP=1",
                        "/I" + str(PROFILE / "game"), "/I" + str(ROOT / "src/game"),
                        "/I" + str(PROFILE / "game/cod1_gsc"), "/I" + str(ROOT / "src/game/cod1_gsc"),
                        *flags, "test.c", "/link", "/incremental:no"], cwd=folder, check=True)
        subprocess.run([folder / "test.exe"], cwd=folder, check=True)


if __name__ == "__main__":
    main()
