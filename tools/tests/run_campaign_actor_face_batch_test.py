"""Exercise the GAME clock, publication, consumers and reentrant callbacks."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_actor_frame_notes_test as clock

TESTS = r"""
static int attack;
static int relay(void *ctx,const cod1ActorFaceNote_t *packet){
 C1FaceFrame*f=cod1FaceFrames;
 assert(deliver(ctx,packet));
 if(attack==1)f->notes[f->count-1].payload[120]^=1;
 if(attack==2)++f->batch;
 if(attack==3){++f->lease.serial;++cod1GenericActors[0].lease.serial;}
 if(attack==4)cod1FaceQueues[0].revision++;
 if(attack==5)((cod1ActorFaceNote_t*)packet)->generation++;
 if(attack==6)cod1FaceFrameOperation->packets.item[0].payload[126]^=1;
 if(attack==7)f->notes=(cod1ActorFaceNote_t*)(uintptr_t)1;
 if(attack==8)f->notes[0].event[63]^=1;
 return 1;
}
static C1ControllerFrame saved;
static C1SightClock eye;
static C1SightNotes seen;
static void capture(C1FaceFrame*f){
 ActorControllerFrameStore(&saved,f);
 ActorSightClockStore(&eye,&seen,f);
}
static void consumers(C1FaceFrame*f){
 C1FaceFrame restored;
 capture(f);
 ActorControllerFrameRestore(&restored,&saved);
 assert(!memcmp(f,&restored,sizeof(restored)));
 assert(ActorControllerFrameSame(&saved,f));
 assert(ActorSightClockSame(f,&eye,&seen));
 assert(saved.nonzero==f->count*sizeof(*f->notes)&&saved.nonzero==eye.full);
 if(!f->count||f->count==1||f->count==C1ANC14_MAX_NOTES)for(size_t i=0;i<sizeof(*f);++i){
  ((unsigned char*)f)[i]^=1;
  assert(!ActorControllerFrameSame(&saved,f)&&!ActorSightClockSame(f,&eye,&seen));
  ((unsigned char*)f)[i]^=1;
 }
 if(f->count){
  size_t offsets[]={0,sizeof(*f->notes)-1,ActorFacePacketBytes(f)/2,ActorFacePacketBytes(f)-1};
  for(unsigned k=0;k<4;k++){
   unsigned char*p=(unsigned char*)f->notes+offsets[k];
   *p^=1;
   assert(!ActorControllerFrameSame(&saved,f)&&!ActorSightClockSame(f,&eye,&seen));
   *p^=1;
  }
  cod1ControllerNotes.bytes[eye.full-1]^=1;
  assert(!ActorControllerFrameSame(&saved,f)&&ActorSightClockSame(f,&eye,&seen));
  cod1ControllerNotes.bytes[eye.full-1]^=1;
  seen.bytes[0]^=1;
  assert(ActorControllerFrameSame(&saved,f)&&!ActorSightClockSame(f,&eye,&seen));
  seen.bytes[0]^=1;
 }
 if(f->count<C1ANC14_MAX_NOTES){
  cod1FaceQueues[0].packets.item[f->count].event[63]^=1;
  assert(ActorControllerFrameSame(&saved,f)&&ActorSightClockSame(f,&eye,&seen));
 }
}
static void refused(C1FaceFrame*f){
 capture(f);
 assert(!ActorControllerFrameSame(&saved,f)&&!ActorSightClockSame(f,&eye,&seen));
 assert(!G_Cod1ActorFaceFrameDrain(&input,100,2,current,deliver,NULL)&&!delivered);
}
int main(void){
 C1FaceFrame*f=cod1FaceFrames;
 C1FacePublication*p=cod1FaceQueues;
 assert(sizeof(C1FacePackets)==65536&&sizeof(*f)<1024);
 unsigned cases=0;
 for(unsigned path=0;path<2;path++)for(unsigned n=0;n<=C1ANC14_MAX_NOTES;n++){
  setup(n,0,0);legacy=path;
  memset(&p->packets,0xa7,sizeof(p->packets));
  assert(invoke(0)&&ActorFaceQueueBound(f)&&!f->notes&&!f->batch);
  assert(invoke(1)&&ActorFaceQueueBound(f)&&f->count==n&&f->open==!!n);
  assert(!n||(f->batch==44&&p->count==n&&f->notes==p->packets.item));
  if(n<256)assert((unsigned char)p->packets.item[n].event[63]==0xa7);
  consumers(f);
  if(n){
   assert(G_Cod1ActorFaceFrameDrain(&input,100,2,current,deliver,NULL)&&delivered==(int)n);
   assert(!f->open&&!f->count&&!f->nextNote&&!f->notes&&!f->batch&&!p->count&&!p->revision);
  }
  ++cases;
 }
 for(int at=1;at<=8;at++){
  setup(8,0,1);assert(invoke(1));failDelivery=at;
  assert(!G_Cod1ActorFaceFrameDrain(&input,100,2,current,deliver,NULL)&&f->nextNote==at-1);
  consumers(f);
  for(unsigned j=0;j<f->nextNote;j++){
   cod1ActorFaceNote_t empty={0};assert(!memcmp(f->notes+j,&empty,sizeof(empty)));
  }
  assert(G_Cod1ActorFaceFrameDrain(&input,100,2,current,deliver,NULL)&&delivered==9);
 }
 for(int step=0;step<2;step++)for(int i=1;i<=10;i++)for(int at=1;at<=(step?2:3);at++){
  setup(3,0,step);fault=i;when=at;
  assert(invoke(step)==(i==9));
 }
 for(attack=1;attack<=8;attack++){
  setup(4,0,1);assert(invoke(1));
  assert(!G_Cod1ActorFaceFrameDrain(&input,100,2,current,relay,NULL)&&delivered==1);
  if(attack==3)assert(!f->poisoned);
  else assert(f->poisoned&&!p->count&&!f->notes&&!f->batch);
 }
 setup(4,0,1);assert(invoke(1));C1FaceFrame live=*f;
 ++f->batch;refused(f);*f=live;
 f->notes=(cod1ActorFaceNote_t*)(uintptr_t)1;refused(f);*f=live;
 ++p->lease.serial;refused(f);--p->lease.serial;
 ++p->identity;refused(f);--p->identity;
 ++p->frame;refused(f);--p->frame;
 f->count=257;refused(f);*f=live;
 f->nextNote=f->count+1;refused(f);*f=live;
 f->lease.actorIndex=COD1_ACTOR_CAPACITY;refused(f);*f=live;
 f->count=0;refused(f);*f=live;
 ActorFaceQueueClear(0);refused(f);
 setup(257,0,1);assert(!invoke(1));
 setup(3,0,1);denied=1;assert(!invoke(1)&&!f->count&&!p->count&&cod1GenericActors[0].revision==42);
 setup(1,0,1);pending.resume=1;assert(invoke(1)&&!f->done);
 assert(G_Cod1ActorFaceFrameDrain(&input,100,2,current,deliver,NULL)&&f->open);
 pending.resume=pending.count=0;assert(invoke(1)&&f->done&&!f->open&&!f->notes);
 assert(actorFaceIdle45);memset(&actorFaceIdle45->call,0x55,sizeof(actorFaceIdle45->call));
 setup(0,0,0);stale=1;assert(!invoke(0));stale=0;assert(invoke(0));
 ActorFaceFrameWorkspaceClear();
 printf("PASS %u batches, %zu-byte clock, owner, poison, capacity, resume and independent consumers\n",cases,sizeof(*f));
 return 0;
}
"""


def program():
    sight = clock.source("game/gsc_host/g_cod1_actor_spawn_sight.inc")
    controller = clock.source("game/gsc_host/g_cod1_actor_scripted_controller.inc")
    consumers = (clock.part(sight, "typedef struct C1SightClock {", "static int ActorSightClockTick(") +
                 clock.part(controller, "typedef struct C1ControllerFrame {", "static int ActorControllerFrameSelected("))
    driver = clock.DRIVER.split("static void verify(void)")[0]
    return "#define COD1_ACTOR_FACE_BATCH 1\n" + clock.build(consumers + driver + TESTS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        clock.compile_case(path, args.asan, program())
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
