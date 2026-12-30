"""Exercise the GAME sight pose sampler on two synthetic DObj parts and live XAnim rows.

The independent bank uses the ENGINE channel mapper for every clip. The
samplers, controller and final DObj builder operate on the same input rows.
This test does not require game assets or a running map.
"""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
OVERLAY = ROOT / "tools/source-revisions/campaign/src"


HEAD = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <assert.h>
#include "cod1_actor_source_channels14.h"
#include "cod1_actor_prone_pose_apply14.h"
#include "cod1_xanim_instance.h"
@ENGINE@
@COUNT@
/* Only ownership and the outer providers are synthetic. Clip pointers,
 * controller inputs and the sparse tree belong to this isolated fixture. */
typedef struct {c1ad14Resource_t*full;} C1FActorTagResource;
typedef struct{
 int sourcePose,now;
 int (*current)(void*);
 void*context;
 unsigned sourceRevision;
 struct {unsigned epoch;} actor;
 struct {int used;const c1atl14Node_t*nodes;} genericBefore;
 struct {struct {struct {unsigned boneCount;} summary;} dobj;struct {unsigned selectionSerial;int currentSource;} scriptedController;} actorBefore;
 struct {struct {unsigned slot;} entity;} lease;
} C1FActorTagCall;
typedef struct {uintptr_t body;} C1MapClipRead;
static struct {int integer;} g_debugMove;
static int cod1NativeDObjEnabled,task,fences,clips,disrupt;
static C1FActorTagCall frame;
static C1FActorTagResource resources;
static c1agt14Definition_t cod1GenericDefinitions[C1GA_COUNT];
static c1atl14Node_t dense[C1GA_COUNT];
static c1XAnimTree_t anim;
static uint16_t slots[C1GA_COUNT];
static c1XAnimRow_t rows[16];
static c1at14Resource_t model;
static c1aw14Skeleton_t raw[2];
static c1ad14Resource_t assembly;
static c1ab14Clip_t clip[8];
typedef struct {
 const void*source,*copy;
 size_t bytes;
 struct {unsigned bank;} eye;
} C1ALCall;
static C1ALCall borrow;
static unsigned char request[16],saved[16];
static int eligible,blocked,control,walkGates,ownerReads,tagReads;
static int ActorLookFence(void*p){(void)p;abort();return 0;}
static int ActorMapEyeScopeLocal(const C1FActorTagCall*c,const C1ALCall*v,int tags){
 assert(c==&frame&&c->sourcePose==3&&v==&borrow&&tags==1);
 assert(fences==1&&!clips);
 ++walkGates;
 return eligible&&!blocked&&!control;
}
static int ActorMapEyeTagMatches(const C1FActorTagCall*c,const C1ALCall*v){
 ++tagReads;
 return c->current==ActorLookFence&&c->context==v;
}
static int ActorMapLocalPoseOwned(const C1FActorTagCall*c){
 ++ownerReads;
 if(c->current!=ActorLookFence)return 1;
 return !blocked&&ActorMapEyeTagMatches(c,&borrow)&&
     !memcmp(request,saved,sizeof(saved))&&c->sourceRevision==borrow.eye.bank;
}
static int ActorMapClipRead(unsigned i,unsigned epoch,C1MapClipRead*out){
 assert(i&&i<=8&&epoch==5);
 if(disrupt==1&&i==2)model.part[0].skeleton.parent[0]=0;
 /* Fault injection at the second clip tests the checks which remain
  * inside the loop even when both borrowed addresses are unchanged. */
 if(i==2){
  if(disrupt==10)request[sizeof(request)-1]^=1;
  if(disrupt==11)saved[sizeof(saved)-1]^=1;
  if(disrupt==12)++frame.sourceRevision;
  if(disrupt==13)frame.context=NULL;
 }
 out->body=(uintptr_t)&clip[i-1];clips++;return !(disrupt==2&&i==3);
}
static const c1ab14Clip_t*ActorSightClip(C1FActorTagCall*c,unsigned i){
 assert(c==&frame&&i&&i<=8);++clips;
 return (disrupt==2&&i==3)?NULL:&clip[i-1];
}
static int ActorFaceTagFence(C1FActorTagCall*c){
 ++fences;
 if(fences==1){
  if(disrupt==6)eligible=0;
  if(disrupt==7)c->current=NULL;
  if(disrupt==8)return 0;
  if(disrupt==9)blocked=1;
 }
 if(!task&&fences==1&&disrupt==5)model.part[1].skeleton.parent[0]=2;
 return disrupt!=3||fences!=2;
}
#define ActorMapLocalProjection(c) 1
#define ActorMapSightUpdate() 1
#define ActorSightTagOwned(c,v) 1
#define ActorSightProjection(o) 1
#define ActorMapSightEnclosed(c) task
#define ActorMapTreeForLease(l) (&anim)
#define ActorFaceInitialSight(c) 1
#define ActorPronePosePacket(a,n,v) (memset(v,0,24),1)
#define ActorMapInitialBranches(c,t,b,n,k,o) C1AST14_Node(b,n,k,0,1,o,1,1,0)
#define G_Printf(...) abort()
'''
MAIN = r'''
static void prepare(int source,unsigned leaves,unsigned absent){
 unsigned i,j;
 c1dtModelInput_t in[2];
 memset(&frame,0,sizeof(frame));memset(&anim,0,sizeof(anim));
 memset(&assembly,0,sizeof(assembly));memset(&model,0,sizeof(model));
 memset(raw,0,sizeof(raw));memset(clip,0,sizeof(clip));
 memset(cod1GenericDefinitions,0,sizeof(cod1GenericDefinitions));
 memset(slots,0,sizeof(slots));memset(rows,0,sizeof(rows));memset(dense,0,sizeof(dense));
 for(i=0;i<2;++i){
  c1mrResource_t*r=model.part+i;
  c1aw14Skeleton_t*s=raw+i;
  s->magic=C1AW14_MAGIC;
  strcpy(r->modelName,i?"face":"frame");strcpy(r->partsName,"parts");
  r->skeleton.rootCount=1;r->skeleton.boneCount=i?13:51;
  for(j=0;j<r->skeleton.boneCount;j++){
   s->bindQ[j][3]=1;r->skeleton.parent[j]=j?(int)j-1:-1;
   snprintf(r->skeleton.boneName[j],sizeof(r->skeleton.boneName[j]),"bone%u",j+(i?50u:0u));
   r->skeleton.local[j].p[(i+j)%3]=.5f;
  }
  s->source=r->skeleton;in[i].resource=r;in[i].tagName=model.tag[i];assembly.raw[i]=s;
 }
 assert(C1DT_Build(in,2,&model.topology)==C1DT_OK);
 model.count=2;model.body=raw;assembly.assembly=&model;resources.full=&assembly;
 assert(model.topology.boneCount==64&&model.topology.bones[51].duplicateBone==50);
 frame.sourcePose=source;frame.actor.epoch=5;frame.genericBefore.used=1;
 frame.actorBefore.dobj.summary.boneCount=64;frame.genericBefore.nodes=dense;
 cod1GenericDefinitions[0].children=leaves?leaves:1;
 anim.count=C1GA_COUNT;anim.high=anim.live=leaves+1;
 anim.capacity=15;anim.rows=rows;anim.slots=slots;
 for(i=0;i<=leaves;i++){
  dense[i].currentWeight=i?1.f/leaves:1;
  if(task)dense[i].phase=i*.125f;
  slots[i]=(unsigned short)i+1;
  rows[i+1].generation=1;rows[i+1].server=dense[i];
  if(i){
   c1ab14Clip_t*c=clip+i-1;c->magic=C1AB14_MAGIC;c->intervals=8;c->bones=i%3?34:7;
   for(j=0;j<c->bones;j++){
    static uint16_t key[2]={0,8};
    static float trans[64][2][3];
    c1ab14Bone_t*t=c->bone+j;
    snprintf(t->name,sizeof(t->name),"BONE%u",absent&&j==0?71:(i*17+j)%63);
    t->simple=1;t->nt=2;t->ti=key;t->t=trans[j];
    trans[j][0][0]=j*.5f;trans[j][1][2]=-1.0f;
   }
  }
 }
 fences=clips=disrupt=0;
 eligible=blocked=control=walkGates=ownerReads=tagReads=0;
}
static c1aw14Pose_t posed;
static c1ab14Accumulator_t accum[128];
/* Independent front end for the known flat input tree. Build the expected
 * bank from its live rows, without a shared index or a compact row walk.
 * Compare every output byte, including untouched accumulator lanes. */
static void reference(unsigned bones){
 c1aw14Pose_t expected;
 c1ab14Accumulator_t check[128];
 c1ast14Bank_t bank;
 c1ast14Node_t nodes[9];
 float controller[6]={0};
 unsigned i;
 int partial=0;
 memset(check,0x77,sizeof(check));
 memset(&bank,0,sizeof(bank));bank.bones=bones;
 if(!frame.genericBefore.used||anim.live==1)memset(check,0,bones*sizeof(*check));
 else{
  assert(anim.live>=2&&anim.live<=9);
  nodes[0]=(c1ast14Node_t){0,-1,-1,1,0};
  for(i=1;i<anim.live;++i){
   const c1ab14Clip_t*t=clip+i-1;
   assert(CDS_Map(&model.topology,t,bank.map[i-1]));
   if(memchr(bank.map[i-1],127,t->bones))partial=1;
   bank.clip[i-1]=t;bank.count++;
   nodes[i]=(c1ast14Node_t){i,0,(int)i-1,dense[i].currentWeight,dense[i].phase};
  }
  assert(C1ASC14_Sample(&bank,nodes,anim.live,check,128,partial));
 }
 assert(C1APP14_Apply(&assembly,controller,check,bones));
 assert(!memcmp(accum,check,sizeof(check)));
 assert(C1AD14_Build(&assembly,check,bones,&expected));
 assert(!memcmp(&posed,&expected,sizeof(posed)));
}
static int attempt(void){
 unsigned bones=77;
 int ok;
 memset(accum,0x77,sizeof(accum));
 ok=ActorMapSightPose(&frame,&resources,accum,&bones);
 if(!ok){assert(bones==77);return 0;}
 assert(bones==64);
 assert(C1AD14_Build(&assembly,accum,bones,&posed));reference(bones);return 1;
}
static int lookAttempt(unsigned n,int absent,int edit,int baseline){
 task=0;prepare(3,n,absent);
 memset(request,70,sizeof(request));memcpy(saved,request,sizeof(saved));
 borrow.source=request;borrow.copy=saved;borrow.bytes=sizeof(request);
 borrow.eye.bank=frame.sourceRevision=14;
 frame.current=ActorLookFence;frame.context=&borrow;
 eligible=1;control=baseline;disrupt=edit;
 if(edit==4)model.part[0].skeleton.parent[0]=7;
 return attempt();
}
static void verifyLookWalk(void){
 int n=0;
 for(unsigned absent=0;absent<2;++absent)for(unsigned leaves=0;leaves<=8;++leaves){
  assert(lookAttempt(leaves,absent,0,1));
  assert(clips==leaves&&fences==2&&ownerReads==leaves&&tagReads==leaves);
  assert(lookAttempt(leaves,absent,0,0));
  assert(clips==leaves&&fences==2&&walkGates==1&&!ownerReads&&tagReads==leaves);
  ++n;
 }
 for(int edit=1;edit<=13;++edit){
  int old=lookAttempt(4,0,edit,1),calls=fences,seen=clips,matches=tagReads;
  int fresh=lookAttempt(4,0,edit,0);
  assert(fresh==old&&calls==fences&&seen==clips&&matches==tagReads);
  if(edit==6||edit==7)assert(fresh&&ownerReads==4&&clips==4);
  else assert(!fresh);
  if(edit==7||edit==8)assert(!walkGates);
  if(edit==8)assert(!clips&&!ownerReads&&fences==1);
  if(edit==9)assert(!clips&&ownerReads==1&&fences==1);
  if(edit>=10)assert(clips==2&&tagReads==3&&!ownerReads&&fences==1);
  ++n;
 }
 assert(n==31);
 printf("PASS %d Look leaf ownership comparisons\n",n);
}
static void verify(void){
 int count=0,rejected=0;
 for(unsigned source=2;source<=3;source++)for(unsigned live=0;live<=(source==2);live++){
  task=live;
  for(unsigned absent=0;absent<2;absent++)for(unsigned n=0;n<=8;n++){
   prepare(source,n,absent);if(!attempt()){fprintf(stderr,"source %u live %u absent %u n %u\n",source,live,absent,n);abort();}
   assert(clips==n&&fences==(live?0:2));
   assert(!walkGates&&ownerReads==(source==3?n:0));
   ++count;
  }
  for(int bad=1;bad<=15;bad++){
   prepare(source,4,0);
   switch(bad){
    case 1:if(source==2)continue;disrupt=1;break;
    case 2:disrupt=2;break;
    case 3:if(live)continue;disrupt=3;break;
    case 4:model.part[0].skeleton.parent[0]=7;break;
    case 5:if(live)continue;disrupt=5;break;
    case 6:clip[1].magic=0;break;
    case 7:clip[2].bone[0].name[0]=(char)128;break;
    case 8:dense[2042].currentWeight=NAN;break;
    case 9:dense[2033].phase=-0.001f;break;
    case 10:cod1GenericDefinitions[1972].parent=1972;break;
    case 11:slots[1]=0;break;
    case 12:rows[1].server.phase=.5f;break;
    case 13:clip[3].bones=128;break;
    case 14:frame.actorBefore.dobj.summary.boneCount=0;break;
    case 15:clip[3].bone[5].ti=NULL;break;
   }
   if(attempt()){fprintf(stderr,"unexpected success %u %u %u\n",source,live,bad);abort();}
   ++rejected;
  }
 }
 /* Inactive rows are still validated. The first and last group overlap
  * the dense loop's short tail at different offsets for different live counts. */
 task=1;prepare(2,3,0);
 for(unsigned i=4;i<C1GA_COUNT;++i){
  dense[i].currentWeight=-0.f;dense[i].phase=-0.f;
 }
 assert(attempt());++count;
 /* Each lane belongs to the first otherwise all-zero group. */
 for(unsigned i=4;i<8;i++){
  dense[i].phase=NAN;assert(!attempt());dense[i].phase=-0.f;
 }
 for(unsigned i=4;i<C1GA_COUNT;++i){
  cod1GenericDefinitions[i].parent=i;
  assert(!attempt());cod1GenericDefinitions[i].parent=0;
  dense[i].currentWeight=NAN;assert(!attempt());dense[i].currentWeight=-0.f;
  dense[i].phase=INFINITY;assert(!attempt());dense[i].phase=0;
  rejected+=3;
 }
 assert(attempt());++count;
 prepare(2,0,0);frame.genericBefore.used=0;
 anim.high=anim.live=anim.capacity=0;anim.rows=NULL;
 assert(attempt());++count;
 anim.live=1;assert(!attempt());++rejected;
 assert(count==57&&rejected==6264);
 printf("PASS %d exact poses, %d invalid inputs and 4 NaN phases in zero-weight rows\n",count,rejected);
}
int main(void){verify();verifyLookWalk();return 0;}
'''


def source(relative):
    path = OVERLAY / relative
    return (path if path.exists() else ROOT / "src" / relative).read_text(encoding="utf-8")


def function(text, name):
    start = text.index("static int " + name + "(")
    return text[start:text.index("\n}", start) + 2]


def build(poison):
    engine = source("server/sv_cod1_play_api.inc")
    mapper = "\n".join(function(engine, name) for name in ("CDS_NamesValid", "CDS_Map"))
    host = source("game/gsc_host/g_cod1_actor_generic_host.inc")
    count = next(line for line in host.splitlines() if line.startswith("#define C1GA_COUNT "))
    pose = function(source("game/gsc_host/g_cod1_actor_map_sight_pose.inc"), "ActorMapSightPose")
    assert "bank.count=0;" in pose and "memset(&bank,0,sizeof(bank))" not in pose
    assert pose.index("bank.count>=C1AST14_LEAVES") < pose.index("memset(bank.map[bank.count]")
    if poison:
        # Keep every unissued byte poisoned. On source 3 the tail of each
        # issued map still matches a previously zeroed full bank.
        boundary = " if(!bank.count){"
        check = """
 if(c->sourcePose==3){
  for(unsigned k=0;k<bank.count;++k){
   assert(bank.clip[k]);
   for(unsigned j=bank.clip[k]->bones;j<128;++j)assert(!bank.map[k][j]);
  }
  for(unsigned k=bank.count;k<C1AST14_LEAVES;++k){
   for(unsigned j=0;j<128;++j)assert(bank.map[k][j]==0xcd);
   const unsigned char*p=(const unsigned char*)(bank.clip+k);
   for(unsigned j=0;j<sizeof(*bank.clip);++j)assert(p[j]==0xcd);
  }
 }
"""
        assert pose.count(boundary) == 1
        pose = pose.replace(boundary, check + boundary)
        declaration = " c1ast14Bank_t bank;"
        assert pose.count(declaration) == 1
        pose = pose.replace(declaration, declaration + "\n memset(&bank,0xcd,sizeof(bank));")
    look = source("game/gsc_host/g_cod1_actor_look_host.inc")
    start = look.index("#define C1_ACTOR_LOOK_LEAF_OWNER 1")
    end = look.index("\n}", look.index("static int ActorMapEyeLeafMatches(", start))
    helper = look[start:end+2]
    return HEAD.replace("@COUNT@", count).replace("@ENGINE@", mapper) + helper + "\n" + pose + "\n" + MAIN


def stage(folder, code):
    # Resolve each nested local header through the same revision overlay.
    queue = [(folder / "qcommon", code)]
    while queue:
        base, text = queue.pop()
        for name in re.findall(r'^\s*#include\s+"([A-Za-z0-9_./]+\.h)"', text, re.MULTILINE):
            target = (base / name).resolve()
            relative = target.relative_to(folder)
            if not target.exists():
                body = source(relative)
                target.parent.mkdir(exist_ok=True, parents=True)
                target.write_text(body, encoding="utf-8")
                queue.append((target.parent, body))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--poison", action="store_true", help="Prefill the local clip bank with nonzero bytes")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2", "/Ob2", "/arch:SSE2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work).resolve()
        code = build(args.poison)
        stage(path, code)
        (path / "sight.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise", *flags,
                        "/Iqcommon", "sight.c", "/link", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "sight.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
