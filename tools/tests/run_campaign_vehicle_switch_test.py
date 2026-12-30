"""Compare an isolated switch with the GAME replace/step/restore order."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_player_link_test import ROOT, GAME

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <float.h>
#include "bg_cod1_vehicle14.h"
#include "bg_cod1_vehicle_frame14.h"
#include "bg_cod1_vehicle_methods14.h"

enum {N=18};
static C1V14PathNode raw[N],work[N],nodes[N],original[N],swapped[N];
static C1V14Definition def;
static unsigned comparisons,waits,ends,differences;
static C1V14Record attach(int i){
 C1V14Record base,out;float v[3]={0};int sound[2]={2047,2047};unsigned mode;
 assert(C1V14_RecordInit(77,0,v,v,sound,&base));
 base.pathNodes[0].reserved6=1124;base.pathNodes[1].reserved6=218;
 assert(C1VM14_Apply(&base,0,C1VM14_ATTACH,nodes,N,i,0,0,&out,&mode)&&!mode);
 return out;
}
static void compare(int from,int to,int at){
 C1V14Record common=attach(at),chosen,ref,second,next,plain,other;
 C1VC14Result got,want,car;
 float current=0,currentOther=0;
 common.waitNode=to;
 assert(C1VP14_SetSwitch(nodes,N,from,to,&common,&chosen));
 assert(chosen.pathNodes[0].reserved6==1124&&chosen.pathNodes[1].reserved6==218);
 assert(chosen.pathNodes[0].id==from&&chosen.pathNodes[1].id==from&&chosen.pathNodes[0].next==to);
 assert(chosen.pathNodes[1].next==nodes[from].next&&chosen.pathNodes[0].target==nodes[from].target);
 assert(!memcmp(chosen.pathNodes[0].angles,nodes[from].angles,12));
 assert(!memcmp(&common,&chosen,offsetof(C1V14Record,pathNodes)));
 memcpy(swapped,nodes,sizeof(nodes));
 swapped[from].next=(int16_t)to;
 for(int k=0;k<3;k++)swapped[from].direction[k]=(float)((double)nodes[to].origin[k]-nodes[from].origin[k]);
 swapped[from].distance=C1VG14_Normalize(swapped[from].direction);
 assert(!memcmp(&swapped[from].distance,&chosen.pathNodes[0].distance,4));
 assert(!memcmp(swapped[from].direction,chosen.pathNodes[0].direction,12));
 ref=second=common;
 for(int t=0;t<45;t++){
    assert(C1VF14_Frame(nodes,N,&def,&chosen,1,0,current,&next,&got));
    assert(C1VF14_Frame(swapped,N,&def,&ref,1,0,current,&plain,&want));
    assert(C1VF14_Frame(nodes,N,&def,&second,1,0,currentOther,&other,&car));
    assert(!memcmp(&want,&got,sizeof(got)));
    assert(!memcmp(nodes,original,sizeof(nodes)));
    assert(!memcmp(next.pathNodes,chosen.pathNodes,sizeof(next.pathNodes)));
    chosen=next;ref=plain;second=other;
    current=got.speed;currentOther=car.speed;
    memcpy(next.pathNodes,plain.pathNodes,sizeof(plain.pathNodes));
    assert(!memcmp(&next,&plain,sizeof(plain)));
    for(unsigned i=0;i<got.count;i++){
        waits+=got.events[i]==C1VC14_WAIT_NODE;
        ends+=got.events[i]==C1VC14_END_NODE;
    }
    differences+=memcmp(other.origin,next.origin,12)!=0;
    comparisons++;
 }
}
static void refusals(void){
 C1V14Record start=attach(0),temp,out=start,old=start;
 C1VC14Result v={0},before={0};
 C1VP14State a,b;
 unsigned mode;int hit;
 assert(!C1VP14_SetSwitch(nodes,N,N,0,&start,&out));
 assert(!C1VP14_SetSwitch(nodes,N,0,-1,&start,&out));
 assert(!C1VP14_SetSwitch(nodes,N,0,1,&start,&start));
 assert(!C1VP14_SetSwitch(nodes,N,0,1,&start,(C1V14Record*)nodes));
 assert(!memcmp(&out,&old,sizeof(old))&&!memcmp(&start,&old,sizeof(old)));
 assert(C1VP14_SetSwitch(nodes,N,0,5,&start,&temp));
 assert(C1VP14_SetSwitch(nodes,N,2,7,&temp,&out)&&out.pathNodes[0].id==2&&out.pathNodes[1].id==2);
 assert(C1VM14_Apply(&out,1,C1VM14_ATTACH,nodes,N,3,0,0,&start,&mode));
 assert(!start.pathNodes[0].targetname&&!start.pathNodes[1].targetname);
 memcpy(&a,&temp,sizeof(a));
 assert(C1VP14_Step(nodes,N,&a,5,&b,&hit));
 out=old;
 for(int fault=0;fault<9;fault++){
  C1V14Record bad=temp;
  switch(fault){
   case 0:bad.pathNodes[0].distance++;break;
   case 1:bad.pathNodes[0].origin[0]++;break;
   case 2:bad.pathNodes[0].direction[0]+=0.01f;break;
   case 3:bad.pathNodes[1].targetname++;break;
   case 4:bad.pathNodes[0].next=N;break;
   case 5:bad.pathNodes[0].id=-1;break;
   case 6:bad.pathNodes[0].targetname=0;break;
   case 7:nodes[5].origin[1]++;break;
   case 8:nodes[0].speed++;break;
  }
  assert(!C1VF14_Frame(nodes,N,&def,&bad,1,0,0,&out,&v));
  assert(!memcmp(&out,&old,sizeof(old))&&!memcmp(&v,&before,sizeof(v)));
  memcpy(nodes,original,sizeof(nodes));
 }
 nodes[1].targetname=nodes[0].targetname;
 assert(!C1VP14_SetSwitch(nodes,N,1,2,&old,&out));
 memcpy(nodes,original,sizeof(nodes));
 nodes[1].origin[1]=FLT_MAX;
 assert(!C1VP14_SetSwitch(nodes,N,1,2,&old,&out));
 memcpy(nodes,original,sizeof(nodes));
}
int main(void){
 def.type=0;def.engineSoundSpeed=100;
 for(int i=0;i<N;i++){
  C1V14PathNode*r=raw+i;
  r->id=(int16_t)i;r->targetname=(uint16_t)(i+1);r->target=(i%6==5)?0:(uint16_t)(i+2);
  r->speed=(float)(50+i);r->lookahead=.1f+(float)(i%3)*.06f;
  r->origin[0]=(float)((i%6)*12);r->origin[1]=(float)((i/6)*10);r->origin[2]=i%2?.125f:0;
  r->angles[1]=(float)(i*11);r->rotate=(i%5==1);
 }
 assert(C1VG14_Prepare(raw,N,work,nodes));
 memcpy(original,nodes,sizeof(nodes));
 for(int i=0;i<N;i++)for(int j=0;j<N;j++){
  compare(i,j,i);compare(i,j,(i/6)*6);
 }
 assert(waits&&ends&&differences);
 refusals();
 printf("PASS %u switched frame pairs, %u wait and %u end notifications, %u private route differences\n",
        comparisons,waits,ends,differences);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "switch.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I", GAME, "/I", ROOT / "src/game", *flags,
                        "switch.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "switch.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
