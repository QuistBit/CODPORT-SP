"""Exercise campaign CGAME resource admission and count actual v29 packet decodes."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / "tools/source-revisions/campaign/src/cgame"
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "q_shared.h"
#include "bg_public.h"
#include "scripted_wire.h"
#include "../qcommon/cod1_actor_scripted_bank14.h"
#include "../qcommon/cod1_actor_source_pose14.h"
static int packets,trees;
static int packetDecode(const c1asp14Packet_t *p,c1asp14Decoded_t *d){
    packets++;return C1ASP14_DecodeInner(p,d);
}
#define C1ASP14_DecodeInner packetDecode
#include "source_pose_wire.h"
#undef C1ASP14_DecodeInner
static int treeDecode(const c1asp14Packet_t *p,c1asp14Decoded_t *d){
    trees++;return C1ASP14_Decode(p,d);
}
#define C1ASP14_Decode treeDecode
typedef struct {int numEntities,serverTime;entityState_t entities[2];} snapshot_t;
typedef struct {entityState_t currentState,nextState;int interpolate;} centity_t;
static snapshot_t a,b;
static struct {snapshot_t *snap,*nextSnap;float frameInterpolation;int time;} cg;
static struct {int cod1MapEntities;} cgs={1};
static struct {int integer;} cg_sharedDObjCompare,cg_sharedDObjRender,cg_debugAnim;
static centity_t cent;
static int reads,regs,submits,alerts,live,fail,upgradeFail,failAlloc,allocated;
static char text[MAX_CONFIGSTRINGS][1024];
static int lastHandle;
static float lastX;
static const char *CG_ConfigString(int index){assert((unsigned)index<MAX_CONFIGSTRINGS);return text[index];}
static void CG_Printf(const char *fmt,...){if(strstr(fmt,"[378 cache"))alerts++;}
static int trap_FS_FOpenFile(const char *s,fileHandle_t *f,int mode){
    ++reads;*f=1;return 1;
}
static void trap_FS_Read(void *p,int n,fileHandle_t f){assert(f==1&&n==1);*(char*)p=1;}
static void trap_FS_FCloseFile(fileHandle_t f){assert(f==1);}
static void CGSP_Reset(void){}
#define CGTA_CACHE 16
static c1at14Resource_t topology;
static void release(c1ad14Resource_t *p){if(p){assert(live>0);--live;free(p);}}
static int createResource(const c1at14Input_t *in,unsigned count,c1ad14Resource_t **out){
    assert(count>=1&&in->model&&in->parts&&!*out);
    *out=calloc(1,sizeof(**out));assert(*out);++live;
    topology.topology.boneCount=1;(*out)->assembly=&topology;return 1;
}
static int modelHeader(const void *p,int n,c1mrModelHeader_t *m){
    assert(n==1&&*(const char*)p==1);strcpy(m->lodName[0],"synthetic");return 1;
}
#define C1AD14_Create createResource
#define C1AD14_Free release
#define C1MR_DecodeModel modelHeader
@OWNER@
static int trap_R_RegisterCod1TurretActor(const cod1TurretActorResourceState_t *d){
    ++regs;assert(d->partCount>=1);
    switch(fail){
    case 1:return 0;
    case 2:a.entities[0].cod1TurretActorGeneration++;break;
    case 3:text[a.entities[0].cod1TurretActorConfig][6]='Q';break;
    case 4:CGFA4_Reset();break;
    case 5:a.entities[1]=a.entities[0];a.numEntities++;break;
    case 6:cg.snap=NULL;break;
    }
    return 100+regs;
}
static int bank(c1ast14Bank_t *b,unsigned n){if(upgradeFail)return 0;b->count=n;return 1;}
#define C1AFU14_Bank(model,clips,b) bank(b,47)
#define C1ASB14_Bank(model,clips,other,b) bank(b,C1ASB14_LEAVES)
#define C1ASB14_Ready(x) 1
#define CGFA4_LoadClips(l) 1
static void *track[2*MAX_COD1_ACTOR_CONFIGS+4];
static void *bankAlloc(size_t n,size_t size){
    if(failAlloc)return NULL;
    assert(allocated<sizeof(track)/sizeof(track[0]));
    void *p=calloc(n,size);assert(p);track[allocated++]=p;return p;
}
static void bankFree(void *p){
    for(int i=0;i<allocated;i++)if(track[i]==p){track[i]=track[--allocated];break;}
    free(p);
}
#define calloc bankAlloc
#define free bankFree
@PROFILE@
@RESOURCE@
#undef calloc
#undef free

/* The packet, resource, endpoint selection, interpolation and submission
 * paths are production code. No retail assets, display or renderer needed. */
#define CGAP32_Frame() ((void)0)
#define CGAP32_Start() 0
#define CGAP32_End(...) ((void)0)
#define CGSP_Enabled() 0
#define CGSP_Endpoint(...) NULL
#define CGSP_SampleCurrentPose(...) NULL
#define CGSP_Render(...) ((void)0)
typedef int cgspEndpoint_t;
typedef struct {cod1TurretActorRenderState_t visual;} cgspClockOwner_t;
static struct {int submittedShared,renderRefused,renderFallback,legacySubmissions;} cgspStats;
static int CGFA4_SourceDecoded(const cgfa4Lease_t *l,cgfa4Resource_t *r,
        const c1asp14Decoded_t *d,const float *controls,c1ab14Accumulator_t *out){
    assert(r&&d->count&&controls&&out);return CGFA4_Current(l);
}
@SOURCE@
@ENDPOINT@
static int CGFA4_SamplePose(const cgfa4Lease_t *l,cgfa4Resource_t *r,
        const void *f,const void *s,const void *c,cod1TurretActorRenderState_t *p){
    c1ab14Accumulator_t acc={0};
    if(l->actor.cod1TurretActorVersion==COD1_SOURCE_POSE_WIRE_VERSION&&!CGFA4_SourceSample(l,r,&acc))return 0;
    memset(p,0,sizeof(*p));p->hModel=r->handle;p->boneCount=1;p->q[0][3]=1;
    p->sampleTick=l->actor.cod1TurretActorTick;p->origin[0]=l->actor.pos.trBase[0];return 1;
}
static int trap_R_AddCod1TurretActorToScene(const cod1TurretActorRenderState_t *state){
    ++submits;lastHandle=state->hModel;lastX=state->origin[0];return 1;
}
#define LerpAngle(a,b,f) ((a)+((b)-(a))*(f))
@POSE@
@ENTITY@

static void reset(void){
    CGFA4_Reset();assert(!live&&!allocated&&!cgfa4Busy);
    memset(&a,0,sizeof(a));memset(&b,0,sizeof(b));memset(&cent,0,sizeof(cent));
    memset(&cg,0,sizeof(cg));cg.snap=&a;cg.time=a.serverTime=500;a.numEntities=1;
    fail=upgradeFail=failAlloc=reads=regs=submits=alerts=packets=trees=0;
}
static void install(int index,unsigned model,int version,int slot){
    entityState_t *s=a.entities;
    memset(s,0,sizeof(*s));s->number=slot;s->eType=ET_GENERAL;
    s->pos.trType=s->apos.trType=TR_STATIONARY;s->cod1TurretEpochLo=1;
    s->cod1TurretActorGeneration=2;s->cod1TurretActorGun=-1;
    s->cod1TurretActorFlags=1;s->cod1TurretActorTick=500;
    s->cod1TurretActorConfig=index;s->cod1TurretActorVersion=version;
    snprintf(text[index],1024,"c1ta1|model%u@|head@tag_head",model);
    if(version==COD1_SOURCE_POSE_WIRE_VERSION){
        c1asp14Packet_t p={0};unsigned path[60],count=0;
        for(unsigned n=index==CS_COD1_JUMPER?892:123;n;n=c1asp14Definition[n].parent)path[count++]=n;
        p.count=count+1;p.weight[0]=1;
        for(unsigned i=1;i<=count;i++){p.source[i]=path[count-i];p.weight[i]=1;}
        assert(C1SourcePoseWireWrite(s,&p));
        if(index==CS_COD1_JUMPER)snprintf(text[index],1024,"j:1:0:%d:2|c1ta1|jump%u@",slot,model);
    }else s->cod1TurretActorGenericCurrent[0]=1;
    cent.currentState=*s;
}
static int draw(void){
    int n=submits;assert(CGFA4_Entity(&cent)==1&&!cgfa4Busy);
    return submits!=n;
}
static int decode(void){
    reset();install(C1TAW_ConfigIndex(22),5,29,578);
    packets=trees=0;assert(draw());int cold=packets;assert(trees==1);
    packets=trees=0;for(int i=0;i<64;i++)assert(draw());
    int hot=packets;assert(!trees&&regs==1&&reads==4);
    b=a;b.serverTime=550;b.entities[0].cod1TurretActorTick=550;b.entities[0].pos.trBase[0]=10;
    cg.nextSnap=&b;cg.frameInterpolation=.25f;cent.interpolate=1;cent.nextState=b.entities[0];
    packets=trees=0;assert(draw()&&lastX==2.5f);int pair=packets;assert(trees==1);
    packets=trees=0;for(int i=0;i<64;i++)assert(draw()&&lastX==2.5f);
    int repeat=packets;assert(!trees);
    printf("packet decodes cold=%d hot64=%d firstPair=%d pair64=%d\n",cold,hot,pair,repeat);
    cent.nextState.cod1TurretActorGeneration++;assert(draw()&&lastX==0);
    cent.nextState=b.entities[0];b.entities[0].cod1TurretEpochHi++;assert(draw()&&lastX==0);
    b.entities[0]=cent.nextState;assert(draw()&&lastX==2.5f);
    a.serverTime=499;assert(!draw());a.serverTime=500;assert(draw());
    a.entities[1]=a.entities[0];a.numEntities=2;assert(!draw());a.numEntities=1;
    a.entities[0].cod1TurretActorCurrent[1][24]=1;assert(!draw());
    a.entities[0]=cent.currentState;a.entities[0].cod1TurretActorGeneration=0;assert(!draw());
    a.entities[0]=cent.currentState;assert(draw());CGFA4_Reset();packets=0;assert(draw()&&packets>0);
    return cold==2&&!hot&&pair==2&&!repeat;
}
static int capacity(void){
    int first[MAX_COD1_ACTOR_CONFIGS]={0},n=0;reset();
    assert(MAX_COD1_ACTOR_CONFIGS==367);
    for(int i=0;i<MAX_COD1_ACTOR_CONFIGS;i++){
        install(C1TAW_ConfigIndex(i),i,29,500+i);
        if(draw()){first[i]=lastHandle;++n;}
    }
    printf("unique compositions %d/%d loaded, registrations=%d warnings=%d\n",n,MAX_COD1_ACTOR_CONFIGS,regs,alerts);
    assert(regs==n&&reads==4*n&&live==n);
    for(int i=MAX_COD1_ACTOR_CONFIGS-1;i>=0;i--){
        install(C1TAW_ConfigIndex(i),i,29,500+i);
        assert(draw()==(first[i]!=0));if(first[i])assert(lastHandle==first[i]);
    }
    assert(regs==n);
    install(C1TAW_ConfigIndex(2),MAX_COD1_ACTOR_CONFIGS+1,29,578);assert(!draw()&&alerts&&regs==n);
    install(C1TAW_ConfigIndex(2),2,29,578);assert(draw()&&lastHandle==first[2]);
    if(n==MAX_COD1_ACTOR_CONFIGS){
        install(C1TAW_ConfigIndex(2),2,4,578);assert(draw()&&lastHandle!=first[2]);
        install(C1TAW_ConfigIndex(2),2,25,578);assert(draw()&&lastHandle==first[2]);
        install(CS_COD1_JUMPER,18,29,578);assert(draw());
        a.entities[0].cod1TurretActorGeneration=3;assert(!draw());
        assert(live==MAX_COD1_ACTOR_CONFIGS+2);
    }
    return n==MAX_COD1_ACTOR_CONFIGS;
}
static void changes(void){
    int config=C1TAW_ConfigIndex(3);reset();install(config,3,29,578);assert(draw());int first=lastHandle;
    install(config,4,29,578);assert(draw()&&lastHandle!=first);int second=lastHandle;
    install(config,3,29,578);assert(draw()&&lastHandle==first);
    install(C1TAW_ConfigIndex(MAX_COD1_ACTOR_CONFIGS-1),4,29,582);assert(draw()&&lastHandle==second&&regs==2);
    install(config,3,25,578);upgradeFail=1;assert(!draw());
    install(config,3,29,578);assert(draw()&&lastHandle==first);
    install(config,3,25,578);upgradeFail=0;assert(draw()&&lastHandle==first);
    install(config,3,4,578);assert(draw()&&lastHandle!=first&&regs==3);
    for(fail=1;fail<=6;){
        int mode=fail;reset();fail=mode;install(config,3,29,578);
        assert(!draw()&&!live&&!allocated);
        fail=0;cg.snap=&a;a.numEntities=1;install(config,3,29,578);
        assert(draw()&&live==1&&regs==2);fail=mode+1;
    }
}
int main(void){
    int one=decode(),two=capacity();changes();reset();
    if(two){
        install(C1TAW_ConfigIndex(0),11,29,578);
        failAlloc=1;assert(!draw()&&!live&&!allocated&&!regs&&alerts==1);
        failAlloc=0;assert(draw()&&live==1);reset();
    }
    if(!one||!two)return 2;
    puts("PASS 367 unique v29 compositions, 25/4, jumper, rollback, snapshot and config changes");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    actor = (CLIENT / "cg_cod1_face_unmounted_actor.inc").read_text(encoding="utf-8")
    source = (ROOT / "src/cgame/cg_cod1_source_pose.inc").read_text(encoding="utf-8")
    resource = (CLIENT / "cg_cod1_face_resource40.inc").read_text(encoding="utf-8")
    # Keep the whole entity submission path up to the optional debug drawings.
    code = (FIXTURE.replace("@OWNER@", actor[:actor.index("static int CGFA4_PrepareProfile")])
            .replace("@PROFILE@", actor[actor.index("static int CGFA4_PrepareProfile"):
                                         actor.index('#include "cg_cod1_face_resource40.inc"')])
            .replace("@RESOURCE@", resource)
            .replace("@SOURCE@", source[source.index("static int CGFA4_SourceSample"):])
            .replace("@ENDPOINT@", actor[actor.index("/* Cache endpoint poses"):actor.index("static int CGFA4_SamplePose")])
            .replace("@POSE@", actor[actor.index("static cgfa4Endpoint_t *CGFA4_PoseImpl"):
                                      actor.index('#include "cg_cod1_shared_pose.inc"')])
            .replace("@ENTITY@", actor[actor.index("static int CGFA4_Entity("):actor.index("reportPose:")] +
                     "reportPose:\n" + actor[actor.index("done:if(cgfa4Busy"):actor.rindex("#endif")]))
    flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "client.c").write_text(code + "\n#endif\n", encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/DWIN32", "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS",
                        "/I" + str(CLIENT.parent / "game"), "/I" + str(ROOT / "src/game"),
                        "/I" + str(ROOT / "src/cgame"), "client.c", "/link", "/incremental:no"],
                       check=True, cwd=path)
        subprocess.run([path / "client.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
