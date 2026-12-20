"""Check CanSee cache ownership, expiry and typed GSC results on x86."""
import argparse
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
#define COD1_SENTIENT_CAPACITY 4
typedef struct {uint32_t epoch,slot,generation;} Ref;
typedef struct {Ref owner;uint64_t serial;} Cod1ObservationTarget;
typedef struct {Ref entity;uint64_t serial;unsigned sentientIndex;} cod1ActorLease_t;
typedef struct {uint32_t word[16];} Row;
typedef struct {
 Cod1ObservationTarget observationTargets[COD1_SENTIENT_CAPACITY];
 struct {Row row[COD1_SENTIENT_CAPACITY];} observations;
} cod1ActorRecord_t;
static int ActorRefEqual(const Ref*x,const Ref*y){return !memcmp(x,y,sizeof(*x));}
/* read observation */
enum { V_NUMBER=2, GSC_ACTOR_LOOK_RESULT_BOOL=5, GSC_ACTOR_LOOK_RESULT_FLOAT=7 };
typedef struct {unsigned kind,boolean,vector_bits[3];} Reply;
static int actor_look_current(const int*l){return *l;}
static int state_entity_live(int r,const Ref*ref){return ref->generation?r:0;}
static int unpack(Reply reply,int r,int l,float*out){
 struct {Ref argument;} q={{1,8,2}};
 struct {int kind;float number;} value={0};
 /* decode */
 if(value.kind!=V_NUMBER)return 0;
 *out=value.number;
 return 1;
invalid:
 return 0;
}
int main(void){
 int count=0,current=0;
 int ages[]={-1,0,1,50,249,250,251,999,2000,2001,5000};
 int budget[]={-1,0,1,250,2000,2001,INT32_MAX};
 float samples[]={0,.25f,.33333334f,.99999f,1,-1,1.00001f,INFINITY,-INFINITY,NAN};
 cod1ActorRecord_t a={0};
 for(int i=0;i<4;i++)for(int stamp=0;stamp<=5000;stamp+=5000)
 for(int k=0;k<11;k++)for(int j=0;j<7;j++)for(int m=0;m<10;m++){
  cod1ActorLease_t t={{23,0,111},10001,i};
  Cod1ObservationTarget b={t.entity,t.serial};
  Reply reply={GSC_ACTOR_LOOK_RESULT_FLOAT,0};
  uint32_t *w=a.observations.row[i].word;
  int now=stamp+ages[k],latency=budget[j];
  float f=samples[m],out=-7;
  int valid=m<5;
  int fresh=valid&&stamp&&ages[k]>=0&&ages[k]<=latency&&((int64_t)stamp+latency<=INT32_MAX);
  a.observationTargets[i]=b;w[0]=!valid;w[2]=stamp;
  memcpy(w+1,&f,4);memcpy(reply.vector_bits,&f,4);
  assert(ActorMapSightFraction(&a,&t,now,latency,&out)==fresh);
  assert(fresh?out==f:out==-7);
  current+=fresh;
  out=-7;
  assert(unpack(reply,1,1,&out)==valid&&(valid?out==f:out==-7));
  assert(!unpack(reply,0,1,&out)&&!unpack(reply,1,0,&out));
  reply.kind=GSC_ACTOR_LOOK_RESULT_BOOL;assert(!unpack(reply,1,1,&out));
  reply.kind=GSC_ACTOR_LOOK_RESULT_FLOAT;reply.boolean=1;assert(!unpack(reply,1,1,&out));
  reply.boolean=0;reply.vector_bits[1]=1;assert(!unpack(reply,1,1,&out));
  reply.vector_bits[1]=0;reply.vector_bits[2]=1;assert(!unpack(reply,1,1,&out));
  t.serial++;assert(!ActorMapSightFraction(&a,&t,now,latency,&out));
  t.serial--;t.entity.generation++;assert(!ActorMapSightFraction(&a,&t,now,latency,&out));
  t.entity.generation--;t.sentientIndex=4;assert(!ActorMapSightFraction(&a,&t,now,latency,&out));
  count++;
 }
 assert(count==6160&&current);
 printf("PASS CanSee %d cache and VM cases, %d current\n",count,current);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    combat = (GAME / "gsc_host/g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    vm = (GAME / "cod1_gsc/gsc_vm_r232_actor_look.inc").read_text(encoding="utf-8")
    start = combat.index("static int ActorMapSightFraction(")
    read = combat[start:combat.index("\n}", start) + 2]
    decode = vm.split("    if(kind==GSC_ACTOR_LOOK_CAN_SEE){\n", 1)[1]
    decode = decode.split("    }else if(kind==GSC_ACTOR_LOOK_CAN_SHOOT||", 1)[0]
    code = CHECK.replace("/* read observation */", read).replace("/* decode */", decode)
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
