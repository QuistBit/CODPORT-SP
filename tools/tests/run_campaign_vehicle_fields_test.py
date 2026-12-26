"""Check the campaign field reader against the live vehicle sample."""
import argparse
from pathlib import Path
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[2] / "tools/source-revisions/campaign/src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
enum { MAX_STRING_CHARS=128, MAX_MODELS=8, CS_MODELS=10 };
typedef struct { unsigned slot,epoch,generation; } GscEntityRef;
typedef struct { unsigned key,topology,revision; } GscTreeModel;
typedef struct { int type,integer; float number; char string[64]; } GscStringCastValue;
typedef int GscMapExecutionCertificate;
typedef struct { struct { int modelindex; }s; int health; const char *model; } gentity_t;
typedef struct {
    unsigned serial,treeRevision;
    struct { unsigned topologySerial; }topology;
    int deleteAttempted,maxHealth;
    float currentSpeed;
} GscVehicleRow;
static gentity_t g_entities[4];
static GscVehicleRow row={12,3,{35},0,0};
static struct { int map_certificate; } cod1ActorPrefixHost={1};
static struct { int time; }level={100};
static unsigned gscVehicleBankEpoch=6;
static int gscVehicleBusy,gscVehicleCancelled,step,mutate,warnings,notice;
static void G_Printf(const char*fmt,...){
    assert(strstr(fmt,"dead entities"));warnings++;
    if(notice==1)row.maxHealth++;
    if(notice==2)gscVehicleCancelled=1;
}

static GscEntityRef owner={2,6,9};
static int C1V14_Overlap(const void *p,size_t n,const void *q,size_t m){
    uintptr_t a=(uintptr_t)p,b=(uintptr_t)q;
    return a<=b?b-a<n:a-b<m;
}
#define Cod1AiOverlap C1V14_Overlap
static int GscVehiclePrivate(const void*p,size_t n){return C1V14_Overlap(&row,sizeof(row),p,n);}
static int Cod1MapModelPrivate(const void*p,size_t n){return C1V14_Overlap(g_entities,sizeof(g_entities),p,n);}
static int Cod1AiRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static GscVehicleRow*GscVehicleFind(const GscEntityRef*r){return Cod1AiRefEqual(r,&owner)?&row:NULL;}
static int GscVehicleCommitted(GscVehicleRow*r,const GscEntityRef*q,unsigned serial){return GscVehicleFind(q)==r && serial==12;}
static int GscVehiclePrepared(GscVehicleRow*r){return r->topology.topologySerial!=0;}
static unsigned GscVehicleKey(GscVehicleRow*r){return r->serial;}
static int Cod1CampaignFieldCurrent(void *pin){
    int *map=pin;
    if(++step==2)switch(mutate){
        case 1:return 0;
        case 2:level.time++;break;
        case 3:row.currentSpeed+=1;break;
        case 4:row.treeRevision++;break;
        case 5:owner.generation++;break;
        case 6:g_entities[2].health--;break;
        case 7:row.topology.topologySerial++;break;
        case 8:row.maxHealth++;break;
        case 9:gscVehicleCancelled=1;break;
        case 10:row.deleteAttempted=1;break;
    }
    return *map==1;
}
static void trap_GetConfigstring(int index,char*out,int cap){
    assert(index==CS_MODELS+2 && cap>=12);strcpy(out,"model/truck");
}
@SNAPSHOT@
@FIELD@
static void health(void){
    static const int numbers[]={INT32_MIN,-1,0,1,7,INT32_MAX};
    static const int initial[][2]={{0,0},{0,1},{-5,0},{-1,4},{8,10},{100,-20}};
    GscStringCastValue v={5,700},out={0},before;
    gentity_t*e=g_entities+owner.slot;
    GscEntityRef ref=owner;
    GscVehicleRow saved;
    int now,i,j,k,expected,old,limit,ff;
    for(i=0;i<6;i++)for(j=0;j<6;j++)for(k=0;k<2;k++){
        int id=k?C1_VEH_MAXHEALTH:C1_VEH_HEALTH;
        old=e->health=initial[i][0];limit=row.maxHealth=initial[i][1];
        v.integer=numbers[j];ff=warnings;expected=k||v.integer>0;
        assert(Cod1CampaignVehicleField(&owner,id,NULL,&v)==expected);
        if(k)limit=v.integer;
        else if(expected&&old<=0&&limit)ff++;
        else if(expected)limit=old=v.integer;
        assert(!gscVehicleBusy&&warnings==ff&&row.maxHealth==limit&&e->health==old);
        assert(Cod1CampaignVehicleField(&owner,C1_VEH_HEALTH,&out,NULL)&&out.type==5&&out.integer==old);
        assert(Cod1CampaignVehicleField(&owner,C1_VEH_MAXHEALTH,&out,NULL)&&out.type==5&&out.integer==limit);
    }
    assert(warnings==6);
    v.type=4;v.number=5500.875f;
    assert(Cod1CampaignVehicleField(&owner,C1_VEH_HEALTH,NULL,&v)&&row.maxHealth==5500&&e->health==5500);
    v.type=5;v.integer=e->health+2000;
    assert(Cod1CampaignVehicleField(&owner,C1_VEH_HEALTH,NULL,&v));
    assert(Cod1CampaignVehicleField(&owner,C1_VEH_HEALTH,&out,NULL)&&out.integer==7500);
    assert(Cod1CampaignVehicleField(&owner,C1_VEH_MAXHEALTH,NULL,&out));
    e->health-=500;
    assert(Cod1CampaignVehicleField(&owner,C1_VEH_MAXHEALTH,&out,NULL)&&out.integer==7500);
    assert(Cod1CampaignVehicleField(&owner,C1_VEH_HEALTH,&out,NULL)&&out.integer==7000);
    v.type=4;v.number=-4.5f;
    assert(Cod1CampaignVehicleField(&owner,C1_VEH_MAXHEALTH,NULL,&v)&&row.maxHealth==-4&&e->health==7000);
    for(i=0;i<4;i++){
        v.number=i==0?NAN:i==1?INFINITY:i==2?2147483648.f:-4294967296.f;
        assert(!Cod1CampaignVehicleField(&owner,C1_VEH_MAXHEALTH,NULL,&v)&&row.maxHealth==-4);
    }
    v.type=1;
    assert(!Cod1CampaignVehicleField(&owner,C1_VEH_HEALTH,NULL,&v));
    v.type=5;v.integer=20;
    now=level.time;saved=row;before=out;
    for(mutate=1;mutate<=10;mutate++){
        if(mutate==3)continue;
        for(k=0;k<2;k++){
            step=1;
            assert(!Cod1CampaignVehicleField(&ref,C1_VEH_MAXHEALTH,k?NULL:&out,k?&v:NULL));
            assert(!gscVehicleBusy&&e->health==7000-(mutate==6)&&
                   row.maxHealth==-4+(mutate==8)&&!memcmp(&out,&before,sizeof(out)));
            level.time=now;owner=ref;row=saved;e->health=7000;
        }
    }
    mutate=0;
    for(notice=1;notice<=2;notice++){
        e->health=-1;
        assert(!Cod1CampaignVehicleField(&owner,C1_VEH_HEALTH,NULL,&v)&&e->health==-1);
        assert(row.maxHealth==-4+(notice==1)&&!gscVehicleBusy);
        row=saved;
    }
    notice=0;gscVehicleCancelled=0;e->health=700;
}
static void reject(void){
    GscStringCastValue v,hold;
    memset(&v,55,sizeof(v));hold=v;step=0;
    assert(!Cod1CampaignVehicleField(&owner,C1_VEH_SPEED,&v,NULL));
    assert(!memcmp(&v,&hold,sizeof(v)));
}
int main(void){
    GscStringCastValue v={0},set={5,700};
    GscTreeModel t={0};float speed;
    GscEntityRef stale=owner;int i;
    g_entities[2].health=600;g_entities[2].s.modelindex=2;g_entities[2].model="model/truck";
    for(i=-1000;i<=1000;i++){
        row.currentSpeed=i*.875f;
        assert(Cod1CampaignVehicleField(&owner,C1_VEH_SPEED,&v,NULL));
        assert(v.type==4 && v.number==row.currentSpeed);
    }
    assert(Cod1CampaignVehicleField(&owner,C1_VEH_MODEL,&v,NULL) && v.type==1 && !strcmp(v.string,"model/truck"));
    assert(Cod1CampaignVehicleField(&owner,C1_VEH_HEALTH,&v,NULL) && v.type==5 && v.integer==600);
    assert(!Cod1CampaignVehicleField(&owner,C1_VEH_SPEED,NULL,&set) && g_entities[2].health==600);
    assert(!Cod1CampaignVehicleField(&owner,C1_VEH_MODEL,NULL,&set));
    assert(Cod1CampaignVehicleField(&owner,C1_VEH_HEALTH,NULL,&set) && g_entities[2].health==700);
    health();
    assert(G_Cod1VehicleScriptTree(&owner,&t) && t.key==12 && t.revision==3 && t.topology==35);
    assert(!G_Cod1VehicleScriptSnapshot(&owner,&t,(float*)&t));
    assert(!G_Cod1VehicleScriptSnapshot(&owner,&t,&row.currentSpeed));
    assert(!G_Cod1VehicleScriptSnapshot(&owner,&t,(float*)&owner));
    for(mutate=1;mutate<=7;mutate++)reject();
    mutate=0;
    assert(!G_Cod1VehicleScriptSnapshot(&stale,&t,&speed));
    gscVehicleBusy=1;reject();gscVehicleBusy=0;
    row.deleteAttempted=1;reject();row.deleteAttempted=0;
    row.serial++;reject();row.serial--;
    gscVehicleBankEpoch++;reject();gscVehicleBankEpoch--;
    row.topology.topologySerial=0;reject();row.topology.topologySerial=35;
    row.currentSpeed=NAN;reject();row.currentSpeed=INFINITY;reject();
    puts("PASS 2001 signed vehicle speeds, model, 72 health/maxhealth transitions, stale identity, aliasing and changes during reads");
    return 0;
}
"""

def source():
    methods = (GAME / "g_cod1_vehicle_methods.inc").read_text(encoding="utf-8")
    fields = (GAME / "g_cod1_actor_bootstrap_host.inc").read_text(encoding="utf-8")
    snapshot = methods[methods.index("int G_Cod1VehicleScriptSnapshot("):methods.index("static int GscVehicleDObjTag(")]
    field = fields[fields.index("enum { C1_VEH_HEALTH"):fields.index("static int Cod1CampaignFieldRead(")]
    return FIXTURE.replace("@SNAPSHOT@", snapshot).replace("@FIELD@", field)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "fields.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        *flags, "fields.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "fields.exe"], cwd=path, check=True)
