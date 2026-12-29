"""Exercise real scripted clip publication and privacy over synthetic storage."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

from run_campaign_actor_tag_query_test import block, read

ROOT=Path(__file__).resolve().parents[2]


def source():
    bank=read("turret_animation_bank.inc")
    script=read("actor_scripted_resources.inc")
    count=(ROOT/"src/qcommon/cod1_actor_scripted_bank14.h").read_text(encoding="utf-8")
    token=re.search(r"#define\s+C1ASB14_COUNT\s+\d+",count).group(0)
    guard=block(script,"static int ActorScriptedDataPrivate(","static int ActorScriptedIndex(")
    assert guard.count("for(i=0;i<C1ASB14_COUNT;i++){")==1
    guard=guard.replace("for(i=0;i<C1ASB14_COUNT;i++){","for(i=0;i<C1ASB14_COUNT;i++){++leaves;")
    return "\n".join((
        HEAD,token,TYPES,
        block(read("actor_registry.inc"),"static inline int ActorOverlap(",
              '#include "g_cod1_actor_scripted_lifecycle.inc"'),
        block(bank,"typedef struct {uintptr_t lo,hi;} TurretClipExtent;",
              "static TurretClipExtent cod1TurretExtent;"),
        block(bank,"static int TurretClipRange(","static void TurretBankReset("),
        block(bank,"static int TurretBodyRanges(","static int TurretBankData("),
        block(script,"typedef struct {",'#include "g_cod1_actor_jumper_resources.inc"'),
        block(script,"static void ActorScriptedBuildRanges(","static int ActorScriptedDataPrivate("),
        guard,PROVIDER,script[script.index("int G_Cod1ActorScriptedResourcesLoad("):],CHECKS))


HEAD=r"""
#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
"""

TYPES=r"""
typedef struct {unsigned char data[19];} c1ar14Root_t;
typedef struct {unsigned nq,nt;unsigned char *qi,*q,*ti,*t;} c1ab14Bone_t;
typedef struct {size_t packedBytes;unsigned bones;c1ab14Bone_t bone[1];} c1ab14Clip_t;
typedef struct {
 c1ar14Root_t *root[C1ASB14_COUNT];
 c1ab14Clip_t *body[C1ASB14_COUNT];
 int metadata[C1ASB14_COUNT];
} c1asb14Bank_t;
static unsigned leaves;
static int cod1EntityActive=1;
static uint64_t cod1EntityEpoch=13;
static struct {int busy;} cod1GenericOperation;
static struct {int spawning;} level={1};
static const char *c1asb14Names[C1ASB14_COUNT];
static unsigned char jumper;
static int ActorJumperPrivate(const void *p,size_t n){return p==&jumper&&n;}
#define ActorFaceReady(e) ((e)==cod1EntityEpoch)
#define ActorJumperReset() ((void)0)
#define C1ASB14_Free(x) memset((x),0,sizeof(*(x)))
#define C1ASB14_Valid(i,r,b) ((r)!=NULL&&(b)!=NULL)
#define C1ANM14_Build(r,m) (*(m)=1)
#define C1ASB14_Ready(b) ((b)->metadata[C1ASB14_COUNT-1])
"""

PROVIDER=r"""
typedef struct {
 unsigned char before[16];
 c1ar14Root_t root[C1ASB14_COUNT];
 unsigned char gap[23];
 c1ab14Clip_t body[C1ASB14_COUNT];
 unsigned char coords[C1ASB14_COUNT][16];
 unsigned char after[19];
} Directory;
static Directory arena[2];
static unsigned reads,which,interrupt;
int G_Cod1ActorScriptedResourcesLoad(void);
static int TurretBankRead(const char *path,c1ar14Root_t **root,c1ab14Clip_t **body,uint64_t epoch){
 C1ScriptedResources *r=&cod1ScriptedResources;
 Directory *d=arena+which;
 unsigned i=reads++;
 c1ab14Bone_t *b;
 assert(path&&i<C1ASB14_COUNT&&epoch==cod1EntityEpoch&&r->busy&&r->stage);
 b=d->body[i].bone;
 *root=d->root+i;*body=d->body+i;
 if(i&1){
  (*body)->bones=1;b->nq=b->nt=2;
  b->qi=d->coords[i];b->q=b->qi+4;b->ti=b->qi+8;b->t=b->qi+14;
 }else (*body)->packedBytes=sizeof(**body);
 assert(ActorScriptedPrivate(*root,sizeof(**root))&&ActorScriptedPrivate(*body,1));
 if(i&1)assert(ActorScriptedPrivate(b->t+1,1));
 if(interrupt==reads){
  ActorScriptedReset();
  assert(r->stage&&r->busy&&!r->epoch&&ActorScriptedPrivate(*body,1));
  assert(!G_Cod1ActorScriptedResourcesLoad());
 }
 return 1;
}
static int exact(const void *p,size_t n,const c1asb14Bank_t *bank){
 unsigned i;
 for(i=0;i<C1ASB14_COUNT;i++)
  if(TurretBodyPrivate(p,n,bank->body[i])||ActorOverlap(p,n,bank->root[i],sizeof(*bank->root[i])))return 1;
 return 0;
}
"""

CHECKS=r"""
int main(void){
 C1ScriptedResources *r=&cod1ScriptedResources;
 unsigned i,k,n;
 for(i=0;i<C1ASB14_COUNT;i++)c1asb14Names[i]="probe";
 for(which=0;which<2;which++){
  Directory *d=arena+which;
  for(interrupt=1;interrupt<=C1ASB14_COUNT;interrupt++){
   reads=0;
   assert(!G_Cod1ActorScriptedResourcesLoad()&&reads==interrupt);
   assert(!r->busy&&!r->epoch&&!r->stage&&!r->stageBytes);
   assert(!ActorScriptedPrivate(d->root,1));
  }
  interrupt=0;reads=0;
  assert(G_Cod1ActorScriptedResourcesLoad()&&r->epoch==cod1EntityEpoch);
  assert(reads==C1ASB14_COUNT&&!r->stage&&!r->busy);
  assert(G_Cod1ActorScriptedResourcesLoad()&&reads==C1ASB14_COUNT);
  assert(ActorScriptedPrivate(&jumper,1)&&ActorScriptedPrivate(&r->published,1));
  leaves=0;
  assert(!ActorScriptedPrivate(d->before,sizeof(d->before)));
  assert(!ActorScriptedPrivate(d->after,1)&&!leaves);
  assert(ActorScriptedPrivate(d->before,sizeof(d->before)+1));
  leaves=0;assert(!ActorScriptedPrivate(d->gap,1)&&leaves==C1ASB14_COUNT);
  leaves=0;assert(!ActorScriptedPrivate((void*)(UINTPTR_MAX-3),8)&&leaves==C1ASB14_COUNT);
  for(k=0;k<sizeof(*d);k++)for(n=0;n<4;n++){
   const unsigned char*p=(const unsigned char*)d+k;
   assert(ActorScriptedDataPrivate(p,n,r)==exact(p,n,&r->bank));
  }
  /* A second in-flight borrower is outside the committed summary. */
  {
   C1ScriptedResources stage={0};
   c1ar14Root_t *other=arena[1-which].root;
   r->stage=&stage;r->stageBytes=sizeof(stage);
   stage.bank.root[C1ASB14_COUNT-1]=other;
   assert(ActorScriptedPrivate(other,1));
   stage.bank.root[C1ASB14_COUNT-1]=other+1;
   assert(!ActorScriptedPrivate(other,1)&&ActorScriptedPrivate(other+1,1));
   r->stage=NULL;r->stageBytes=0;
   assert(!ActorScriptedPrivate(other+1,1));
  }
  ActorScriptedReset();assert(!r->epoch&&!ActorScriptedPrivate(d->root,1));cod1EntityEpoch++;
 }
 puts("PASS scripted storage publication, range holes, interruptions and reset");
 return 0;
}
"""


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan",action="store_true")
    args=parser.parse_args()
    flags=["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2","/Ob2"]
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        (folder/"test.c").write_text(source(),encoding="utf-8")
        subprocess.run(["cl","/nologo","/std:c11","/MT","/W3",*flags,"test.c",
                        "/link","/incremental:no"],cwd=folder,check=True)
        subprocess.run([folder/"test.exe"],cwd=folder,check=True)


if __name__=="__main__":
    main()
