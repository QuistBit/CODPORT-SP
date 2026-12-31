"""Check visible target angles and strict teammate firing-line crossings."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
static float ActorFloatFromBits(uint32_t x){float y;memcpy(&y,&x,4);return y;}
#include "bg_cod1_path_search.h"
#include "bg_cod1_actor_immediate14.h"
#include "bg_cod1_actor_orientation14.h"
#include "bg_cod1_actor_body_turn14.h"
#include "cod1_actor_root_interval14.h"
#include "bg_cod1_path_follow.h"
#include "bg_cod1_actor_gait14.h"
#include "g_cod1_actor_postinit_target.h"
#include <stdlib.h>
/* pure functions */
static void interest(void){
 C1PSNode nodes[4]={{0,2,{0}},{2,1,{2,0,0}},{3,0,{100,0,0}},{3,0,{3,0,0}}};
 C1PSLink links[3]={{1,{0},1},{2,{0,1},1},{3,{0},1}};
 C1PSScratch scratch[4];
 C1PSResult result;
 C1PSInterest query={{0,1,1,0},-1};
 float from[3]={10,-1,2},to[3]={12,2,-4},target[3]={3,0,0};
 float planes[1][2]={{1,0}},limit[1]={1};
 assert(ActorInterestCost(from,to,0)==49);
 assert(ActorInterestCost(from,to,1)==12.25);
 /* Both visible nodes cost one. The second active link wins the tie,
  * even though its endpoint is much farther from the observer. */
 for(unsigned team=0;team<4;team++){
  assert(C1PSRun(nodes,4,links,3,0,3,team,target,NULL,NULL,0,scratch,&result,&query));
  assert(query.selected==(team==1?1:2)&&result.found&&result.expanded==1);
  assert(!scratch[1].heuristic&&!scratch[2].heuristic);
 }
 query.visible[0]=1;
 assert(C1PSRun(nodes,4,links,3,0,3,2,target,NULL,NULL,0,scratch,&result,&query));
 assert(query.selected==0&&!result.expanded);
 memset(query.visible,0,sizeof(query.visible));
 assert(C1PSRun(nodes,4,links,3,0,3,2,target,NULL,NULL,0,scratch,&result,&query));
 assert(query.selected==3&&result.found&&scratch[3].parent==1);
 links[2].blocked[2]=1;
 assert(C1PSRun(nodes,4,links,3,0,3,2,target,NULL,NULL,0,scratch,&result,&query));
 assert(query.selected==-1&&!result.found);
 query.visible[3]=2;
 assert(!C1PSRun(nodes,4,links,3,0,3,2,target,NULL,NULL,0,scratch,&result,&query));
 assert(query.selected==-1&&!result.found);
 assert(C1PSSearch(nodes,4,links,3,0,3,1,target,scratch,&result));
 assert(result.found&&scratch[1].heuristic==1);
 assert(C1PSSearchWithPlanes(nodes,4,links,3,0,3,1,target,planes,limit,1,scratch,&result));
 assert(!result.found&&result.expanded==1);
 puts("PASS interest weighting, visibility, team, frontier order and ordinary path planes");
}
static void arrival(void){
 unsigned char p[C1PF_BYTES]={0};
 float target[3]={0},pos[]={32,0,80};
 assert(ActorMapGoalRange(p,pos,target,32)==1);
 pos[2]=80.01f;assert(!ActorMapGoalRange(p,pos,target,32));
 pos[2]=0;pos[0]=32.1f;assert(!ActorMapGoalRange(p,pos,target,32));
 pos[0]=10;
 C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x388,2);
 C1PFSetFloat(p,0x3ac,24);C1PFSetFloat(p,0x3b4,4);
 C1PFSetFloat(p,0x3c4,12);C1PFSetFloat(p,20,24);
 assert(ActorMapGoalRange(p,pos,target,32)==1);
 C1PFSetFloat(p,20,24.01f);assert(!ActorMapGoalRange(p,pos,target,32));
 C1PFSetFloat(p,0x38c,1);assert(ActorMapGoalRange(p,pos,target,32)==1);
 C1PFSetShort(p,0x388,3);assert(ActorMapGoalRange(p,pos,target,32)<0);
 assert(ActorMapGoalYaw(-1,180,0)==1);
 {
  float facing[3]={12,180,181},heading=181;
  assert(ActorMapStopFacing(-1,facing,&heading));
  assert(facing[0]==12&&facing[1]==180&&facing[2]==181&&heading==181);
  assert(!ActorMapStopFacing(NAN,facing,&heading)&&heading==181);
  assert(ActorMapStopFacing(450,facing,&heading)&&heading==90);
  assert(facing[0]==0&&facing[1]==90&&facing[2]==90);
  facing[1]=NAN;
  assert(!ActorMapStopFacing(-1,facing,&heading));
 }
 for(int i=-720;i<=720;i++){
  assert(ActorMapGoalYaw(0,(float)i,45)==(abs(i%360)<=45||abs(i%360)>=315));
  assert(ActorMapGoalYaw(180,(float)i,90)==(abs(i%360)>=90&&abs(i%360)<=270));
 }
 assert(ActorMapGoalYaw(10,55.01f,45)==0);
 assert(ActorMapGoalYaw(10,NAN,45)<0);
 printf("PASS stationary and retained goal ranges, 2882 yaw checks\n");
}
static void target_age(void){
 unsigned char path[C1PF_BYTES]={0};
 uint32_t row[16]={0};
 int checks=0,direct=0;
 int now[]={0,50,299,301,24500,INT32_MAX};
 int dt[]={-800,-1,0,50,299,300,301,501,6000};
 int ages[]={-100,-1,0,50,499,500,501,6000};
 unsigned bits[]={0,1,255,256,0xff000000};
 for(int i=0;i<6;i++)for(int j=0;j<9;j++)for(int k=0;k<8;k++)for(int m=0;m<5;m++){
  int stamp=(int)((unsigned)now[i]-dt[j]);
  C1PFSetWord(path,0x3bc,stamp);
  row[0]=bits[m];row[2]=(unsigned)now[i]-ages[k];
  int visible=ActorMapDirectFacing(now[i],path,row);
  assert(!!visible==((bits[m]&255u)!=0||((int64_t)now[i]-stamp)<=300||ages[k]<=500));
  checks++;
  direct+=!!visible;
 }
 assert(checks==2160&&direct==2040);
 printf("PASS timed target origins %d/%d\n",direct,checks);
}
static void turn_modes(void){
 C1PredictionFacing f={0};
 C1PredictionMotion motion;
 c1ari14Result_t root={{0,1},{0,0,0}};
 float eye[]={1,1,1},enemy[]={1,101,1};
 f.from=eye;f.enemy=enemy;f.now=50;
 f.base[2]=15;f.alternate[2]=30;
 assert(ActorPredictionCompute(&f,4,&root,&motion)&&motion.physics==2);
 assert(motion.desired==90&&motion.base[2]==90&&motion.alternate[2]==30);
 f.useAlternate=1;
 assert(ActorPredictionCompute(&f,4,&root,&motion)&&motion.desired==90);
 assert(motion.alternate[2]==90&&!memcmp(f.base,motion.base,sizeof(f.base)));
 f.enemy=NULL;
 assert(ActorPredictionCompute(&f,4,&root,&motion)&&motion.desired==30);
 assert(!memcmp(f.alternate,motion.alternate,sizeof(f.alternate)));
}

static int degree(float ang){return (int)(ang*65536./360.+.5);}
static void approach(void){
 unsigned char p[C1PF_BYTES]={0};
 float enemy[3]={1,0,0},origin[3]={0};
 C1PFSetShort(p,0x380,3);
 C1PFSetShort(p,0x388,2);
 C1PFSetWord(p,0x3bc,1000);
 C1PFSetFloat(p,0x398,1);
 C1PFSetFloat(p,0x3ac,24);
 C1PFSetFloat(p,0x3c4,64);
 C1PFSetFloat(p,20,40);
 assert(!ActorMapLongApproach(p));
 assert(ActorMapApproachFacing(p,origin,enemy,9000));
 C1PFSetFloat(p,20,40.5f);
 assert(ActorMapLongApproach(p));
 assert(ActorMapApproachFacing(p,origin,enemy,5999));
 assert(!ActorMapApproachFacing(p,origin,enemy,6000));
 {
  const float far[3]={1540,0,0},invalid[3]={0,0,INFINITY};
  assert(ActorMapMovingFacing(p,origin,far,5999)==1);
  assert(!ActorMapMovingFacing(p,origin,far,6000));
  assert(ActorMapMovingFacing(p,origin,invalid,5999)<0);
 }
 C1PFSetFloat(p,0x3d0,6);
 assert(ActorMapApproachFacing(p,origin,enemy,1300));
 C1PFSetFloat(p,0x3d0,6.001f);
 assert(!ActorMapApproachFacing(p,origin,enemy,1300));
 assert(ActorMapApproachFacing(p,origin,enemy,1299));
 C1PFSetFloat(p,0x3ac,72);
 C1PFSetFloat(p,0x3d0,0);
 enemy[0]=-1;
 assert(ActorMapApproachFacing(p,origin,enemy,1499));
 assert(!ActorMapApproachFacing(p,origin,enemy,1500));
 C1PFSetFloat(p,0x3ac,71.999f);
 assert(!ActorMapApproachFacing(p,origin,enemy,1300));
 C1PFSetFloat(p,0x3ac,128);
 C1PFSetShort(p,0x386,1);
 C1PFSetShort(p,0x388,0);
 C1PFSetFloat(p,28,144);
 C1PFSetFloat(p,36,24);
 assert(ActorMapApproachFacing(p,origin,enemy,1300));
 C1PFSetFloat(p,36,24.125f);
 assert(!ActorMapApproachFacing(p,origin,enemy,1300));
 puts("PASS route age, partial distance, enemy projection and height bounds");
}
static void combat_path(void){
 C1AG14Input in={0};
 C1AG14Result out={0};
 unsigned char path[C1PF_BYTES]={0};
 int i,j,n=0;
 uint32_t times[]={250,35050,INT32_MAX-50};
 for(i=0;i<3;i++)for(j=-400;j<=400;j++){
  in.now=times[i];
  for(int k=0;k<=2;k++){
   uint32_t until=times[i]+j;
   in.classified=k;
   C1PFSetWord(path,0x3d4,until);
   assert(ActorMapCombatGait(path,&in,&out,215)==(k!=1));
   if(k==1)continue;
   assert(out.cell0120==4&&out.category==1&&!out.cell0269);
   assert(out.action==(until&&j<200?C1AG14_STOP:k?C1AG14_WALK:C1AG14_RUN));
   ++n;
  }
 }
 in.nonzero11d0=1;
 for(int k=0;k<=2;k+=2){
  in.classified=k;
  for(int x=-17;x<=17;x++)for(int y=-17;y<=17;y++){
   in.velocity[0]=x/16.f;in.velocity[1]=y/16.f;
   for(int j=0;j<3;j++){
    assert(ActorMapCombatGait(path,&in,&out,j==0?100:j==1?211:215));
    assert(out.category==7&&out.cell0120==4&&!out.cell0269);
    assert(out.action==(x*x+y*y>=256?C1AG14_WALK:C1AG14_STOP));
   }
  }
  in.velocity[1]=NAN;assert(!ActorMapCombatGait(path,&in,&out,215));in.velocity[1]=0;
 }
 puts("PASS 7350 contact gaits for both movement decisions after the Sentient scan");
 in.nonzero11d0=0;
 in.inRange=1;assert(!ActorMapCombatGait(path,&in,&out,215));
 assert(ActorMapCombatGait(path,&in,&out,211)&&out.category==1&&out.action==C1AG14_WALK);
 in.inRange=0;
 in.stationaryComplete=1;assert(!ActorMapCombatGait(path,&in,&out,215));
 in.classified=1;
 assert(ActorMapCombatGait(path,&in,&out,215)&&out.category==7&&out.cell0120==4&&
        out.action==C1AG14_STOP&&!out.cell0269);
 in.nonzero11d0=1;
 for(int x=-17;x<=17;x++)for(int y=-17;y<=17;y++){
  in.velocity[0]=x/16.f;in.velocity[1]=y/16.f;
  for(int j=0;j<3;j++){
   assert(ActorMapCombatGait(path,&in,&out,j==0?100:j==1?211:215));
   assert(out.category==7&&out.cell0120==4&&!out.cell0269);
   assert(out.action==(x*x+y*y>=256?C1AG14_WALK:C1AG14_STOP));
  }
 }
 in.velocity[1]=NAN;assert(!ActorMapCombatGait(path,&in,&out,215));in.velocity[1]=0;
 in.nonzero11d0=2;assert(!ActorMapCombatGait(path,&in,&out,215));
 in.nonzero11d0=0;
 in.inRange=1;assert(!ActorMapCombatGait(path,&in,&out,215));
 assert(ActorMapCombatGait(path,&in,&out,211)&&out.category==7&&out.action==C1AG14_STOP);
 printf("PASS combat deadline decisions %d\n",n);
}
/* Heading, VM mode and root displacements on approach, first Think
 * and the following Think. The body can still be turning toward the
 * selected direction. Input comes from a 50 ms isolated GAME visit. */
static void traverse_turns(void){
 static const float angle[]={0,1,16,47.915f,90,117.75f,180,270,315,359,360};
 FILE*f=fopen("turns.bin","wb");assert(f);
 for(int i=0;i<11;i++)for(int mode=1;mode<=3;mode++)for(int alt=0;alt<=2;alt+=2){
  C1PredictionFacing face={0};
  c1ari14Result_t root={{0,1},{2,1,3}};
  assert(ActorQuantizeAngle(angle[i],&face.base[2])&&ActorQuantizeAngle(16,&face.body));
  face.base[1]=face.base[2];face.look[1]=16;
  for(int tick=0;tick<3;tick++){
   C1PredictionMotion m={0};
   face.now=24800+50*tick;
   if(!tick){
    m.category=1;memcpy(m.base,face.base,12);m.desired=alt?32:face.base[2];
    assert(C1ABT14_Apply(face.body,m.desired,0,0,0,face.now,&m.body));
   }else{
    int cat=ActorMapTraverseCategory(tick==1?2:mode);
    assert(ActorPredictionCompute(&face,cat,&root,&m));
    assert(m.physics==(cat==5?3:cat==6?4:2));
   }
   unsigned item[]={1,tick?0:alt,m.category,tick!=0};
   float vector[]={m.base[2],m.desired,m.body.yaw,m.world[0],m.world[1],m.world[2]};
   assert(fwrite(item,4,4,f)==4&&fwrite(vector,4,6,f)==6);
   face.body=m.body.yaw;
  }
 }
 assert(!fclose(f));
}
int main(void){
 traverse_turns();
 combat_path();approach();interest();
 float a[]={-2,0,350},b[]={2,0,0},p[]={0,3,-90},q[]={0,-3,850};
 float keep[]={30,42,42},from[]={0,0,0},to[]={0,1,1};
 int count=0;
 turn_modes();target_age();arrival();
 for(int y=-100;y<=100;y++)for(int x=-100;x<=100;x++){
  p[0]=q[0]=(float)x;p[1]=(float)y;q[1]=(float)-y;
  int cross=(x>-2&&x<2&&y!=0);
  assert(ActorMoveCross(a,b,p,q)==cross&&ActorMoveCross(q,p,b,a)==cross);
  count++;
 }
 assert(ActorVisibleAngles(from,to,0,keep));
 assert(degree(keep[1])==16384&&keep[2]==keep[1]&&degree(keep[0])==57344);
 to[1]=.9f;
 assert(ActorVisibleAngles(from,to,90,keep)&&degree(keep[1])==16384);
 to[1]=-2;to[2]=0;
 assert(ActorVisibleAngles(from,to,90,keep)&&keep[1]==0&&keep[0]==0);
 to[0]=NAN;
 assert(!ActorVisibleAngles(from,to,0,keep)&&keep[1]==0&&keep[0]==0);
 printf("PASS crossings=%d facing, clipping, horizontal cutoff and finite output\n",count);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    code = CHECK
    host = GAME / "gsc_host"
    def function(name, prefix):
        body = (host / name).read_text(encoding="utf-8")
        start = body.index("static " + prefix + "(")
        return body[start:body.index("\n}", start) + 2]
    movement = (host / "g_cod1_actor_locomotion_resources.inc").read_text(encoding="utf-8")
    a = movement.index("typedef struct {", movement.index('#include "../bg_cod1_actor_body_turn14.h"'))
    b = movement.index("/* The prediction class", a)
    step = (ROOT / "src/game/gsc_host/g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
    cost = step[step.index("static double ActorInterestCost("):step.index("static int ActorInterestTarget(")]
    index = step.index("static int ActorMapDirectFacing(")
    function_for_path = step[index:step.index("static int ActorInterestPoint(", index)]
    route = (ROOT / "src/game/gsc_host/g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    start = route.index("static int ActorMapCombatGait(")
    gait = route[start:route.index("\n}", start) + 2]
    code = CHECK.replace("/* pure functions */", "\n".join((
        function("g_cod1_actor_registry.inc", "int ActorQuantizeAngle"),
        function("g_cod1_actor_locomotion_select.inc", "int ActorMapTraverseCategory"),
        movement[a:b],
        function_for_path, gait, cost,
        function("g_cod1_actor_may_move.inc", "double ActorMoveSide"),
        function("g_cod1_actor_may_move.inc", "int ActorMoveCross"))))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)
        turns = (path / "turns.bin").read_bytes()
        assert len(turns) == 198 * 40
        digest = hashlib.sha256(turns).hexdigest()
        assert digest == "a13d0032298eab9eac5f343ac2d6e9ef40c889fd44bcc9da169796ba38fde24e", digest
        print("PASS 198 GAME traversal frames, root offsets, gravity modes and independent body turns")


if __name__ == "__main__":
    main()
