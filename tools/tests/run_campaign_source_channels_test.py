"""Verify GAME and CGAME ordered DObj bindings against the ENGINE mapper."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "cod1_actor_source_channels14.h"

@ENGINE@

static c1at14Resource_t model;
static c1ad14Resource_t resource;
static c1ab14Clip_t clip,trimmed;
static c1ast14Bank_t bank;
static c1ast14Node_t nodes[2]={{0,-1,-1,1,0},{1,0,0,1,0}};
static unsigned rnd=42;
static unsigned pick(unsigned count){rnd=rnd*1664525u+1013904223u;return (rnd>>8)%count;}
static void part(unsigned index,unsigned count){
 c1dtTopology_t *top=&model.topology;
 c1dtModel_t *m=top->models+index;
 c1mrResource_t *asset=model.part+index;
 c1mrSkeleton_t *s=&asset->skeleton;
 strcpy(asset->modelName,"fixture");strcpy(asset->partsName,"bind");
 s->boneCount=count;s->rootCount=1;s->parent[0]=-1;
 m->firstBone=top->boneCount;m->resource=asset;m->boneCount=count;
 top->boneCount+=count;top->modelCount=index+1;model.count=index+1;
}
static void reset(void){
 memset(&model.topology,0,sizeof(model.topology));
 resource.assembly=&model;
 clip.magic=C1AB14_MAGIC;
}
static void visit(void){
 c1asc14Walk_t walk;
 unsigned char a[128],b[128],saved[128];
 unsigned i;
 memset(&walk,0xd1,sizeof(walk));walk.owner=NULL;
 reset();part(0,40);part(1,16);
 for(i=0;i<56;i++){
  sprintf(model.part[i>=40].skeleton.boneName[i<40?i:i-40],"bone%u",i);
  sprintf(clip.bone[i].name,"BONE%u",i);
 }
 for(i=1;i<=56;i++){
  clip.bones=i;memset(a,0x59,128);memset(b,0x59,128);
  assert(CDS_Map(&model.topology,&clip,a));
  assert(C1ASC14_MapVisit(&resource,&clip,b,&walk)==C1ASC14_FULL);
  assert(!memcmp(a,b,128)&&walk.indexed==(i>=16));
 }
 memcpy(saved,b,128);
 clip.bone[3].name[0]=(char)128;
 assert(!C1ASC14_MapVisit(&resource,&clip,b,&walk)&&!memcmp(saved,b,128));
 clip.bone[3].name[0]='B';
 assert(!C1ASC14_MapVisit(&resource,&clip,(unsigned char*)&walk,&walk));
 assert(!C1ASC14_MapVisit(&resource,&clip,(unsigned char*)&clip,&walk));
 {c1ad14Resource_t other=resource;
  assert(!C1ASC14_MapVisit(&other,&clip,b,&walk)&&!memcmp(saved,b,128));}
 /* An intervening call ends the walk, even with the same address. */
 walk.owner=NULL;
 model.part[0].skeleton.boneName[0][0]='x';
 assert(C1ASC14_MapVisit(&resource,&clip,b,&walk)==C1ASC14_PARTIAL&&b[0]==127);
 walk.owner=NULL;
 model.part[0].skeleton.parent[0]=0;
 assert(!C1ASC14_MapVisit(&resource,&clip,b,&walk));
 memset(&model,0,sizeof(model));memset(&clip,0,sizeof(clip));
}
static void compare(const c1ab14Clip_t *input,int expected){
 unsigned i,n=input->bones;
 unsigned char a[128],b[128];
 memset(a,253,128);memset(b,253,128);
 assert(CDS_Map(&model.topology,input,a));
 assert(C1ASC14_Map(&resource,input,b)==expected);
 assert(!memcmp(a,b,128));
 for(i=n;i<128;i++)assert(b[i]==253);
}
static void animated(const c1ab14Clip_t *input){
 unsigned i,p;
 c1ab14Accumulator_t a[128],b[128];
 reset();part(0,8);part(1,11);
 assert(input->bones==20);
 for(i=1;i<20;i++){
  char *name=model.part[i>8].skeleton.boneName[i>8?i-9:i-1];unsigned j;
  strcpy(name,input->bone[i].name);
  for(j=0;name[j];j++)if(name[j]>='A'&&name[j]<='Z')name[j]+='a'-'A';
 }
 compare(input,C1ASC14_PARTIAL);
 trimmed=*input;trimmed.bones=19;
 memcpy(trimmed.bone,input->bone+1,19*sizeof(input->bone[0]));
 compare(&trimmed,C1ASC14_FULL);
 bank.bones=19;bank.count=1;
 for(p=0;p<=128;p++){
  nodes[1].phase=(float)p/128;
  bank.clip[0]=input;
  assert(C1ASC14_Map(&resource,input,bank.map[0])==C1ASC14_PARTIAL);
  assert(bank.map[0][0]==127);
  for(i=1;i<20;i++)assert(bank.map[0][i]==i-1);
  assert(!C1ASC14_Sample(&bank,nodes,2,a,128,0));
  assert(C1ASC14_Sample(&bank,nodes,2,a,128,1));
  assert(!C1ASC14_Sample(&bank,nodes,2,a,18,1));
  bank.map[0][0]=126;assert(!C1ASC14_Sample(&bank,nodes,2,b,128,1));
  bank.map[0][0]=0;assert(!C1ASC14_Sample(&bank,nodes,2,b,128,1));
  bank.clip[0]=&trimmed;
  assert(C1ASC14_Map(&resource,&trimmed,bank.map[0])==C1ASC14_FULL);
  assert(C1ASC14_Sample(&bank,nodes,2,b,128,0));
  assert(!memcmp(a,b,19*sizeof(a[0])));
  for(i=0;i<19;i++)assert(a[i].weight==1);
 }
}
static void cache(void){
 static c1asc14Cache_t first,second;
 unsigned n,k;
 unsigned char a[128],b[128],saved[128];
 assert(sizeof(first)<40000&&C1ASP14_RESOURCES>C1ASC14_SLOTS);
 memset(&first,0xff,sizeof(first));
 C1ASC14_Reset(&first);
 for(n=0;n<C1ASP14_RESOURCES;n++){
  unsigned mode=1+(n&1);
  for(k=0;k<128;k++)a[k]=(unsigned char)(n*3+k*5);
  memset(b,0x71,sizeof(b));memcpy(saved,b,sizeof(b));
  assert(!C1ASC14_Find(&first,n,b)&&!memcmp(saved,b,128));
  C1ASC14_Remember(&first,n,mode,a);
  assert(C1ASC14_Find(&first,n,b)==mode&&!memcmp(a,b,128));
  if(n>=C1ASC14_SLOTS){
   assert(!C1ASC14_Find(&first,n-C1ASC14_SLOTS,b)&&!memcmp(a,b,128));
   assert(C1ASC14_Find(&first,n-C1ASC14_SLOTS+1,b)==1+((n+1)&1));
  }
  assert(!C1ASC14_Find(&second,n,b));
 }
 n=C1ASP14_RESOURCES-1;
 k=first.next;
 C1ASC14_Remember(&first,n,C1ASC14_PARTIAL,saved);
 assert(first.next==k&&C1ASC14_Find(&first,n,b)==C1ASC14_PARTIAL&&!memcmp(saved,b,128));
 C1ASC14_Remember(&second,n,C1ASC14_FULL,a);
 C1ASC14_Remember(&second,n,0,saved);
 C1ASC14_Remember(&second,n+1,C1ASC14_FULL,saved);
 C1ASC14_Reset(&first);
 for(k=0;k<=C1ASP14_RESOURCES;k++)assert(!C1ASC14_Find(&first,k,b));
 assert(!C1ASC14_Find(&second,n+1,b));
 assert(C1ASC14_Find(&second,n,b)==C1ASC14_FULL&&!memcmp(a,b,128));
 printf("Binding cache %u vs %u bytes per model, %u resources\n",
  (unsigned)sizeof(first),129*C1ASP14_RESOURCES,C1ASP14_RESOURCES);
}
/* Resolve 127 collisions in the final bucket. The first occurrence of a
 * physical name wins even inside a single model. The last matching
 * clip channel wins independently. Every lookup is rebuilt after edits. */
static void physical_order(void){
 unsigned i,n=0,serial=0;
 unsigned char map[128],saved[128];
 char name[32];
 reset();part(0,64);part(1,63);clip.bones=127;
 while(n<127){
  sprintf(name,"joint_%u",serial++);
  assert(serial<200000);
  if(C1ASC14_Key(name,(unsigned)strlen(name))!=C1DT_NAME_SLOTS-1)continue;
  strcpy(model.part[n/64].skeleton.boneName[n%64],name);
  strcpy(clip.bone[n].name,name);
  ++n;
 }
 compare(&clip,C1ASC14_FULL);
 strcpy(model.part[1].skeleton.boneName[62],model.part[0].skeleton.boneName[4]);
 strcpy(model.part[0].skeleton.boneName[5],model.part[0].skeleton.boneName[4]);
 strcpy(clip.bone[91].name,clip.bone[4].name);clip.bone[91].name[0]='J';
 compare(&clip,C1ASC14_PARTIAL);
 memset(map,233,sizeof(map));assert(C1ASC14_Map(&resource,&clip,map)==C1ASC14_PARTIAL);
 assert(map[4]==127&&map[5]==127&&map[91]==4&&map[126]==127&&map[127]==233);
 strcpy(model.part[0].skeleton.boneName[4],"renamed");
 compare(&clip,C1ASC14_PARTIAL);
 assert(C1ASC14_Map(&resource,&clip,map)==C1ASC14_PARTIAL&&map[91]==5);
 memcpy(saved,map,sizeof(saved));
 for(i=0;i<127;i++){
  char prior=clip.bone[i].name[0];
  clip.bone[i].name[0]=(char)128;
  assert(!C1ASC14_Map(&resource,&clip,map)&&!memcmp(map,saved,sizeof(map)));
  clip.bone[i].name[0]=prior;
 }
 memset(model.part[1].skeleton.boneName[0],'z',sizeof(model.part[1].skeleton.boneName[0]));
 assert(!C1ASC14_Map(&resource,&clip,map)&&!memcmp(map,saved,sizeof(map)));
 memset(&model,0,sizeof(model));memset(&clip,0,sizeof(clip));
}
static void boundaries(void){
 unsigned i,n=sizeof(clip.bone[0].name);
 unsigned char result[128];
 if(n>C1MR_NAME_MAX)n=C1MR_NAME_MAX;
 reset();part(0,32);clip.bones=16;
 for(i=0;i<clip.bones;i++){
  sprintf(clip.bone[i].name,"joint%u",i);
  strcpy(model.part[0].skeleton.boneName[i],clip.bone[i].name);
 }
 /* Extra unnamed physical bones are legal. Exercise both short key
  * lengths and the longest terminated clip name on the indexed path. */
 strcpy(clip.bone[0].name,"A");strcpy(model.part[0].skeleton.boneName[0],"a");
 strcpy(clip.bone[1].name,"BB");strcpy(model.part[0].skeleton.boneName[1],"bb");
 memset(clip.bone[2].name,'X',n-1);clip.bone[2].name[n-1]=0;
 memset(model.part[0].skeleton.boneName[2],'x',n-1);
 model.part[0].skeleton.boneName[2][n-1]=0;
 compare(&clip,C1ASC14_FULL);
 model.part[0].skeleton.boneName[2][1]='z';
 compare(&clip,C1ASC14_PARTIAL);
 assert(C1ASC14_Map(&resource,&clip,result)==C1ASC14_PARTIAL&&result[2]==127);
 model.part[0].skeleton.boneName[2][1]='x';
 compare(&clip,C1ASC14_FULL);
 memset(&model,0,sizeof(model));memset(&clip,0,sizeof(clip));
}
int main(int argc,char **argv){
 visit();
 boundaries();
 cache();
 physical_order();
 unsigned i,j,k;
 unsigned char map[128],saved[128];
 static float translations[20][2][3];
 static uint16_t key[2]={0,8};
 reset();part(0,2);part(1,1);
 strcpy(model.part[0].skeleton.boneName[0],"jaw");
 strcpy(model.part[0].skeleton.boneName[1],"jaw");
 strcpy(model.part[1].skeleton.boneName[0],"jaw");
 clip.bones=3;
 strcpy(clip.bone[0].name,"JAW");strcpy(clip.bone[1].name,"extra");strcpy(clip.bone[2].name,"Jaw");
 compare(&clip,C1ASC14_PARTIAL);
 assert(C1ASC14_Map(&resource,&clip,map)==C1ASC14_PARTIAL);
 assert(map[0]==127&&map[1]==127&&map[2]==0);
 memset(map,111,128);memcpy(saved,map,128);
 assert(!C1ASC14_Map(&resource,&clip,(unsigned char*)&clip));
 model.topology.models[1].firstBone=1;assert(!C1ASC14_Map(&resource,&clip,map));
 model.topology.models[1].firstBone=2;
 clip.bone[0].name[0]=0;assert(!C1ASC14_Map(&resource,&clip,map));
 clip.bone[0].name[0]=(char)128;assert(!C1ASC14_Map(&resource,&clip,map));
 memset(clip.bone[0].name,'x',sizeof(clip.bone[0].name));assert(!C1ASC14_Map(&resource,&clip,map));
 assert(!memcmp(map,saved,128));
 for(i=0;i<4096;i++){
  unsigned models=1+pick(8);
  reset();
  for(j=0;j<models;j++){
   unsigned count=1+pick(15);part(j,count);
   for(k=0;k<count;k++)sprintf(model.part[j].skeleton.boneName[k],"bone%u",pick(60));
  }
  clip.bones=1+pick(127);
  for(j=0;j<clip.bones;j++)sprintf(clip.bone[j].name,pick(2)?"Bone%u":"bone%u",pick(80));
  assert(CDS_Map(&model.topology,&clip,map));
  compare(&clip,memchr(map,127,clip.bones)?C1ASC14_PARTIAL:C1ASC14_FULL);
 }
 clip.bones=20;clip.intervals=8;
 for(i=0;i<20;i++){
  c1ab14Bone_t *t=clip.bone+i;
  sprintf(t->name,"extra%u",i);
  t->simple=1;t->nt=2;t->ti=key;t->t=translations[i];
  for(j=0;j<3;j++){t->t[0][j]=(float)i;t->t[1][j]=(float)(i*2+j);}
 }
 animated(&clip);
 if(argc==2){
  unsigned char data[65536];size_t bytes;
  c1ab14Clip_t *local=NULL;
  FILE *f=fopen(argv[1],"rb");assert(f);
  bytes=fread(data,1,sizeof(data),f);assert(feof(f));fclose(f);
  assert(C1AB14_Decode(data,bytes,&local));animated(local);C1AB14_Free(local);
 }
 printf("PASS 4096 mappings, 129 phases x %d clips, duplicate, malformed and absent channels\n",argc);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--clip", type=Path, help="Local twenty-channel clip with one absent leading track")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    source = (ROOT / "src/server/sv_cod1_play_api.inc").read_text(encoding="utf-8")
    def function(name):
        start = source.index("static int " + name + "(")
        return source[start:source.index("\n}", start) + 2]
    code = FIXTURE.replace("@ENGINE@", function("CDS_NamesValid") + "\n" + function("CDS_Map"))
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "src/qcommon"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        cmd = [path / "work.exe"]
        if args.clip:
            cmd.append(args.clip.resolve())
        subprocess.run(cmd, cwd=path, check=True)


if __name__ == "__main__":
    main()
