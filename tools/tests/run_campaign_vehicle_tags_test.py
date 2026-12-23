"""Bind the 16 GAME vehicle roles and take the first live world sample."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_player_link_test import ROOT, GAME, span

DRIVER = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include "bg_cod1_vehicle14.h"
#include "bg_cod1_vehicle_frame14.h"
#include "cod1_actor_world14.h"
typedef struct {int version,bytes,phase;uint64_t key,topologySerial;char tag[64];}cod1DObjQuery_t;
typedef struct {int version,bytes,boneIndex;unsigned modelCount,boneCount;uint64_t topologySerial;char model[128];}cod1DObjQueryResult_t;
typedef struct {float matrix[4][3];}cod1ScriptTagResult_t;
typedef struct {
 C1V14Record record;struct {unsigned boneCount;uint64_t topologySerial;} topology;
 char model[128];
}GscVehicleRow;
typedef struct {GscVehicleRow*row;}GscVehicleLease;
typedef struct {GscVehicleRow expected,*row;}GscVehicleMethodLease;
static struct {C1V14Definition definitions[32];unsigned count;}gscVehicleBank;
enum {COD1_DOBJ_QUERY_VERSION=3,COD1_DOBJ_QUERY_BONE=2,COD1_DOBJ_OK=1};
static int fault,queries,samples,models,distances,wheelCount;
static c1aw14Skeleton_t*raw;
static c1aw14Pose_t pose;
static GscVehicleRow owner;
static uint64_t GscVehicleKey(const GscVehicleRow*r){return 123456;}
static int GscVehiclePrepared(const GscVehicleRow*r){return r==&owner&&r->topology.topologySerial==555;}
static int GscVehicleCurrent(const GscVehicleLease*l){return l->row==&owner&&!(fault==1&&queries==9);}
static int GscVehicleMethodCurrent(const GscVehicleMethodLease*l){
 return l->row==&owner&&!memcmp(&l->expected,&owner,sizeof(owner))&&!(fault==6&&samples);
}
static int index_of(const char*name){
 for(int i=raw->source.boneCount-1;i>=0;i--)if(!_stricmp(name,raw->source.boneName[i]))return i;
 return -1;
}
static int trap_Cod1DObjQuery(cod1DObjQuery_t*q,cod1DObjQueryResult_t*r){
 assert(q->version==3&&q->bytes==sizeof(*q)&&q->phase==2&&q->key==123456&&q->topologySerial==555);
 r->version=3;r->bytes=sizeof(*r);r->topologySerial=555;
 r->boneCount=raw->source.boneCount;r->modelCount=1;
 strcpy(r->model,owner.model);r->boneIndex=index_of(q->tag);
 if(++queries==13){
  if(fault==2)q->tag[0]=0;
  if(fault==3)r->topologySerial++;
  if(fault==4)r->boneIndex=r->boneCount;
  if(fault==5)owner.record.waitNode++;
  if(fault==7)r->model[0]=0;
 }
 return COD1_DOBJ_OK;
}
static int GscVehicleDObjTag(const GscVehicleRow*r,const char*name,int id,cod1ScriptTagResult_t*out){
 assert(id>=0&&id==index_of(name)&&id<(int)pose.bones);samples++;
 for(int i=0;i<4;i++)memcpy(out->matrix[i],pose.matrix[id]+4*i,12);
 return 1;
}
@BIND@
@WHEELS@
@FIRST@
static void setup(int type){
 c1ab14Accumulator_t a[128]={0};
 int children[2]={2047,2047};float pos[3]={5,10,15},angles[3]={0};
 gscVehicleBank.count=1;gscVehicleBank.definitions[0].type=(int16_t)type;
 memset(&owner,0,sizeof(owner));owner.topology.topologySerial=555;
 owner.topology.boneCount=raw->source.boneCount;strcpy(owner.model,"xmodel/test");
 assert(C1AW14_Build(raw,a,raw->source.boneCount,&pose));
 assert(C1V14_RecordInit(77,0,pos,angles,children,&owner.record));
 queries=samples=0;
}
static void run(int type,int synthetic){
 GscVehicleLease l={&owner};GscVehicleMethodLease m;
 C1V14Record next;C1VC14Result ev;
 setup(type);assert(GscVehicleBindTags(&l)&&queries==16);
 m.row=&owner;m.expected=owner;next=owner.record;
 assert(GscVehicleFirstPose(&m,&next));
 for(int i=0;i<16;i++)assert(next.tags[i]==index_of(gscVehicleTagName[i]));
 if(next.tags[C1VT14_FLASH]>=0&&next.tags[C1VT14_BARREL]>=0){
  assert(isfinite(next.barrelLength)&&next.barrelLength>0);
  distances++;
 }else assert(!next.barrelLength);
 if(synthetic){
  assert(next.barrelLength==13);
  assert(samples==8&&next.wheelB[0]==16&&next.wheelB[5]==21);
 }
 for(int i=0;i<6;i++)if(next.tags[C1VT14_WHEEL+i]>=0)wheelCount++;
 if(type==2||type==3){
  C1V14Record first,again;
  assert(C1VF14_Frame(NULL,0,gscVehicleBank.definitions,&next,0,1,0,&first,&ev));
  assert(C1VF14_Frame(NULL,0,gscVehicleBank.definitions,&first,0,0,0,&again,&ev));
  assert(!memcmp(first.origin,again.origin,12));
 }
 models++;
}
int main(int argc,char**argv){
 c1aw14Skeleton_t s={0};
 GscVehicleLease l={&owner};
 raw=&s;s.magic=C1AW14_MAGIC;s.source.rootCount=1;s.source.boneCount=9;
 for(int i=0;i<9;i++){
  int role=i==0?C1VT14_BODY:i==1?C1VT14_BARREL:i==2?C1VT14_FLASH:C1VT14_WHEEL+i-3;
  s.source.parent[i]=i?0:-1;
  s.bindQ[i][3]=1;
  strcpy(s.source.boneName[i],gscVehicleTagName[role]);
  if(i>=3)s.source.local[i].p[2]=(float)(i-2);
 }
 s.source.local[2].p[0]=3;s.source.local[2].p[1]=4;s.source.local[2].p[2]=12;
 run(1,1);
 for(fault=1;fault<=7;fault++){
  setup(1);
  if(fault==6){
   GscVehicleMethodLease m;C1V14Record next;
   assert(GscVehicleBindTags(&l));m.row=&owner;m.expected=owner;next=owner.record;
   assert(!GscVehicleFirstPose(&m,&next));continue;
  }
  assert(!GscVehicleBindTags(&l));
  for(int i=0;i<16;i++)assert(owner.record.tags[i]==-1);
 }
 fault=0;strcpy(s.source.boneName[8],"unused");setup(1);
 assert(!GscVehicleBindTags(&l));run(0,0);
 s.source.boneCount=1;
 run(2,0);run(3,0);
 for(int i=1;i<argc;i++){
  FILE*f=fopen(argv[i],"rb");unsigned char data[65536];size_t n;int type;
  assert(f);type=fgetc(f);n=fread(data,1,sizeof(data),f);assert(feof(f));fclose(f);
  raw=NULL;assert(C1AW14_Decode(data,n,&raw));run(type,0);C1AW14_Free(raw);
 }
 printf("PASS %d definitions, %d barrel lengths, %d wheel heights, root aliases and 7 mutation cuts\n",
        models,distances,wheelCount);
 return 0;
}
"""


def source():
    def unit(name):
        return (GAME / f"gsc_host/g_cod1_vehicle_{name}.inc").read_text(encoding="utf-8")
    bind = span(unit("host"), "static const char *const gscVehicleTagName", "static int GscVehicleCreateEntity(")
    wheels = span(unit("methods"), "static int GscVehicleWheelTags(", "/* Every read comes from")
    first = span(unit("frame"), "static int GscVehicleTagPoint(", "/* CGAME 15B27")
    return DRIVER.replace("@BIND@", bind).replace("@WHEELS@", wheels).replace("@FIRST@", first)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--parts", type=Path, help="type byte followed by v14 parts per .parts file")
    args = parser.parse_args()
    files = sorted(args.parts.resolve().glob("*.parts")) if args.parts else []
    if args.parts and not files:
        parser.error("no .parts files")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", GAME, "/I", ROOT / "src/game",
                        "/I", ROOT / "src/qcommon", "test.c", "/link", "/incremental:no",
                        "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe", *files], cwd=path, check=True)


if __name__ == "__main__":
    main()
