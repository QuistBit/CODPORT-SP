"""Verify declared MG42 row widths using local, unmodified generic_human clips."""
import argparse
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <fcntl.h>
#include <io.h>
#include "cod1_actor_source_pose_profile14.h"
#include "cod1_actor_mounted_pose14.h"
#include "cod1_turret_animated_pose14.h"
#include "cod1_actor_source_order14.h"
#include "cod1_xanim_pose.h"
#include "cod1_xanim_commands.h"

static const unsigned roots[6]={1340,1359,1378,1397,1422,1447};
static c1agt14Definition_t defs[C1ASP14_CATALOG];
static c1agf14Topology_t topology;
static void build(void){
 int first[C1ASP14_CATALOG],next[C1ASP14_CATALOG];
 unsigned order[C1ASP14_CATALOG],end,i,j;
 for(i=0;i<C1ASP14_CATALOG;i++){
  defs[i].parent=c1asp14Definition[i].parent;
  defs[i].children=c1asp14Definition[i].children;
 }
 for(i=0;i<6;i++)defs[roots[i]].flags=(i%3)?14:13;
 for(i=0;i<6;i++)for(j=1340;j<1472;j++)
  if(defs[j].parent==roots[i])defs[j].flags=defs[roots[i]].flags&3;
 assert(C1AGO14_Build(defs,C1ASP14_CATALOG,first,next,order,&end));
 assert(C1AGF14_Build(defs,C1ASP14_CATALOG,order,&topology));
}
static void sparse(unsigned g,const c1att14Tree_t*start,const c1att14Tree_t*after,
                   float yaw,float step,float desired,const c1att14Selection_t*expected){
 c1XAnimTree_t tree={0};
 c1XAnimTxn_t tx;
 c1amp14Group_t shape,wrong;
 c1XAnimRow_t*node,prior;
 c1att14Selection_t result={0};
 c1asp14Packet_t packet;
 c1asp14Decoded_t decoded;
 const c1XAnimRow_t*row;
 unsigned i,group=roots[g],width=g<3?5:7;
 assert(C1XAnimInit(&tree,defs,&topology)&&C1XAnimStart(&tx,&tree));
 assert(!C1AMP14_Group(&tree,1338,group,&shape)&&C1AMP14_Group(&tree,1339,group,&shape));
 assert(shape.width==width&&shape.node[0]==group);
 node=C1XAnimEnsure(&tx,group,C1XANIM_SERVER,C1XANIM_UNIT_ANCESTORS);
 assert(node);
 node->server=start->node[0];
 node->client.phase=.3125f;
 node->flag.token=12;node->flag.cursor=-1;node->registrationGeneration=67;
 assert(C1XAnimCommit(&tx));
 prior=*C1XAnimGet(&tree,group);
 assert(C1XAnimStart(&tx,&tree));
 wrong=shape;wrong.node[8]=shape.node[10];
 assert(!C1AMP14_Stage(&tx,1339,&wrong,start->bank,yaw,step,desired,&result));
 assert(!tx.count&&!C1XAnimGet(&tree,shape.node[1]));
 assert(C1AMP14_Stage(&tx,1339,&shape,start->bank,yaw,step,desired,&result));
 assert(!memcmp(expected,&result,sizeof(result))&&!C1XAnimGet(&tree,shape.node[1]));
 assert(C1XAnimCommit(&tx));
 row=C1XAnimGet(&tree,group);
 assert(row&&!memcmp(&row->server,&prior.server,sizeof(row->server)));
 assert(!memcmp(&row->client,&prior.client,sizeof(row->client)));
 assert(!memcmp(&row->flag,&prior.flag,sizeof(row->flag))&&row->registrationGeneration==67);
 for(i=1;i<4+3*width;i++){
  row=C1XAnimGet(&tree,shape.node[i]);
  if(!row)assert(!after->node[i].currentWeight&&!after->node[i].goalWeight);
  else assert(!memcmp(&row->server,after->node+i,sizeof(row->server))&&!row->client.currentWeight);
 }
 /* Clearing an active row sets its goal to zero but preserves current
  * weight until the next clock step. Include every such leaf on the wire. */
 assert(C1XAnimCollectPose(&tree,&packet,&decoded));
 {
  unsigned live=0,goals=0,j;
  for(i=0;i<3*width;i++){
   const c1atl14Node_t*height=after->node+1+i/width;
   const c1atl14Node_t*leaf=after->node+4+i;
   if(height->goalWeight>0&&leaf->goalWeight>0)++goals;
   if(height->currentWeight<=0||leaf->currentWeight<=0)continue;
   for(j=0;j<decoded.leaves;j++)if(c1asp14Source[decoded.resource[j]]==shape.node[4+i])break;
   assert(j<decoded.leaves);++live;
  }
  assert(goals>0&&goals<=4&&live>=goals&&live<=6&&decoded.leaves==live);
 }
 C1XAnimDestroy(&tree);
}
static unsigned cases,statics,marks,starts;
static void restart(unsigned group,const c1att14Tree_t*t,float yaw,float step,float height){
 static c1anm14Metadata_t notes[21];
 const c1anm14Metadata_t *meta[C1ASP14_CATALOG]={0};
 c1XAnimTree_t tree={0};
 c1XAnimTxn_t tx;
 c1amp14Group_t shape;
 c1att14Selection_t pose;
 const c1XAnimRow_t*row;
 const float scalar[3]={1,.2f,1},zero[3]={0,.2f,1};
 c1XAnimCommand_t cmd={C1XANIM_KNOB,group,0,group+1,1,.2f,1,1};
 unsigned i,best=0,column=0,leaf;
 c1att14Tree_t expected=*t;
 assert(C1XAnimInit(&tree,defs,&topology)&&C1AMP14_Group(&tree,1339,group,&shape));
 for(i=0;i<3*shape.width;i++){
  assert(C1AGM14_Build(t->bank[i],notes+i));
  meta[shape.node[4+i]]=notes+i;
 }
 /* No row has ever been fitted. An ordinary named knob has no leaf. */
 assert(C1XAnimStart(&tx,&tree)&&!C1XAnimCommandStage(&tx,&cmd,meta));
 C1XAnimDiscard(&tx);
 assert(!tree.live&&C1XAnimStart(&tx,&tree));
 assert(!C1AMP14_Select(&tx,1339,&shape,t->bank,yaw,step,height,zero,&pose)&&!tx.count);
 assert(C1AMP14_Select(&tx,1339,&shape,t->bank,yaw,step,height,scalar,&pose));
 assert(C1ATT14_SelectWidth(shape.width,&expected,yaw,step,height,&pose));
 for(i=1;i<3;i++)if(expected.node[1+i].goalWeight>expected.node[1+best].goalWeight)best=i;
 best=4+best*shape.width;
 for(i=1;i<shape.width;i++)
  if(expected.node[best+i].goalWeight>expected.node[best+column].goalWeight)column=i;
 leaf=shape.node[best+column];
 assert(C1XAC_NotifyLeaf(&tx,group)==leaf);
 meta[leaf]=NULL;
 assert(!C1XAnimCommandStage(&tx,&cmd,meta)&&tx.failed);
 C1XAnimDiscard(&tx);
 assert(!tree.live);
 meta[leaf]=notes+best+column-4;
 assert(C1XAnimStart(&tx,&tree)&&C1AMP14_Select(&tx,1339,&shape,t->bank,yaw,step,height,scalar,&pose));
 assert(C1XAnimCommandStage(&tx,&cmd,meta)&&!tree.live);
 row=C1XAnimRead(&tx,group);
 assert(row&&row->flag.descendant==leaf&&row->flag.token==group+1&&row->flag.cursor==0);
 assert(row->server.phase==0&&row->server.goalWeight==1&&row->server.remaining==.2f);
 assert(C1XAnimCommit(&tx));
 row=C1XAnimGet(&tree,leaf);
 assert(row&&row->server.goalWeight>0&&row->server.phase==0);
 C1XAnimDestroy(&tree);++starts;
}
static void validate(unsigned g){
 unsigned width=g<3?5:7,count=3*width,i,y,h,k;
 c1ar14Root_t*clips[21]={0};
 c1att14Tree_t t={0};
 float step=g<3?20.f:15.f;
 t.magic=C1ATT14_MAGIC;
 t.node[0].currentWeight=t.node[0].goalWeight=t.node[0].rate=1;
 for(i=0;i<count;i++){
  unsigned n,bytes,row=roots[g]+1+(2-i/width)*(1+width);
  void*data;
  assert(fread(&n,4,1,stdin)==1&&n==row+width-i%width);
  assert(c1asp14Definition[n].parent==row&&c1asp14Definition[row].parent==roots[g]);
  assert(c1asp14Definition[row].children==width&&c1asp14Definition[n].leaf>=0);
  assert(fread(&bytes,4,1,stdin)==1&&bytes&&bytes<16000000);
  data=malloc(bytes);
  assert(data&&fread(data,1,bytes,stdin)==bytes&&C1AR14_Decode(data,bytes,&clips[i]));
  free(data);t.bank[i]=clips[i];marks+=clips[i]->noteCount;statics+=!clips[i]->intervals;
  assert(clips[i]->flags&2);
 }
 for(i=1;i<4+count;i++)t.node[i].rate=1;
 for(i=4+count;i<25;i++)memset(t.node+i,0xa9,sizeof(*t.node));
 for(k=0;k<5;k++)for(y=0;y<21;y++){
  float yaw=(int)(y*7)-70.f;
  c1att14Selection_t s={0};
  c1att14Tree_t a=t,b;
  float mid,values[5];
  a.node[0].phase=clips[0]->intervals?k*.25f:0;
  b=a;
  assert(!C1ATT14_SelectWidth(6,&b,yaw,step,10,&s)&&!memcmp(&a,&b,sizeof(a)));
  b.bank[count-1]=NULL;
  assert(!C1ATT14_SelectWidth(width,&b,yaw,step,1000,&s));
  b=a;
  if(!C1ATT14_SelectWidth(width,&b,yaw,step,1000,&s)){
   printf("group=%u phase=%g yaw=%g failed\n",g,a.node[0].phase,yaw);
   fflush(stdout);exit(1);
  }
  assert(s.queriedRows==3&&s.endpoint==1&&s.upperRow==2&&s.yaw.lower<width);
  for(i=0;i<3;i++){
   c1ar14Sample_t lo,hi;
   unsigned leaf=i*width+s.yaw.lower;
   assert(C1AR14_SampleShort(clips[leaf],a.node[0].phase,&lo));
   hi=lo;
   if(s.yaw.fraction){
    assert(s.yaw.lower+1<width);
    assert(C1AR14_SampleShort(clips[leaf+1],a.node[0].phase,&hi));
   }
   mid=lo.translation[2]*(1-s.yaw.fraction)+hi.translation[2]*s.yaw.fraction;
   assert(fabsf(mid-s.rowHeight[i])<.00006f);
  }
  values[0]=s.rowHeight[0]-1;values[1]=(s.rowHeight[0]+s.rowHeight[1])*.5f;
  values[2]=s.rowHeight[1];values[3]=(s.rowHeight[1]+s.rowHeight[2])*.5f;values[4]=s.rowHeight[2]+1;
  for(h=0;h<5;h++){
   c1att14Tree_t v=a;
   c1att14Selection_t p;
   assert(C1ATT14_SelectWidth(width,&v,yaw,step,values[h],&p));
   assert(p.endpoint==(h==0?-1:h==4?1:0));
   assert(!memcmp(v.node+4+count,a.node+4+count,(21-count)*sizeof(*a.node)));
   if(h==1||h==3)assert(fabsf(p.heightFraction-.5f)<.0001f);
   if(width==7){
    c1att14Tree_t orig=a;
    c1att14Selection_t ref;
    assert(C1ATT14_Select(&orig,yaw,step,values[h],&ref));
    assert(!memcmp(&ref,&p,sizeof(ref))&&!memcmp(&orig,&v,sizeof(v)));
   }
   assert(!memcmp(&v.node[0],&a.node[0],sizeof(a.node[0])));
   for(i=0;i<count;i++)if(v.node[4+i].goalWeight>0){
    unsigned col=i%width;
    assert(col==p.yaw.lower||(p.yaw.fraction&&col==p.yaw.lower+1));
    assert(v.node[4+i].phase==a.node[0].phase);
   }
   sparse(g,&a,&v,yaw,step,values[h],&p);
    if(!k&&g%3==2)restart(roots[g],&t,yaw,step,values[h]);
   ++cases;
  }
 }
 for(i=0;i<count;i++)C1AR14_Free(clips[i]);
}
static void gun(void){
 c1aw14Skeleton_t *bones=NULL;
 c1ar14Root_t *root[3]={0};
 c1ab14Clip_t *decoded[3]={0};
 const c1ab14Clip_t *clips[3];
 float phases[3]={0},weights[3]={1,0,0},controls[3]={17,-8,3};
 c1aw14Pose_t base,actual,copy;
 for(unsigned i=0;i<4;i++){
  unsigned bytes;void*data;
  assert(fread(&bytes,4,1,stdin)==1&&bytes&&bytes<16000000);
  data=malloc(bytes);assert(data&&fread(data,1,bytes,stdin)==bytes);
  if(i==0)assert(C1AW14_Decode(data,bytes,&bones));
  else{
   unsigned n=i-1;
   assert(C1AB14_DecodePair(data,bytes,root+n,decoded+n));
   assert(root[n]->fps==30&&root[n]->bones==9&&!root[n]->noteCount);
   assert(root[n]->flags==(n==1?3:2));
   clips[n]=decoded[n];
  }
  free(data);
 }
 assert(root[2]->frames==10&&root[2]->intervals==9);
 unsigned samples=0;
 for(int i=0;i<=10;i++)for(int j=0;j<=10;j++)for(int k=0;k<=10-j;k++){
  phases[1]=(10-i)*.1f;phases[2]=i*.1f;
  weights[0]=(10-j-k)*.1f;weights[1]=j*.1f;weights[2]=k*.1f;
  assert(C1TAP14_SampleTracks(bones,clips,phases,weights,controls,&actual,3));
  assert(actual.bones==13);
  if(!k){
   assert(C1TAP14_SampleGun(bones,clips,phases,weights,controls,&base));
   assert(!memcmp(&actual,&base,sizeof(base)));
  }
  samples++;
 }
 copy=actual;weights[2]=-.1f;
 assert(!C1TAP14_SampleTracks(bones,clips,phases,weights,controls,&actual,3));
 weights[2]=1;phases[2]=1.01f;
 assert(!C1TAP14_SampleTracks(bones,clips,phases,weights,controls,&actual,3));
 phases[2]=.3f;clips[2]=NULL;
 assert(!C1TAP14_SampleTracks(bones,clips,phases,weights,controls,&actual,3));
 assert(!C1TAP14_SampleTracks(bones,clips,phases,weights,controls,&actual,4));
 assert(!memcmp(&actual,&copy,sizeof(copy)));
 for(int i=0;i<3;i++){C1AR14_Free(root[i]);C1AB14_Free(decoded[i]);}
 C1AW14_Free(bones);
 printf("PASS %u real MG42 gun blends, standing parity, rejected recovery data\n",samples);
}
int main(void){
 unsigned i;
 _setmode(_fileno(stdin),_O_BINARY);
 build();
 for(i=0;i<6;i++)validate(i);
 gun();
 assert(fgetc(stdin)==EOF);
 assert(starts==210);
 printf("PASS %u MG42 sparse pose commits, %u named restarts, 108 roots, %u static, %u marks\n",cases,starts,statics,marks);
 return 0;
}
"""


def payload(path):
    catalog = (ROOT / "src/qcommon/cod1_actor_source_pose_profile14.h").read_text(encoding="utf-8")
    index = catalog.split("c1asp14Source[C1ASP14_RESOURCES]={")[1].split("};")[0]
    clips = catalog.split("c1asp14Name[C1ASP14_RESOURCES]={")[1].split("};")[0]
    names = dict(zip(map(int, re.findall(r"\d+", index)), re.findall(r'"([^"]+)"', clips), strict=True))
    out = bytearray()
    with zipfile.ZipFile(path) as pak:
        files = {f.lower(): f for f in pak.namelist()}
        for role in ("aim", "fire"):
            assert pak.read(files[f"xanim/standmg42gun_{role}_foward"]) == pak.read(
                files[f"xanim/pronemg42gun_{role}_forward_medium"])
        for root in (1340, 1359, 1378, 1397, 1422, 1447):
            width = 5 if root < 1397 else 7
            for y in (2, 1, 0):
                for x in range(width, 0, -1):
                    n = root + 1 + y * (width + 1) + x
                    data = pak.read(files["xanim/" + names[n].lower()])
                    out.extend(struct.pack("<II", n, len(data)) + data)
        for key in ("xmodelparts/mg42_bipod1", "xanim/standmg42gun_aim_foward",
                    "xanim/standmg42gun_fire_foward", "xanim/pronemg42gun_recover_forward_medium"):
            data = pak.read(files[key])
            out.extend(struct.pack("<I", len(data)) + data)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--pak", type=Path, required=True, help="Local original pak0.pk3")
    args = parser.parse_args()
    buf = payload(args.pak)
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(ROOT / "src/qcommon"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, input=buf, check=True)


if __name__ == "__main__":
    main()
