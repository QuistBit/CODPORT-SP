"""Recompose registered GAME models and compare with raw, independent DObj builds."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_dobj_bone_query_test as training
from run_campaign_actor_tag_query_test import block, read
from run_render_material_efx_sampling import ROOT, stage


def source():
    tags = read("actor_face_tags.inc")
    clips = read("turret_animation_bank.inc")
    extent = block(clips, "typedef struct {uintptr_t lo,hi;} TurretClipExtent;",
                   "static TurretClipExtent cod1TurretExtent;")
    index = (block(read("actor_registry.inc"), "static inline int ActorOverlap(", "static int ActorArguments(") +
             block(clips, "static int TurretClipRange(", "static void TurretBankReset(") +
             block(tags, "static int ActorFaceTagResourceRanges(", "static int ActorFaceTagPrivate("))
    query = (ROOT / "tools/tests/dobj_bone_query_test.c").read_text(encoding="utf-8")
    fields = block(tags, "typedef struct C1FActorTagResource", "static uint64_t ActorSourceTagRevision(")
    assert "int buildingComposition;" in fields
    return (TEST.replace("@WITNESS@", block(query, "typedef struct {\n    unsigned magic,tick,slot,generation,kind,models,bone,bones;",
                                            "static void controlled_eye("))
                .replace("@EXTENT@", extent).replace("@INDEX@", index)
                .replace("@RESET@", block(tags, "static void ActorFaceTagReset(", "static int ActorFaceTagUninterrupted("))
                .replace("@READ@", block(tags, "static void *ActorFaceTagRead(", "static const c1ast14Bank_t *ActorFaceTagBank("))
                .replace("@RELEASE@", block(tags, "static void ActorFaceTagRelease(", "/* A physical read")))


TEST = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include "src/qcommon/cod1_dobj_bone_query.h"
#define CHECK(x) assert(x)
@WITNESS@
/* Only the FS and the unrelated owner state are fixtures. Read, release,
 * map reset, cache lookup, assembly, topology and all poses use production. */
#define COD1_ACTOR_CAPACITY 1
#define FS_READ 0
#define Com_sprintf snprintf
typedef int fileHandle_t;
typedef struct { char model[128],tag[128]; } Descriptor;
typedef struct { unsigned descriptorCount; Descriptor descriptors[8]; } cod1ActorModelComposition_t;
@EXTENT@
typedef struct C1FActorTagResource {
 struct C1FActorTagResource *next;
 uint64_t epoch;
 cod1ActorModelComposition_t composition;
 c1ad14Resource_t *full;
 TurretClipExtent storage;
} C1FActorTagResource;
typedef struct {
 struct { uint64_t epoch; } actor;
 struct { cod1ActorModelComposition_t modelComposition; } actorBefore;
 void *models[8],*parts[8],*readBuffer;
 size_t modelBytes[8],partBytes[8],readBytes;
 c1ad14Resource_t *stageFull;
 C1FActorTagResource *stageResource;
 int buildingComposition;
 uint64_t serial;
} C1FActorTagCall;

static C1FActorTagResource *cod1FaceTagResources;
static uint64_t cod1FaceTagBusy,cod1FaceTagSerial;
static int cod1FaceTagExhausted;
static C1FActorTagCall *cod1FaceTagOperation;
static int opens,closes,fences,interrupt,failOpen,retired;
static int comparisons;
static c1at14Input_t files[8];
static char paths[16][256];
static void ActorFaceBonesRetire(unsigned index){assert(!index);++retired;}
@INDEX@
@RESET@
static int ActorFaceTagFence(C1FActorTagCall *c){
 if(++fences==interrupt)ActorFaceTagReset();
 return c->serial==cod1FaceTagSerial;
}
static int trap_FS_FOpenFile(const char *path,int *fd,int mode){
 unsigned k;
 assert(mode==FS_READ);
 ++opens;if(opens==failOpen)return -1;
 for(k=0;k<2*witness.models;k++)if(!strcmp(paths[k],path)){
  *fd=k+1;
  return (int)(k%2?files[k/2].partsBytes:files[k/2].modelBytes);
 }
 return -1;
}
static void trap_FS_Read(void *p,int n,int fd){
 int k=fd-1;
 assert(n==(int)(k%2?files[k/2].partsBytes:files[k/2].modelBytes));
 memcpy(p,k%2?files[k/2].parts:files[k/2].model,n);
}
static void trap_FS_FCloseFile(int fd){assert(fd>0);++closes;}
@READ@
@RELEASE@
static void compare(const c1ad14Resource_t *model,const c1at14Input_t file[8],unsigned n,int captured){
 c1ad14Resource_t *reference=NULL;
 static c1aw14Pose_t actual,expected;
 static c1DObjBones_t cache;
 unsigned i;
 assert(C1AD14_Create(file,n,&reference));
 const c1at14Resource_t *a=model->assembly,*b=reference->assembly;
 assert(a->count==n&&a->topology.boneCount==b->topology.boneCount);
 for(i=0;i<n;++i){
  assert(!memcmp(a->part+i,b->part+i,sizeof(a->part[i])));
  assert(!memcmp(a->bind+i,b->bind+i,sizeof(a->bind[i])));
  assert(!strcmp(a->tag[i],b->tag[i]));
  assert(!memcmp(model->raw[i],reference->raw[i],sizeof(*model->raw[i])));
 }
 assert(C1AD14_Build(model,witness.accum,a->topology.boneCount,&actual));
 assert(C1AD14_Build(reference,witness.accum,b->topology.boneCount,&expected));
 assert(!memcmp(&actual,&expected,sizeof(actual)));
 if(captured){
  float placed[16];
  assert(actual.bones==witness.bones);
  for(i=0;i<actual.bones;i++){
   assert(!memcmp(actual.q[i],witness.pose.q[i],sizeof(actual.q[i])));
   assert(!memcmp(actual.matrix[i],witness.pose.matrix[i],sizeof(actual.matrix[i])));
  }
  assert(C1DObjBonesReset(&cache,model,witness.generation));
  c1DObjBonePlan_t plan;
  assert(C1DObjPlanBone(&cache,witness.bone,&plan));
  if(plan.count){
   c1ab14Accumulator_t compact[128];
   for(i=0;i<plan.count;i++)compact[i]=witness.accum[plan.bone[i]];
   assert(C1DObjBuildBones(&cache,&plan,compact));
  }
  assert(C1DObjWorldTag(&cache,witness.bone,witness.origin,witness.angles,placed));
  assert(!memcmp(placed,witness.world,sizeof(placed)));
  assert(C1DObjBonesReset(&cache,NULL,0));
 }
 C1AD14_Free(reference);++comparisons;
}
static C1FActorTagResource *query(uint64_t epoch,const char *order,const char *lastTag,
 int expected,int reads,int resetAt,int refuseAt,int hit){
 C1FActorTagCall *c=calloc(1,sizeof(*c));
 unsigned i,n=(unsigned)strlen(order);
 c1at14Input_t file[8]={0};
 assert(c&&n>0&&n<=8&&!cod1FaceTagBusy&&!cod1FaceTagOperation);
 c->actor.epoch=cod1FaceTagBusy=epoch;
 cod1FaceTagOperation=c;
 c->serial=cod1FaceTagSerial;
 c->actorBefore.modelComposition.descriptorCount=n;
 for(i=0;i<n;++i){
  unsigned k=order[i]-'0';
  assert(k<witness.models);
  file[i]=files[k];
  if(i==n-1&&lastTag)file[i].tag=lastTag;
  strcpy(c->actorBefore.modelComposition.descriptors[i].model,paths[2*k]);
  strcpy(c->actorBefore.modelComposition.descriptors[i].tag,file[i].tag);
 }
 opens=closes=fences=0;interrupt=resetAt;failOpen=refuseAt;
 C1FActorTagResource *r=ActorFaceTagResource(c);
 assert(!!r==expected&&opens==reads&&closes==reads-!!refuseAt);
 assert(!!c->buildingComposition==!hit);
 if(hit)assert(!fences);
 if(r){
  const C1FActorTagResource *s;
  for(s=cod1FaceTagResources;s;s=s->next){
   assert(ActorFaceTagListMayOverlap(cod1FaceTagResources,s,sizeof(*s)));
   assert(ActorFaceTagListMayOverlap(cod1FaceTagResources,s->full,sizeof(*s->full)));
   assert(ActorFaceTagListMayOverlap(cod1FaceTagResources,s->full->assembly,sizeof(*s->full->assembly)));
   for(i=0;i<8;i++)if(s->full->raw[i])
    assert(ActorFaceTagListMayOverlap(cod1FaceTagResources,s->full->raw[i],sizeof(*s->full->raw[i])));
  }
 }
 if(resetAt)assert(fences>=resetAt&&!cod1FaceTagResources);
 ActorFaceTagRelease(c);
 assert(!cod1FaceTagOperation&&!cod1FaceTagBusy);
 if(r)compare(r->full,file,n,!lastTag&&!strcmp(order,"0123"));
 return r;
}
static void reject_incomplete(const c1ad14Resource_t *model){
 c1at14Input_t in=files[0];
 c1at14RegisteredPart_t p={model->assembly->part,model->assembly->bind,model->raw[0]};
 c1ad14Resource_t *out=NULL;
 assert(!C1AD14_CreateRegistered(&in,1,&p,&out)&&!out);
 in.model=in.parts=NULL;in.modelBytes=in.partsBytes=0;
 in.modelName=files[1].modelName;
 assert(!C1AD14_CreateRegistered(&in,1,&p,&out)&&!out);
 in.modelName=files[0].modelName;in.partsName=files[1].partsName;
 assert(!C1AD14_CreateRegistered(&in,1,&p,&out)&&!out);
 in.partsName=files[0].partsName;p.raw=NULL;
 assert(!C1AD14_CreateRegistered(&in,1,&p,&out)&&!out);
 p.raw=model->raw[0];p.bind=NULL;
 assert(!C1AD14_CreateRegistered(&in,1,&p,&out)&&!out);
 p.bind=model->assembly->bind;p.model=NULL;
 assert(!C1AD14_CreateRegistered(&in,1,&p,&out)&&!out);
 assert(!C1AD14_CreateRegistered(&in,0,&p,&out)&&!out);
 assert(!C1AD14_CreateRegistered(&in,9,&p,&out)&&!out);
}
static void run(void){
 FILE *f=fopen("witness.bin","rb");
 assert(f&&fread(&witness,sizeof(witness),1,f)==1&&witness.models==4);
 fclose(f);
 for(int i=0;i<4;i++){
  files[i].modelName=witness.model[i];files[i].partsName=witness.parts[i];
  files[i].tag=witness.attachment[i];
  files[i].model=read_asset(i,"model",&files[i].modelBytes);
  files[i].parts=read_asset(i,"parts",&files[i].partsBytes);
  sprintf(paths[2*i],"xmodel/%s",witness.model[i]);
  sprintf(paths[2*i+1],"xmodelparts/%s",witness.parts[i]);
 }
 query(1,"0",NULL,1,2,0,0,0);
 query(1,"01",NULL,1,2,0,0,0);
 query(1,"012",NULL,1,2,0,0,0);
 C1FActorTagResource *all=query(1,"0123",NULL,1,2,0,0,0);
 reject_incomplete(all->full);
 assert(all==query(1,"0123",NULL,1,0,0,0,1));
 query(1,"0132",NULL,1,0,0,0,0);
 query(1,"013",NULL,1,0,0,0,0);
 query(1,"013","unavailable_attachment",0,0,0,0,0);
 assert(all==query(1,"0123",NULL,1,0,0,0,1));
 assert(all!=query(2,"0123",NULL,1,8,0,0,0));
 ActorFaceTagReset();
 /* Every open/read/close of an uncached part may retire a borrowed base.
  * The final fence can also reset after assembling without a single read. */
 for(int i=1;i<=7;i++){
  query(3,"0",NULL,1,2,0,0,0);
  query(3,"01",NULL,0,i<=3?1:2,i,0,0);
 }
 query(4,"0123",NULL,1,8,0,0,0);
 query(4,"01",NULL,0,0,1,0,0);
 query(5,"0",NULL,1,2,0,0,0);
 query(5,"01",NULL,0,1,0,1,0);
 query(5,"01",NULL,0,2,0,2,0);
 query(5,"01",NULL,1,2,0,0,0);
 ActorFaceTagReset();
 assert(!cod1FaceTagResources&&retired==10&&!cod1FaceTagExhausted);
 for(int i=0;i<4;i++){free((void*)files[i].model);free((void*)files[i].parts);}
 printf("PASS registered parts. %d raw pose comparisons, %u captured bones, 8 interrupted builds\n",
        comparisons,witness.bones);
}
int main(void){run();return 0;}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True, help="Local install's Main directory")
    parser.add_argument("--evidence", type=Path, default=training.EVIDENCE, help="Archived Training tag witness directory")
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        training.extract(folder, args.main, args.evidence)
        (folder / "src").mkdir()
        stage(folder / "src")
        (folder / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I.", "/Isrc/game", "/Isrc/qcommon",
                        *flags, "test.c", "/link", "/incremental:no"], cwd=folder, check=True)
        subprocess.run([folder / "test.exe"], cwd=folder, check=True)


if __name__ == "__main__":
    main()
