"""Verify the one active sight sample, protected ranges and cleanup after cancellation."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
CHECK = r"""
#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "src/qcommon/cod1_exact_bytes_r242.h"
typedef struct {int tick; unsigned char head[29]; unsigned char notes[256][256];} C1FaceFrame;
typedef struct {unsigned char image[14976];} cod1ActorRecord_t;
typedef struct {unsigned char image[2160];} playerState_t;
typedef struct {unsigned char image[1120];} gentity_t;
typedef struct {unsigned char image[208];} cod1SentientRecord_t;
typedef struct {unsigned char image[80];} C1ActorEyeCache;
typedef struct {unsigned char image[64];} c1XAnimTree_t;
typedef struct {unsigned char image[40];} cod1ActorLease_t;
typedef struct {unsigned char image[16];} GscEntityRef;
typedef struct {unsigned char image[32];} cod1ActorBankOwner_t;
typedef struct {unsigned char image[64];} C1GARecord;
typedef int C1ActorPoseRead,C1TargetScan,C1SpawnControllerScope,C1MapPerception,C1ALCall;
static const C1TargetScan*cod1TargetScan;
static int ActorOverlap(const void *p,size_t n,const void *q,size_t m){
 uintptr_t a=(uintptr_t)p,b=(uintptr_t)q;
 return n&&m&&(a<b?b-a<n:a-b<m);
}
@SAMPLE@
static int nested(void){
 @NESTED@
 return 1;
}
static void privateCheck(void){
 const unsigned char*p=(const unsigned char*)&cod1SightStorage;
 size_t n=sizeof(cod1SightStorage);
 assert(ActorSightPrivate(p,1)&&ActorSightPrivate(p+n-1,1)&&ActorSightPrivate(p,n));
 assert(ActorSightPrivate(&cod1Sight,sizeof(cod1Sight))&&!ActorSightPrivate(p,0));
 for(size_t i=0;i<n;i+=157)assert(ActorSightPrivate(p+i,1));
}
static C1FaceFrame left,right;
static cod1ActorRecord_t cod1Actors[2];
static void cleared(const void*block,size_t actor,size_t bytes){
 const unsigned char*p=block;
 const size_t end=actor+sizeof(cod1ActorRecord_t);
 assert(ActorSightZeroBytes(p,actor)&&ActorSightZeroBytes(p+end,bytes-end));
}
static void released(void){
 assert(!cod1Sight);
 cleared(&cod1SightStorage.sample,offsetof(C1ActorSight,actor),sizeof(C1ActorSight));
 cleared(&cod1SightStorage.peer,offsetof(C1SightPeer,actor),sizeof(C1SightPeer));
}
int main(void){
 int n=0;
 for(int repeat=0;repeat<3;repeat++)for(int peer=0;peer<2;peer++)
 for(int cancel=0;cancel<2;cancel++)for(int pattern=0;pattern<16;pattern++){
  C1ALCall script=7;
  C1MapPerception update=9;
  C1TargetScan initial=11;
  C1ActorSight*o=&cod1SightStorage.sample;
  C1SightPeer*q=&cod1SightStorage.peer;
  released();
  privateCheck();
  memset(&left,0,sizeof(left));memset(&right,0,sizeof(right));
  left.tick=40+n;right.tick=30+n;
  if(pattern&1)left.notes[0][0]=1;
  if(pattern&2)left.notes[255][255]=0x80;
  if(pattern&4)right.notes[0][0]=2;
  if(pattern&8)right.notes[255][255]=0x80;
  cod1TargetScan=&initial;
  assert(ActorSightPrivate(&initial,sizeof(initial)));
  cod1TargetScan=NULL;
  assert(!ActorSightPrivate(&initial,sizeof(initial)));
  o->script=&script;o->update=&update;
  cod1ActorRecord_t*a=cod1Actors;
  memset(&o->actor,0x55,sizeof(o->actor));
  memset(a,0x33,sizeof(*a));((unsigned char*)a)[sizeof(*a)-1]=(unsigned char)n;
  @COPYSELF@
  assert(!memcmp(&o->actor,a,sizeof(*a)));
  ActorSightClockStore(&o->clock,&o->notes,&left);
  assert(o->clock.full==!!(pattern&3));
  assert(ActorSightClockTick(&o->clock)==left.tick);
  cod1Sight=o;
  if(peer){
   o->pair=q;q->reading=1;
   C1SightPeer*peer=q;
   unsigned k=1;
   memset(&q->actor,0xaa,sizeof(q->actor));
   memset(cod1Actors+k,0x66,sizeof(q->actor));
   ((unsigned char*)(cod1Actors+k))[sizeof(q->actor)-1]=(unsigned char)(n+1);
   @COPYPEER@
   assert(!memcmp(&q->actor,cod1Actors+k,sizeof(q->actor)));
   ActorSightClockStore(&q->clock,&q->notes,&right);
   assert(q->clock.full==!!(pattern&12));
   assert(ActorSightClockSame(&right,&q->clock,&q->notes));
   right.notes[255][255]^=1;
   assert(!ActorSightClockSame(&right,&q->clock,&q->notes));
  }
  privateCheck();
  assert(ActorSightPrivate(&script,sizeof(script))&&ActorSightPrivate(&update,sizeof(update)));
  if(cancel)assert(!nested()&&cod1Sight==o&&o->cancelled);
  assert(ActorSightClockSame(&left,&o->clock,&o->notes));
  left.notes[255][255]^=1;
  assert(!ActorSightClockSame(&left,&o->clock,&o->notes));
  ActorSightRelease(peer);
  released();
  assert(!memcmp(&o->actor,cod1Actors,sizeof(o->actor)));
  if(peer)assert(!memcmp(&q->actor,cod1Actors+1,sizeof(q->actor)));
  assert(!ActorSightPrivate(&script,sizeof(script))&&!ActorSightPrivate(&update,sizeof(update)));
  ++n;
 }
 printf("PASS %d sight lifetimes including private tails, cancellation and nested refusal\n",n);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (HOST / "g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    start = source.index("typedef struct {\n unsigned char head[offsetof(C1FaceFrame,notes)];")
    core = source[start:source.index("static int ActorSightPeerCurrent(")]
    core = core.replace('#include "g_cod1_actor_map_perception.inc"', '')
    sample = source[source.index("static int ActorSightSample("):source.index("static int ActorSpawnSight(")]
    nested = "if(cod1Sight){ActorSightCancel();return 0;}"
    first = sample.index("o=&cod1SightStorage.sample;")
    assert sample.index(nested) < first < sample.index("cod1Sight=o;")
    assert sample.count("ActorSightRelease(isPeer);") == 1
    assert "return " not in sample[first:sample.index("ActorSightRelease(isPeer);")]
    assert "o->pair=&cod1SightStorage.peer;" in sample
    assert "malloc(" not in sample and "free(" not in sample
    assert sample.index("done:") < sample.index("ActorSightRelease(isPeer);") < sample.index("if(!ok)")
    self_copy = "memcpy(&o->actor,a,sizeof(o->actor));"
    peer_copy = "memcpy(&peer->actor,cod1Actors+k,sizeof(peer->actor));"
    assert first < sample.index(self_copy) < sample.index("cod1Sight=o;")
    assert sample.index("o->pair=&cod1SightStorage.peer;") < sample.index(peer_copy) < sample.index("ActorPoseReadBeginMode(")
    assert sample.index(peer_copy) < sample.index("held=ActorSightSynchronous(o)")
    fixture = CHECK.replace("@COPYSELF@", self_copy).replace("@COPYPEER@", peer_copy)
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        path.joinpath("storage.c").write_text(fixture.replace("@SAMPLE@", core).replace("@NESTED@", nested), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/I" + str(ROOT),
                        "storage.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "storage.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
