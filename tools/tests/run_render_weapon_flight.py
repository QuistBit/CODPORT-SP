"""Exercise CG_CalcEntityLerpPositions through flight, contact and final GAME placement."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools/source-revisions/campaign/src"

PRE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "q_shared.h"
#include "bg_public.h"
#include "tr_types.h"
typedef struct {entityState_t currentState;int interpolate;vec3_t lerpOrigin,lerpAngles;} centity_t;
static struct {int gametype,cod1MapEntities;} cgs;
static struct snap {int serverTime;} snap;
static struct {int time;struct snap *snap;centity_t predictedPlayerEntity;} cg;
gitem_t bg_itemlist[MAX_ITEMS];
int bg_numItems=8;
#include "cg_cod1_weapon_flight.h"
static int traces,mode,interpolated,generic,moved;
static float floorZ;
void CG_TraceCapsule(trace_t *tr,const vec3_t from,const vec3_t lo,const vec3_t hi,
                     const vec3_t to,int skip,int mask){
    int i;
    assert(skip==77 && mask==0x491);
    for(i=0;i<3;i++)assert(lo[i]==-1 && hi[i]==1);
    ++traces;memset(tr,0,sizeof(*tr));
    tr->fraction=1;
    if(mode==1){tr->startsolid=1;return;}
    if(mode==2){tr->fraction=-1;return;}
    if(mode==3){tr->allsolid=1;return;}
    if(mode==4){tr->fraction=0;tr->endpos[0]=NAN;return;}
    if(to[2]<floorZ+hi[2]){
        assert(from[2]>=floorZ+hi[2]);
        tr->fraction=(from[2]-floorZ-hi[2])/(from[2]-to[2]);
        for(i=0;i<3;i++)tr->endpos[i]=from[i]+tr->fraction*(to[i]-from[i]);
    }
}
#define CG_InterpolateEntityPosition(cent) (++interpolated)
#define CG_AdjustPositionForMover(...) (++moved)
static void eval(const trajectory_t*t,int now,vec3_t out){
    vec3_t v; ++generic;
    if(t->trType==TR_GRAVITY || t->trType==TR_LINEAR){
        assert(C1DM_Evaluate(t->trType==TR_GRAVITY,t->trTime,now,t->trBase,t->trDelta,out,v));
    }else VectorCopy(t->trBase,out);
}
#define BG_EvaluateTrajectory eval
"""

POST = r"""
int main(void){
    centity_t c={0};
    entityState_t *s=&c.currentState,before;
    vec3_t v,control;
    int dt,n=0;
    cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    bg_itemlist[3].giType=IT_WEAPON;
    s->number=77;s->eType=ET_ITEM;s->modelindex=3;s->modelindex2=85;s->otherEntityNum2=1;
    s->pos.trType=TR_GRAVITY;s->apos.trType=TR_LINEAR;
    s->pos.trTime=s->apos.trTime=22100;
    /* Snapshot/extrapolation times from Pathfinder. The plane and velocity
     * are controlled inputs. Crossing below zero used to be visible. */
    VectorSet(s->pos.trBase,162.093f,1065.4f,46.8315f);
    VectorSet(s->pos.trDelta,95.24f,36.97f,52.82f);
    VectorSet(s->apos.trDelta,0,100,-45);
    snap.serverTime=22400;cg.snap=&snap;cg.time=22568;
    assert(C1DM_Evaluate(1,22100,22400,s->pos.trBase,s->pos.trDelta,s->origin,v));
    floorZ=8;before=*s;
    eval(&s->pos,cg.time,control);assert(control[2]<-16);generic=0;
    CG_CalcEntityLerpPositions(&c);
    /* The 350..400 ms chord intersects z=9 at 379.608 ms. The same
     * fractional trace cuts angle time back to whole milliseconds. */
    assert(traces==2&&fabsf(c.lerpOrigin[2]-9)<.001f&&fabsf(c.lerpOrigin[0]-198.24686f)<.001f);
    assert(fabsf(c.lerpAngles[1]-37.9f)<.001f && !generic && !moved);
    assert(!memcmp(s,&before,sizeof(*s)));
    for(dt=1;dt<=480;dt++){
        cg.time=snap.serverTime+dt;traces=0;
        CG_CalcEntityLerpPositions(&c);
        assert(traces>=1&&traces<=8&&c.lerpOrigin[2]>=8.999f&&!generic&&!moved);
        if(dt<80){
            assert(C1DM_Evaluate(1,22100,cg.time,s->pos.trBase,s->pos.trDelta,control,v));
            assert(!memcmp(c.lerpOrigin,control,sizeof(v)));
        }
        assert(!memcmp(s,&before,sizeof(*s)));n++;
    }
    floorZ=-50000;cg.time=23400;traces=0;CG_CalcEntityLerpPositions(&c);
    assert(traces==8 && C1DM_Evaluate(1,22100,cg.time,s->pos.trBase,s->pos.trDelta,control,v));
    assert(!memcmp(c.lerpOrigin,control,sizeof(v)));
    for(mode=1;mode<=4;mode++){
        traces=0;CG_CalcEntityLerpPositions(&c);
        assert(traces==1 && !memcmp(c.lerpOrigin,s->origin,sizeof(v)) && !memcmp(s,&before,sizeof(*s)));
    }
    mode=0;traces=0;
#define EXCLUDED(f,val) do{int old=(int)f;f=val;assert(!CG_Cod1WeaponFlight(&c));f=old;}while(0)
    EXCLUDED(s->eType,ET_PLAYER);EXCLUDED(s->pos.trType,TR_LINEAR);
    EXCLUDED(s->otherEntityNum2,0);EXCLUDED(s->modelindex,0);EXCLUDED(s->modelindex,8);
    EXCLUDED(s->modelindex2,0);EXCLUDED(s->modelindex2,MAX_MODELS);
    EXCLUDED(cgs.cod1MapEntities,0);EXCLUDED(cgs.gametype,GT_TEAM);
    EXCLUDED(bg_itemlist[3].giType,IT_HEALTH);EXCLUDED(cg.time,snap.serverTime);
    EXCLUDED(s->pos.trTime,snap.serverTime+1);
    c.interpolate=1;s->pos.trType=TR_INTERPOLATE;
    CG_CalcEntityLerpPositions(&c);assert(interpolated==1&&!traces);
    *s=before;
    s->apos.trType=s->pos.trType=TR_STATIONARY;s->groundEntityNum=ENTITYNUM_WORLD;
    VectorSet(s->pos.trBase,198.46f,1079.52f,9.25f);VectorSet(s->apos.trBase,357.91f,15.92f,92.06f);
    CG_CalcEntityLerpPositions(&c);
    assert(!memcmp(c.lerpOrigin,s->pos.trBase,sizeof(v))&&!memcmp(c.lerpAngles,s->apos.trBase,sizeof(v)));
    assert(moved==1&&generic==2&&!traces);
    printf("PASS %d time offsets, contact and rotation, stale/invalid traces, snapshot ownership and exclusions\n",n);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (ROOT / "src/cgame/cg_ents.c").read_text(encoding="latin1")
    start = source.index("static void CG_CalcEntityLerpPositions(")
    end = source.index("\n}", start)+2
    paths = [PROFILE / "game", PROFILE / "cgame", ROOT / "src/game",
             ROOT / "src/cgame", PROFILE / "renderer", ROOT / "src/renderer", ROOT / "src"]
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path/"items.c").write_text(PRE + source[start:end] + POST, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/DWIN32",
                        "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS", *["/I"+str(p) for p in paths],
                        "/Gy", "items.c", str(ROOT / "src/game/q_math.c"),
                        "/link", "/incremental:no", "/opt:ref"], cwd=path, check=True)
        subprocess.run([path / "items.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
