"""Compare live server tag queries with dense vehicle poses, also within one tick.

An optional directory of decoded-by-the-test XModelParts inputs can be supplied.
No game files are required for the synthetic hierarchy and stale-plan checks.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "cod1_actor_sparse_tree14.h"
#include "cod1_dobj_bone_query.h"
#include "cod1_vehicle_bone14.h"
#define COD1_DOBJ_TAG_ABSENT -5
typedef struct cdScriptPose_s cdScriptPose_t;
@STRUCT@
@FUNCTIONS@
static c1dtTopology_t topology;
static c1mrResource_t model;
static cdScriptPose_t server;
static c1aw14Pose_t dense;
static c1ab14Accumulator_t channels[128];
static unsigned models,bodies,guns,checks,reuses;
static void check(unsigned tag){
 c1DObjBonePlan_t plan;c1ab14Accumulator_t compact[128];
 if(!C1DObjBoneReady(&server.bones,tag)){
  assert(C1DObjPlanBone(&server.bones,tag,&plan));
  for(unsigned i=0;i<plan.count;i++)compact[i]=channels[plan.bone[i]];
  assert(CDS_BodyControl(&server,&plan,compact));
  assert(C1DObjBuildBones(&server.bones,&plan,compact));
 }else reuses++;
 assert(C1DObjBoneReady(&server.bones,tag));
 assert(!memcmp(dense.q[tag],server.bones.pose.q[tag],16));
 assert(!memcmp(dense.matrix[tag],server.bones.pose.matrix[tag],64));checks++;
}
static void exercise(const c1aw14Skeleton_t*raw,int fixture){
 c1dtModelInput_t in={&model,""};
 c1ab14Accumulator_t local[128];
 c1DObjBonePlan_t stale;
 unsigned count=raw->source.boneCount;
 float angles[3]={0},gun[3]={0};int idx,yaw,pitch;
 memset(&server,0,sizeof(server));
 strcpy(model.modelName,"vehicle");strcpy(model.partsName,"body");
 model.skeleton=raw->source;
 assert(C1DT_Build(&in,1,&topology)==C1DT_OK);
 server.count=1;server.views[0].top=&topology;server.views[0].bindQ=raw->bindQ;
 server.views[0].count=count;
 idx=C1DT_FindBone(&topology,"tag_body");
 server.bodyIndex=idx<0?COD1_DOBJ_TAG_ABSENT:idx;
 yaw=C1DT_FindBone(&topology,"tag_turret");pitch=C1DT_FindBone(&topology,"tag_barrel");
 server.turretIndex=yaw<0?COD1_DOBJ_TAG_ABSENT:yaw;
 server.barrelIndex=pitch<0?COD1_DOBJ_TAG_ABSENT:pitch;
 models++;bodies+=idx>=0;guns+=yaw>=0&&pitch>=0;
 memset(channels,0,sizeof(channels));
 if(fixture){
  assert(idx==1);
  channels[0].q[2]=.6f;channels[0].q[3]=.8f;channels[0].weight=1;
  channels[1].q[0]=1;channels[1].weight=1;channels[1].t[1]=100;
  channels[2].q[1]=.8f;channels[2].q[3]=.6f;channels[2].weight=1;channels[2].t[1]=4;
 }
 assert(CDS_PoseFrame(&server,1,angles,gun));
 assert(C1DObjPlanBone(&server.bones,count-1,&stale));
 for(int step=0;step<40;step++){
  unsigned frame=1+step/2;
  if(!(step&1)||yaw<0){
   angles[0]=(float)(step-20)*.4f;
   angles[2]=(float)(step%7-3)*2.5f;
  }
  gun[0]=(float)(step%9-4)*9;gun[1]=(float)(step-20)*8;
  memcpy(local,channels,sizeof(local));
  if(idx>=0)assert(C1VB14_Body(angles,local+idx));
  if(yaw>=0){
   const float localYaw[3]={0,gun[1],0};
   assert(C1VB14_Rotation(localYaw,local+yaw));
  }
  if(pitch>=0){
   const float localPitch[3]={gun[0],0,0};
   assert(C1VB14_Rotation(localPitch,local+pitch));
  }
  assert(C1AW14_Build(raw,local,count,&dense));
  assert(CDS_PoseFrame(&server,frame,angles,gun));
  if(!step&&idx>=0)assert(!C1DObjBuildBones(&server.bones,&stale,local));
  if(fixture){
   /* The wheel has the root as its parent. The passenger rides the
    * body, with its own local animation retained below the control. */
   assert(fabs(dense.matrix[3][12]-.28*4)<.00001);
   assert(fabs(dense.matrix[3][13]-.96*4)<.00001);
   assert(fabs(dense.matrix[1][14]-5)<.00001);
   assert(fabs(dense.matrix[2][14]-(5-sin(angles[0]*.017453292519943295)*8
                    +cos(angles[0]*.017453292519943295)*sin(angles[2]*.017453292519943295)*4))<.00001);
   /* The unrotated gun mount is on the root, with one intermediate
    * spacer between turret and barrel. A stale flash would keep the
    * previous yaw or pitch on every second iteration. */
   double t=atan2(.96,.28)+gun[1]*.017453292519943295;
   double p=gun[0]*.017453292519943295,h=3+cos(p)*15;
   assert(fabs(dense.matrix[7][12]-cos(t)*h)<.00001);
   assert(fabs(dense.matrix[7][13]-sin(t)*h)<.00001);
   assert(fabs(dense.matrix[7][14]-(2-sin(p)*15))<.00001);
   check(7);
   check(step%2?2:3);
  }
  for(unsigned i=0;i<count;i++)check(step&1?i:count-i-1);
  uint64_t stamp=server.bones.revision;
  assert(CDS_PoseFrame(&server,frame,angles,gun)&&server.bones.revision==stamp);
  check(count-1);
 }
}
int main(int argc,char**argv){
 c1aw14Skeleton_t raw={0};
 float bad[3]={0,1,0};c1ab14Accumulator_t a={0};
 raw.magic=C1AW14_MAGIC;raw.source.rootCount=1;raw.source.boneCount=8;
 const char*names[]={"root","tag_body","tag_player","tag_wheel_front_left",
                    "tag_turret","axle","tag_barrel","tag_flash"};
 for(int i=0;i<8;i++){
  strcpy(raw.source.boneName[i],names[i]);raw.bindQ[i][3]=1;
  raw.source.parent[i]=i==0?-1:i>=5?i-1:i==2?1:0;
 }
 raw.source.local[1].p[2]=5;raw.source.local[2].p[0]=8;raw.source.local[3].p[0]=4;
 raw.source.local[4].p[2]=2;raw.source.local[5].p[0]=3;raw.source.local[7].p[0]=15;
 exercise(&raw,1);
 assert(!C1VB14_Body(bad,&a)&&!a.weight);
 bad[1]=0;bad[0]=NAN;assert(!C1VB14_Body(bad,&a)&&!a.weight);
 bad[0]=0;bad[2]=4000;assert(!C1VB14_Body(bad,&a)&&!a.weight);
 assert(!C1VB14_Turret(bad,&a)&&!C1VB14_Barrel(bad,&a)&&!a.weight);
 for(int i=1;i<argc;i++){
  unsigned char data[65536];c1aw14Skeleton_t*s=NULL;
  FILE*f=fopen(argv[i],"rb");assert(f);
  size_t n=fread(data,1,sizeof(data),f);assert(feof(f));fclose(f);
  if(!C1AW14_Decode(data,n,&s)){fprintf(stderr,"decode failed at %d\n",i);return 1;}
  exercise(s,0);C1AW14_Free(s);
 }
 printf("PASS %u models, %u bodies, %u guns, %u exact tag rows, %u cache hits, same-frame and stale plan\n",
        models,bodies,guns,checks,reuses);
 return 0;
}
"""


def source():
    code = (ROOT / "src/server/sv_cod1_play_api.inc").read_text(encoding="utf-8")
    fields = code[code.index("struct cdScriptPose_s {"):code.index("/* Check the accumulated ranges")]
    funcs = code[code.index("static int CDS_PoseFrame("):code.index("/* Borrow only for immediate internal use.")]
    return CHECK.replace("@STRUCT@", fields).replace("@FUNCTIONS@", funcs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--parts", type=Path)
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    files = sorted(args.parts.resolve().glob("*.parts")) if args.parts else []
    if args.parts and not files:
        parser.error("no .parts files")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", ROOT / "tools/source-revisions/campaign/src/qcommon",
                        "/I", ROOT / "src/qcommon", "test.c", "/link", "/incremental:no",
                        "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe", *files], cwd=path, check=True)


if __name__ == "__main__":
    main()
