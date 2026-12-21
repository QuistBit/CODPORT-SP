"""Exercise the AI array pool mask when state 6 leaves bodies allocated."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum { COD1_ACTOR_CAPACITY=32,COD1_ACTOR_LEASE_ACTOR=2 };
typedef struct { unsigned slot,generation; } GscEntityRef;
typedef struct { unsigned kind,actorIndex;GscEntityRef entity; } Lease;
typedef struct { Lease lease;unsigned team,alive; } cod1ActorReservationView_t;
typedef struct { unsigned actor_index;GscEntityRef entity; } GscAiArrayMember;
typedef struct { unsigned count;GscAiArrayMember members[32]; } GscAiArraySnapshot;
static cod1ActorReservationView_t rows[32];
static size_t size;
static int G_Cod1ActorCollectReservations(cod1ActorReservationView_t*out,size_t cap,size_t*n,char*e,size_t bytes){
 assert(out&&cap==32&&size<=cap&&n&&!e&&!bytes);
 memcpy(out,rows,size*sizeof(*rows));*n=size;return 1;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*ref){return ref->generation==1;}
@ACTUAL@
int main(void){
 /* Aggregate counts for masks 2,4,...,14 from GAME 4DAC0/4DB10.
  * The independent per-pool order check includes every selected slot. */
 const unsigned totals[]={2812,2876,5556,2857,5603,5639,8280};
 unsigned sums[7]={0},x=147,k;
 cod1ActorReservationView_t views[32];
 GscAiArraySnapshot out,want;
 size_t used;
 for(k=0;k<4096;k++){
  unsigned i,mask=2+2*(k%7);
  memset(&want,0,sizeof(want));size=0;
  for(i=0;i<32;i++){
   cod1ActorReservationView_t*r;
   x=x*1664525u+1013904223u;
   if(!(x>>30))continue;
   r=rows+size++;
   r->team=(x>>8)%5;r->alive=(x&1)&&r->team!=4;
   r->lease.kind=COD1_ACTOR_LEASE_ACTOR;r->lease.actorIndex=i;
   r->lease.entity.slot=104-i;r->lease.entity.generation=1;
   if(r->team!=0&&r->team!=4&&(mask&(1u<<r->team))){
    GscAiArrayMember*m=want.members+want.count++;
    m->actor_index=i;m->entity=r->lease.entity;
   }
  }
  assert(Cod1AiCollect(mask,views,&used,&out)&&used==size);
  assert(!memcmp(&out,&want,sizeof(want)));
  sums[k%7]+=out.count;
 }
 assert(!memcmp(sums,totals,sizeof(totals)));
 /* A stale corpse is still a broken census even if its team is masked. */
 size=2;rows[1].team=4;rows[1].alive=0;rows[1].lease.entity.generation=2;
 assert(!Cod1AiCollect(14,views,&used,&out)&&!memcmp(&out,&want,sizeof(out)));
 rows[1].lease.entity.generation=1;rows[1].team=5;
 assert(!Cod1AiCollect(14,views,&used,&out)&&!memcmp(&out,&want,sizeof(out)));
 rows[1].team=4;rows[1].lease.actorIndex=rows[0].lease.actorIndex;
 assert(!Cod1AiCollect(14,views,&used,&out)&&!memcmp(&out,&want,sizeof(out)));
 printf("PASS AI arrays on 4096 mixed pools, team masks, order and stale body refusal\n");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    host = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
    source = (host / "g_cod1_ai_array_host.inc").read_text(encoding="utf-8")
    a = source.index("static int Cod1AiCollect(")
    code = FIXTURE.replace("@ACTUAL@", source[a:source.index("\n}", a) + 2])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
