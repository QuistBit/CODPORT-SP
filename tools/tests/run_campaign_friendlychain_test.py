"""Check the map chain contact against sorted node and Sentient state."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <math.h>

typedef struct {unsigned char*records,*authoredToPhysical;unsigned count;} C1DPGraphCandidate;
typedef struct {uint64_t receipt;unsigned slot;float radius;} C1SentientNode;
typedef struct {uint64_t receipt;} Cod1RouteGraphPin;
typedef struct {unsigned slot;uint64_t epoch;} GscEntityRef;
typedef struct {int handle,integer;} vmCvar_t;
typedef int GscSession;
typedef struct {struct {int connected;}pers;} gclient_t;
typedef struct {gclient_t*client;const char*classname,*target;int touch,spawnflags;} gentity_t;
typedef struct {GscEntityRef entity;unsigned sentientIndex,kind,actorIndex;uint64_t serial;} cod1ActorLease_t;
typedef struct {
 uint64_t chainGraph;unsigned node0044,followPending,followDirect;
 struct {unsigned node0040,node004c;}rawGoal;
 struct {float goalradius,goalradiusSquared;unsigned team;}defaults;
} cod1SentientRecord_t;

#define CON_CONNECTED 2
#define MAX_CLIENTS 1
#define COD1_ACTOR_LEASE_PLAYER 1
#define COD1_ACTOR_LEASE_ACTOR 2
#define COD1_ACTOR_CAPACITY 1
vmCvar_t g_cod1SpawnAI={42,1};
static struct {int nativeDataInitialized;}cod1Actors[1];
static cod1SentientRecord_t cod1Sentients[1];
static gclient_t clients[1];
static struct {int time;gclient_t*clients;}level={5000,clients};
static gentity_t g_entities[3];
static unsigned char records[6*116],permutation[6*2];
static C1DPGraphCandidate graph={records,permutation,6},*cod1GraphStaged=&graph;
static struct {unsigned tokenCount;const char*tokens[4];uint64_t sessionId;}
 tokens={4,{"red","green","blue","other"},17};
#define cod1GraphPrepared (&tokens)
static int checks,reads,ends,fault;
static unsigned C1NAV14_SortU16(const unsigned char*r){return r[0]+256u*r[1];}
static void word(unsigned char*r,unsigned v){r[0]=(unsigned char)v;r[1]=(unsigned char)(v>>8);}
static int Cod1NodeText(const char*s,size_t n,size_t*l){*l=strlen(s);return *l<n;}
static int Cod1RouteGraphBegin(GscSession*s,uint64_t id,int now,Cod1RouteGraphPin*out){
 if(!s||id!=17||now!=level.time||fault==1)return 0;
 out->receipt=31;++reads;return 1;
}
static int Cod1RouteGraphEnd(const Cod1RouteGraphPin*p){
 assert(p->receipt==31);++ends;
 if(fault==3)g_entities[1].target="blue";
 return fault!=2;
}
int G_Cod1PathTriggerMultipleCurrent(const GscEntityRef*q){
 ++checks;return q->slot==1&&(fault!=4||checks==1);
}
static uint64_t G_Cod1PositionGoalGraph(uint64_t epoch){return epoch==99&&fault!=7?31:0;}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return fault!=5&&(l->entity.slot==0||
  (l->entity.slot==2&&l->serial==19&&l->entity.epoch==99));
}
static int SentientLeaseForEntity(const GscEntityRef*ref,cod1ActorLease_t*l){
 memset(l,0,sizeof(*l));l->entity=*ref;
 if(ref->slot==2){l->serial=19;l->kind=fault==6?COD1_ACTOR_LEASE_PLAYER:COD1_ACTOR_LEASE_ACTOR;return 1;}
 l->kind=fault==6?2:COD1_ACTOR_LEASE_PLAYER;return ref->slot==0;
}
@CHAIN@
static int touch(const char*target,int inject){
 GscEntityRef brush={1,99},player={0};GscSession session=17;
 fault=inject;checks=0;g_entities[1].target=target;
 return G_Cod1SentientTouchChain(&session,17,&brush,&player);
}
int main(void){
 int i,before;
 float radius=13.25f;
 cod1SentientRecord_t*s=cod1Sentients,old;
 gentity_t*e=g_entities+1;
 clients[0].pers.connected=CON_CONNECTED;g_entities[0].client=clients;
 e->touch=1;e->classname="trigger_friendlychain";
 s->defaults.goalradius=12;s->defaults.goalradiusSquared=144;
 s->rawGoal.node0040=5;s->rawGoal.node004c=6;
 for(i=0;i<6;i++){
  unsigned char*r=records+116*i;
  word(permutation+(5-i)*2,i);word(r+0x28,5-i);
  word(r+0x50,i<4?i+1:0);word(r+0x2c,i==3?2:i==5?3:1);
  memcpy(r+0x48,&radius,4);
 }
 old=*s;
 assert(touch("red",0)&&s->node0044==1&&s->chainGraph==31);
 old.node0044=1;old.chainGraph=31;assert(!memcmp(s,&old,sizeof(old)));
 s->node0044=old.node0044=3;
 assert(touch("red",0)&&!memcmp(s,&old,sizeof(old)));
 assert(!touch("blue",0)&&!touch("other",0)&&!touch("missing",0));
 assert(!touch("",0)&&!touch(NULL,0)&&!memcmp(s,&old,sizeof(old)));
 for(i=1;i<=6;i++)assert(!touch("green",i)&&!memcmp(s,&old,sizeof(old)));
 before=reads;g_cod1SpawnAI.integer=0;assert(touch("missing",0)&&reads==before);
 g_cod1SpawnAI.integer=1;e->spawnflags=8;assert(!touch("green",0));e->spawnflags=0;
 e->classname="trigger_multiple";assert(!touch("green",0));e->classname="trigger_friendlychain";
 e->touch=0;assert(!touch("green",0));e->touch=1;
 word(permutation+4,0);assert(!touch("green",0));word(permutation+4,3);
 word(records+116+0x50,65535);assert(!touch("green",0));word(records+116+0x50,2);
 assert(!memcmp(s,&old,sizeof(old)));
 s->chainGraph=30;assert(!touch("green",0));s->chainGraph=31;
 s->node0044=7;assert(!touch("green",0));s->node0044=3;
 assert(touch("green",0));old.node0044=4;
 assert(!memcmp(s,&old,sizeof(old))&&reads==ends);
 {
  GscEntityRef actor={2,99},brush={1,99},player={0,99};
  before=reads;cod1Actors[0].nativeDataInitialized=1;
  e->touch=0;e->spawnflags=10;e->target="red";
  s->defaults.team=2;old=*s;old.node0044=1;
  assert(G_Cod1ActorTouchChain(17,&brush,&actor,19)&&!memcmp(s,&old,sizeof(old)));
  assert(G_Cod1ActorTouchChain(17,&brush,&actor,19)&&!memcmp(s,&old,sizeof(old)));
  e->target="green";
  assert(!G_Cod1ActorTouchChain(17,&brush,&actor,18)&&!G_Cod1ActorTouchChain(18,&brush,&actor,19));
  assert(!G_Cod1ActorTouchChain(17,&brush,&player,19));
  actor.epoch=98;assert(!G_Cod1ActorTouchChain(17,&brush,&actor,19));actor.epoch=99;
  brush.epoch=98;assert(!G_Cod1ActorTouchChain(17,&brush,&actor,19));brush.epoch=99;
  for(fault=5;fault<=7;fault++)assert(!G_Cod1ActorTouchChain(17,&brush,&actor,19));
  fault=0;cod1Actors[0].nativeDataInitialized=0;
  assert(!G_Cod1ActorTouchChain(17,&brush,&actor,19));cod1Actors[0].nativeDataInitialized=1;
  for(i=0;i<5;i++)if(i!=2){
   s->defaults.team=i;assert(!G_Cod1ActorTouchChain(17,&brush,&actor,19));
  }
  s->defaults.team=2;s->chainGraph=30;
  assert(!G_Cod1ActorTouchChain(17,&brush,&actor,19));s->chainGraph=31;
  s->node0044=7;assert(!G_Cod1ActorTouchChain(17,&brush,&actor,19));s->node0044=1;
  e->classname="trigger_multiple";assert(!G_Cod1ActorTouchChain(17,&brush,&actor,19));
  e->classname="trigger_friendlychain";e->target="missing";
  assert(!G_Cod1ActorTouchChain(17,&brush,&actor,19));
  g_cod1SpawnAI.integer=0;assert(G_Cod1ActorTouchChain(17,&brush,&actor,19));g_cod1SpawnAI.integer=1;
  assert(!memcmp(s,&old,sizeof(old)));
  /* A pending follow may retain the graph even with no previous anchor. */
  s->node0044=0;s->rawGoal.node004c=0;s->followPending=1;old=*s;
  e->target="green";old.node0044=4;
  assert(G_Cod1ActorTouchChain(17,&brush,&actor,19)&&!memcmp(s,&old,sizeof(old)));
  assert(before==reads&&reads==ends);
 }
 printf("PASS physical chain prefix, same target, gate, stale bindings, unchanged goals, %d balanced graph reads\n",ends);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    pieces = []
    for path, names in [
        ("g_cod1_node_graph_stage.inc", ["static C1SentientNode Cod1ChainNodeAt",
                                        "static C1SentientNode Cod1TouchChainNode",
                                        "static C1SentientNode Cod1NamedTouchChain",
                                        "C1SentientNode G_Cod1NodeActorTouchChain",
                                        "C1SentientNode G_Cod1NodeTouchChain"]),
        ("gsc_host/g_cod1_actor_registry.inc", ["static const char*SentientChainWrite",
                                               "int G_Cod1ActorTouchChain",
                                               "int G_Cod1SentientTouchChain"]),
    ]:
        source = (GAME / path).read_text(encoding="utf-8")
        for name in names:
            start = source.index("\n" + name + "(") + 1
            pieces.append(source[start:source.index("\n}", start) + 2])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "chain.c").write_text(CHECK.replace("@CHAIN@", "\n".join(pieces)), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "chain.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "chain.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
