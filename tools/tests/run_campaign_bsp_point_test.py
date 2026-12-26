"""Exercise stationary points and contact brush constructors on BSP input.
Run without arguments for synthetic cases, or pass ordered local pk3 paths.
The fixture substitutes engine CM/link calls and retains no map data.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

from campaign_bsp_census import campaign_index, entity_rows
from run_campaign_vehicle_event_test import ROOT, CAMPAIGN

GAME = CAMPAIGN / "src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <limits.h>
#include <stdint.h>
#include <fcntl.h>
#include <io.h>
#include "g_local.h"
#include "gsc_fixture.h"
#define COD1_GSC_TEST_WIP 1

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_gametype;
vec3_t vec3_origin;
static GscEntityRef owner={7,19,4};
static int g_cod1MapEntities=1, fault, links, reads, refused;
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return !memcmp(r,&owner,sizeof(*r))&&g_entities[owner.slot].inuse;
}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*out){
 if(e!=g_entities+owner.slot||!e->inuse)return 0;*out=owner;return 1;
}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
int VectorCompare(const vec3_t a,const vec3_t b){return a[0]==b[0]&&a[1]==b[1]&&a[2]==b[2];}
qboolean G_Cod1MapEntities(void){return g_cod1MapEntities;}
int G_Cod1GscTestEntityEventsEnabled(void){return 1;}
#define C1CP47_F_MODE 1
int G_Cod1GscFeature47(int key){assert(key==C1CP47_F_MODE);return 43;}
void G_Cod1TriggerMultipleTouch(gentity_t*a,gentity_t*b,trace_t*c){abort();}
void G_Cod1TriggerUse(gentity_t*a,gentity_t*b,gentity_t*c){abort();}
static int releasing;
void G_FreeEntity(gentity_t*e){
 assert(releasing && e==g_entities+owner.slot && e->inuse && !e->r.linked);
 releasing=0;e->inuse=0;
}
void G_SetMovedir(vec3_t a,vec3_t b){abort();}
void QDECL Com_sprintf(char*buf,int size,const char*fmt,...){
 va_list ap;va_start(ap,fmt);vsnprintf(buf,size,fmt,ap);va_end(ap);
}
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,n);}
static uint64_t G_Cod1EntityMapEpoch(void){return owner.epoch;}
void QDECL G_Printf(const char*fmt,...){}
static int cod1TriggerUseAdmissions,cod1TriggerAdmissions;
static const char*cod1TriggerModelFailure;
static int G_Cod1TriggerModelCount(const GscEntityRef*ref){
 assert(G_Cod1EntitySameAllocation(ref));return MAX_GENTITIES;
}
static void G_Cod1TriggerRejected(gentity_t*e,const GscEntityRef*r,const char*reason,int use){refused++;}
qboolean G_SpawnFloat(const char*k,const char*d,float*out){
 reads++;*out=(float)atof(d);
 if(!strcmp(k,"life")&&fault==5)*out=NAN;
 return qfalse;
}
int G_SoundIndex(const char*s){
 assert(!strcmp(s,"world_hurt_me"));
 if(fault==6)owner.generation++;
 return fault==4?0:57;
}
void hurt_touch(gentity_t*a,gentity_t*b,trace_t*c){fputs("unexpected hurt contact\n",stderr);abort();}

void trap_LinkEntity(gentity_t*e){
 e->r.linked=qtrue;e->r.linkcount++;links++;
 if(links==1&&fault==1)owner.generation++;
 if(links==2&&fault==2)e->s.modelindex++;
 if(links==2&&fault==3)e->r.contents^=8;
}
void trap_SetBrushModel(gentity_t*e,const char*name){
 assert(name&&*name=='*');
 e->s.modelindex=atoi(name+1);e->r.bmodel=qtrue;e->r.contents=-1;
 for(int i=0;i<3;i++){e->r.mins[i]=-10-i;e->r.maxs[i]=12+i;}
 trap_LinkEntity(e);
}
static const void*Cod1PathProjectionRecord(const GscEntityRef*r){abort();}
static void G_Cod1PathTriggerProjectedBorn(gentity_t*e,const GscEntityRef*r,int k){abort();}
/* Real constructors */

static gentity_t*create(char*name,int flags){
 gentity_t*e=g_entities+owner.slot;
 owner.generation++;
 memset(e,0,sizeof(*e));level.spawning=1;links=reads=refused=0;
 e->s.number=owner.slot;e->inuse=1;e->classname="noclass";
 Cod1PathEntityMapBirth(e);
 e->classname=name;e->spawnflags=flags;
 return e;
}
static void point(float*origin,float*angles,int fail){
 gentity_t*e=create("info_notnull",0);GscEntityRef ref=owner;
 char name[]="target_a";
 VectorCopy(origin,e->s.origin);VectorCopy(angles,e->s.angles);e->targetname=name;
 Cod1PathEntityDispatch(e);SP_info_notnull(e);
 if(fail==1)e->r.linked=1;
 if(fail==2)e->s.pos.trDelta[0]=1;
 if(fail==3)e->r.currentOrigin[1]++;
 if(fail==4)e->r.contents=CONTENTS_TRIGGER;
 if(fail==5)e->s.pos.trTime=100;
 if(fail==6)e->s.origin[0]=NAN;
 if(fail==7)e->s.modelindex=4;
 if(fail==8)owner.generation++;
 if(fail==9)level.spawning=0;
 if(fail==10)e->classname="info_null";
 if(fail==11)e->s.pos.trBase[0]++;
 if(fail==12)e->s.pos.trDuration=10;
 if(fail==13)e->r.bmodel=1;
 if(fail==14)e->takedamage=1;
 if(fail){assert(!Cod1InfoPointBorn(e,&ref)&&!Cod1InfoPointCurrent(&ref));return;}
 assert(Cod1InfoPointBorn(e,&ref)&&!Cod1InfoPointBorn(e,&ref));
 level.spawning=0;
 assert(Cod1InfoPointCurrent(&ref)&&!links&&e->targetname==name&&!e->r.linked);
 assert(!memcmp(origin,e->r.currentOrigin,12)&&!memcmp(angles,e->s.angles,12));
 e->r.linked=1;assert(!Cod1InfoPointCurrent(&ref));e->r.linked=0;
 e->s.origin[0]++;G_SetOrigin(e,e->s.origin);assert(!Cod1InfoPointCurrent(&ref));
 e->s.origin[0]=origin[0];G_SetOrigin(e,e->s.origin);assert(Cod1InfoPointCurrent(&ref));
 owner.generation++;assert(!Cod1InfoPointCurrent(&ref));
}
static void hurt(int flags,int model,int dmg,int fail){
 gentity_t*e=create("trigger_hurt",flags);GscEntityRef ref=owner;
 int expect=flags>=0&&flags<=63&&model>0&&model<MAX_GENTITIES&&!fail;
 char text[32];snprintf(text,sizeof(text),"*%d",model);
 e->model=model<0?NULL:text;e->damage=dmg;
 level.numSpawnVars=2;
 level.spawnVars[0][0]="classname";level.spawnVars[0][1]=e->classname;
 level.spawnVars[1][0]="model";level.spawnVars[1][1]=e->model;
 fault=fail;Cod1ContactBeginMap();Cod1ContactRecord(1);Cod1PathEntityDispatch(e);
 assert(Cod1SpawnHurt(e,&ref)==expect);
 Cod1ContactOutcome(&ref,1);Cod1ContactSealMap(1,1);level.spawning=0;
 if(!expect){
  assert(!G_Cod1PathTriggerHurtCurrent(&ref)&&!cod1ContactMap.sealed);return;
 }
 assert(cod1ContactMap.sealed&&cod1ContactMap.matched==1&&reads==1&&links==2);
 assert(G_Cod1PathTriggerHurtCurrent(&ref)&&!G_Cod1PathTriggerMultipleCurrent(&ref));
 assert((unsigned)e->r.contents==0x405c0008u&&e->noise_index==57&&e->damage==(dmg?dmg:5));
 assert(e->use==hurt_use&&e->touch==((flags&1)?NULL:hurt_touch));
 e->use(e,NULL,NULL);assert(e->touch==((flags&1)?hurt_touch:NULL));
 assert(G_Cod1PathTriggerHurtCurrent(&ref));
 e->use(e,NULL,NULL);
 e->damage++;assert(!G_Cod1PathTriggerHurtCurrent(&ref));e->damage--;
 e->r.contents^=8;assert(!G_Cod1PathTriggerHurtCurrent(&ref));e->r.contents^=8;
 e->touch=G_Cod1TriggerMultipleTouch;assert(!G_Cod1PathTriggerHurtCurrent(&ref));e->touch=NULL;
 e->r.maxs[2]++;assert(!G_Cod1PathTriggerHurtCurrent(&ref));e->r.maxs[2]--;
 owner.generation++;assert(!G_Cod1PathTriggerHurtCurrent(&ref));
}
static void contact(int flags,int model,int once,int fail){
 gentity_t*e=create(once?"trigger_once":"trigger_multiple",flags);GscEntityRef ref=owner;
 char text[32];snprintf(text,sizeof(text),"*%d",model);
 e->model=(model==-1||fail==4)?NULL:text;
 level.numSpawnVars=(model==-1)?1:2;
 level.spawnVars[0][0]="classname";level.spawnVars[0][1]=e->classname;
 level.spawnVars[1][0]="model";level.spawnVars[1][1]=text;
 if(fail==5)e->s.modelindex=3;
 if(fail==6)text[0]=0;
 if(fail==7)text[1]='x';
 fault=fail;Cod1ContactBeginMap();Cod1ContactRecord(1);
 Cod1PathEntityDispatch(e);assert(Cod1DispatchMultiple(e));
 Cod1ContactOutcome(&ref,1);Cod1ContactSealMap(1,1);level.spawning=0;
 if(fail||flags<0||flags>31||model==0||model>=MAX_GENTITIES){
  assert(!G_Cod1PathTriggerMultipleCurrent(&ref)&&!cod1ContactMap.sealed);return;
 }
 assert(!refused&&links==2&&reads==(once?0:2));
 assert(cod1ContactMap.sealed&&cod1ContactMap.matched==1);
 assert(G_Cod1PathTriggerMultipleCurrent(&ref)&&e->s.modelindex==(model==-1?0:model)&&e->r.bmodel);
 if(model==-1){
  assert(!e->model);e->model="*0";assert(!G_Cod1PathTriggerMultipleCurrent(&ref));e->model=NULL;
  e->s.modelindex=1;assert(!G_Cod1PathTriggerMultipleCurrent(&ref));e->s.modelindex=0;
 }
 assert(e->wait==(once?-1.0f:.5f)&&!e->random&&!e->use);
 assert((flags&8)?!e->touch:e->touch==G_Cod1TriggerMultipleTouch);
 assert((unsigned)e->r.contents==G_Cod1TriggerMultipleContents(flags));
 e->classname=once?"trigger_multiple":"trigger_once";
 assert(!G_Cod1PathTriggerMultipleCurrent(&ref));
}
static void marker(char*name,int cod1,int expected){
 gentity_t*e=create(name,0);GscEntityRef ref=owner;
 g_cod1MapEntities=cod1;
 Cod1PathEntityDispatch(e);
 releasing=expected;
 assert(Cod1ReleaseMapMarker(e)==expected);
 assert(!releasing&&!links&&G_Cod1EntitySameAllocation(&ref)==!expected);
 g_cod1MapEntities=1;
}
int main(void){
 int count,points=0,brushes=0,hurts=0,markers=0;
 char*names[]={"info_null","light","misc_model","corona"};
 for(int i=0;i<4;i++){marker(names[i],0,0);marker(names[i],1,1);}
 marker("info_notnull",1,0);marker("corona_fx",1,0);marker("script_model",1,0);
 float origin[3]={12,-0.5f,-720},angles[3]={0,270,0};
 g_gametype.integer=GT_SINGLE_PLAYER;
 for(int i=0;i<=14;i++)point(origin,angles,i);
 for(int i=-1;i<=32;i++)for(int once=0;once<2;once++)contact(i,4,once,0);
 for(int i=-1;i<=64;i++)hurt(i,5,0,0);
 for(int i=1;i<=6;i++)hurt(0,5,10,i);
 hurt(0,-1,5,0);hurt(0,0,5,0);hurt(0,MAX_GENTITIES,5,0);
 for(int i=1;i<=3;i++)contact(0,4,1,i);
 contact(0,0,1,0);contact(0,MAX_GENTITIES,1,0);
 contact(0,-1,1,0);contact(0,-1,0,0);
 contact(0,5,1,4);contact(0,-1,1,5);contact(0,5,1,6);contact(0,6,1,7);
 _setmode(_fileno(stdin),_O_BINARY);
 assert(fread(&count,4,1,stdin)==1&&count>=0);
 for(int i=0;i<count;i++){
  int row[4];assert(fread(row,4,4,stdin)==4);
  assert(fread(origin,4,3,stdin)==3&&fread(angles,4,3,stdin)==3);
  if(row[0]>=3){assert(row[0]<7);marker(names[row[0]-3],1,1);markers++;continue;}
  if(!row[0]){point(origin,angles,0);points++;}
  else if(row[0]==2){assert(row[2]>0);hurt(row[1],row[2],row[3],0);hurts++;}
  else{assert(row[1]>=0&&row[1]<32&&(row[2]>0||row[2]==-1)&&row[2]<MAX_GENTITIES);contact(row[1],row[2],1,0);brushes++;}
 }
 printf("PASS %d released BSP markers, %d BSP points, %d once brushes, %d hurt brushes, 32/64 flag combinations, invalid births and retired allocations\n",markers,points,brushes,hurts);
 return 0;
}
"""


def corpus(paths):
    rows = []
    markers = (b"info_null", b"light", b"misc_model", b"corona")
    if paths:
        maps, lookup = campaign_index(paths)
        for name in maps:
            for _, fields in entity_rows(lookup, name):
                kind = fields.get(b"classname", b"").lower()
                if kind in markers:
                    assert kind == fields[b"classname"]
                    rows.append(struct.pack("<i36x", markers.index(kind) + 3))
                    continue
                if kind not in (b"info_notnull", b"trigger_once", b"trigger_hurt"):
                    continue
                brush = 2 if kind == b"trigger_hurt" else int(kind == b"trigger_once")
                flags = int(fields.get(b"spawnflags", b"0"))
                model = fields.get(b"model")
                assert not brush or model is None or model.startswith(b"*")
                index = int(model[1:]) if model else -1
                xyz = [float(v) for key in (b"origin", b"angles")
                       for v in fields.get(key, b"0 0 0").split()]
                assert not brush or not any(xyz[3:])
                rows.append(struct.pack("<iiii6f", brush, flags, index, int(fields.get(b"dmg", b"0")), *xyz))
    return struct.pack("<I", len(rows)) + b"".join(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("archives", type=Path, nargs="*")
    args = parser.parse_args()
    host = (GAME / "g_cod1_path_entity_registry.inc").read_text(encoding="utf-8")
    trigger = (GAME / "g_trigger.c").read_text(encoding="utf-8")
    contact = (ROOT / "src/game/g_cod1_contact_world.inc").read_text(encoding="utf-8")

    def function(text, key):
        start = text.index(key)
        return text[start:text.index("\n}", start) + 2]

    markers = [function((p / "g_cod1_mapspawn.h").read_text(encoding="utf-8"),
                        "static qboolean Cod1ReleaseMapMarker(") for p in (GAME, ROOT / "src/game")]
    assert markers[0] == markers[1]
    code = [markers[0],
            function((GAME / "g_utils.c").read_text(encoding="utf-8"), "void G_SetOrigin("),
            function((ROOT / "src/game/g_misc.c").read_text(encoding="utf-8"), "void SP_info_notnull("),
            function(trigger, "uint32_t G_Cod1TriggerMultipleContents("),
            host[host.index("typedef struct {"):host.index("static int Cod1PathProjectionActive(")],
            host[host.index("static void Cod1PathEntityMapBirth("):host.index("static void Cod1PathEntityOriginBorn(")],
            function(trigger, "void hurt_think("),
            function(trigger, "void hurt_use("),
            host[host.index("/* 43d00 retains"):host.index("/* Freeze only construction data")],
            host[host.index("static int Cod1MultipleBound("):host.index("/* Allow a physical pose update")],
            host[host.index("static int Cod1InfoPointShape("):host.index("/* Actual original397F0")],
            function(trigger, "static int G_Cod1TriggerInlineIndex("),
            function(trigger, "static void G_Cod1TriggerInert("),
            function(trigger, "static qboolean G_Cod1TriggerHasAbsentModelKey( const gentity_t *self ) {"),
            function(trigger, "void InitTrigger( gentity_t *self ) {"),
            trigger[trigger.index("typedef struct {gentity_t body;char model"):trigger.index("/* GAME 43B50")],
            function(trigger, "static int Cod1DispatchMultiple("),
            function(trigger, "static int Cod1SpawnHurt("),
            contact[contact.index("typedef struct {"):contact.index("/* The unfiltered area")]]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "points.c").write_text(CHECK.replace("/* Real constructors */", "\n".join(code)), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/D_CRT_SECURE_NO_WARNINGS",
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(ROOT / "src/game/cod1_gsc"),
                        "points.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "points.exe"], input=corpus(args.archives), check=True, cwd=path)


if __name__ == "__main__":
    main()
