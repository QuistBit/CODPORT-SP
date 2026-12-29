"""Exercise CG_General routing, ammo compatibility and real v14 vehicle pose data without GL."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools/source-revisions/campaign/src/cgame"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <fcntl.h>
#include <io.h>
#include "qcommon/cod1_actor_world14.h"
#include "renderer/cod1_actor_assembly14.h"
#include "renderer/cod1_turret_actor_state.h"
#include "game/bg_cod1_script_entity.h"
#include <float.h>
#include "q_shared.h"
#include "bg_public.h"
#include "tr_types.h"
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "bg_cod1_weapondef.h"
#include "bg_cod1_turret_actor_wire.h"
typedef struct {entityState_t currentState,nextState;int interpolate;
    float lerpAngles[3],lerpOrigin[3];refEntity_t refEnt;} centity_t;
static struct {int cod1MapEntities,gametype;qhandle_t gameModels[MAX_MODELS];} cgs={1,GT_SINGLE_PLAYER};
typedef struct {int serverTime;struct {int clientNum;} ps;} snapshot_t;
static snapshot_t first={100},second={150};
static struct {snapshot_t *snap,*nextSnap;float frameInterpolation;} cg={&first,&second,.5f};
static char cfg[128];
static unsigned char *data[3];
static int sizes[3];
static int requests,submits,warnings,refs,cg_renderTestActive=1,observed;
static xm14Model meta;
static cv14Skeleton sk;
static cv14Pose empty;
static c1aa14Resource_t *resource;
static cnsArena_t arena;
static const char *CG_ConfigString(int k){assert(k>CS_MODELS&&k<CS_MODELS+MAX_MODELS);return cfg;}
int Q_stricmp(const char *a,const char *b){return _stricmp(a,b);}
int Q_stricmpn(const char *a,const char *b,int n){return _strnicmp(a,b,n);}
int Q_strncmp(const char *a,const char *b,int n){return strncmp(a,b,n);}
static void trap_R_AddRefEntityToScene(const refEntity_t *r){assert(r->hModel==7);++refs;}
static void CG_RenderTestObserved(const centity_t *c,const char *stage,int handle,int submitted){
    if(submitted){assert(!strcmp(stage,"model")||!strcmp(stage,"skeleton"));++observed;}
}
static int CG_Cod1TurretActorEntity(centity_t *c){return c->currentState.cod1TurretActorVersion!=0;}
static int CG_Cod1TurretEntity(centity_t *c){return c->currentState.cod1TurretVersion!=0;}
static int CG_Cod1ActorSceneEntity(centity_t *c,refEntity_t *e){return 0;}
static int CG_TrainingRig(centity_t *c){return 0;}
static int CG_RenderTestRig(centity_t *c){return 0;}
static int CG_Cod1ScriptPose(const centity_t *c){return 0;}
#include "cg_cod1_entity_visibility.h"
#include "cg_cod1_ammo_entity.inc"
static void CG_Printf(const char *fmt,...){warnings++;}
static void *CGTA_Read(const char *name,int *n){
    int i=!strncmp(name,"xmodelparts/",12);
    if(i?Q_stricmp(name+12,meta.lod[0]):Q_stricmp(name,cfg))return NULL;
    void *p=malloc(sizes[i]);assert(p);*n=sizes[i];memcpy(p,data[i],*n);return p;
}
/* The renderer's typed resource and CPU mesh capture are real. No GL
 * material registration, draw or screen visibility is asserted here. */
static int trap_R_RegisterCod1TurretActor(const cod1TurretActorResourceState_t *d){
    requests++;assert(d->partCount==1&&!strcmp(d->model[0],cfg+7));
    return resource?11:0;
}
static int trap_R_AddCod1TurretActorToScene(const cod1TurretActorRenderState_t *state){
    cv14Transform transforms[128];
    assert(state->ownerNum==MAX_CLIENTS+1&&state->hModel==11&&state->generation==17&&(state->epochLo==401||(uint32_t)state->epochHi==UINT32_MAX));
    assert(state->sampleTick==first.serverTime&&state->boneCount==sk.n);
    for(int i=0;i<state->boneCount;++i){
        memcpy(transforms[i].p,state->p[i],12);memcpy(transforms[i].q,state->q[i],16);
        assert(C1AA14_TransformValid(transforms+i));
    }
    CNS_Reset(&arena);
    c1aa14Frame_t *frame=C1AA14_CaptureFull(resource,transforms,state->boneCount,&arena);
    if(!frame||frame->surfaceCount!=meta.ns[0])return 0;
    submits++;return 1;
}
#include "cg_cod1_script_trace.inc"
#include "cg_cod1_vehicle_body.inc"
@GENERAL@
static int dispatch(centity_t *c){
    int before=refs+submits;CG_General(c);
    assert(refs+submits-before<=1);return refs+submits-before;
}
static void ammo(void){
    int count=0;
    vec3_t origin={12,-76,21},angles={6,11,45};
    for(int id=1;id<COD1_ITEM_COUNT;++id){
        cod1ItemDescriptor_t d;
        if(!CI_Descriptor(id,&d)||d.type!=2||d.dynamic)continue;
        ++count;strcpy(cfg,d.models[0]);
        for(int variant=0;variant<2;++variant){
            centity_t c={0};
            int model=variant?MAX_MODELS-1:1,slot=variant?ENTITYNUM_MAX_NORMAL-1:MAX_CLIENTS;
            assert(CAN_BuildPacket(slot,id,model,CI_Fingerprint(),origin,angles,&c.currentState));
            entityState_t expected=c.currentState;cgs.gameModels[model]=7;
            for(int marker=679;marker<=COD1_AMMO_NET_MARKER;++marker){
                c.currentState=expected;c.currentState.density=marker;
                cod1AmmoEntityView_t readback;
                assert(CAN_ReadPacket(&c.currentState,&readback)&&readback.slot==slot&&readback.itemIndex==id);
                if(!variant){
                    for(int i=MAX_CLIENTS;i<ENTITYNUM_MAX_NORMAL;++i){
                        c.currentState.number=i;assert(dispatch(&c)==1);
                    }
                    c.currentState.number=slot;
                    for(int i=1;i<MAX_MODELS;++i){
                        c.currentState.modelindex=i;cgs.gameModels[i]=7;assert(dispatch(&c)==1);
                    }
                    c.currentState.modelindex=model;
                }
                assert(dispatch(&c)==1&&c.refEnt.hModel==7&&!memcmp(c.refEnt.origin,origin,sizeof(origin)));
                c.currentState.time^=1;assert(!dispatch(&c));c.currentState.time^=1;
                c.currentState.time2++;assert(!dispatch(&c));c.currentState.time2--;
                c.currentState.effect2Time=1;assert(!dispatch(&c));c.currentState.effect2Time=0;
                c.currentState.modelindex2=0;assert(!dispatch(&c));c.currentState.modelindex2=id;
                c.currentState.angles2[0]=1;assert(!dispatch(&c));c.currentState.angles2[0]=0;
                c.currentState.eFlags=EF_NODRAW;assert(!dispatch(&c));c.currentState.eFlags=0;
                cfg[0]='?';assert(!dispatch(&c));cfg[0]='x';
                cgs.gameModels[model]=0;assert(!dispatch(&c));cgs.gameModels[model]=7;
            }
        }
    }
    assert(count==2);
    printf("ammo=%d vehicle=%d descriptors=%d\n",COD1_AMMO_NET_MARKER,COD1_VEHICLE_NET_MARKER,count);
}
static void vehicle(centity_t *c){
    entityState_t saved=c->currentState;
    assert(COD1_VEHICLE_NET_MARKER==679&&COD1_AMMO_NET_MARKER==680);
    observed=0;int owned=CG_Cod1AmmoEntity(c),accepted=dispatch(c);
    printf("dispatch=%d ammo_claim=%d ",accepted,owned);
    assert(!owned&&accepted==1&&observed>0);
    for(int i=MAX_CLIENTS;i<ENTITYNUM_MAX_NORMAL;++i){
        c->currentState.number=i;assert(!CG_Cod1AmmoEntity(c));
    }
    c->currentState=saved;
    for(int i=1;i<MAX_MODELS;++i){
        c->currentState.modelindex=i;assert(!CG_Cod1AmmoEntity(c));
    }
    c->currentState=saved;
    c->currentState.pos.trType=c->currentState.apos.trType=TR_INTERPOLATE;
    c->currentState.otherEntityNum2=512;c->currentState.loopSound=2;
    c->currentState.event=8;c->currentState.eventParm=17;c->currentState.eventSequence=3;
    c->currentState.solid=37;c->currentState.eFlags=EF_TELEPORT_BIT;
    c->currentState.effect1Time=0;assert(dispatch(c)==1);
    c->currentState.effect1Time=-1;c->currentState.effect3Time=0;assert(dispatch(c)==1);
    c->currentState=saved;c->currentState.apos.trType=TR_LINEAR;assert(!dispatch(c));
    c->currentState=saved;c->currentState.pos.trBase[1]=INFINITY;assert(!dispatch(c));
    c->currentState=saved;c->currentState.apos.trBase[2]=NAN;assert(!dispatch(c));
    c->currentState=saved;c->currentState.origin2[0]=3601;assert(!dispatch(c));
    c->currentState=saved;c->currentState.cod1TurretAngles[1]=-3601;assert(!dispatch(c));
    c->currentState=saved;c->currentState.eFlags=EF_NODRAW;assert(!dispatch(c));
    c->currentState=saved;c->currentState.density=COD1_AMMO_NET_MARKER;assert(!dispatch(c));
    c->currentState=saved;c->currentState.effect2Time=0;assert(!dispatch(c));
    c->currentState=saved;c->currentState.effect1Time=c->currentState.effect3Time=0;assert(!dispatch(c));
    c->currentState=saved;c->currentState.angles2[2]=0;assert(!dispatch(c));
    c->currentState=saved;c->currentState.modelindex2=65;assert(!dispatch(c));
    c->currentState=saved;c->currentState.origin2[1]=7;assert(!dispatch(c));
    c->currentState=saved;c->currentState.cod1TurretAngles[2]=3;assert(!dispatch(c));
    c->currentState=saved;c->currentState.origin2[0]=NAN;assert(!dispatch(c));
    c->currentState=saved;c->currentState.number=MAX_CLIENTS-1;assert(!dispatch(c));
    c->currentState=saved;c->currentState.number=ENTITYNUM_WORLD;assert(!dispatch(c));
    c->currentState=saved;c->currentState.modelindex=0;assert(!dispatch(c));
    c->currentState=saved;c->currentState.modelindex=MAX_MODELS;assert(!dispatch(c));
    c->currentState=saved;cfg[0]='?';assert(!dispatch(c));cfg[0]='x';
    c->currentState=saved;
}

static int word(void){
    int value;assert(fread(&value,4,1,stdin)==1&&value>0&&value<=16*1024*1024);return value;
}
static void run(void){
    int n=word();assert(n<sizeof(cfg));assert(fread(cfg,1,n,stdin)==n);cfg[n]=0;
    for(int i=0;i<3;i++){sizes[i]=word();data[i]=malloc(sizes[i]);assert(data[i]);assert(fread(data[i],1,sizes[i],stdin)==sizes[i]);}
    assert(XM14_Model(data[0],sizes[0],&meta));
    assert(CV14_Parts(data[1],sizes[1],&sk));
    cv14Transform identity;CV14_Identity(&identity);CV14_ApplyPose(&sk,&empty,&identity);
    xm14Mesh mesh={0};int drawable=CV14_Mesh(data[2],sizes[2],&sk,&mesh)&&meta.ns[0]==mesh.ns;
    int out=0,total=0;float low=1e9f,high=-1e9f;
    if(drawable)for(int i=0;i<mesh.ns;i++)for(int j=0;j<mesh.s[i].nv;j++){
        total++;
        for(int k=0;k<3;k++){
            float v=mesh.s[i].v[j].xyz[k];if(v<low)low=v;if(v>high)high=v;
            if(!(v>=-512&&v<512))out++;
        }
    }
    XM14_Free(&mesh);
    c1aa14PartInput_t part={0};
    part.modelName=cfg+7;part.partsName=meta.lod[0];part.tag="";
    part.model=data[0];part.modelBytes=sizes[0];part.parts=data[1];part.partsBytes=sizes[1];
    part.mesh=data[2];part.meshBytes=sizes[2];
    int loaded=C1AA14_Create(&part,1,&resource);CNS_Reset(&arena);
    int capture=loaded&&C1AA14_Capture(resource,sk.world,sk.n,&arena)!=NULL;
    centity_t c={0};
    c.currentState.number=MAX_CLIENTS+1;c.currentState.modelindex=4;c.currentState.eType=ET_GENERAL;
    c.currentState.density=COD1_VEHICLE_NET_MARKER;
    c.currentState.effect1Time=93;c.currentState.effect2Time=17;c.currentState.effect3Time=401;
    for(int k=0;k<3;k++)c.currentState.angles2[k]=1;
    c.nextState=c.currentState;c.interpolate=1;
    cgs.gameModels[4]=7;vehicle(&c);
    int neutral=CG_VehicleBody(&c);
    c.nextState.origin2[0]=6;c.nextState.cod1TurretAngles[1]=31;
    int tilted=CG_VehicleBody(&c);
    assert(dispatch(&c)==1);
    printf("%s bones=%d surfaces=%d verts=%d coordinates=%.2f..%.2f md3_mesh=%d out_of_range=%d assembly=%d capture=%d neutral=%d tilt=%d warnings=%d\n",
        cfg+7,sk.n,meta.ns[0],total,low,high,drawable,out,loaded,capture,neutral,tilted,warnings);
    CG_VehicleBodiesReset();C1AA14_Free(resource);resource=NULL;
    requests=submits=warnings=0;
    for(int i=0;i<3;i++)free(data[i]);
}
int main(void){
    _setmode(_fileno(stdin),_O_BINARY);
    arena.capacity=16u*1024*1024;arena.data=malloc(arena.capacity);assert(arena.data);
    ammo();int count=word();for(int i=0;i<count;i++)run();
    free(arena.data);return 0;
}
"""


def packed(data):
    return struct.pack("<I", len(data)) + data


def inputs(main, models):
    with ExitStack() as stack:
        files = {}
        for path in sorted(main.glob("*.pk3"), key=lambda p: p.name.lower()):
            archive = stack.enter_context(zipfile.ZipFile(path))
            for key in archive.namelist():
                files[key.lower().replace("\\", "/")] = (archive, key)

        def get(name):
            archive, name = files[name.lower()]
            return archive.read(name)

        names = models or sorted(s[7:] for s in files if s.startswith("xmodel/vehicle_")
                                 or s.startswith("xmodel/parachute_") or s == "xmodel/c47")
        result = bytearray(struct.pack("<I", len(names)))
        for name in names:
            key = "xmodel/" + name
            model = get(key)
            assert struct.unpack_from("<H", model)[0] == 14
            lod = model[30:model.index(0, 30)].decode("ascii")
            for blob in (key.encode("ascii"), model, get("xmodelparts/" + lod), get("xmodelsurfs/" + lod)):
                result.extend(packed(blob))
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("models", nargs="*")
    args = parser.parse_args()
    entities = PROFILE / "cg_ents.c"
    if not entities.exists():
        entities = ROOT / "src/cgame/cg_ents.c"
    source = entities.read_text(encoding="utf-8")
    begin = source.index("static void CG_General(")
    end = source.index("\n}\n", begin) + 2
    code = CHECK.replace("@GENERAL@", source[begin:end])
    flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "vehicle.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/DWIN32",
                        "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS", "/I" + str(ROOT / "src"),
                        "/I" + str(PROFILE.parent / "game"), "/I" + str(PROFILE),
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/cgame"),
                        "/Gy", "vehicle.c", str(ROOT / "src/game/q_math.c"),
                        "/link", "/incremental:no", "/opt:ref"],
                       check=True, cwd=path)
        subprocess.run([path / "vehicle.exe"], input=inputs(args.main, args.models),
                       check=True, cwd=path)


if __name__ == "__main__":
    main()
