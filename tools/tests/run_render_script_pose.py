"""Compare server tag samples and CGAME poses using local SP v14 data. MSVC x86.

Model owners, placement and the fixed input schedule are fixtures. The animation
catalogs and model data come from the supplied PK3s. Server clocks, entity deltas,
CG_General and CPU mesh capture use the production implementations. No GL or game
process is required. Run with --main <directory> or --manifest <build-manifest>.
"""
import argparse
import re
import struct
import zipfile
from contextlib import ExitStack
import subprocess
import sys
import tempfile
from pathlib import Path
from run_render_material_common import ROOT, archive_paths
from run_render_actor_pose_test import COMMON, CHECK as pose_fixture, packed

PROFILE = ROOT / "tools/source-revisions/campaign/src"
SRC = ROOT / "src"


def path(name):
    p = PROFILE / name
    return p if p.is_file() else SRC / name


def read(name):
    return path(name).read_bytes().decode("latin1").replace("\r\n", "\n")


def one(text, first, replacement):
    if text.count(first) != 1:
        raise ValueError(f"Expected exactly one occurrence of {first!r}")
    return text.replace(first, replacement)


def inputs(args):
    models="""character_foley head_foley gear_us_helmet_scrim gear_us_foley weapon_thompson
       character_airborne basehead_01 gear_us_helmet gear_us_load3 gear_us_frntgnrc gear_us_thompsonbelt
       parachute_animrig c47 parachute_flat_a vehicle_german_truck_truckride vehicle_car vehicle_peugeot_carride vehicle_peugeot_glass_front
       vehicle_peugeot_glass_rear vehicle_peugeot_shatteredglass_front
       vehicle_peugeot_shatteredglass_rear""".split()
    with ExitStack() as stack:
        index={}
        for pk3 in archive_paths(args):
            z=stack.enter_context(zipfile.ZipFile(pk3))
            for name in z.namelist():
                index[name.lower().replace("\\","/")]=(z,name)
        def read_original(name):
            z,source=index[name.lower()]
            return z.read(source)
        files={}
        for model in models:
            key="xmodel/"+model
            data=files[key]=read_original(key)
            assert struct.unpack_from("<H",data)[0]==14
            lod=data[30:data.index(0,30)].decode("ascii")
            for folder in ("xmodelparts/","xmodelsurfs/"):
                files[folder+lod]=read_original(folder+lod)
        layouts=b""
        for name in ("animation_rig_parachute","c47","germantruck"):
            raw=read_original("animtrees/"+name+".atr").decode("ascii")
            leaves=[s.strip() for s in raw.splitlines() if s.strip()]
            assert 0<len(leaves)<=31 and len(set(leaves))==len(leaves)
            layouts+=struct.pack("<I",len(leaves))
            for leaf in leaves:
                assert re.fullmatch(r"[a-zA-Z0-9_]{1,63}",leaf)
                key="xanim/"+leaf
                files[key]=read_original(key)
                layouts+=packed(leaf.encode("ascii"))
        # Match the observed compiled size and target ordinal using a bounded
        # retained subset. Siblings are compiled in reverse declaration order.
        raw=read_original("animtrees/stalingrad_drones.atr").decode("ascii")
        raw=re.sub(r"//[^\r\n]*","",raw)
        branch=re.search(r"\bwalk_run\s*:\s*loopsync\s*\{([^}]*)\}",raw)
        assert branch
        deaths=raw[:branch.start()].split()[:9]
        runs=[s for s in branch[1].split() if re.fullmatch(r"(?:pistol_)?crouchrun_loop_forward_[123]",s)]
        assert len(deaths)==9 and len(runs)==6 and runs[-4]=="pistol_crouchrun_loop_forward_3"
        for leaf in deaths[::-1]+runs[::-1]:
            key="xanim/"+leaf
            files[key]=read_original(key)
            layouts+=packed(leaf.encode("ascii"))
        return struct.pack("<I",len(files))+b"".join(packed(k.encode("ascii"))+packed(v)
            for k,v in files.items())+layouts


def take(s, first, last):
    i=s.index(first)
    return s[i:s.index(last,i)]


def declarations():
    common=take(COMMON,"#include <stdint.h>","static void match(")
    common=one(common,'#include "bg_public.h"','#include "bg_public.h"\n#define COD1_WEAPONDEF_IMPLEMENTATION\n#include "bg_cod1_weapondef.h"')
    common=one(common,'#include "q_shared.h"','#include "q_shared.h"\n#include "qcommon.h"')
    common=one(common,'static int word(void){','''static int resetOnRead;
static void mutateOnRead(void);
static void CGSPX14_Reset(void);
static int word(void){''')
    common=one(common,'if(retire){','if(resetOnRead)mutateOnRead();\n    if(retire){')
    common=one(common,'#include "bg_public.h"','#include "bg_public.h"\n#include "tr_types.h"\n#include <float.h>')
    common=one(common,'int serverTime;','int serverTime;struct {int clientNum;}ps;')
    common=one(common,'vec3_t lerpOrigin,lerpAngles;','vec3_t lerpOrigin,lerpAngles;refEntity_t refEnt;')
    common=one(common,'int interpolate;','int interpolate,currentValid;')
    common=one(common,'static struct {int cod1MapEntities;} cgs={1};',
                    'static struct {int cod1MapEntities,localServer,gametype; qhandle_t gameModels[MAX_MODELS];} cgs={1,1,GT_SINGLE_PLAYER};')
    common=one(common,'static int trap_R_AddCod1TurretActorToScene(',
        'static cod1TurretActorRenderState_t submittedState;\nstatic int trap_R_AddCod1TurretActorToScene(')
    common=one(common,'++submitted;','++submitted;submittedState=*s;')
    pool=read("server/sv_cod1_dobj_pool.h")
    dobj=read("server/sv_cod1_dobj.inc")
    query=read("server/sv_cod1_dobj_query.inc")
    spatial=read("server/sv_cod1_spatial.inc")
    api=read("server/sv_cod1_play_api.inc")
    entities=read("cgame/cg_ents.c")
    general=take(entities,"static void CG_General(","\n}\n")+"\n}\n"
    return '\n'.join([common,r"""
#undef ent
static cvar_t off;
cvar_t *cl_shownet=&off;
short LittleShort(short s){return s;}
int LittleLong(int i){return i;}
void Q_strncpyz(char *dst,const char *src,int size){CHECK(strlen(src)<(size_t)size);strcpy(dst,src);}
void QDECL Com_Printf(const char *fmt,...){}
void QDECL Com_Error(int code,const char *fmt,...){
    va_list ap;va_start(ap,fmt);vfprintf(stderr,fmt,ap);va_end(ap);exit(2);
}
void Com_Memset(void *dst,const int val,const size_t count){memset(dst,val,count);}
void Com_Memcpy(void *dst,const void *src,const size_t count){memcpy(dst,src,count);}

static int delta(entityState_t *from,entityState_t *to,entityState_t *result){
    byte buffer[MAX_MSGLEN];
    msg_t msg;
    MSG_Init(&msg,buffer,sizeof(buffer));
    MSG_Bitstream(&msg);
    MSG_WriteDeltaEntity(&msg,from,to,qtrue);
    CHECK(!msg.overflowed&&msg.cursize>0&&msg.cursize<MAX_MSGLEN);
    int end=msg.bit;
    MSG_BeginReading(&msg);
    int number=MSG_ReadBits(&msg,GENTITYNUM_BITS);
    CHECK(number==to->number);
    MSG_ReadDeltaEntity(&msg,from,result,number);
    CHECK(end==msg.bit);
    if(memcmp(result,to,sizeof(*to))){
        for(unsigned i=0;i<sizeof(*to);i++)if(((byte *)to)[i]!=((byte *)result)[i]){
            fprintf(stderr,"mismatch byte %u %u -> %u\n",i,((byte *)to)[i],((byte *)result)[i]);break;
        }
    }
    CHECK(!memcmp(result,to,sizeof(*to)));
    return msg.cursize;
}
static entityState_t base(void){
    entityState_t s={0};
    s.eType=ET_GENERAL;s.number=155;s.modelindex=71;s.groundEntityNum=ENTITYNUM_NONE;
    s.density=COD1_SCRIPT_MODEL_NET_MARKER;
    s.angles2[0]=s.angles2[1]=s.angles2[2]=1;
    s.pos.trType=s.apos.trType=TR_INTERPOLATE;
    s.pos.trBase[0]=-143.5625f;s.pos.trBase[2]=2377.25f;s.apos.trBase[1]=38.25f;
    return s;
}

static cvar_t cg_debugAnim;
#include "cg_cod1_script_trace.inc"
#include "cg_cod1_script_pose.inc"
#include "cg_cod1_entity_visibility.h"
static int ordinaryDraws;
int Q_strncmp(const char *a,const char *b,int n){return strncmp(a,b,n);}
static int CG_Cod1TurretActorEntity(centity_t *c){return c->currentState.cod1TurretActorVersion!=0;}
static int CG_Cod1TurretEntity(centity_t *c){return c->currentState.cod1TurretVersion!=0;}
static int CG_Cod1ActorSceneEntity(centity_t *c,refEntity_t *r){return 0;}
static int CG_TrainingRig(centity_t *c){return 0;}
static void trap_R_AddRefEntityToScene(const refEntity_t *r){CHECK(r->hModel==23);++ordinaryDraws;}
#include "cg_cod1_ammo_entity.inc"
#include "cg_cod1_vehicle_body.inc"
""",general,r"""
#include "g_public.h"
#include "cod1_dobj.h"
#include "cod1_precache.h"
static sharedEntity_t receiver;
static sharedEntity_t *SV_GentityNum(int slot){return slot==receiver.s.number?&receiver:NULL;}
static struct {int num_entities; char *configstrings[MAX_CONFIGSTRINGS];}sv;
static int changeVehicleOnRead;
static int CS_TableReady(void){return sv.num_entities>0 && sv.num_entities<=ENTITYNUM_WORLD;}
static int committed;
int SV_Cod1CommittedScriptTick(void){return committed;}
#include "sv_cod1_dobj_frame_work.h"
svCod1DObjFrameWork_t SV_Cod1DObjFrameWorkCurrent(void){
    return (svCod1DObjFrameWork_t){(uint64_t)committed,31,committed,GAME_RUN_FRAME};
}
void *Z_Malloc(int n){return calloc(1,n);}
void Z_Free(void *ptr){free(ptr);}
int FS_ReadFile(const char *path,void **out){
    fileHandle_t file=0;
    int n=trap_FS_FOpenFile(path,&file,FS_READ);
    if(!file)return -1;
    if(changeVehicleOnRead==2){
        sv.configstrings[CS_MODELS+225]=cfg[CS_MODELS+2];changeVehicleOnRead=0;
    }else if(changeVehicleOnRead){++receiver.s.effect2Time;changeVehicleOnRead=0;}
    *out=malloc(n);CHECK(*out&&trap_FS_ReadCount(*out,n,file)==n);
    trap_FS_FCloseFile(file);return n;
}
void FS_FreeFile(void *ptr){free(ptr);}
#include "sv_cod1_model_collision.h"
""",take(pool,'#define CD_RESOURCE_MAX','#endif'),
    take(spatial,'typedef struct {','#include "sv_cod1_location_trace.h"'),
    take(spatial,'static cod1SpatialActorState_t cod1SpatialActors','static int cod1SpatialActive'),
    take(spatial,'static int CS_Finite(','static int CS_Contents('),
    take(dobj,'#define CD_BLOB_MAX','static void SV_Cod1DObjClearScene('),
    take(dobj,'static int CD_BuildModel(','int SV_Cod1DObjSceneReset('),
    take(query,'static int CD_QueryResourcesValid(','int SV_Cod1DObjQuery('),
    api,
    '#include "sv_cod1_script_snapshot.inc"'])

BODY = r"""
static cod1DObjInstance_t object;
static cdTree_t *fixture;
static cdPlayback_t play;
static cdAssets_t assets;
static cdTreeSlot_t *sl;
static cdScriptPose_t pose;
static centity_t cent;
static c1ad14Resource_t *dobj;
static entityState_t previous;
static unsigned checkedBones,checkedPoses,failures;
static int packetBytes;
static void setup(const char *model,const char *jump,const char *idle,const char *hit){
    cod1TurretActorResourceState_t def={0};char wire[1024];
    const char *nameset[]={NULL,NULL,jump,idle,hit};
    ++current.generation;place(model);
    memset(&receiver,0,sizeof(receiver));memset(&cent,0,sizeof(cent));
    memset(&object,0,sizeof(object));memset(&pose,0,sizeof(pose));
    memset(&play,0,sizeof(play));memset(&assets,0,sizeof(assets));fixture=calloc(1,sizeof(cdTree_t)+32);CHECK(fixture);
    receiver.s=base();receiver.s.number=current.slot;receiver.s.modelindex=2;
    receiver.r.linked=qtrue;sv.num_entities=current.slot+1;
    sv.configstrings[CS_MODELS+2]=cfg[CS_MODELS+2];
    cent.currentValid=1;
    cent.lerpOrigin[2]=27;cent.lerpOrigin[1]=-35;cent.lerpAngles[0]=-73;cent.lerpAngles[1]=27;
    CHECK(C1RIG14_Composition(model,wire,&def));
    dobj=GRT_DObj(&def);CHECK(dobj);
    object.topology=dobj->assembly->topology;
    object.key=(cod1SpatialActorKey_t){current.epoch,121,current.slot,current.generation};
    object.entity=&receiver;object.serial=7;
    cod1DObjInstances[current.slot]=&object;
    for(unsigned i=0;i<def.partCount;++i){
        cod1DObjResourceEntry_t *e=cod1DObjResources+i;
        object.resources[i].slot=i;object.resources[i].identity=i+1;
        e->references=1;e->identity=i+1;e->resource=&dobj->assembly->part[i];
        snprintf(e->path,sizeof(e->path),"xmodel/%s",def.model[i]);e->scriptBind=dobj->raw[i]->bindQ;
        if(i>0){
            int index=CS_MODELS+220+i;
            strcpy(cfg[index],e->path);
            sv.configstrings[index]=cfg[index];
        }
        pose.views[i].top=&object.topology;pose.views[i].bindQ=e->scriptBind;
        pose.views[i].count=object.topology.models[i].boneCount;
    }
    pose.bank.bones=object.topology.boneCount;pose.count=object.topology.modelCount;
    cdScriptEpoch=cod1DObjEpoch=current.epoch;
    sl=cdTrees+current.slot;memset(sl,0,sizeof(*sl));sl->script=&receiver;
    sl->scriptIndex=2;sl->scriptKey=object.key;sl->revision=1;sl->owner=fixture;
    sl->server.model=&object;sl->server.tree=fixture;sl->client=sl->server;
    fixture->key=object.key;fixture->definition=42;fixture->nodes=5;fixture->assets=&assets;fixture->playback=&play;
    play.stepped=1;play.cursor=1;play.time=committed=first.serverTime=level.time+=50;
    play.space=(cdScriptSpace_t){1,2,3,4};
    assets.epoch=current.epoch;assets.space=(cod1PlaySpace_t){1,2,3,42,4,5};
    assets.def[0].children=1;assets.def[1].children=3;
    play.state.nodes[1].currentWeight=1;
    for(unsigned i=2;i<fixture->nodes;++i){
        c1ab14Clip_t *body=NULL;size_t size;
        void *bytes=GRT_Read("xanim",nameset[i],&size);
        CHECK(bytes && C1AB14_Decode(bytes,size,&body));free(bytes);
        assets.def[i].parent=1;
        assets.body[i]=body;strcpy(assets.layout.row[i].name,nameset[i]);
        play.state.nodes[i].phase=.25f;
    }
    play.state.nodes[2].currentWeight=1;
    previous=receiver.s;
}
static void cleanup(void){
    CGSPX14_Reset();C1AA14_Free(asset);asset=NULL;
    C1AD14_Free(dobj);dobj=NULL;
    for(unsigned i=2;i<fixture->nodes;++i)C1AB14_Free((c1ab14Clip_t *)assets.body[i]);
    cod1DObjInstances[current.slot]=NULL;memset(cod1DObjResources,0,sizeof(cod1DObjResources));
    memset(sl,0,sizeof(*sl));free(fixture);fixture=NULL;CHECK(!opened);
}
static void ready(void){
    entityState_t original=receiver.s;
    entityState_t packet=original;
    cdPlayback_t source=*sl->owner->playback;
    CHECK(SV_Cod1CopyScriptPose(&receiver,&packet,committed)==1);
    CHECK(!memcmp(&receiver.s,&original,sizeof(original))&&!memcmp(&source,sl->owner->playback,sizeof(source)));
    packetBytes=delta(&previous,&packet,&cent.currentState);previous=cent.currentState;
}
static void checkBones(const char *tag){
    c1ast14Node_t nodes[32];unsigned n;
    CHECK(C1DObjBonesResetViews(&pose.bones,pose.views,pose.count,first.serverTime));
    CHECK(CDS_ActiveNodes(&pose,sl->owner,nodes,&n)&&n>1);
    CHECK(geometry->boneCount==object.topology.boneCount&&geometry->partCount==object.topology.modelCount);
    int matched=0;
    for(unsigned i=0;i<geometry->boneCount;++i){
        if(!C1DObjBoneReady(&pose.bones,i)){
            c1DObjBonePlan_t plan;c1ab14Accumulator_t compact[128];
            CHECK(C1DObjPlanBone(&pose.bones,i,&plan));
            CHECK(C1AST14_SampleBonesMode(&pose.bank,nodes,n,plan.lane,plan.count,compact,128,1));
            CHECK(C1DObjBuildBones(&pose.bones,&plan,compact));
        }
        if(!strcmp(geometry->boneName[i],tag))++matched;
        CHECK(!memcmp(geometry->world[i].p,pose.bones.pose.matrix[i]+12,12));
        float axis[16];C1AW14_Axis(geometry->world[i].q,axis);
        for(unsigned j=0;j<3;++j)for(unsigned k=0;k<3;++k)
            CHECK(fabs(axis[4*j+k]-pose.bones.pose.matrix[i][4*j+k])<.00001);
        ++checkedBones;
    }
    CHECK(matched>0);++checkedPoses;
}
static void draw(const char *tag){
    int before=submitted,r,reg;
    int staticBefore=ordinaryDraws;
    CG_General(&cent);CHECK(submitted==before+1&&ordinaryDraws==staticBefore);
    CHECK(!memcmp(&cent.currentState,&previous,sizeof(previous)));
    CHECK(!memcmp(submittedState.origin,cent.lerpOrigin,sizeof(vec3_t)));
    CHECK(!memcmp(submittedState.baseAngles,cent.lerpAngles,sizeof(vec3_t)));
    checkBones(tag);
    r=reads;reg=registered;
    CG_General(&cent);
    CHECK(submitted==before+2&&r==reads&&reg==registered&&ordinaryDraws==staticBefore);
}
static void fail(void){
    entityState_t original=receiver.s,copy=original;
    CHECK(!SV_Cod1CopyScriptPose(&receiver,&copy,committed));
    CHECK(!memcmp(&original,&copy,sizeof(copy))&&!memcmp(&receiver.s,&original,sizeof(original)));
    ++failures;
}
static void omit(void){
    int before=submitted;
    CHECK(!CGSPX14_Submit(&cent)&&submitted==before);++failures;
}
static cod1PlayLayout_t original[3],drone;
static void layouts(void){
    for(int tree=0;tree<3;++tree){
        int n=word();CHECK(n<32);
        original[tree].row[0].children=n;
        for(int i=1;i<=n;++i){
            int length=word();CHECK(length>0&&length<64);
            CHECK(fread(original[tree].row[i].name,1,length,stdin)==length);
        }
    }
    drone.row[0].children=10;
    drone.row[1].children=6;
    drone.row[1].branchFlags=COD1_PLAY_BRANCH_LOOPSYNC;
    for(int i=2;i<=16;++i){
        int length=word();CHECK(length>0&&length<64);
        drone.row[i].parent=(i>=11);
        CHECK(fread(drone.row[i].name,1,length,stdin)==length);
    }
}
static unsigned leafId(const cod1PlayLayout_t *t,const char *name){
    for(unsigned i=1;i<=t->row[0].children;++i)if(!Q_stricmp(t->row[i].name,name))return i;
    CHECK(0);return 0;
}
static unsigned eventCount;
static cod1PlayRequest_t request;
static cod1PlayLayout_t layout;
static void command(int operation,unsigned node){
    cod1PlayResult_t result;
    cod1PlayBatch_t batch;
    int step=operation==COD1_PLAY_STEP||operation==COD1_PLAY_RESUME;
    request.operation=operation;
    request.gameTime=committed;
    request.clip=node?(4u<<16)|node:0;
    request.root=node && operation!=COD1_PLAY_FLAGGED_KNOB_RESTART ? (4u<<16) : 0;
    int code=SV_Cod1DObjPlayback(&request,operation==COD1_PLAY_LOAD?&layout:NULL,&result,step?&batch:NULL);
    if(code!=COD1_DOBJ_OK)fprintf(stderr,"play code %d op %d node %u time %d\n",code,operation,node,committed);
    CHECK(code==COD1_DOBJ_OK);
    CHECK(result.frame==committed);
    request.cursor=result.cursor;
    if(step){
        eventCount+=result.count;
        if(result.resume){
            CHECK(sl->owner->playback->pending);
            fail();
            command(COD1_PLAY_RESUME,0);
        }
    }
}
static void real(int index,const char *name,const char *jump,const char *idle,const char *hit,const char *tag){
    setup(name,jump,idle,hit);
    /* Replace the direct fixture with the actual allocator, gameplay operations and transfer. */
    sl->owner=NULL;sl->server.tree=NULL;memset(&sl->client,0,sizeof(sl->client));
    object.references=1;
    layout=original[index];
    unsigned count=layout.row[0].children+1;
    CHECK(CDT_Select(&object.key,object.serial,sl->revision,42,count)==COD1_DOBJ_OK);
    CHECK(sl->queued);fail();
    CHECK(SV_Cod1TransferEntityTrees()&&sl->client.model==&object&&object.references==2);
    fail();
    memset(&request,0,sizeof(request));
    request.version=COD1_PLAYBACK_VERSION;request.bytes=sizeof(request);
    request.key=object.key;request.space=assets.space;request.space.nodes=count;
    request.topology=object.serial;request.revision=sl->revision;
    strcpy(request.notify,"animation_finished");
    command(COD1_PLAY_LOAD,0);fail();
    unsigned ids[]={leafId(&layout,jump),leafId(&layout,idle),leafId(&layout,hit)};
    unsigned active=ids[0],maxActive=0,stopped=0,starts=0;
    unsigned included=0,peak=0,total=0;
    for(int tick=0;tick<252;++tick){
        if(tick>0){
            committed=first.serverTime=level.time+=50;
            command(COD1_PLAY_PREPARE,0);
            fail();
        }
        if(tick==0||tick==80||tick==160){
            if(tick){command(COD1_PLAY_STOP,active);active=ids[starts];}
            command(COD1_PLAY_START,active);++starts;
            if(tick==0){
                command(COD1_PLAY_SAMPLE,active);
                c1spx14Pose_t packet={0};
                if(CDS_SnapshotPacket(&object,sl->owner,committed,&packet)){ready();draw(tag);}
                else fail();
            }
        }
        command(COD1_PLAY_STEP,0);
        if(tick<249)command(COD1_PLAY_SAMPLE,active);
        if(tick==248)command(COD1_PLAY_STOP,active);
        cdPlayback_t *clock=sl->owner->playback;
        c1spx14Pose_t packet={0};
        unsigned leaves=0;
        for(unsigned j=1;j<count;++j)leaves+=clock->state.nodes[j].currentWeight>0;
        if(!leaves){fail();continue;}
        if(leaves>maxActive)maxActive=leaves;
        if(tick>=248&&!clock->activeClip)++stopped;
        ready();draw(tag);++included;
        total+=packetBytes;if((unsigned)packetBytes>peak)peak=packetBytes;
        CHECK(C1SPX14_Read(&cent.currentState,committed,&packet));
        for(unsigned j=1;j<packet.count;++j){
            unsigned index=packet.node[j].ordinal;
            CHECK(packet.node[j].phase==clock->state.nodes[index].phase);
            CHECK(packet.node[j].currentWeight==clock->state.nodes[index].currentWeight);
        }
    }
    printf("real %s frames=%u peak_bytes=%u total_bytes=%u simultaneous=%u after_stop=%u\n",
           tag,included,peak,total,maxActive,stopped);
    CHECK(maxActive>=2&&stopped==4&&starts==3&&included>=251);
    CDT_Set(current.slot,NULL,NULL);fail();
    CHECK(SV_Cod1TransferEntityTrees()&&object.references==1&&!cdAssetList);
    fail();cleanup();
}
/* Original XAnim and an equipped original character. Keep the synthetic
 * receiver independent of the actual map allocation and model choice. */
static void dronePose(void){
    cod1PlayResult_t result={0};
    unsigned prior=eventCount;
    CHECK(!strcmp(drone.row[14].name,"pistol_crouchrun_loop_forward_3"));
    setup(foley,drone.row[14].name,drone.row[15].name,drone.row[2].name);
    sl->owner=NULL;sl->server.tree=NULL;memset(&sl->client,0,sizeof(sl->client));
    object.references=1;
    CHECK(CDT_Select(&object.key,object.serial,sl->revision,42,17)==COD1_DOBJ_OK);
    CHECK(SV_Cod1TransferEntityTrees()&&sl->client.model==&object&&object.references==2);
    layout=drone;
    memset(&request,0,sizeof(request));
    request.version=3;request.bytes=sizeof(request);request.gameTime=committed;
    request.key=object.key;request.space=assets.space;request.space.nodes=17;
    request.space.index=5;request.topology=object.serial;request.revision=sl->revision;
    request.operation=COD1_PLAY_LOAD;
    CHECK(SV_Cod1DObjPlayback(&request,&layout,&result,NULL)==COD1_DOBJ_INVALID);
    CHECK(!sl->owner->assets&&!sl->owner->playback&&!cdAssetList);
    request.version=COD1_PLAYBACK_VERSION;
    command(COD1_PLAY_LOAD,0);
    request.clip=327694u;
    request.operation=COD1_PLAY_FLAGGED_KNOB;
    request.origin[COD1_KNOB_WEIGHT]=request.origin[COD1_KNOB_RATE]=1;
    strcpy(request.notify,"animdone");
    CHECK(SV_Cod1DObjPlayback(&request,NULL,&result,NULL)==COD1_DOBJ_OK);
    CHECK(result.cursor>request.cursor);request.cursor=result.cursor;
    for(int tick=0;tick<10;tick++){
        c1spx14Pose_t packet={0};
        if(tick){
            committed=first.serverTime=level.time+=50;
            command(COD1_PLAY_PREPARE,0);
        }
        command(COD1_PLAY_STEP,0);
        ready();draw("tag_eye");
        CHECK(C1SPX14_Read(&cent.currentState,committed,&packet));
        CHECK(packet.count==3&&packet.node[1].ordinal==1&&packet.node[2].ordinal==14);
        CHECK(packet.node[2].parent==1&&!strcmp(packet.node[2].clip,drone.row[14].name));
        CHECK(packet.node[1].phase==packet.node[2].phase);
        CHECK(packet.node[2].phase==sl->owner->playback->state.nodes[14].phase);
    }
    CHECK(eventCount==prior+3&&sl->owner->playback->state.nodes[14].cycle==1);
    CDT_Set(current.slot,NULL,NULL);fail();
    CHECK(SV_Cod1TransferEntityTrees()&&object.references==1&&!cdAssetList);
    cleanup();
}
static void vehicleMissing(void){
    entityState_t state=receiver.s,copy=state;
    CHECK(SV_Cod1CopyScriptPose(&receiver,&copy,committed)==-1);
    CHECK(!memcmp(&state,&receiver.s,sizeof(state))&&!memcmp(&copy,&state,sizeof(state)));
}
static void vehicleTag(const char *name){
    cod1ScriptTagRequest_t q={0};
    cod1ScriptTagResult_t tag={0};
    float a[16];
    q.version=COD1_SCRIPT_TAG_API;q.bytes=sizeof(q);
    q.model.version=COD1_TREE_API;q.model.bytes=sizeof(q.model);
    q.model.key=request.key;q.model.topology=request.topology;q.model.expected=request.revision;
    q.model.modelIndex=2;q.model.gameTime=committed;strcpy(q.model.path,cfg[CS_MODELS+2]);
    q.space=request.space;q.cursor=request.cursor;
    strcpy(q.name,name);q.expectedIndex=-1;
    CHECK(SV_Cod1DObjScriptTag(&q,&tag)==COD1_DOBJ_OK&&!tag.hasMatrix);
    q.expectedIndex=tag.index;
    CHECK(SV_Cod1DObjScriptTag(&q,&tag)==COD1_DOBJ_OK&&tag.hasMatrix&&tag.index==q.expectedIndex);
    CHECK((unsigned)tag.index<geometry->boneCount&&!strcmp(geometry->boneName[tag.index],name));
    CHECK(!memcmp(geometry->world[tag.index].p,tag.matrix[3],12));
    C1AW14_Axis(geometry->world[tag.index].q,a);
    for(int j=0;j<3;j++)for(int k=0;k<3;k++)CHECK(fabs(a[4*j+k]-tag.matrix[j][k])<.00001);
}
/* A physical vehicle with a single XModel. The cargo attached via linkto
 * has its own entity states. All of its anchors belong to this body. */
static void vehicleGate(void){
    const entityState_t saved=cent.currentState;
    int before=submitted,ordinary=ordinaryDraws;
    CHECK(CG_Cod1VehiclePacket(&saved)&&!CG_Cod1AmmoEntity(&cent));
    cent.currentState.modelindex2=13;
    CG_General(&cent);
    cent.currentState=saved;cent.currentState.effect2Time=0;
    CG_General(&cent);
    cent.currentState=saved;cent.currentState.angles2[1]=0;
    CG_General(&cent);
    cent.currentState=saved;cent.currentState.eFlags|=EF_NODRAW;
    CG_General(&cent);
    cent.currentState=saved;cent.currentState.density=COD1_AMMO_NET_MARKER;
    CG_General(&cent);
    cent.currentState=saved;
    CHECK(submitted==before&&ordinaryDraws==ordinary);
}
static void truckTags(void){
    char name[32];
    vehicleTag("tag_body");
    vehicleTag("tag_driver");
    vehicleTag("tag_player");
    vehicleTag("tag_pfaust_box");
    for(int i=1;i<=6;++i){
        if(i<=5){snprintf(name,sizeof(name),"tag_pf%02d",i);vehicleTag(name);}
        snprintf(name,sizeof(name),"tag_pfause_lid%02d",i);vehicleTag(name);
        snprintf(name,sizeof(name),"tag_pfaust_box%02d",i);vehicleTag(name);
    }
}
static void singleVehicle(int truck){
    const char *name=truck?"vehicle_german_truck_truckride":"c47";
    unsigned bones=truck?38:10;
    cod1DObjBuild_t init={0};
    cod1DObjSummary_t initial={0};
    cod1DObjFree_t release={0};
    unsigned leaves[3],seen=0;
    float phase=-1;
    ++current.generation;place(name);
    memset(&cent,0,sizeof(cent));cent.currentValid=1;
    cent.lerpOrigin[2]=1300;cent.lerpAngles[1]=133;
    committed=first.serverTime=level.time+=50;
    memset(&receiver,0,sizeof(receiver));
    receiver.s=base();receiver.s.number=current.slot;receiver.s.modelindex=2;
    receiver.s.density=COD1_VEHICLE_NET_MARKER;
    receiver.s.effect1Time=(int)(current.epoch>>32);
    receiver.s.effect2Time=(int)current.generation;receiver.s.effect3Time=(int)current.epoch;
    receiver.r.svFlags=SVF_NOCLIENT;
    sv.num_entities=current.slot+1;
    sv.configstrings[CS_MODELS+2]=cfg[CS_MODELS+2];
    sl=cdTrees+current.slot;
    CHECK(!sl->owner&&!sl->script&&!sl->pose&&!cod1DObjInstances[current.slot]);
    init.version=COD1_DOBJ_VERSION;init.bytes=sizeof(init);init.modelCount=1;
    init.key=(cod1SpatialActorKey_t){current.epoch,121,current.slot,current.generation};
    strcpy(init.models[0].model,cfg[CS_MODELS+2]);
    CHECK(SV_Cod1DObjBuild(&init,&initial)==COD1_DOBJ_OK&&initial.modelCount==1&&initial.boneCount==bones);
    receiver.r.svFlags=0;receiver.r.linked=1;receiver.r.contents=0x2080;
    receiver.s.solid=0x302010;
    previous=receiver.s;
    fail();
    if(truck){
        /* Test the ordinary handle route before a tree owns the snapshot.
         * As elsewhere in this fixture the handle is a recording API. */
        int before=submitted,ordinary=ordinaryDraws;
        cgs.gameModels[2]=23;
        cent.currentState=receiver.s;
        vehicleGate();CG_General(&cent);
        CHECK(!C1SPX14_Marked(&cent.currentState)&&submitted==before&&ordinaryDraws==ordinary+1);
        CHECK(cgVehicleBodies[2].skeleton&&cgVehicleBodies[2].body>=0);
        cent.currentState.origin2[0]=4;
        CG_General(&cent);
        CHECK(submitted==before+1&&ordinaryDraws==ordinary+1&&geometry->boneCount==bones);
        CHECK(!strcmp(geometry->modelName[0],name)&&geometry->surfaceCount==26);
        CG_VehicleBodiesReset();C1AA14_Free(asset);asset=NULL;
    }
    layout=original[truck?2:1];
    unsigned count=layout.row[0].children+1;
    CHECK(CDT_Select(&init.key,initial.topologySerial,sl->revision,42,count)==COD1_DOBJ_OK);
    CHECK(SV_Cod1TransferEntityTrees()&&sl->client.model==cod1DObjInstances[current.slot]);
    CHECK(!sl->script&&!sl->client.model->vehicleComposition);
    fail();
    memset(&request,0,sizeof(request));
    request.version=COD1_PLAYBACK_VERSION;request.bytes=sizeof(request);
    request.key=init.key;request.space=(cod1PlaySpace_t){1,2,3,42,4,count};
    request.topology=initial.topologySerial;request.revision=sl->revision;
    command(COD1_PLAY_LOAD,0);fail();
    if(truck){
        leaves[0]=leafId(&layout,"truckride_truck_climbin");
        leaves[1]=leafId(&layout,"truckride_truck_start_unarmed2giveidle");
        leaves[2]=leafId(&layout,"truckride_truck_start_giveidle2attackidle");
    }else{
        leaves[0]=leafId(&layout,"c47_idlea");leaves[1]=leafId(&layout,"c47_spin");
    }
    strcpy(request.notify,truck?"knob":"flight");
    request.origin[COD1_KNOB_WEIGHT]=request.origin[COD1_KNOB_RATE]=1;
    for(int tick=0;tick<(truck?12:8);++tick){
        c1spx14Pose_t packet;
        if(tick){
            committed=first.serverTime=level.time+=50;
            command(COD1_PLAY_PREPARE,0);
        }
        if(!(tick%4))command(truck?COD1_PLAY_FLAGGED_KNOB_RESTART:COD1_PLAY_FLAGGED_KNOB_ALL,leaves[tick/4]);
        request.operation=COD1_PLAY_STEP;request.gameTime=committed;request.root=request.clip=0;
        for(;;){
            cod1PlayResult_t result;
            cod1PlayBatch_t batch;
            CHECK(SV_Cod1DObjPlayback(&request,NULL,&result,&batch)==COD1_DOBJ_OK);
            request.cursor=result.cursor;
            if(!result.resume)break;
            vehicleMissing();request.operation=COD1_PLAY_RESUME;
        }
        ready();
        CHECK(cent.currentState.solid==receiver.s.solid&&C1SPX14_Read(&cent.currentState,committed,&packet));
        CHECK(packet.parts==1&&packet.count>=2&&!strcmp(packet.model[0],name));
        vehicleGate();
        for(unsigned j=1;j<packet.count;++j)if(packet.node[j].ordinal==leaves[tick/4]){
            CHECK(packet.node[j].phase==sl->owner->playback->state.nodes[leaves[tick/4]].phase);
            if(tick%4&&phase!=packet.node[j].phase)seen|=1u<<(tick/4);
            phase=packet.node[j].phase;
        }
        int before=submitted,ordinary=ordinaryDraws;
        CG_General(&cent);
        CHECK(submitted==before+1&&ordinaryDraws==ordinary);
        CHECK(geometry->partCount==1&&geometry->boneCount==bones&&!strcmp(geometry->modelName[0],name));
        if(truck){CHECK(geometry->surfaceCount==26);truckTags();}
        else {vehicleTag("tag_prop_right");vehicleTag("tag_door_left");}
        if(!tick){
            entityState_t copy=receiver.s;
            packet.count=1;
            CHECK(!C1SPX14_Write(&copy,&packet)&&!memcmp(&copy,&receiver.s,sizeof(copy)));
            ++receiver.s.effect2Time;vehicleMissing();--receiver.s.effect2Time;
            sl->client.bank^=1;vehicleMissing();sl->client.bank^=1;
            sl->queued=1;vehicleMissing();sl->queued=0;
            sl->owner->playback->pending=1;vehicleMissing();sl->owner->playback->pending=0;
            ++cent.currentState.effect2Time;omit();cent.currentState=previous;
            cent.currentState.cod1TurretActorGenericCurrent[1]=0;omit();cent.currentState=previous;
        }
    }
    CHECK(seen==(truck?7u:3u));
    if(truck)cgs.gameModels[2]=0;
    memset(&sl->owner->playback->state,0,sizeof(sl->owner->playback->state));fail();
    CGSPX14_Reset();C1AA14_Free(asset);asset=NULL;
    release.version=COD1_DOBJ_VERSION;release.bytes=sizeof(release);release.key=init.key;
    CHECK(SV_Cod1DObjFree(&release)==COD1_DOBJ_OK&&SV_Cod1TransferEntityTrees());
    CHECK(!sl->pose&&!sl->owner&&!cod1DObjInstances[current.slot]&&!cdAssetList);
    for(unsigned i=0;i<CD_RESOURCE_MAX;i++)CHECK(!cod1DObjResources[i].references);
    printf("single vehicle %s: flagged goals, packet owner, animated mesh and server tags\n",name);
}
static void run(const char *name,const char *jump,const char *idle,const char *hit,const char *tag){
    setup(name,jump,idle,hit);
    ready();draw(tag);
    printf("%s %u parts %u bones bytes %d",tag,geometry->partCount,geometry->boneCount,packetBytes);
    for(int tick=1;tick<=7;++tick){
        play.time=committed=first.serverTime=level.time+=50;
        play.state.nodes[2].phase=.1f*tick;
        play.state.nodes[3].phase=.075f*tick;
        play.state.nodes[4].phase=.11f*tick;
        play.state.nodes[2].currentWeight=tick<5?1-.25f*(tick-1):0;
        play.state.nodes[3].currentWeight=tick<5?.25f*(tick-1):(7-tick)*.5f;
        play.state.nodes[4].currentWeight=tick<5?0:(tick-5)*.5f;
        ready();draw(tag);
        printf(" %d",packetBytes);
    }
    puts("");cleanup();
}
static void mutateOnRead(void){
    if(resetOnRead==1)CGSPX14_Reset();
    if(resetOnRead==2)cent.currentState.cod1TurretActorGenericCurrent[8]+=1;
    if(resetOnRead==3)cent.currentState.modelindex=3;
    if(resetOnRead==4)++cfg[CS_MODELS+221][8];
    resetOnRead=0;
}
static void controls(void){
    setup("parachute_animrig","parachute_jumpa","parachute_idlea","parachute_hita");
    entityState_t before=receiver.s,copy=receiver.s;
    sharedEntity_t clone=receiver;
    CHECK(!SV_Cod1CopyScriptPose(&receiver,&receiver.s,committed));
    CHECK(!SV_Cod1CopyScriptPose(&clone,&copy,committed));
    CHECK(!SV_Cod1CopyScriptPose(&receiver,&copy,committed+1));
    CHECK(!memcmp(&receiver.s,&before,sizeof(before))&&!memcmp(&copy,&before,sizeof(copy)));
    CHECK(!CG_Cod1ScriptPose(&cent));
    copy.pos.trBase[0]+=1;
    CHECK(!SV_Cod1CopyScriptPose(&receiver,&copy,committed));
    receiver.r.linked=0;fail();receiver.r.linked=1;
    receiver.r.bmodel=1;fail();receiver.r.bmodel=0;
    receiver.r.svFlags=SVF_NOCLIENT;fail();
    receiver.r.svFlags=SVF_BOT;fail();
    receiver.r.svFlags=SVF_CASTAI;fail();receiver.r.svFlags=0;
    receiver.s.eFlags|=EF_NODRAW;fail();receiver.s.eFlags=before.eFlags;
    receiver.s.density=COD1_VEHICLE_NET_MARKER;fail();receiver.s=before;
    receiver.s.eType=ET_PLAYER;fail();receiver.s=before;
    receiver.s.cod1TurretActorVersion=29;fail();receiver.s=before;
    receiver.s.angles2[0]=1.01f;fail();receiver.s=before;
    receiver.s.effect1Time=1;fail();receiver.s=before;
    receiver.s.cod1TurretActorGenericCurrent[3]=.75f;copy=receiver.s;
    CHECK(SV_Cod1CopyScriptPose(&receiver,&copy,committed)==-1);
    CHECK(!memcmp(&receiver.s,&copy,sizeof(copy)));receiver.s=before;
    cod1SpatialActors[current.slot].active=1;fail();cod1SpatialActors[current.slot].active=0;
    sl->queued=1;fail();sl->queued=0;
    sl->revision=0;fail();sl->revision=1;
    sl->script=NULL;fail();sl->script=&receiver;
    sl->client.tree=NULL;fail();sl->client=sl->server;
    sl->client.model=NULL;fail();sl->client=sl->server;
    sl->client.bank=1;fail();sl->client=sl->server;
    sl->scriptIndex=1;fail();sl->scriptIndex=2;
    sl->scriptKey.generation++;fail();sl->scriptKey=object.key;
    sl->scriptKey.lease++;fail();sl->scriptKey=object.key;
    fixture->key.epoch++;fail();fixture->key=object.key;
    fixture->key.slot++;fail();fixture->key=object.key;
    object.serial=0;fail();object.serial=7;
    cod1DObjInstances[current.slot]=NULL;fail();cod1DObjInstances[current.slot]=&object;
    cod1DObjResources[0].identity++;fail();cod1DObjResources[0].identity--;
    ++cod1DObjEpoch;fail();--cod1DObjEpoch;
    ++cdScriptEpoch;fail();--cdScriptEpoch;
    ++assets.epoch;fail();--assets.epoch;
    ++play.space.catalog;fail();--play.space.catalog;
    ++assets.space.definition;fail();--assets.space.definition;
    cod1DObjBuildBusy=1;fail();cod1DObjBuildBusy=0;
    cdPlayBusy=1;fail();cdPlayBusy=0;
    --play.time;fail();++play.time;
    play.pending=1;fail();play.pending=0;
    play.cursor=0;fail();play.cursor=1;
    fixture->playback=NULL;fail();fixture->playback=&play;
    fixture->assets=NULL;fail();fixture->assets=&assets;
    const c1ab14Clip_t *saved=assets.body[2];
    assets.body[2]=NULL;fail();assets.body[2]=saved;
    play.state.nodes[1].currentWeight=0;fail();play.state.nodes[1].currentWeight=1;
    play.state.nodes[2].currentWeight=0;fail();play.state.nodes[2].currentWeight=1;
    assets.def[2].parent=2;fail();assets.def[2].parent=1;
    sv.configstrings[CS_MODELS+2]="xmodel/c47";fail();sv.configstrings[CS_MODELS+2]=cfg[CS_MODELS+2];
    ready();
    cent.currentValid=0;omit();cent.currentValid=1;
    cgs.localServer=0;omit();cgs.localServer=1;
    cgs.cod1MapEntities=0;omit();cgs.cod1MapEntities=1;
    cgs.gametype=-1;omit();cgs.gametype=GT_SINGLE_PLAYER;
    cg.snap=NULL;omit();cg.snap=&first;
    ++first.serverTime;omit();--first.serverTime;
    ++cent.currentState.modelindex;omit();--cent.currentState.modelindex;
    cent.currentState.eFlags|=EF_NODRAW;omit();cent.currentState=previous;
    cent.currentState.cod1TurretActorCurrent[1][24]=1;omit();cent.currentState=previous;
    cent.currentState.cod1TurretActorGenericCurrent[8]=0;omit();cent.currentState=previous;
    ++cfg[CS_MODELS+2][8];omit();--cfg[CS_MODELS+2][8];
    resetOnRead=1;omit();CHECK(!resetOnRead&&!asset);
    resetOnRead=2;omit();CHECK(!resetOnRead&&!asset);cent.currentState=previous;
    resetOnRead=3;omit();CHECK(!resetOnRead&&!asset);cent.currentState=previous;
    refuse=1;omit();CHECK(!asset);refuse=0;
    draw("tag_player");
    int n=registered,r=reads;
    ++current.generation;++object.key.generation;++object.key.lease;
    sl->scriptKey=fixture->key=object.key;
    ++first.serverTime;committed=play.time=first.serverTime;
    omit();ready();draw("tag_player");
    CHECK(registered==n&&r==reads);
    play.state.nodes[2].currentWeight=0;play.state.nodes[3].currentWeight=1;
    ready();resetOnRead=2;omit();CHECK(!resetOnRead);cent.currentState=previous;
    resetOnRead=1;omit();CHECK(!resetOnRead&&asset&&!cgspx14Models[2]);
    C1AA14_Free(asset);asset=NULL;
    draw("tag_player");
    int count=submitted;
    refuse=2;CHECK(!CGSPX14_Submit(&cent)&&submitted==count+1);
    CHECK(CG_Cod1ScriptPose(&cent)==1&&submitted==count+2);refuse=0;
    receiver.s.modelindex=3;strcpy(cfg[CS_MODELS+3],"xmodel/parachute_flat_a");
    sv.configstrings[CS_MODELS+3]=cfg[CS_MODELS+3];fail();
    delta(&previous,&receiver.s,&cent.currentState);
    CHECK(!CG_Cod1ScriptPose(&cent)&&!C1SPX14_Marked(&cent.currentState));
    cgs.gameModels[3]=23;int was=ordinaryDraws;count=submitted;
    CG_General(&cent);CHECK(ordinaryDraws==was+1&&submitted==count);
    cent.currentState.eFlags|=EF_NODRAW;
    CG_General(&cent);CHECK(ordinaryDraws==was+1&&submitted==count);
    cleanup();
    setup(foley,"airborne_jumpa","airborne_idlea","airborne_hita");
    sv.configstrings[CS_MODELS+221]=NULL;fail();
    sv.configstrings[CS_MODELS+221]=cfg[CS_MODELS+221];
    ready();
    char initial=cfg[CS_MODELS+221][0];cfg[CS_MODELS+221][0]=0;omit();
    cfg[CS_MODELS+221][0]=initial;
    resetOnRead=4;omit();CHECK(!resetOnRead&&!asset);--cfg[CS_MODELS+221][8];
    draw("tag_eye");cleanup();
}
static cod1ScriptTagResult_t carTag(const cod1ScriptModelRequest_t *owner,const char *name){
    cod1ScriptTagRequest_t q={0};
    cod1ScriptTagResult_t hit={0};
    q.version=COD1_SCRIPT_TAG_API;q.bytes=sizeof(q);
    q.model=*owner;q.model.version=COD1_TREE_API;q.model.bytes=sizeof(q.model);
    if(sl->owner)q.space=(cod1PlaySpace_t){1,2,3,sl->owner->definition,4,sl->owner->nodes};
    strcpy(q.name,name);q.expectedIndex=-1;
    CHECK(SV_Cod1DObjScriptTag(&q,&hit)==COD1_DOBJ_OK&&!hit.hasMatrix);
    q.expectedIndex=hit.index;
    CHECK(SV_Cod1DObjScriptTag(&q,&hit)==COD1_DOBJ_OK&&hit.hasMatrix);
    return hit;
}
static void carParts(void){
    static const char *names[]={"vehicle_peugeot_glass_front","vehicle_peugeot_glass_rear",
                                "vehicle_peugeot_shatteredglass_front","vehicle_peugeot_shatteredglass_rear"};
    static const int steps[][4]={{1,0},{1,2,0},{1,2,3,0},{2,3,0},{2,3,4,0},{3,4,0},{0}};
    cod1DObjBuild_t init={0};
    cod1DObjSummary_t initial={0};
    cod1VehicleComposition_t v={0};
    cod1ScriptModelRequest_t *q=&v.models.base;
    cod1DObjFree_t release={0};
    int before;
    ++current.generation;place("vehicle_car");
    memset(&cent,0,sizeof(cent));cent.currentValid=1;
    cent.lerpOrigin[2]=31;cent.lerpAngles[1]=43;
    committed=first.serverTime=level.time+=50;
    memset(&receiver,0,sizeof(receiver));
    receiver.s=base();receiver.s.number=current.slot;receiver.s.modelindex=2;
    receiver.s.density=COD1_VEHICLE_NET_MARKER;
    receiver.s.effect1Time=(int)(current.epoch>>32);
    receiver.s.effect2Time=(int)current.generation;receiver.s.effect3Time=(int)current.epoch;
    receiver.s.origin2[0]=13;receiver.s.origin2[2]=21;
    receiver.r.svFlags=SVF_NOCLIENT;
    sv.num_entities=current.slot+1;
    sv.configstrings[CS_MODELS+2]=cfg[CS_MODELS+2];
    sl=cdTrees+current.slot;
    CHECK(!sl->owner&&!sl->script&&!sl->pose&&!cod1DObjInstances[current.slot]);
    init.version=COD1_DOBJ_VERSION;init.bytes=sizeof(init);init.modelCount=1;
    init.key=(cod1SpatialActorKey_t){current.epoch,121,current.slot,current.generation};
    strcpy(init.models[0].model,"xmodel/vehicle_car");
    CHECK(SV_Cod1DObjBuild(&init,&initial)==COD1_DOBJ_OK&&initial.modelCount==1&&initial.boneCount==32);
    receiver.r.svFlags=0;receiver.r.linked=1;receiver.r.contents=0x2080;
    receiver.s.solid=0x302010;
    previous=receiver.s;
    for(int i=0;i<4;i++){
        int id=CS_MODELS+221+i;
        snprintf(cfg[id],sizeof(cfg[id]),"xmodel/%s",names[i]);
        sv.configstrings[id]=cfg[id];
    }
    q->key=init.key;q->topology=initial.topologySerial;
    q->modelIndex=2;q->gameTime=committed;strcpy(q->path,"xmodel/vehicle_car");
    q->version=COD1_VEHICLE_COMPOSITION_API;q->bytes=sizeof(v);
    v.resultBytes=sizeof(cod1VehicleCompositionResult_t);
    cod1ScriptTagResult_t passenger=carTag(q,"tag_passenger"),body=carTag(q,"tag_body");
    for(unsigned n=0;n<sizeof(steps)/sizeof(steps[0]);n++){
        cod1VehicleCompositionResult_t out={0};
        cod1ScriptParts_t *parts=&v.models.parts;
        entityState_t state=receiver.s,copy=state;
        memset(parts,0,sizeof(*parts));
        for(unsigned j=0;steps[n][j];j++){
            cod1ScriptPart_t *p=parts->part+parts->count++;
            p->index=220+steps[n][j];
            strcpy(p->path,sv.configstrings[CS_MODELS+p->index]);
            strcpy(p->tag,"tag_body");
        }
        if(!n){
            cod1VehicleComposition_t bad=v;
            cod1DObjInstance_t *keep=cod1DObjInstances[current.slot];
            CHECK(!SV_Cod1CopyScriptPose(&receiver,&copy,committed));
            ++bad.models.base.key.lease;
            CHECK(SV_Cod1DObjScriptModel(&bad.models.base,&out.base)==COD1_DOBJ_STALE);
            bad=v;--bad.resultBytes;
            CHECK(SV_Cod1DObjScriptModel(&bad.models.base,&out.base)==COD1_DOBJ_INVALID);
            bad=v;bad.models.parts.part[0].tag[0]='T';
            CHECK(SV_Cod1DObjScriptModel(&bad.models.base,&out.base)==COD1_DOBJ_INVALID);
            bad=v;bad.models.parts.part[0].index++;
            CHECK(SV_Cod1DObjScriptModel(&bad.models.base,&out.base)==COD1_DOBJ_STALE);
            changeVehicleOnRead=1;
            CHECK(SV_Cod1DObjScriptModel(q,&out.base)==COD1_DOBJ_STALE&&!changeVehicleOnRead);
            receiver.s.effect2Time--;
            CHECK(cod1DObjInstances[current.slot]==keep&&!out.base.frame&&keep->serial==q->topology);
        }
        if(n==3){
            cod1TreeSelect_t t={0};cod1TreeResult_t tree={0};
            t.version=COD1_TREE_API;t.bytes=sizeof(t);t.gameTime=committed;
            t.key=q->key;t.topology=q->topology;t.expected=q->expected;t.definition=66;t.nodes=4;
            CHECK(SV_Cod1DObjTree(&t,&tree)==COD1_DOBJ_OK && tree.revision);
            CHECK(SV_Cod1TransferEntityTrees());q->expected=tree.revision;
        }
        cdTree_t *selected=sl->owner;
        CHECK(SV_Cod1DObjScriptModel(q,&out.base)==COD1_DOBJ_OK);
        CHECK(out.base.version==q->version&&out.base.bytes==sizeof(out)&&out.base.frame);
        CHECK(out.base.topology>q->topology&&out.base.topology==out.summary.topologySerial);
        CHECK(out.summary.modelCount==parts->count+1&&out.summary.boneCount==32+parts->count);
        CHECK(!memcmp(&out.summary.firstModelBounds,&initial.firstModelBounds,sizeof(initial.firstModelBounds)));
        CHECK(!sl->script&&sl->owner==selected&&!sl->pose&&out.base.revision==sl->revision);
        CHECK(selected?out.base.revision>q->expected:out.base.revision==q->expected);
        CHECK(SV_Cod1TransferEntityTrees());
        q->topology=out.base.topology;q->expected=out.base.revision;
        cod1ScriptTagResult_t now=carTag(q,"tag_passenger"),pivot=carTag(q,"tag_body");
        CHECK(now.index==passenger.index&&!memcmp(now.matrix,passenger.matrix,sizeof(now.matrix)));
        CHECK(pivot.index==body.index&&!memcmp(pivot.matrix,body.matrix,sizeof(pivot.matrix)));
        CHECK(!memcmp(&state,&receiver.s,sizeof(state)));
        if(!parts->count){
            CHECK(!SV_Cod1CopyScriptPose(&receiver,&copy,committed));
            delta(&previous,&copy,&cent.currentState);
            CHECK(!CG_Cod1ScriptPose(&cent));
            continue;
        }
        CHECK(SV_Cod1CopyScriptPose(&receiver,&copy,committed)==1);
        CHECK(!memcmp(&state,&receiver.s,sizeof(state))&&copy.solid==state.solid);
        packetBytes=delta(&previous,&copy,&cent.currentState);previous=cent.currentState;
        c1spx14Pose_t packet;
        CHECK(C1SPX14_Read(&cent.currentState,committed,&packet)&&packet.count==1&&packet.parts==1+parts->count);
        ++cent.currentState.effect2Time;omit();cent.currentState=previous;
        ++cent.currentState.effect3Time;omit();cent.currentState=previous;
        before=submitted;int ordinary=ordinaryDraws;
        CG_General(&cent);
        CHECK(submitted==before+1&&ordinaryDraws==ordinary);
        CHECK(geometry->partCount==parts->count+1&&geometry->boneCount==out.summary.boneCount);
        for(unsigned i=0;i<parts->count;i++){
            CHECK(!strcmp(geometry->modelName[i+1],names[steps[n][i]-1]));
            CHECK(cod1DObjInstances[current.slot]->topology.models[i+1].anchorBone==body.index);
        }
        cdScriptPose_t *p=sl->pose;
        for(unsigned i=0;i<geometry->boneCount;i++){
            if(!C1DObjBoneReady(&p->bones,i)){
                c1DObjBonePlan_t plan;c1ab14Accumulator_t compact[128]={0};
                CHECK(C1DObjPlanBone(&p->bones,i,&plan)&&CDS_BodyControl(p,&plan,compact));
                CHECK(C1DObjBuildBones(&p->bones,&plan,compact));
            }
            CHECK(!memcmp(geometry->world[i].p,p->bones.pose.matrix[i]+12,12));
            float axis[16];C1AW14_Axis(geometry->world[i].q,axis);
            for(unsigned j=0;j<3;++j)for(unsigned k=0;k<3;++k)
                CHECK(fabs(axis[4*j+k]-p->bones.pose.matrix[i][4*j+k])<.00001);
        }
        CGSPX14_Reset();C1AA14_Free(asset);asset=NULL;
        if(n==1||n==5){
            cod1VehicleRefresh_t change={0},bad;
            cod1VehicleRefreshResult_t receipt={0};
            cod1DObjInstance_t *keep=cod1DObjInstances[current.slot];
            cod1ScriptModelRequest_t *old=&change.previous.models.base;
            cod1ScriptModelResult_t *result=&receipt.composition.base;
            change.previous=v;change.previous.resultBytes=sizeof(receipt);
            old->version=COD1_VEHICLE_REFRESH_API;old->bytes=sizeof(change);
            change.replacementIndex=225;
            strcpy(change.replacement,"xmodel/vehicle_peugeot_carride");
            strcpy(cfg[CS_MODELS+225],change.replacement);
            sv.configstrings[CS_MODELS+225]=cfg[CS_MODELS+225];
            change.requiredRoles=1u|(15u<<C1VT14_WHEEL);
            bad=change;bad.previous.models.parts.count--;
            CHECK(SV_Cod1DObjScriptModel(&bad.previous.models.base,result)==COD1_DOBJ_STALE);
            bad=change;strcpy(bad.previous.models.parts.part[0].tag,"tag_driver");
            CHECK(SV_Cod1DObjScriptModel(&bad.previous.models.base,result)==COD1_DOBJ_STALE);
            bad=change;bad.previous.models.base.modelIndex=225;
            CHECK(SV_Cod1DObjScriptModel(&bad.previous.models.base,result)==COD1_DOBJ_STALE);
            bad=change;bad.replacementIndex=2;
            CHECK(SV_Cod1DObjScriptModel(&bad.previous.models.base,result)==COD1_DOBJ_STALE);
            bad=change;bad.replacementIndex=0;
            CHECK(SV_Cod1DObjScriptModel(&bad.previous.models.base,result)==COD1_DOBJ_INVALID);
            bad=change;bad.requiredRoles|=1u<<C1VT14_COUNT;
            CHECK(SV_Cod1DObjScriptModel(&bad.previous.models.base,result)==COD1_DOBJ_INVALID);
            bad=change;--bad.previous.resultBytes;
            CHECK(SV_Cod1DObjScriptModel(&bad.previous.models.base,result)==COD1_DOBJ_INVALID);
            bad=change;--bad.previous.models.base.bytes;
            CHECK(SV_Cod1DObjScriptModel(&bad.previous.models.base,result)==COD1_DOBJ_INVALID);
            if(n==1){
                changeVehicleOnRead=2;
                CHECK(SV_Cod1DObjScriptModel(old,result)==COD1_DOBJ_STALE&&!changeVehicleOnRead);
                sv.configstrings[CS_MODELS+225]=cfg[CS_MODELS+225];
            }
            bad=change;bad.requiredRoles|=1u<<C1VT14_DETACH;
            CHECK(SV_Cod1DObjScriptModel(&bad.previous.models.base,result)==COD1_DOBJ_INVALID);
            CHECK(!result->frame&&keep==cod1DObjInstances[current.slot]&&sl->owner==selected);
            CHECK(SV_Cod1DObjScriptModel(old,result)==COD1_DOBJ_OK);
            CHECK(result->version==old->version&&result->bytes==sizeof(receipt)&&result->frame);
            CHECK(result->topology>q->topology&&sl->owner==selected&&!sl->pose);
            CHECK(selected?result->revision>q->expected:result->revision==q->expected);
            CHECK(!memcmp(&receiver.s,&state,sizeof(state))&&receipt.primaryBones==31);
            CHECK(receipt.tags[C1VT14_BODY]==2&&receipt.tags[C1VT14_PLAYER]==29&&
                  receipt.tags[C1VT14_WHEEL]==5&&receipt.tags[C1VT14_DETACH]==-1);
            CHECK(receipt.composition.summary.boneCount==33&&receipt.composition.summary.modelCount==3);
            CHECK(memcmp(&receipt.composition.summary.firstModelBounds,&initial.firstModelBounds,sizeof(initial.firstModelBounds)));
            /* Publish the GAME model index on the same live entity. DObj
             * transfer and the actual packet/mesh path then run normally. */
            receiver.s.modelindex=old->modelIndex=change.replacementIndex;
            strcpy(old->path,change.replacement);
            old->topology=result->topology;old->expected=result->revision;
            CHECK(SV_Cod1TransferEntityTrees());
            CHECK(carTag(old,"tag_body").index==2&&carTag(old,"tag_driver").index==11);
            CHECK(carTag(old,"tag_passenger").index==17&&carTag(old,"tag_player").index==29);
            copy=receiver.s;
            CHECK(SV_Cod1CopyScriptPose(&receiver,&copy,committed)==1&&copy.solid==state.solid);
            delta(&previous,&copy,&cent.currentState);previous=cent.currentState;
            CHECK(C1SPX14_Read(&cent.currentState,committed,&packet)&&packet.parts==3);
            before=submitted;CG_General(&cent);
            CHECK(submitted==before+1&&ordinaryDraws==ordinary);
            CHECK(geometry->partCount==3&&geometry->boneCount==33);
            CHECK(!strcmp(geometry->modelName[0],"vehicle_peugeot_carride"));
            for(unsigned i=0;i<2;++i){
                CHECK(!strcmp(geometry->modelName[i+1],names[steps[n][i]-1]));
                CHECK(cod1DObjInstances[current.slot]->topology.models[i+1].anchorBone==2);
            }
            CHECK(!memcmp(geometry->world[17].p,sl->pose->bones.pose.matrix[17]+12,12));
            CGSPX14_Reset();C1AA14_Free(asset);asset=NULL;
            change.replacementIndex=2;strcpy(change.replacement,"xmodel/vehicle_car");
            CHECK(SV_Cod1DObjScriptModel(old,result)==COD1_DOBJ_OK&&receipt.primaryBones==32);
            CHECK(receipt.tags[C1VT14_BODY]==3&&receipt.tags[C1VT14_PLAYER]==30);
            receiver.s.modelindex=2;q->topology=result->topology;q->expected=result->revision;
            CHECK(SV_Cod1TransferEntityTrees()&&carTag(q,"tag_passenger").index==18);
        }
    }
    release.version=COD1_DOBJ_VERSION;release.bytes=sizeof(release);release.key=q->key;
    CHECK(SV_Cod1DObjFree(&release)==COD1_DOBJ_OK&&SV_Cod1TransferEntityTrees());
    CHECK(!sl->pose&&!sl->owner&&!cod1DObjInstances[current.slot]);
    for(unsigned i=0;i<CD_RESOURCE_MAX;i++)CHECK(!cod1DObjResources[i].references);
    puts("vehicle DObj glass, body replacement, shifted tags, deltas and CPU mesh verified locally");
}
"""
INIT=take(pose_fixture,"int main(void){","    strcpy(cfg[CS_COD1_JUMPER]")
MAIN=r"""
    cg_renderTestActive=0;
    layouts();controls();
    run("parachute_animrig","parachute_jumpa","parachute_idlea","parachute_hita","tag_player");
    run(foley,"airborne_jumpa","airborne_idlea","airborne_hita","tag_eye");
    run("c47","c47_idlea","c47_spin","c47_idlea","tag_door_left");
    real(0,"parachute_animrig","parachute_jumpa","parachute_idlea","parachute_hita","tag_player");
    real(0,"character_airborne|basehead_01|gear_us_helmet|gear_us_load3|gear_us_frntgnrc|gear_us_thompsonbelt","airborne_jumpa","airborne_idlea","airborne_hita","tag_eye");
    real(1,"c47","c47_idlea","c47_spin","c47_idlea","tag_prop_right");
    dronePose();
    singleVehicle(0);singleVehicle(1);carParts();
    CHECK(eventCount>0&&checkedPoses>=750&&failures>=800&&checkedBones>=40000);
    printf("events=%u\n",eventCount);
    for(int i=1;i<=files;++i)free(data[i]);free(arena.data);
    printf("poses %u bones %u controls %u\n",checkedPoses,checkedBones,failures);
    return 0;
}
"""

def run_pose(data,asan):
    # Match the campaign overlay before relative includes from the base tree.
    check='#include "cod1_model_resource.h"\n'+declarations()+BODY+'\n'+INIT+MAIN
    flags=["/Od","/fsanitize=address","/Zi"] if asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        where=Path(work)
        (where/"check.c").write_text(check,encoding='latin1')
        includes=[base/folder for base in (where,PROFILE,SRC)
                  for folder in ("game","cgame","server","qcommon","renderer","")]
        args=["cl","/nologo","/W3","/MT","/std:c11",*flags,"/Gy","/DWIN32","/D_WINDOWS",
              "/D_CRT_SECURE_NO_WARNINGS",*["/I"+str(p) for p in includes],"check.c",
              str(path("game/q_math.c")),str(path("qcommon/msg.c")),str(path("qcommon/huffman.c")),
              "/link","/incremental:no","/opt:ref"]
        subprocess.run(args,cwd=where,check=True,stdout=sys.stderr)
        subprocess.run([where / "check.exe"],input=data,cwd=where,check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--main", type=Path)
    source.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    run_pose(inputs(args), args.asan)
