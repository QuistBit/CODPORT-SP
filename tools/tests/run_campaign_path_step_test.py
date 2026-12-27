"""Deterministic x86 path displacements with independent XAnim samples."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include "bg_cod1_actor_path_step14.h"
#include "g_cod1_actor_traverse_core.h"

static void straight(unsigned char*p,int d,float length,float dz){
 memset(p,0,C1PF_BYTES);
 C1PFSetShort(p,0x380,1);C1PFSetShort(p,0x382,1);
 C1PFSetFloat(p,0x3b0,64);
 C1PFSetFloat(p,0x3c8+4*(d&1),d>=2?-length:length);C1PFSetFloat(p,0x3d0,dz);
}
typedef struct {int mask,query,probe,blocked,fail;} Floor;
static int floorTrace(void*ctx,int cap,const float*a,const float*b,const float*lo,
 const float*hi,int pass,uint32_t mask,c1mmp14Trace_t*t){
 Floor*f=ctx;
 assert(cap==1&&pass==2047&&mask==(unsigned)f->mask);
 assert(lo[0]==-15&&lo[1]==-15&&lo[2]==18&&hi[0]==15&&hi[1]==15&&hi[2]==72);
 if(++f->query==f->fail)return 0;
 memset(t,0,sizeof(*t));t->fraction=1;memcpy(t->end,b,12);
 if(a[2]!=b[2]){
  assert(a[2]-b[2]==72);t->fraction=.25f;t->normal[2]=1;t->end[2]=a[2]-18;
 }else if(f->blocked){t->fraction=0;memcpy(t->end,a,12);}
 return 1;
}
static int targetOnly(void*ctx,const float*a,const float*b,const float*lo,const float*hi,int target,int*hit){
 Floor*f=ctx;
 assert(target==81&&lo[0]==-15&&hi[2]==72);
 f->probe++;*hit=f->blocked;return f->fail!=3;
}
static void previousPlane(void){
 int count=0,rejected=0;
 for(int tail=0;tail<3;tail++)for(int cursor=-1;cursor<=2;cursor++)
 for(int skip=0;skip<2;skip++)for(int blocked=0;blocked<2;blocked++)
 for(int fail=0;fail<4;fail++){
  int slot=tail==1?81:tail==2?0:2047,actor=cursor&&tail==1;
  unsigned char p[C1PF_BYTES]={0},saved[C1PF_BYTES];
  float origin[3]={0},root[3]={8,0,0};
  C1PathHeading h={0};
  C1PathStep next,before;
  Floor f={cursor&&tail==2?0x2820011:0x820011,0,0,blocked,fail};
  C1PathStepTrace t={skip,tail?tail==1:-1,floorTrace,targetOnly,&f};
  for(int i=0;i<2;++i){
   C1PFSetFloat(p,28*i,320.f-160*i);C1PFSetFloat(p,28*i+12,1);C1PFSetFloat(p,28*i+20,160);
  }
  C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x384,cursor);
  C1PFSetShort(p,0x388,1);C1PFSetShort(p,0x38a,slot);
  C1PFSetFloat(p,0x38c,320);C1PFSetFloat(p,0x398,1);C1PFSetFloat(p,0x3a4,1);
  C1PFSetFloat(p,0x3ac,140);C1PFSetFloat(p,0x3b0,400);C1PFSetFloat(p,0x3c4,160);
  C1PFSetFloat(p,0x3b4,20);memcpy(saved,p,sizeof(p));
  memset(&next,0x55,sizeof(next));before=next;
  int ok=C1PathStepPrepare(&next,p,&h,origin,root,t);
  assert(!memcmp(saved,p,sizeof(p))&&!h.next);
  assert(f.probe==(!skip&&actor));
  if(!skip&&((actor&&fail==3)||(!(blocked&&actor)&&fail>0&&fail<3&&f.query>=fail))){
   assert(!ok&&!memcmp(&before,&next,sizeof(next)));rejected++;continue;
  }
  assert(ok&&next.step==8&&next.history.next==1);
  assert((!f.query)==(skip||(blocked&&actor)));
  assert(!!(C1PFWord(next.path,0x3b8)&2)==(!skip&&!blocked));
  count++;
 }
 printf("PASS previous plane: %d updates and %d refused providers, negative cursor, actor probe and player mask\n",count,rejected);
}
static void approach(unsigned char*p,float length){
 memset(p,0,C1PF_BYTES);
 C1PFSetShort(p,0x380,2);C1PFSetShort(p,0x382,2);C1PFSetShort(p,0x38a,2047);
 C1PFSetFloat(p,4,length);C1PFSetFloat(p,16,1);C1PFSetFloat(p,20,160);
 C1PFSetFloat(p,32,length-160);C1PFSetFloat(p,0x390,length);
 C1PFSetFloat(p,0x39c,1);C1PFSetFloat(p,0x3a8,1);C1PFSetFloat(p,0x3ac,1);
 C1PFSetFloat(p,0x3b0,64);C1PFSetFloat(p,0x3c4,160);C1PFSetFloat(p,0x3cc,length-160);
}
static void boundaries(void){
 static const struct {float x,y;unsigned packed;} cases[]={
  {1,0,0},{1,1,8192},{0,1,16384},{-1,1,24576},{-1,0,32768},
  {-1,-1,40960},{0,-1,49152},{1,-1,57344},
  {.470973909f,.882147133f,11269},{-.999703526f,.0243495386f,32514},
  {-.44506678f,.895497382f,21194},{-.999837577f,.0180232991f,32580},
  {-.681022346f,-.732262611f,41338}
 };
 unsigned char path[C1PF_BYTES];
 float position[3]={0},root[3]={.2f,0,0};
 const C1PathStepTrace clear={1,-1};
 approach(path,0);
 for(unsigned i=0;i<sizeof(cases)/sizeof(*cases);i++){
  C1PathStep next;
  C1PathHeading h={0};
  h.direction[9][0]=cases[i].x;h.direction[9][1]=cases[i].y;
  assert(C1PathStepPrepare(&next,path,&h,position,root,clear)&&!next.retainFacing);
  assert(next.heading==cases[i].packed*(360.f/65536));
 }
 printf("PASS turn angles: 8 compass points and 5 short-angle boundaries\n");
}
static void arriving(void){
 const C1PathStepTrace clear={1,-1};
 unsigned char path[C1PF_BYTES];
 float position[3]={0},root[3]={-.000026f,.2f,0},base[3];
 C1PathHeading h={0};
 C1PathStep next;
 approach(path,0);
 /* Stand on the end point for more than two full history wraps.
  * The last nonzero sample is overwritten on the tenth tick. */
 h.direction[9][1]=1;
 for(unsigned i=1;i<=23;i++){
  assert(C1PathStepPrepare(&next,path,&h,position,root,clear));
  assert(C1PFShort(next.path,0x380)==2&&C1PFFloat(next.path,0x3ac)==0);
  assert(!next.delta[0]&&!next.delta[1]&&!next.delta[2]);
  assert(next.retainFacing==(i>=10)&&next.history.next==i%10);
  C1PathStepFacing(&next,3,33,72,base);
  if(i>=10){assert(base[0]==3&&base[1]==33&&base[2]==72);}
  else{assert(!base[0]&&base[1]==90&&base[2]==90);}
  h=next.history;memcpy(path,next.path,sizeof(path));
 }
 for(int lower=0;lower<2;lower++)for(int i=0;i<3;i++){
  float length=i==0?1:i==1?59.9998f:60;
  straight(path,1,length,70);
  C1PFSetShort(path,0x380,lower+1);C1PFSetShort(path,0x382,2);C1PFSetShort(path,0x386,lower);
  assert(C1PathStepPrepare(&next,path,&h,position,root,clear));
  assert(next.retainFacing==(i<2)&&next.history.direction[h.next][1]==1);
  C1PathStepFacing(&next,3,33,72,base);
  assert(base[0]==(i<2?3:0)&&base[1]==(i<2?33:90)&&base[2]==(i<2?72:90));
 }
 approach(path,1);
 assert(C1PathStepPrepare(&next,path,&h,position,root,clear));
 assert(!next.retainFacing&&next.heading==90);
 approach(path,100);memset(&h,0,sizeof(h));
 h.direction[9][1]=-.55555556f;h.direction[8][1]=-.5625f;
 assert(C1PathStepPrepare(&next,path,&h,position,root,clear)&&next.retainFacing);
 assert(next.history.direction[0][1]==1&&next.history.direction[8][1]==-.5f&&next.history.direction[9][1]==-.5f);
 h.direction[8][0]=.0001f;
 assert(C1PathStepPrepare(&next,path,&h,position,root,clear)&&!next.retainFacing&&next.heading==0);
 printf("PASS facing at arrival: 23 stationary steps, 7 final/active distances, 2 opposing histories\n");
}
/* Fixed input stream evaluated separately against the GAME 55840
 * motion selector. The checks include all three destination words. */
static void motionStream(int category,unsigned expected,unsigned turns){
 C1PathStep plan={0},before;
 uint32_t seed=0x6da333u,sig=0;
 unsigned i,d,n=0;
 C1PFSetShort(plan.path,0x380,3);
 C1PFSetFloat(plan.path,0x3ac,157.f);
 for(i=0;i<4096;i++){
  float alternate[3]={19,51,(float)((i*97)%360)},base[3],desired;
  for(d=0;d<20;d++){
   seed=seed*1664525u+1013904223u;
   plan.history.direction[d>>1][d&1]=((int)(seed>>8)-8388608)/8388608.f;
  }
  plan.history.next=i%10;
  if(category==1)assert(C1PathReadHeading(&plan.history,plan.path,1,87,&plan.heading,&plan.retainFacing));
  before=plan;
  assert(C1PathMotionFacing(&plan,category,2,73,95,alternate,base,&desired));
  assert(base[0]==2&&base[1]==73&&base[2]==95&&desired==alternate[2]);
  assert(!memcmp(&plan,&before,sizeof(plan)));
  n+=alternate[0]==0;
  for(d=0;d<3;d++){
   uint32_t bits;memcpy(&bits,alternate+d,4);sig=sig*31u+bits;
  }
 }
 if(n!=turns||sig!=expected)fprintf(stderr,"motion category=%d changes=%u signature=%08x\n",category,n,sig);
 assert(n==turns&&sig==expected);
}
static void faceMotion(void){
 C1PathStep plan={0};
 C1PathHeading*h=&plan.history;
 float a[3]={19,51,87},base[3],desired;
 int i;
 C1PFSetShort(plan.path,0x380,3);C1PFSetFloat(plan.path,0x3ac,59.999f);
 h->direction[0][1]=1;
 for(i=0;i<4;i++){
  C1PFSetWord(plan.path,0x3b8,(unsigned)i);
  assert(C1PathReadHeading(h,plan.path,1,0,&plan.heading,&plan.retainFacing));
  assert(plan.retainFacing==(i&1));
  a[0]=19;a[1]=51;a[2]=87;
  assert(C1PathMotionFacing(&plan,1,2,73,95,a,base,&desired));
  assert(desired==((i&1)?87:90)&&a[0]==((i&1)?19:0)&&a[1]==((i&1)?51:90));
 }
 C1PFSetFloat(plan.path,0x3ac,60);
 assert(C1PathReadHeading(h,plan.path,1,0,&plan.heading,&plan.retainFacing));
 assert(!plan.retainFacing&&plan.heading==90);
 for(i=2;i<=8;i++){
  assert(C1PathHeldHeading(h,plan.path,i,a));
  assert(a[0]==19&&a[1]==51&&a[2]==87);
 }
 C1PFSetShort(plan.path,0x380,0);a[2]=0;
 assert(C1PathHeldHeading(h,plan.path,7,a)&&a[2]==0);
 C1PFSetShort(plan.path,0x380,3);
 h->direction[0][0]=.9f;h->direction[0][1]=.43588994f;
 assert(C1PathHeldHeading(h,plan.path,7,a)&&a[0]==19&&a[1]==51&&a[2]==0);
 h->direction[0][0]=0;h->direction[0][1]=1;
 assert(C1PathHeldHeading(h,plan.path,7,a)&&!a[0]&&a[1]==90&&a[2]==90);
 h->direction[0][0]=1e-8f;h->direction[1][1]=-1;h->direction[2][1]=1e-8f;
 assert(C1PathReadHeading(h,plan.path,1,0,&plan.heading,&plan.retainFacing));
 assert(!plan.retainFacing&&plan.heading==45);
 h->direction[2][1]=NAN;
 assert(!C1PathHeldHeading(h,plan.path,7,a)&&a[1]==90);
 h->next=10;
 assert(!C1PathReadHeading(h,plan.path,1,0,&plan.heading,&plan.retainFacing));
 assert(!C1PathMotionFacing(&plan,3,2,73,95,a,base,&desired));
 motionStream(1,0x722a0a80u,4096);motionStream(7,0x9943e400u,3497);
 puts("PASS face motion: 8192 headings, ring order, distance 60, dot .9, retained triples and no second visit");
}
/* GAME approach from a seven-point path. The physical node supplies
 * label 3 in these vectors. A non-arrival leaves the normal delta. */
static void traverseArrival(void){
 static const int flags[]={1,16,64,81},lower[]={1,5,6};
 static const float points[][2]={{0,0},{.001f,0},{.0009999999f,0},{.0007f,.0007f},
  {.0008f,.0008f},{.0006f,.0008f},{.0006001f,.0008f},{-.0005f,-.00075f},
  {.0006f,.0007999999f},{0,-.00099999993f}};
 const float pos[]={0,0,7.239200592041016f};
 FILE*f=fopen("arrivals.bin","wb");
 int total=0,push=0;
 assert(f);
 for(int i=0;i<3;i++)for(int j=0;j<4;j++)for(int z=0;z<2;z++)for(int k=0;k<10;k++){
  unsigned char p[C1PF_BYTES]={0},saved[C1PF_BYTES];
  cod1ActorCriticalState_t state={0};
  float delta[3]={0};
  const int l=lower[i];
  state.stack[0]=4;state.native_cell02a4=1;
  C1PFSetShort(p,0x380,7);C1PFSetShort(p,0x382,7);C1PFSetShort(p,0x386,l);
  C1PFSetWord(p,0x3b8,flags[j]);C1PFSetFloat(p,0x3ac,80);
  C1PFSetFloat(p,28*l,points[k][0]);C1PFSetFloat(p,28*l+4,points[k][1]);
  C1PFSetFloat(p,28*l+8,z?-33.f:pos[2]+4);memcpy(saved,p,sizeof(saved));
  int at=C1PathTraverseArrival(p,pos,delta);
  assert(!memcmp(saved,p,sizeof(p)));
  if(at){
   assert(at==l&&C1TraversePush(&state)==1&&state.top==1&&state.stack[1]==11);
   ++push;
  }
  int event[]={at?3:0,state.commands[0].operation,state.commands[0].state,state.command_count};
  assert(fwrite(delta,1,sizeof(delta),f)==sizeof(delta)&&fwrite(event,1,sizeof(event),f)==sizeof(event));
  ++total;
 }
 assert(!fclose(f)&&total==240&&push==72);
 {
  C1PathStep next;
  C1PathHeading h={0};
  unsigned char p[C1PF_BYTES]={0};
  const C1PathStepTrace clear={1,-1};
  const float zero[3]={0},begin[]={.0006f,.00079999998f,29};
  C1PFSetShort(p,0x380,2);C1PFSetShort(p,0x382,2);C1PFSetShort(p,0x386,1);
  C1PFSetFloat(p,0x3b0,64);memcpy(p+28,begin,12);memcpy(p+0x3c8,begin,12);
  assert(C1PathStepPrepare(&next,p,&h,pos,zero,clear)&&!next.traverse);
  C1PFSetFloat(p,28,.00059999997f);
  assert(C1PathStepPrepare(&next,p,&h,pos,zero,clear)&&next.traverse==1);
  assert(next.delta[0]==C1PFFloat(p,28)&&next.delta[1]==begin[1]&&next.delta[2]==29.f-pos[2]);
  C1PFSetShort(p,0x386,0);memset(p,0,28);
  assert(!C1PathTraverseArrival(p,pos,next.delta));
 }
}
int main(void){
 traverseArrival();
 faceMotion();
 previousPlane();
 arriving();
 boundaries();
 static const float strides[7][3]={{0,0,0},{.5f,0,.25f},{0,1.5f,0},{3,4,0},{4,-3,8},{10,0,0},{0,-300,0}};
 static const float lengths[7]={0,.5f,1.5f,5,5,10,300};
 unsigned char path[C1PF_BYTES],saved[C1PF_BYTES];
 float position[3]={0},root[3]={3,4,1};
 int d,i,j,k,cases=0,invalid=0;
 C1PathStep next,before;
 const C1PathStepTrace clear={1,-1};
 C1PathHeading h={0},old;
 for(d=0;d<4;d++)for(i=0;i<7;i++)for(j=1;j<=4;j++){
  const float distance=(float)(j*j),sign=d>=2?-1.f:1.f;
  const float travel=lengths[i]<distance?lengths[i]:distance;
  straight(path,d,distance,distance*.25f);memcpy(saved,path,sizeof(saved));
  memset(&h,0,sizeof(h));
  for(k=0;k<23;k++){
   float diff;
   old=h;
   assert(C1PathStepPrepare(&next,path,&h,position,strides[i],clear));
   assert(!memcmp(saved,path,sizeof(path))&&!memcmp(&h,&old,sizeof(h)));
   assert(next.step==lengths[i]&&next.history.next==(unsigned)((k+1)%10));
   assert(next.delta[d&1]==sign*travel&&next.delta[(d&1)^1]==0&&next.delta[2]==travel*.25f);
   assert(next.history.direction[k%10][d&1]==sign);
   if(k>0)assert(fabsf(next.history.direction[(k+9)%10][d&1]-.9f*sign)<1e-6f);
   diff=fabsf(next.heading-90*d);
   assert(diff<.006f||diff>359.994f);
   h=next.history;++cases;
  }
 }
 straight(path,0,64,0);memset(&h,0,sizeof(h));
 for(i=0;i<10;i++){
  assert(C1PathStepPrepare(&next,path,&h,position,root,clear));h=next.history;
 }
 straight(path,1,64,0);
 for(i=0;i<10;i++){
  float last=i?next.heading:0;
  assert(C1PathStepPrepare(&next,path,&h,position,root,clear));
  assert(next.heading>last&&next.heading<=90.006f);h=next.history;++cases;
 }
 assert(next.heading>89.994f);
 before=next;
#define REJECT(test) do { assert(!(test));assert(!memcmp(&next,&before,sizeof(next)));++invalid; } while(0)
 h.next=10;REJECT(C1PathStepPrepare(&next,path,&h,position,root,clear));h.next=0;
 h.direction[3][0]=INFINITY;REJECT(C1PathStepPrepare(&next,path,&h,position,root,clear));h.direction[3][0]=0;
 root[0]=NAN;REJECT(C1PathStepPrepare(&next,path,&h,position,root,clear));root[0]=3;
 REJECT(C1PathStepPrepare(&next,next.path,&h,position,root,clear));
 REJECT(C1PathStepPrepare(&next,path,&next.history,position,root,clear));
 REJECT(C1PathStepPrepare(&next,path,&h,next.delta,root,clear));
 REJECT(C1PathStepPrepare(&next,path,&h,position,next.delta,clear));
 REJECT(C1PathStepPrepare(&next,NULL,&h,position,root,clear));
 C1PFSetShort(path,0x380,0);REJECT(C1PathStepPrepare(&next,path,&h,position,root,clear));
 C1PFSetShort(path,0x380,2);C1PFSetShort(path,0x382,8);C1PFSetWord(path,0x3b8,4);
 REJECT(C1PathStepPrepare(&next,path,&h,position,root,clear));
 printf("PASS path step=%d atomic rejection=%d\n",cases,invalid);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        # Resolve nested path headers in the same order as --campaign.
        for folder in (ROOT / "src/game", ROOT / "tools/source-revisions/campaign/src/game"):
            for header in folder.glob("bg_cod1_*.h"):
                (path / header.name).write_bytes(header.read_bytes())
        (path / "step.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), *flags, "step.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "step.exe"], cwd=path, check=True)
        data = (path / "arrivals.bin").read_bytes()
        assert len(data) == 240 * 28
        assert hashlib.sha256(data).hexdigest() == "c22b6cf2c053256409132f8e7faa1b0838e37b197247959c1e346237cfa9ca55"
        print("PASS 240 GAME approaches, 72 queued traversals and exact three-axis offsets")


if __name__ == "__main__":
    main()
