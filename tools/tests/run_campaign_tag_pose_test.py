"""Exercise the actual GAME -> c1t -> CGAME path with typed DObj and EFX boundaries."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include "tools/source-revisions/campaign/src/game/cod1_gsc/gsc_fixture.h"
#include "tools/source-revisions/campaign/src/game/bg_cod1_entity_link_math.h"
#include "src/game/bg_cod1_tag_pose.h"
#define COD1_VEHICLE_TAG_FX 1
#define COD1_VEHICLE_NET_MARKER 679
#define COD1_SCRIPT_MODEL_NET_MARKER 680
#define G_Cod1ScriptTreeBound(...) (abort(),(GscTreeModel*)0)
#define G_Cod1ScriptTreeSelectAcquire(...) (abort(),(GscTreeModel*)0)
#define G_Cod1ScriptPlayback(...) (abort(),(GscScriptPlayback*)0)
#define G_Cod1ScriptFxTag(...) (abort(),0)
#define MAX_COD1_SCRIPT_FX 64
#define CS_COD1_SCRIPT_FX_TABLE 102
#define MAX_STRING_CHARS 1024
typedef int GscSession;
typedef struct {uint64_t topologySerial;} cod1ActorDObjLease_t;
typedef struct {int key;uint64_t topology,revision;} GscTreeModel;
typedef struct {unsigned runtime;} cod1PlaySpace_t;
typedef struct {uint64_t cursor;cod1PlaySpace_t space;} GscScriptPlayback;
typedef struct {char model[128];cod1PlaySpace_t treeSpace;uint64_t treeCursor;} GscVehicleRow;
typedef struct {uint64_t frame;int index,hasMatrix;float matrix[4][3];} cod1ScriptTagResult_t;
typedef struct {
    const char *model;
    struct {int density;} s;
    struct {float currentOrigin[3],currentAngles[3];} r;
} gentity_t;
typedef struct {
    GscSession *session;
    uint64_t id,epoch,map_epoch,incarnation,sequence,revision;
    int mode;
    char names[64][64];
} GscTestFxScene;

static GscTestFxScene gscTestFx;
static GscSession session;
static struct {int time,framenum;} level;
static GscVehicleRow vehicle;
static GscTreeModel tree;
static gentity_t g_entities[5];
static GscEntityRef owner={5,4,9};
static int gscTestStopRequested,alive,mode,reads,sends,actors;
static char message[1024],resourceText[128];
static int G_Cod1GscNativeCampaignActive(void){return alive;}
static int G_Cod1ScriptFrameEntered(void){return level.time==900 && alive;}
static int G_Cod1EntitySameAllocation(const GscEntityRef *q){
    return alive && q->epoch==5 && q->generation==9 && q->slot==4;
}
static GscVehicleRow *GscVehicleFind(const GscEntityRef *q){
    return G_Cod1EntitySameAllocation(q)?&vehicle:NULL;
}
static int G_Cod1VehicleScriptTree(const GscEntityRef *q,GscTreeModel *out){
    if(!GscVehicleFind(q)||g_entities[4].s.density!=COD1_VEHICLE_NET_MARKER)return 0;
    *out=tree;return 1;
}
static int G_Cod1VehicleScriptTag(const GscEntityRef *q,const GscTreeModel *seal,
        const char *name,int index,cod1ScriptTagResult_t *out){
    int i;
    assert(GscVehicleFind(q)&&seal->revision==tree.revision&&!strcmp(name,"Tag_Muzzle"));
    assert(index==-1||index==7);
    if(mode==1)return -1;
    if(mode==2)return 0;
    if(mode==3)tree.revision++;
    memset(out,0,sizeof(*out));
    out->frame=31;out->index=7;
    if(index>=0){
        if(mode==26)return 0;
        out->hasMatrix=1;
        for(i=0;i<3;i++)out->matrix[i][i]=1;
        out->matrix[3][0]=11;out->matrix[3][1]=-2;out->matrix[3][2]=5;
        if(mode==4)out->frame++;
        if(mode==5)out->index++;
        if(mode==6)vehicle.treeCursor++;
        if(mode==7)out->matrix[0][0]=-1;
        if(mode==8)out->matrix[3][1]=CQ_FloatFromBits(0x7f800000);
        if(mode==9)g_entities[4].r.currentAngles[0]++;
        if(mode==10)alive=0;
        if(mode==11)out->hasMatrix=0;
    }
    return 1;
}
static int G_Cod1EntityTagFxQuery(void *u,int ms,GscTagFxQuery *q,char *e,size_t n){
    assert(!g_entities[4].s.density);actors++;
    if(q->phase==GSC_TAG_FX_MODEL){
        q->model_identity=21;q->model_present=1;strcpy(q->model_name,"actor");
    }else q->bone_index=7;
    return 1;
}
static int G_Cod1ActorCaptureDObj(const GscEntityRef *q,cod1ActorDObjLease_t *d,char *e,size_t n){
    assert(!g_entities[4].s.density);d->topologySerial=21;return 1;
}
static int G_Cod1EntityTagFxValidate(const GscTagFxEvent *e,char *error,size_t n){
    assert(!g_entities[4].s.density);actors++;return 1;
}
static int G_Cod1EntityCapture(gentity_t *p,GscEntityRef *e){e->slot=0;return p==g_entities;}
static int GscTestQuakePlayerCurrent(const GscEntityRef *p){return !p->slot;}
static int GscTestFxAdmission(const GscTestFxScene *l){return l->epoch==gscTestFx.epoch;}
static int GscTestFxTimeCurrent(const GscTestFxScene *l,int now){return now==850&&GscTestFxAdmission(l);}
static int GscTestFxMarker(const GscTestFxScene *l,int now){return GscTestFxTimeCurrent(l,now);}
static int GscTestFxResourceText(char *s,size_t n,uint64_t epoch,int i,const char *name){
    return CF_EncodeResource(s,n,epoch,i,name);
}
static int GscTestFxRead(const GscTestFxScene *l,int slot,char *s,size_t n,int now,int running){
    if(++reads==2){
        if(mode==12)g_entities[4].r.currentOrigin[1]++;
        if(mode==13)tree.topology++;
        if(mode==14)level.framenum++;
        if(mode==15)strcpy(vehicle.model,"other");
        if(mode==16)gscTestFx.epoch++;
        if(mode==17)vehicle.treeSpace.runtime++;
        if(mode==18)return 0;
    }
    strcpy(s,resourceText);return slot==CS_COD1_SCRIPT_FX_TABLE+12;
}
static void GscTestError(char *s,size_t n,const char *e){if(s&&n)snprintf(s,n,"%s",e);}
static int trap_Cod1TrySendServerCommand(int slot,const char *cmd){
    assert(!slot);
    if(mode==19)return 0;
    sends++;strcpy(message,cmd);return 1;
}
#include "src/game/gsc_host/g_cod1_tag_fx_host.inc"

static char reason[192];
static int emit(void){
    reason[0]=0;
    GscTagFxQuery q={0};
    GscTagFxEvent e={0};
    q.operation_id=1;q.phase=GSC_TAG_FX_MODEL;q.bone_index=-1;q.entity=owner;q.index=12;
    if(!GscTestTagFxQuery(NULL,11,850,&q,NULL,0))return 0;
    q.phase=GSC_TAG_FX_BONE;strcpy(q.tag,"Tag_Muzzle");
    if(mode==20)q.entity.generation++;
    if(mode==21)vehicle.treeCursor++;
    if(mode==22)tree.revision++;
    if(!GscTestTagFxQuery(NULL,11,850,&q,NULL,0))return 0;
    if(q.bone_index<0){assert(mode==1);return 0;}
    e.entity=owner;e.index=12;e.operation_id=1;e.model_identity=q.model_identity;
    strcpy(e.tag,q.tag);strcpy(e.token,"12Tag_Muzzle");
    if(mode==23)e.model_identity++;
    if(mode==24)level.time++;
    if(mode==25)strcpy(e.token,"12Tag_muzzle");
    return GscTestTagFxPublish(NULL,11,850,&e,reason,sizeof(reason));
}
static void reset(int scenario){
    GscTestTagFxReset();mode=scenario;alive=1;reads=sends=actors=0;
    memset(&gscTestFx,0,sizeof(gscTestFx));gscTestFx.session=&session;
    gscTestFx.mode=43;gscTestFx.id=11;gscTestFx.epoch=3;gscTestFx.map_epoch=5;
    gscTestFx.incarnation=1;gscTestFx.sequence=44;
    strcpy(gscTestFx.names[12],"fixture/flash");
    assert(CF_EncodeResource(resourceText,sizeof(resourceText),3,12,gscTestFx.names[12]));
    level.time=900;level.framenum=10;
    memset(g_entities,0,sizeof(g_entities));g_entities[4].s.density=COD1_VEHICLE_NET_MARKER;
    g_entities[4].r.currentOrigin[0]=100;g_entities[4].r.currentOrigin[2]=-9;
    g_entities[4].r.currentAngles[1]=90;
    strcpy(vehicle.model,"fixture");vehicle.treeCursor=8;vehicle.treeSpace.runtime=2;
    tree.topology=978;tree.revision=16;tree.key=33;
}

typedef int qboolean, qhandle_t;
typedef float vec3_t[3];
#define qtrue 1
static struct {int time;} cg;
static int argc,plays,registrations,cancel;
static const char *args[12];
static char assembled[1024];
static uint64_t generation=8;
static cod1TagPose_t received;
static int trap_Argc(void){return argc;}
static void trap_Argv(int i,char *s,size_t n){snprintf(s,n,"%s",args[i]);}
static const char *CG_ConfigString(int slot){
    assert(slot==CS_COD1_SCRIPT_FX_TABLE+12);
    return resourceText;
}
static void CFL_Reset(qboolean full){(void)full;}
static void CFL_ResetEnd(void){}
#include "resource_path.inc"
#include "src/cgame/cg_cod1_tag_fx.inc"
uint64_t CG_Cod1EfxGeneration(void){return generation;}
void CG_Cod1EfxScriptClear(void){}
int CG_Cod1EfxScriptRegister(const char *s,cod1ScriptFxAdmission_t f,void *u){
    assert(f(u)&&!strcmp(s,"fixture/flash"));registrations++;
    return 17;
}
int CG_Cod1EfxScriptPlayBasis(int id,const float origin[3],const float basis[3][3],
        cod1ScriptFxAdmission_t f,void *u){
    assert(id==17&&f(u));
    if(cancel==1)generation++;
    if(cancel==2)CG_Cod1TagFxCommand();
    if(cancel==3)CG_Cod1ScriptFxReset(0);
    if(cancel==4)cg.time++;
    if(cancel==5)cgCod1ScriptFx.sequence++;
    if(cancel){assert(!f(u));return 0;}
    memcpy(received.basis,basis,sizeof(received.basis));
    memcpy(received.origin,origin,sizeof(received.origin));
    plays++;return 1;
}
static void split(const char *s){
    char *p;
    strcpy(assembled,s);args[0]=assembled;argc=1;
    for(p=assembled;*p;p++)if(*p==' '){*p=0;assert(argc<12);args[argc++]=p+1;}
}
static void encode(cod1TagFx_t *event,const cod1TagPose_t *pose){
    assert(CT_EncodePose(message,sizeof(message),event,pose));split(message);
}
static void codec(cod1TagFx_t event){
    cod1TagPose_t pose,out,original;
    cod1TagFx_t copy,expected;
    char buffer[COD1_TAG_POSE_CAPACITY],broken[98];
    float origin[3]={-0.0f,-1.0f,1.0f},angles[3],basis[12];
    int i;
    memset(event.token+2,'x',127);event.token[129]=0;
    for(i=0;i<4096;i++){
        angles[0]=(float)(i%360);angles[1]=(float)(i*97%360);angles[2]=(float)(i*17%360);
        origin[2]=(float)i*0.1f;
        assert(C1EL_Frame(origin,angles,basis));memcpy(pose.basis,basis,sizeof(pose.basis));
        memcpy(pose.origin,basis+9,sizeof(pose.origin));
        assert(CT_EncodePose(buffer,sizeof(buffer),&event,&pose));
        assert(strlen(buffer)==sizeof(buffer)-1);split(buffer);
        assert(CT_DecodePose(argc,args,&copy,&out)&&!memcmp(&out,&pose,sizeof(out)));
        assert(copy.sequence==event.sequence&&!strcmp(copy.token,event.token));event.sequence++;
    }
    buffer[0]='!';assert(!CT_EncodePose(buffer,sizeof(buffer)-1,&event,&pose)&&buffer[0]=='!');
    expected=copy;original=out;strcpy(broken,args[10]);args[10]=broken;
    for(i=0;i<96;i++){
        char c=broken[i];broken[i]='X';
        assert(!CT_DecodePose(argc,args,&copy,&out));broken[i]=0;
        assert(!CT_DecodePose(argc,args,&copy,&out));broken[i]=c;
    }
    broken[96]='0';broken[97]=0;assert(!CT_DecodePose(argc,args,&copy,&out));broken[96]=0;
    memcpy(broken,"7fc00000",8);assert(!CT_DecodePose(argc,args,&copy,&out));
    assert(!memcmp(&expected,&copy,sizeof(copy))&&!memcmp(&original,&out,sizeof(out)));
    assert(!CT_DecodePose(argc-1,args,&copy,&out));args[1]="1";
    assert(!CT_DecodePose(argc,args,&copy,&out));
}

#include "src/game/bg_cod1_debug_line.h"
typedef int cod1DebugTextClientLease_t;
typedef int cod1DebugLineClientLease_t;
static int debugText,debugLine,loopCommands;
static int CCT_Current(int *l){return *l;}
static int CCDL_Current(int *l){return *l;}
static void CG_Cod1DebugTextCommand(void){debugText++;}
static void CG_Cod1DebugLineCommand(void){debugLine++;}
void CG_Cod1LoopFxCommand(void){loopCommands++;}
#include "src/cgame/cg_cod1_fx_dispatch.inc"
static void dispatch_check(void){
    int valid=1,stale=0,i;
    assert(!strcmp(COD1_DEBUG_TEXT_COMMAND,COD1_TAG_FX_COMMAND));
    assert(!strcmp(COD1_DEBUG_LINE_COMMAND,COD1_LOOP_FX_COMMAND));
    assert(!CG_Cod1FxDispatch("c1f",&valid,&valid));
    for(i=0;i<32;i++){
        argc=i;
        if(i!=COD1_TAG_FX_ARGC&&i!=COD1_TAG_POSE_ARGC)
            assert(CG_Cod1FxDispatch("c1t",&valid,&valid));
        assert(CG_Cod1FxDispatch("c1l",&valid,&valid));
    }
    argc=COD1_DEBUG_TEXT_ARGC;assert(CG_Cod1FxDispatch("c1t",&stale,&valid));
    argc=COD1_DEBUG_LINE_ARGC;assert(CG_Cod1FxDispatch("c1l",&valid,&stale));
    assert(debugText==1&&debugLine==1&&loopCommands==1);
}
int main(void){
    int i;
    cod1TagFx_t event;
    cod1TagPose_t pose;
    for(i=1;i<=26;i++){
        reset(i);
        assert(!emit()&&!sends&&!actors&&!gscTestTagFx.sequence&&!gscTestTagFx.tokens[1][0]);
        if(i==4||i==5||i==11)assert(strstr(reason,"model bone frame"));
        if(i==6||i==9||i==10)assert(strstr(reason,"model changed during sample"));
        if(i==7)assert(strstr(reason,"world pose"));
        if(i==8)assert(strstr(reason,"world transform"));
        if(i==18)assert(strstr(reason,"resource after sample"));
        if(i==19)assert(strstr(reason,"reliable queue")&&strstr(reason,"entity=4 fx=12 bone=7 tag=Tag_Muzzle"));
        if(i==23||i==24||i==25)assert(strstr(reason,"request or scene"));
        if(i==26)assert(strstr(reason,"model bone sample"));
    }
    dispatch_check();
    cg.time=400;cgCod1ScriptFx.epoch=3;cgCod1ScriptFx.sequence=99;
    reset(0);assert(emit()&&sends==1&&!actors&&!emit()&&sends==1);
    split(message);assert(CT_DecodePose(argc,args,&event,&pose));
    assert(event.generation==9&&event.entity_slot==4&&event.model_identity==978&&event.sequence==1);
    assert(fabs(pose.origin[0]-102)<0.001&&fabs(pose.origin[1]-11)<0.001&&pose.origin[2]==-4);
    assert(fabs(pose.basis[0][1]-1)<0.001&&fabs(pose.basis[1][0]+1)<0.001);
    assert(CG_Cod1FxDispatch(args[0],NULL,NULL));CG_Cod1TagFxCommand();
    assert(plays==1&&registrations==1&&!memcmp(&received,&pose,sizeof(pose)));
    assert(cgCod1ScriptFx.sequence==99&&cgCod1TagFx.sequence==1);
    event.sequence=2;event.map_epoch++;encode(&event,&pose);CG_Cod1TagFxCommand();event.map_epoch--;
    event.epoch++;encode(&event,&pose);CG_Cod1TagFxCommand();event.epoch--;
    event.token[2]='t';encode(&event,&pose);CG_Cod1TagFxCommand();event.token[2]='T';
    cg.time--;encode(&event,&pose);CG_Cod1TagFxCommand();cg.time++;
    assert(plays==1&&cgCod1TagFx.sequence==1);
    for(cancel=1;cancel<=5;cancel++){
        event.sequence++;encode(&event,&pose);CG_Cod1TagFxCommand();
        assert(plays==1&&cgCod1TagFx.sequence==event.sequence);
        CG_Cod1TagFxCommand();assert(plays==1);
    }
    cancel=0;event.sequence++;encode(&event,&pose);CG_Cod1TagFxCommand();
    assert(plays==2&&registrations==2);
    event.sequence++;encode(&event,&pose);resourceText[0]=0;CG_Cod1TagFxCommand();
    assert(plays==2&&cgCod1TagFx.sequence==event.sequence);
    reset(0);g_entities[4].s.density=0;assert(emit()&&actors==3&&sends==1);
    CG_Cod1ScriptFxReset(1);cgCod1ScriptFx.epoch=3;split(message);
    assert(argc==10&&!strcmp(args[1],"1"));assert(CG_Cod1FxDispatch(args[0],NULL,NULL));
    assert(plays==2&&cgCod1TagFx.sequence==1);
    codec(event);
    puts("PASS c1t/c1l dispatch, 4096 exact poses, 26 GAME refusals with separate sample and queue errors, v1, dictionary, replay, independent sequences, EFX cancellation");
    return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    options = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if options.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        out = Path(work)
        # Reuse the production resource/cache lease code up to its public handlers.
        client = (ROOT / "src/cgame/cg_cod1_script_fx.inc").read_text(encoding="utf-8")
        prefix, _ = client.split("void CG_Cod1ScriptFxConfigChanged(")
        (out / "resource_path.inc").write_text(prefix, encoding="utf-8")
        (out / "fixture.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise", "/D_CRT_SECURE_NO_WARNINGS",
                        "/I", ROOT, "/I", ROOT / "src/cgame", "/I", ROOT / "src/game/cod1_gsc",
                        *flags, "fixture.c", "/link", "/INCREMENTAL:NO"], cwd=out, check=True)
        subprocess.run([out / "fixture.exe"], cwd=out, check=True)

if __name__ == "__main__":
    main()
