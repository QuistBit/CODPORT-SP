"""Verify independent entity and controller positions on a live script_vehicle."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_vehicle_parts_test as parts

ROOT, GAME = parts.ROOT, parts.GAME


def source():
    def cut(text, first, last):
        i = text.index(first)
        return text[i:text.index(last, i + len(first))]

    base = parts.source().split("int main(void){")[0]
    host = (GAME/"gsc_host/g_cod1_entity_host.c").read_text(encoding="utf-8")
    methods = (GAME/"gsc_host/g_cod1_vehicle_methods.inc").read_text(encoding="utf-8")
    utilities = (GAME/"g_utils.c").read_text(encoding="utf-8")
    assert base.count("if(mutate==22)++gscVehicles->serial;") == 1
    base = base.replace("if(mutate==22)++gscVehicles->serial;",
                        "if(mutate==22)++gscVehicles->serial;\n" + CALLBACK)
    base = base.replace("void trap_LinkEntity(gentity_t *e){",
                        "int G_Cod1VehicleOriginField(const GscEntityRef *,const float [3]);\n"
                        "void trap_LinkEntity(gentity_t *e){")
    return "\n".join((
        base,
        '#include "bg_cod1_vehicle_methods14.h"',
        cut(utilities, "void G_SetOrigin(", "\n}") + "\n}",
        cut(utilities, "void G_SetAngle(", "\n}") + "\n}",
        '#define G_Cod1MapEntities() 1',
        '#define G_Cod1VehiclePathCurrent(...) (abort(),0)',
        '#define G_Cod1TurretFactoryOwns(...) (abort(),0)',
        '#define G_Cod1TurretFactorySetOrigin(...) (abort(),0)',
        '#define G_Cod1PlayerSetOrigin(...) (abort(),0)',
        '#define EntityControlSetOrigin(...) (abort(),0)',
        '#include "gsc_host/g_cod1_vehicle_origin.inc"',
        cut(host, "static int EntityControlOriginField(", "const GscEntityControlHost *G_Cod1EntityControlHost("),
        cut(methods, "typedef struct {", '#include "../bg_cod1_vehicle_ground14.h"'),
        cut(methods, "static int GscVehicleMethodPublish(", "/* 40540/40560"),
        CASES,
    ))


CALLBACK = r"""
    if(mutate==30)++e->s.pos.trTime;
    if(mutate==31)e->s.pos.trDelta[1]=0.5f;
    if(mutate==32)e->s.pos.trBase[0]+=0.5f;
    if(mutate==33)++level.framenum;
    if(mutate==34)++gscTestId;
    if(mutate==35)++gscVehicles->treeRevision;
    if(mutate==36)gscVehicleCancelled=1;
    if(mutate==37)e->r.currentOrigin[2]+=1.0f;
    if(mutate==38)++gscVehicles->record.nodeIndex;
    if(mutate==39)++e->health;
    if(mutate==40)e->s.pos.trType=TR_INTERPOLATE;
    if(mutate==41){
        float v[3]={10,20,30};
        assert(!G_Cod1VehicleOriginField(&car,v)&&gscVehicleCancelled);
    }
"""

CASES = r"""
static int moveTo(float v[3]){
    int ok=EntityControlOriginField(NULL,&car,v,error,sizeof(error));
    assert(!gscVehicleBusy);return ok;
}
static int publish(const C1V14Record *pose){
    GscVehicleMethodRequest input={0};
    GscVehicleMethodLease l={0};
    int ok;
    input.owner=car;input.kind=1;
    l.input=&input;l.q=input;l.time=level.time;l.epoch=car.epoch;
    l.current=GscVehicleSetModelCurrent;l.context=&input.owner;
    l.row=gscVehicles;l.expected=*gscVehicles;l.health=GscVehicleHealth(l.row);
    gscVehicleBusy=1;
    ok=GscVehicleMethodPublish(&l,pose);
    gscVehicleBusy=0;
    return ok;
}
int main(void){
    float point[3]={11.25f,22.5f,-33.125f};
    float other[3]={-18,49,10};
    float badValue[3]={0,0,NAN};
    GscVehicleRow *r=gscVehicles;
    gentity_t *e=g_entities+CAR;
    C1V14Record old,next;
    C1V14PathNode path={0};
    GscTreeModel model;
    unsigned mode=99;
    _set_error_mode(_OUT_TO_STDERR);
    _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);
    reset();
    r->record.velocity[2]=6;r->record.speed=9;
    old=r->record;
    assert(moveTo(other)&&links==1);
    assert(!memcmp(&r->record,&old,sizeof(old)));
    assert(moveTo(point)&&links==2&&r->fieldOriginActive);
    assert(!memcmp(&r->record,&old,sizeof(old)));
    assert(!memcmp(e->s.pos.trBase,point,12)&&!memcmp(e->r.currentOrigin,point,12));
    assert(e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_INTERPOLATE);
    assert(G_Cod1VehicleScriptSnapshot(&car,&model,NULL));
    assert(GscVehicleSeatProof(r,NULL,NULL)&&!memcmp(prior,cod1EntityLinks,sizeof(prior)));
    /* The path starts at the same origin. Publication still owns the
     * trajectory and advances both the current and old path origins. */
    memcpy(path.origin,point,12);memcpy(path.angles,old.angles,12);
    path.next=-1;path.speed=17;
    assert(C1VM14_Apply(&old,0,C1VM14_ATTACH,&path,1,0,0,0,&next,&mode));
    assert(!mode&&!memcmp(next.oldOrigin,point,12)&&!memcmp(next.origin,point,12));
    assert(publish(&next)&&links==3&&!r->fieldOriginActive);
    assert(!memcmp(&next,&r->record,sizeof(next))&&e->s.pos.trType==TR_INTERPOLATE);
    assert(publish(&next)&&links==3);
    assert(GscVehiclePrepared(r)&&GscVehicleSeatProof(r,NULL,NULL));
    reset();
    assert(!moveTo(NULL)&&!moveTo(badValue)&&!links);
    ++r->owner.generation;assert(!moveTo(point)&&!links);
    reset();r->treePending=1;assert(!moveTo(point)&&!links);
    reset();e->r.linkcount=INT_MAX;assert(!moveTo(point)&&!links);
    reset();mutate=22;assert(!moveTo(point)&&links==1&&!r->broken);
    reset();mutate=20;assert(!moveTo(point)&&links==1&&r->broken);
    for(int i=30;i<=41;i++){
        reset();mutate=i;
        assert(!moveTo(point)&&links==1&&r->broken);
        assert(!moveTo(point)&&links==1);
    }
    puts("PASS raw vehicle origin, seat, path publication, stale owners and relink cancellation");
    return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path/"gate.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/DCOD1_GSC_TEST_WIP=1",
                        "/DCOD1_GSC_R216_GAMEPLAY_WIP=1", "/I", GAME, "/I", GAME/"cod1_gsc",
                        "/I", ROOT/"src/game", "/I", ROOT/"src/game/cod1_gsc",
                        "gate.c", "/link", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path/"gate.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
