"""Exercise physical team counts with both dynamic owners and real search."""
import argparse

from run_campaign_badplace_geometry_test import run_check

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include "g_cod1_badplace_links.h"
#include "bg_cod1_path_search.h"

static C1DPNode nodes[]={{0,2,2,{-32,0,0}},{2,1,1,{0,0,0}},{3,0,0,{-32,64,0}}};
static C1DPLink links[]={{1,0,1,{0,0x42000000}},{2,0,0,{0,0x42800000}},{0,0,1,{0,0x42000000}}};
static C1BPGraph g={nodes,links,3,3};
static C1DPState dynamic;
static C1BPPool pool;
static C1BPShape shape;
static unsigned char path[84];
static void point(int k,int value){memcpy(path+28*k+24,&value,4);}
static int change(const char *name,int duration,unsigned mask){
 C1BPPlan p;
 int ok;
 assert(C1BPBegin(&p,&pool,&g));
 ok=C1BPChange(&p,name,100,duration,mask?&shape:NULL,mask);
 if(ok){
  assert(p.added==!!mask);
  C1BPPublish(&p,&pool,links);
 }
 C1BPEnd(&p);
 return ok;
}
static void tick(int now){
 C1BPPlan p;
 assert(C1BPDue(&pool,now)&&C1BPBegin(&p,&pool,&g));
 assert(C1BPExpire(&p,now)&&!p.added);
 C1BPPublish(&p,&pool,links);
 C1BPEnd(&p);
}
static int route(unsigned from,unsigned to,unsigned team){
 C1PSNode n[3];C1PSLink l[3];C1PSScratch scratch[3];C1PSResult r;
 for(int i=0;i<3;i++){
  n[i].first=nodes[i].first;n[i].active=nodes[i].active;memcpy(n[i].origin,nodes[i].origin,12);
  l[i].target=links[i].target;
  memcpy(l[i].blocked,links[i].payload,4);memcpy(&l[i].distance,links[i].payload+1,4);
 }
 assert(C1PSSearch(n,3,l,3,from,to,team,n[to].origin,scratch,&r));
 return r.found;
}
static void policy(void){
 C1BPPlan p;
 dynamic.nodes=nodes;dynamic.links=links;
 assert(route(0,1,2)&&route(1,0,2)&&route(0,2,2));
 assert(C1DP_Block(&dynamic,0,0)==C1DP_OK&&links[1].target==1&&!route(0,1,2));
 assert(change("A",-1,6)&&links[1].payload[0]==0x00010100);
 assert(change("a",30,12)&&links[1].payload[0]==0x01020100);
 assert(change("",50,4)&&links[1].payload[0]==0x01030100);
 assert(links[0].payload[0]==0&&links[2].payload[0]==0&&links[1].flags==1);
 assert(C1DP_Unblock(&dynamic,0,1)==C1DP_OK);
 assert(links[1].target==1&&links[1].payload[1]==0x42000000);
 assert(!route(0,1,2)&&route(1,0,2)&&route(0,2,2)&&route(0,1,0));
 assert(C1BPBegin(&p,&pool,&g));
 point(0,1);point(1,0);point(2,-1);
 assert(C1BPBlocked(&p,path,3,2)==1&&C1BPBlocked(&p,path,2,0)==0);
 point(0,0);point(1,1);
 assert(C1BPBlocked(&p,path,2,2)==0);
 point(0,1);point(1,-1);point(2,0);
 assert(C1BPBlocked(&p,path,3,2)==0);
 point(1,4);
 assert(C1BPBlocked(&p,path,3,2)==-1&&C1BPBlocked(&p,path,33,2)==-1);
 assert(C1BPBlocked(&p,path,2,4)==-1&&C1BPBlocked(&p,path,1,2)==0);
 C1BPEnd(&p);
 assert(!C1BPDue(&pool,129)&&change("A",0,8)&&route(0,1,1));
 assert(links[1].payload[0]==0x02020000);
 tick(130);
 assert(links[1].payload[0]==0x01010000&&!route(0,1,3));
 assert(change("a",0,0)&&change("A",0,0)&&route(0,1,3)&&!route(0,1,2));
 tick(151);
 assert(!C1BPDue(&pool,300)&&route(0,1,2));
}
static void boundaries(void){
 C1BPPool saved;
 C1BPPlan p;
 char key[128]={0};
 assert(!change("",0,0)&&!change("",0,2)&&!change("",-1,12));
 assert(!change("x",20,1)&&!change("x",20,16));
 memset(key,'s',128);assert(!change(key,2,2));key[127]=0;
 for(unsigned i=0;i<32;i++){
  snprintf(key,sizeof(key),"zone%u",i);
  assert(change(key,50,2));
 }
 saved=pool;
 assert(!change("extra",100,2)&&!memcmp(&pool,&saved,sizeof(saved)));
 assert(links[1].payload[0]==0x2000&&change("zone4",60,4));
 assert(links[1].payload[0]==0x11f00&&pool.slot[4].teams==4);
 tick(150);assert(links[1].payload[0]==0x10000);
 tick(160);assert(!links[1].payload[0]);
 links[1].payload[0]=0xff0000;
 assert(!change("overflow",10,6)&&links[1].payload[0]==0xff0000);
 links[1].payload[0]=0;
 assert(change("kept",20,4));
 links[1].payload[0]=0;
 saved=pool;
 assert(!change("kept",10,2)&&!memcmp(&pool,&saved,sizeof(saved)));
 links[1].payload[0]=0x10000;tick(120);
 nodes[0].active=1;assert(!C1BPBegin(&p,&pool,&g));nodes[0].active=2;
 links[0].target=3;assert(!C1BPBegin(&p,&pool,&g));links[0].target=2;
 g.linkCount=2;assert(!C1BPBegin(&p,&pool,&g));g.linkCount=3;
 assert(route(0,1,2)&&route(0,2,2)&&route(1,0,2));
}
int main(void){
 assert(C1BPDefine(&shape,nodes[1].origin,8,16,NULL,0,0));
 policy();boundaries();
 puts("PASS dynamic links, directed search, masks, replace, expire, 32 slots, refused changes");
 return 0;
}
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    run_check(CHECK, parser.parse_args().asan)
