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
    segments = {
        "@RANGE@": block(read("actor_registry.inc"), "static inline int ActorOverlap(",
                         '#include "g_cod1_actor_scripted_lifecycle.inc"'),
        "@STORAGE@": block(tags, "static C1FActorTagResource *cod1FaceTagResources;",
                           "static void ActorFaceTagReset("),
        "@BUFFERS@": block(read("actor_goal.inc"), "static int cod1ActorGoalBusy",
                           "static int ActorClockLease("),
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
typedef struct Row { struct Row *next; c1ad14Resource_t *full; } C1FActorTagResource;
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
    inspections=acquires=releases=checks=0;
    extra=NULL;cod1FaceTagSerial=7;
    int ok=world?G_Cod1ActorFaceTagWorld(&data.actor,data.name,level.time,origin,angles,provider,&data)
                :G_Cod1ActorFaceTagMatrix(&data.actor,data.name,level.time,origin,provider,&data);
    assert(ok==valid && !memcmp(&data,&expected,sizeof(data)));
    assert(acquires==started && releases==acquires && cod1FaceTagOperation==NULL);
    if(valid)assert(checks==2 && inspections==(world?14:6));
    cases++;
}

int main(void){
    float *out=data.origin,*angles=data.angles;
    const char *ranges[]={(char *)&data.actor,data.name,(char *)out,(char *)angles};
    int world,i,j;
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
                for(mode=1;mode<=5;mode++){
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
