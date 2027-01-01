"""GAME 53500 allied and opposing client, projection across one segment and a bend."""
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
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#include "bg_cod1_actor_detour14.h"
static int check(int count,int flags,float x,float y,float nx,float ny,float look,int team,int tail){
 C1AF14Frame v={0},before;
 C1AF14Stage step={0};
 unsigned char path[C1PF_BYTES]={0},old[C1PF_BYTES];
 for(unsigned i=0;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
 v.members[0].kind=C1AF14_ACTOR;v.members[0].slot=178;v.members[0].team=1;
 v.members[1].kind=C1AF14_OTHER;v.members[1].team=team;v.members[1].trBase[0]=x;v.members[1].trBase[1]=y;
 v.now=37500;v.empty778=1;v.mask=0x2000000;v.interval=240;v.category=4;v.delta[0]=10;
 C1PFSetShort(path,0x380,count);C1PFSetShort(path,0x382,7);
 C1PFSetShort(path,0x38a,tail);C1PFSetFloat(path,0x398,1);
 C1PFSetFloat(path,0x3a4,nx);C1PFSetFloat(path,0x3a8,ny);
 C1PFSetFloat(path,0x3ac,98);C1PFSetFloat(path,0x3b0,look);
 path[0x3b8]=(unsigned char)flags;
 before=v;memcpy(old,path,sizeof(old));
 assert(C1AF14Scan(path,&v,&step));
 assert(!memcmp(&before,&v,sizeof(v))&&!memcmp(old,path,sizeof(old)));
 if(step.classified<0)assert(step.nearKind==C1AF14_OTHER&&step.nearIndex==1);
 else if(tail==0)assert(step.classified==1&&step.store6fe&&step.tail==2047&&
                       !step.nearKind&&step.nearIndex==C1AF14_ROWS&&C1AF14KeepsPath(&v,&step));
 else assert(!step.classified&&!step.nearKind&&step.nearIndex==C1AF14_ROWS);
 return C1AF14Resolve(path,&v,&step);
}
static void detached(void){
 C1AF14Frame v={0};
 C1AF14Stage step={0};
 unsigned char path[C1PF_BYTES]={0};
 for(int i=0;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
 v.members[0].kind=C1AF14_ACTOR;v.members[0].slot=5;
 v.members[1].kind=C1AF14_ACTOR;v.members[1].slot=14;v.members[1].team=4;
 v.now=37500;v.empty778=1;v.mask=0x2000000;v.interval=30;v.category=2;v.delta[0]=10;
 C1PFSetShort(path,0x380,4);C1PFSetShort(path,0x382,7);
 C1PFSetShort(path,0x38a,2047);C1PFSetFloat(path,0x398,1);
 C1PFSetFloat(path,0x3a4,1);C1PFSetFloat(path,0x3ac,98);C1PFSetFloat(path,0x3b0,30);
 for(int i=0;i<4;i++){
  v.members[0].team=i;
  v.members[1].trBase[0]=90;
  assert(C1AF14Scan(path,&v,&step)&&step.classified==-1&&step.nearIndex==1);
  assert(!C1AF14Resolve(path,&v,&step));
  v.members[1].trBase[0]=512;
  assert(C1AF14Resolve(path,&v,&step)&&step.classified==0);
 }
 v.members[0].team=4;assert(!C1AF14Scan(path,&v,&step));
 v.members[0].team=1;v.members[1].team=5;assert(!C1AF14Scan(path,&v,&step));
 v.members[1].team=4;v.members[1].kind=C1AF14_OTHER;assert(!C1AF14Scan(path,&v,&step));
}
/* The opposed-motion decision is made during the first pass, before
 * assigning a detour peer. Reproduce the 4096-case reference grid. */
static void oncoming(void){
 static const float speed[][2]={{-.05f,0},{-.0499f,0},{-3.1f,-4.117f},{-.001f,8},
                                 {.01f,-.05f},{0,4},{-.04f,.03f},{-.04f,.031f}};
 static const float distance[]={33.45f,45,85,96};
 static const int categories[]={1,2,4,7},tails[]={536,532,2047,0};
 unsigned char path[C1PF_BYTES]={0},old[C1PF_BYTES];
 C1AF14Frame v={0},before;
 C1AF14Member *r=v.members+1;
 C1AF14Stage step,saved;
 int i,kept=0,passed=0;
 for(i=0;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
 v.members[0].kind=C1AF14_ACTOR;v.members[0].team=1;
 r->kind=C1AF14_ACTOR;r->slot=536;r->team=1;r->hit=2047;r->motionKnown=r->goalKnown=1;
 v.now=37500;v.empty778=1;v.mask=0x2820011;v.interval=96;v.delta[0]=4;v.velocity[0]=80;
 C1PFSetShort(path,0x380,5);C1PFSetShort(path,0x382,5);
 C1PFSetFloat(path,0x398,1);C1PFSetFloat(path,0x3a4,1);C1PFSetFloat(path,0x3b0,.001f);
 C1PFSetWord(path,0x3b8,16);
 for(i=0;i<4096;i++){
  const int j=(i/2)%4,k=(i/256)%8;
  const int expect=((i/64)&1)&&j!=3&&(k==0||k==2||k==3||k==7);
  int actual;
  v.members[0].slot=i&1?537:535;v.category=categories[(i/8)%4];
  v.deadline=(i/32)&1?38300:0;v.inRange=(i/64)&1;
  r->inRange=(i/128)&1;r->trBase[0]=distance[j];
  r->delta[0]=speed[k][0];r->delta[1]=speed[k][1];
  C1PFSetShort(path,0x38a,tails[j]);C1PFSetFloat(path,0x3ac,i<2048?4.897f:92.4f);
  memcpy(old,path,sizeof(old));before=v;
  assert(C1AF14Scan(path,&v,&step));
  actual=step.classified==1&&step.store770&&step.timeout==38000&&!step.retire&&!step.pairedStop;
  assert(!memcmp(old,path,sizeof(old))&&!memcmp(&before,&v,sizeof(v)));
  assert(actual==expect&&step.opposing==expect);
  if(!expect){passed++;continue;}
  assert(step.tail==tails[j]&&step.deadline==v.deadline&&!step.store6fe&&!step.store774);
  assert(!step.nearKind&&step.nearIndex==C1AF14_ROWS&&C1AF14KeepsPath(&v,&step));
  saved=step;step.timeout--;assert(!C1AF14KeepsPath(&v,&step));
  step=saved;step.store774=1;assert(!C1AF14KeepsPath(&v,&step));
  step=saved;step.opposing=0;assert(!C1AF14KeepsPath(&v,&step));
  kept++;
 }
 assert(kept==768&&passed==3328);
 r->trBase[0]=33;v.now=INT32_MAX-499;
 memset(&step,0x5a,sizeof(step));saved=step;
 assert(!C1AF14Scan(path,&v,&step)&&!memcmp(&step,&saved,sizeof(step)));
 v.now--;assert(C1AF14Scan(path,&v,&step)&&step.opposing&&step.timeout==INT32_MAX);
 v.now=37500;r->category=7;r->link=(C1AF14Link){2,1};
 assert(C1AF14Scan(path,&v,&step)&&!step.opposing&&step.classified==-1);
 printf("PASS oncoming waits=%d other=%d retained deadline, tail, timeout and overflow\n",kept,passed);
}
/* 53500 resolves +778 before deciding that two Actors are moving in
 * opposite directions. A follower can still owe a wait to a third
 * Actor when its own timer reaches the current frame. */
static void opposingRelay(void){
 static const int ends[]={37450,37451,37500,37501,37550};
 static const int actions[]={100,211,214,215,500},tails[]={534,536,2047};
 static const float d[]={33.45f,45,85};
 unsigned char path[C1PF_BYTES]={0},old[C1PF_BYTES];
 C1AF14Frame v={0},before;
 C1AF14Member *r=v.members+1,*root=v.members+2;
 C1AF14Stage step,saved;
 int held=0,expired=0;
 FILE*rows=NULL;
 assert(!fopen_s(&rows,"opposing-relay.bin","wb")&&rows);
 for(int i=0;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
 v.members[0].kind=C1AF14_ACTOR;v.members[0].slot=537;v.members[0].team=1;
 r->kind=C1AF14_ACTOR;r->slot=536;r->team=1;r->hit=2047;r->motionKnown=r->goalKnown=1;
 root->kind=C1AF14_ACTOR;root->slot=534;root->team=1;root->category=7;
 root->trBase[0]=-400;root->trBase[2]=114;
 v.members[0].link=root->link=(C1AF14Link){3,2};
 v.now=v.timeout=37500;v.mask=0x2820011;v.interval=96;v.delta[0]=4;v.velocity[0]=80;
 C1PFSetShort(path,0x380,5);C1PFSetShort(path,0x382,5);
 C1PFSetFloat(path,0x398,1);C1PFSetFloat(path,0x3a4,1);
 C1PFSetFloat(path,0x3ac,5.95f);C1PFSetFloat(path,0x3b0,.001f);
 C1PFSetWord(path,0x3b8,16);
 for(int category=1;category<=7;category+=6)for(int due=37500;due<=37550;due+=50)
 for(int t=0;t<5;t++)for(int j=0;j<5;j++)for(int k=0;k<3;k++)
 for(int later=0;later<2;later++)for(int i=0;i<3;i++)for(int fast=0;fast<2;fast++){
  v.category=category;root->scheduled=due;root->until=ends[t];
  v.members[0].action=actions[j];v.deadline=later?38300:37400;
  r->trBase[0]=d[i];r->delta[0]=fast?-3.1f:-.05f;
  C1PFSetShort(path,0x38a,tails[k]);memcpy(old,path,sizeof(old));before=v;
  assert(C1AF14Scan(path,&v,&step)&&!memcmp(path,old,sizeof(old))&&!memcmp(&before,&v,sizeof(v)));
  if(v.now>=root->until+(v.now>=due?50:0)){
   assert(!step.opposing&&!step.links[0].driver&&!step.links[0].blocker);
   expired++;continue;
  }
  assert(!v.inRange&&step.opposing&&C1AF14KeepsPath(&v,&step));
  int data[]={step.classified,C1PFShort(path,0x380),step.tail,step.timeout,step.deadline,
    step.links[0].driver==3,step.links[0].blocker==2};
  assert(fwrite(data,sizeof(data),1,rows)==1);held++;
  saved=step;step.links[0].driver=0;assert(!C1AF14KeepsPath(&v,&step));
  step=saved;step.links[0].driver=1;assert(!C1AF14KeepsPath(&v,&step));
  step=saved;step.links[0].blocker=1;assert(!C1AF14KeepsPath(&v,&step));
  root->until=37450;assert(!C1AF14KeepsPath(&v,&saved));
  root->until=ends[t];v.inRange=2;assert(!C1AF14KeepsPath(&v,&saved));v.inRange=0;
 }
 assert(!fclose(rows)&&held==2160&&expired==1440);
 printf("PASS %d inherited pauses, %d expired links, %d stale owners\n",held,expired,held*5);
}
static void firstPath(void){
 C1AF14Frame v={0},before;
 C1AF14Stage step,saved;
 C1AF14Member *r=v.members+1;
 unsigned char p[C1PF_BYTES]={0};
 int i;
 for(i=0;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
 v.members[0].kind=C1AF14_ACTOR;v.members[0].team=1;
 r->kind=C1AF14_ACTOR;r->slot=536;r->team=1;r->hit=2047;r->motionKnown=r->goalKnown=1;r->trBase[0]=315;
 v.now=37500;v.empty778=1;v.mask=0x2820011;v.interval=96;
 C1PFSetShort(p,0x380,5);C1PFSetShort(p,0x382,5);C1PFSetShort(p,0x38a,2047);
 C1PFSetFloat(p,0x398,1);C1PFSetFloat(p,0x3a4,1);C1PFSetFloat(p,0x3b0,.001f);
 C1PFSetWord(p,0x3b8,16);
 for(i=0;i<512;i++){
  v.members[0].slot=i&1?537:535;v.inRange=(i>>3)&1;r->inRange=(i>>4)&1;
  v.delta[0]=i&32?0.f:4.f;r->delta[0]=i&64?-3.1f:0.f;r->delta[1]=i&128?1.f:0.f;
  C1PFSetFloat(p,0x3ac,i&256?4.8f:72.f);
  v.category=4;assert(C1AF14Resolve(p,&v,&saved)&&!saved.classified);
  /* A returning negotiation has the same corridor and speed rules
   * as a held root. Both the return and the physical pose must agree. */
  for(int category=5;category<=6;category++){
   v.members[0].category=v.category=category;
   step=saved;
   assert(!C1AF14Scan(p,&v,&step)&&!memcmp(&step,&saved,sizeof(saved)));
   v.traverseReturn=1;before=v;
   assert(C1AF14Resolve(p,&v,&step)&&!memcmp(&step,&saved,sizeof(step))&&!memcmp(&before,&v,sizeof(v)));
   ++v.members[0].category;assert(!C1AF14Scan(p,&v,&step));--v.members[0].category;
   v.traverseReturn=2;assert(!C1AF14Scan(p,&v,&step));v.traverseReturn=0;
  }
  v.members[0].category=0;
  v.category=0;step=saved;before=v;
  assert(!C1AF14Scan(p,&v,&step)&&!memcmp(&step,&saved,sizeof(saved))&&!memcmp(&before,&v,sizeof(v)));
  v.firstSelection=1;before=v;
  assert(C1AF14Resolve(p,&v,&step)&&!memcmp(&step,&saved,sizeof(step))&&!memcmp(&before,&v,sizeof(v)));
  v.firstSelection=0;
 }
 v.firstSelection=2;assert(!C1AF14Scan(p,&v,&step));
 v.firstSelection=1;
 v.traverseReturn=1;assert(!C1AF14Scan(p,&v,&step));v.traverseReturn=0;
 v.category=1;assert(!C1AF14Scan(p,&v,&step));v.category=0;
 v.deadline=1;assert(!C1AF14Scan(p,&v,&step));v.deadline=0;
 v.timeout=1;assert(!C1AF14Scan(p,&v,&step));v.timeout=0;
 v.nonzero11d0=1;assert(!C1AF14Scan(p,&v,&step));v.nonzero11d0=0;
 v.empty778=0;assert(!C1AF14Scan(p,&v,&step));
 puts("PASS 512 first paths before MAIN, 1024 traversal returns, category, timer, contact and pair boundaries");
}
static void movingActor(void){
 C1AF14Frame v={0},before;
 C1AF14Member *r=v.members+1;
 C1AF14Stage step={0};
 unsigned char path[C1PF_BYTES]={0};
 for(int i=0;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
 v.members[0].kind=C1AF14_ACTOR;v.members[0].slot=5;v.members[0].team=1;
 r->kind=C1AF14_ACTOR;r->slot=14;r->team=1;r->hit=2047;r->trBase[0]=90;
 v.now=37500;v.empty778=1;v.mask=0x2000000;v.interval=30;v.category=2;v.delta[0]=10;
 C1PFSetShort(path,0x380,4);C1PFSetShort(path,0x382,7);
 C1PFSetShort(path,0x38a,2047);C1PFSetFloat(path,0x398,1);
 C1PFSetFloat(path,0x3a4,1);C1PFSetFloat(path,0x3ac,98);C1PFSetFloat(path,0x3b0,30);
 r->trBase[1]=40;
 assert(!C1AF14Resolve(path,&v,&step));
 r->motionKnown=1;
 before=v;assert(C1AF14Resolve(path,&v,&step)&&!memcmp(&v,&before,sizeof(v)));
 r->trBase[1]=0;
 assert(!C1AF14Resolve(path,&v,&step));
 r->delta[0]=.049f;
 assert(!C1AF14Resolve(path,&v,&step));
 r->delta[0]=.05f;
 assert(C1AF14Resolve(path,&v,&step));
 v.interval=240;
 assert(!C1AF14Resolve(path,&v,&step));
 r->delta[0]=-.05f;
 assert(C1AF14Resolve(path,&v,&step));
 v.inRange=1;
 assert(C1AF14Resolve(path,&v,&step)&&step.opposing&&C1AF14KeepsPath(&v,&step));
 v.inRange=0;r->trBase[0]=29.999f;
 assert(!C1AF14Resolve(path,&v,&step));
 v.velocity[0]=1;
 assert(C1AF14Resolve(path,&v,&step));
 r->hit=15;
 assert(!C1AF14Resolve(path,&v,&step));
 r->trBase[0]=30;
 assert(C1AF14Resolve(path,&v,&step));
 r->slot=3;
 assert(!C1AF14Resolve(path,&v,&step));
 r->trBase[1]=40;r->delta[0]=0;r->delta[1]=-1;
 assert(C1AF14Resolve(path,&v,&step));
 r->delta[1]=1;
 assert(!C1AF14Resolve(path,&v,&step));
 r->delta[1]=NAN;
 assert(!C1AF14Resolve(path,&v,&step));
}
static void retainedPlayer(void){
 C1AF14Frame v={0},before;
 C1AF14Stage step={0};
 C1AF14Member *r=v.members+1,*peer=v.members+2;
 unsigned char p[C1PF_BYTES]={0};
 for(int i=0;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
 v.members[0].kind=C1AF14_ACTOR;v.members[0].slot=5;v.members[0].team=1;
 r->kind=C1AF14_OTHER;r->team=2;r->player=1;
 v.now=37500;v.empty778=1;v.mask=0x2000000;v.interval=30;v.category=1;v.delta[0]=10;
 C1PFSetShort(p,0x380,4);C1PFSetShort(p,0x382,7);
 C1PFSetShort(p,0x38a,2047);C1PFSetFloat(p,0x398,1);
 C1PFSetFloat(p,0x3a4,1);C1PFSetFloat(p,0x3ac,98);C1PFSetFloat(p,0x3b0,.001f);
 v.deadline=38000;
 for(int k=-60;k<=60;k++){
  if(!k)continue;
  r->trBase[0]=(float)k;
  before=v;int ok=C1AF14Resolve(p,&v,&step);
  assert(ok==(abs(k)>=38)&&!memcmp(&v,&before,sizeof(v)));
  if(ok)assert(!step.classified&&!step.tail&&step.store6fe&&step.store774&&!step.deadline);
 }
 r->trBase[0]=37.49999f;
 assert(C1AF14Scan(p,&v,&step)&&step.classified==-1&&step.nearIndex==1);
 assert(!C1AF14AlliedClient(&v,&step)&&C1AF14ClientObstacle(&v,&step));
 C1AF14Stage close=step;
 step.nearSquared=1406.25f;assert(!C1AF14ClientObstacle(&v,&step));
 step.nearSquared=-1;assert(!C1AF14ClientObstacle(&v,&step));
 step=close;
 v.mask=0;assert(!C1AF14ClientObstacle(&v,&step));v.mask=0x2000000;
 r->player=0;assert(!C1AF14ClientObstacle(&v,&step));r->player=1;
 r->slot=9;assert(!C1AF14ClientObstacle(&v,&step));r->slot=0;
 r->team=4;assert(!C1AF14ClientObstacle(&v,&step));r->team=2;
 r->enemy=1;assert(!C1AF14ClientObstacle(&v,&step));
 assert(C1AF14Resolve(p,&v,&step)&&step.retire&&step.classified==1&&step.store6fe&&!step.tail&&
   step.store770&&step.timeout==38000&&step.store774&&!step.deadline);
 assert(!step.opposing&&!step.peerDelay&&!v.nonzero11d0&&C1AF14SingleWait(&v,&step));
 step.links[v.owner].driver=1;step.links[v.owner].blocker=2;assert(!C1AF14SingleWait(&v,&step));
 step.links[v.owner].driver=0;assert(!C1AF14SingleWait(&v,&step));
 v.now=INT32_MAX-499;assert(!C1AF14Scan(p,&v,&step));v.now=37500;
 r->trBase[0]=37.5f;
 assert(C1AF14Resolve(p,&v,&step)&&!step.retire&&step.store6fe&&!step.tail);
 assert(!C1AF14SingleWait(&v,&step));
 r->enemy=0;
 C1PFSetShort(p,0x38a,0);
 assert(C1AF14Resolve(p,&v,&step)&&!step.store6fe&&!step.store774&&step.deadline==38000);
 peer->kind=C1AF14_ACTOR;peer->slot=9;peer->team=1;peer->trBase[0]=38;
 assert(C1AF14Resolve(p,&v,&step)&&!step.tail);
 peer->trBase[0]=37;
 assert(!C1AF14Resolve(p,&v,&step));
 assert(C1AF14Scan(p,&v,&step)&&step.nearIndex==2);
 peer->kind=C1AF14_FREE;
 r->slot=9;assert(!C1AF14Scan(p,&v,&step));r->slot=0;
 r->kind=C1AF14_ACTOR;assert(!C1AF14Scan(p,&v,&step));r->kind=C1AF14_OTHER;
 r->trBase[0]=-112;
 C1PFSetFloat(p,0x3b0,.002f);
 assert(C1AF14Resolve(p,&v,&step)&&step.tail==2047&&step.store6fe);
 assert(!C1AF14KeepsPath(&v,&step));
 v.deadline=v.now;v.category=3;
 assert(C1AF14Resolve(p,&v,&step)&&C1AF14KeepsPath(&v,&step));
 v.category=0;assert(!C1AF14Scan(p,&v,&step));
 v.category=8;assert(!C1AF14Scan(p,&v,&step));
 v.category=4;
 assert(C1AF14Resolve(p,&v,&step)&&C1AF14KeepsPath(&v,&step));
 assert(step.classified==1&&step.store6fe&&step.tail==2047&&!step.retire);
 v.deadline++;assert(!C1AF14KeepsPath(&v,&step));
 v.timeout=v.now+500;
 assert(C1AF14Scan(p,&v,&step)&&C1AF14KeepsPath(&v,&step)&&!step.store6fe);
 for(int i=1;i<500;i++){
  v.now++;assert(C1AF14Scan(p,&v,&step)&&C1AF14KeepsPath(&v,&step));
 }
 v.now++;assert(!C1AF14KeepsPath(&v,&step));
 v.nonzero11d0=1;
 assert(C1AF14Scan(p,&v,&step)&&step.store770&&!C1AF14KeepsPath(&v,&step));
 puts("PASS delay and cleared-peer pauses keep the route, pending actor contact excluded");
}
/* A short lookahead can keep selecting a peer that both segments
 * and the current stride are moving away from. Keep the two sides of
 * each encounter symmetric. Crossing and near peers still need a bend. */
static void passedAlly(void){
 const float samples[][4]={{51.97f,-130.31f,.012f,1.f},{-21.19f,-62.53f,-.31f,.95f},
    {-90.86f,-2.29f,.83f,.55f},{-76.89f,-2.05f,.86f,.51f}};
 int released=0,kept=0;
 for(unsigned row=0;row<sizeof(samples)/sizeof(samples[0]);row++)
 for(int client=0;client<2;client++)for(int swap=0;swap<2;swap++)for(int axis=0;axis<4;axis++){
  unsigned char p[C1PF_BYTES]={0},old[C1PF_BYTES];
  C1AF14Frame v={0},before;
  C1AF14Member *r=v.members+1;
  C1AF14Stage step;
  float tx=(axis&1?-1:1)*samples[row][swap],ty=(axis&2?-1:1)*samples[row][1-swap];
  float x=(axis&1?-1:1)*samples[row][2+swap],y=(axis&2?-1:1)*samples[row][3-swap];
  for(int i=0;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
  v.members[0].kind=C1AF14_ACTOR;v.members[0].team=2;v.members[0].slot=304;
  r->kind=client?C1AF14_OTHER:C1AF14_ACTOR;r->player=client;
  r->team=2;r->slot=client?0:307;r->motionKnown=r->goalKnown=1;r->hit=2047;
  r->trBase[0]=tx;r->trBase[1]=ty;
  v.empty778=1;v.now=127250;v.mask=0x2820011;v.interval=128;v.category=1;
  v.delta[0]=x*9;v.delta[1]=y*9;v.velocity[0]=v.delta[0]*20;v.velocity[1]=v.delta[1]*20;
  C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x38a,2047);
  C1PFSetFloat(p,0x398,x);C1PFSetFloat(p,0x39c,y);C1PFSetFloat(p,0x3a4,x);C1PFSetFloat(p,0x3a8,y);
  C1PFSetShort(p,0x384,1);
  C1PFSetFloat(p,0x3ac,row==0?25.34f:row==1?.97f:74.84f);
  C1PFSetWord(p,0x3b8,0x12);C1PFSetFloat(p,0x3b0,32768);
  for(int n=0;n<20;++n)assert(C1PFFeedback(p,p,0));
  assert(C1PFFloat(p,0x3b0)==.001f);
  before=v;memcpy(old,p,sizeof(p));
  assert(C1AF14Scan(p,&v,&step)&&!step.nearKind&&step.classified==0);
  assert(!memcmp(p,old,sizeof(p))&&!memcmp(&before,&v,sizeof(v)));released++;
#define KEEP(edit) do{v=before;memcpy(p,old,sizeof(p));edit; \
 assert(C1AF14Scan(p,&v,&step)&&step.classified==-1&&step.nearIndex==1);kept++;}while(0)
  KEEP(r->trBase[0]=-tx;r->trBase[1]=-ty);
  KEEP(r->trBase[0]=tx*.2f;r->trBase[1]=ty*.2f);
  KEEP(v.delta[0]=v.delta[1]=0);
  KEEP(v.delta[0]=-x*9;v.delta[1]=-y*9);
  KEEP(C1PFSetFloat(p,0x398,-x);C1PFSetFloat(p,0x39c,-y));
  KEEP(C1PFSetFloat(p,0x3a4,-x);C1PFSetFloat(p,0x3a8,-y));
  KEEP(v.category=7);KEEP(v.inRange=1);
  KEEP(C1PFSetShort(p,0x384,0));KEEP(C1PFSetShort(p,0x384,-1));
  if(!client)KEEP(r->delta[0]=-x*.08f;r->delta[1]=-y*.08f;v.members[0].slot=318;v.interval=160);
#undef KEEP
  v=before;memcpy(p,old,sizeof(p));
  /* A carried tail still runs its own 60-unit release check.
   * Neither branch may start a fresh turn or consume the cursor. */
  for(int near=0;near<2;near++){
   unsigned char out[C1PF_BYTES];
   C1PFSetShort(p,0x38a,r->slot);
   if(near){r->trBase[0]=-x*53;r->trBase[1]=-y*53;}
   assert(C1AF14Scan(p,&v,&step)&&!step.nearKind&&step.classified==-1);
   assert(C1AD14Try(out,p,&v,&step,r->trBase,500,NULL,NULL,NULL));
   assert(step.classified==0&&C1PFShort(out,0x384)==1&&C1PFShort(out,0x38a)==(near?r->slot:2047));
  }
  v=before;memcpy(p,old,sizeof(p));
  /* A farther obstacle ahead of this actor must win the scan. */
  v.members[2]=v.members[1];v.members[2].kind=C1AF14_ACTOR;v.members[2].slot=309;
  v.members[2].player=0;v.members[2].trBase[0]=160*x;v.members[2].trBase[1]=160*y;
  assert(C1AF14Scan(p,&v,&step)&&step.classified==-1&&step.nearIndex==2);
 }
 printf("PASS %d receding allies with a farther blocker and %d retained corridor checks\n",released,kept);
}
static void alliedPlayer(void){
 C1AF14Frame v={0};C1AF14Stage step={0};
 unsigned char path[C1PF_BYTES]={0};
 C1AF14Member *r=v.members+1;
 for(int i=0;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
 v.members[0].kind=C1AF14_ACTOR;v.members[0].slot=537;v.members[0].team=2;
 r->kind=C1AF14_OTHER;r->team=2;r->player=1;
 v.now=37500;v.empty778=1;v.mask=0x2820011;v.interval=96;
 C1PFSetShort(path,0x380,3);C1PFSetShort(path,0x382,3);C1PFSetShort(path,0x388,1);
 C1PFSetFloat(path,0x398,1);C1PFSetFloat(path,0x3a4,1);C1PFSetFloat(path,0x3ac,140);
 for(int j=0;j<=1;j++)for(int k=0;k<3;k++){
  C1PFSetShort(path,0x38a,j?0:2047);
  v.category=k==2?7:k;v.firstSelection=!k;
  C1PFSetFloat(path,0x3b0,400);
  r->trBase[0]=63;r->trBase[1]=0;
  assert(C1AF14Scan(path,&v,&step)&&step.classified==-1&&step.nearIndex==1);
  r->trBase[1]=40;
  assert(C1AF14Scan(path,&v,&step)&&step.classified>=0&&!step.nearKind);
  r->trBase[0]=1;r->trBase[1]=-84;
  assert(C1AF14Scan(path,&v,&step)&&step.classified>=0&&!step.nearKind);
  C1PFSetFloat(path,0x3b0,.001f);
  assert(C1AF14Scan(path,&v,&step)&&step.classified==-1&&step.nearIndex==1);
  r->player=0;C1PFSetFloat(path,0x3b0,400);r->trBase[0]=63;
  assert(C1AF14Scan(path,&v,&step)&&step.classified==-1);r->player=1;
 }
 v.members[0].team=3;v.category=7;v.firstSelection=0;v.interval=128;
 C1PFSetShort(path,0x38a,438);v.now=v.timeout=94000;
 r->trBase[0]=26.25f;r->trBase[1]=0;
 assert(C1AF14Scan(path,&v,&step)&&step.classified==-1&&step.nearIndex==1);
 assert(!C1AF14AlliedClient(&v,&step)&&C1AF14ClientObstacle(&v,&step));
 v.mask=0;assert(!C1AF14ClientObstacle(&v,&step));v.mask=0x2820011;
 r->enemy=1;assert(!C1AF14ClientObstacle(&v,&step));r->enemy=0;
 r->trBase[1]=80;C1PFSetShort(path,0x38a,0);C1PFSetShort(path,0x384,1);
 assert(C1AF14Scan(path,&v,&step)&&!step.nearKind&&step.classified==-1);
 assert(C1AF14ClientObstacle(&v,&step)&&!C1AF14OpposingTail(&v,&step));
 step.tail=438;assert(!C1AF14ClientObstacle(&v,&step));
 puts("PASS allied and neutral player corridors, first selection, start, retry, and untyped peers");
}
int main(void){
 passedAlly();alliedPlayer();detached();movingActor();retainedPlayer();oncoming();opposingRelay();firstPath();
 int n=0;
 for(int i=-5000;i<=5000;i++){
  float y=(float)i/100;
  assert(check(1,0,100,y,1,0,70,2,2047)==(abs(i)>=3750));
  assert(check(3,1,100,y,1,0,70,2,2047)==(abs(i)>=3750));
  assert(check(3,0,100,y,1,0,70,2,2047)==(abs(i)>=3000));
  n+=3;
 }
 assert(!check(3,0,60,31,1,0,70,2,2047));
 assert(check(3,0,60.125f,31,1,0,70,2,2047));
 assert(!check(3,0,89.999f,31,0,1,70,2,2047));
 assert(check(3,0,90,31,0,1,70,2,2047));
 assert(!check(3,0,120,45,1,0,.001f,2,2047));
 /* 54877 clears the prior peer at the expired deadline and returns
  * class 1. This is a resolved stop, with a retained route. */
 assert(check(3,0,120,45,1,0,70,2,0));
 assert(!check(3,0,120,45,1,0,70,1,2047));
 printf("PASS %d client corridor cases, bend, look, team, moving and detached actors, retained player and nearest peer\n",n);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    code = CHECK
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)
        native = (path / "opposing-relay.bin").read_bytes()
        digest = hashlib.sha256(native).hexdigest()
        assert len(native) == 2160 * 28 and digest == "df8cc3096682e1ec72f888ecdccf251128e2e9c34bae75c20c098ee0b7d34010", digest
        print("PASS 2160 GAME opposing-relay decisions", digest)


if __name__ == "__main__":
    main()
