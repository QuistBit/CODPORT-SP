"""Replay two deterministic sets of 8192 client and Actor cases against the observed GAME 53500 output.
The reference digest includes every path byte, decision, timer, and 61B30 query.
World queries return the requested endpoint or the unchanged start according
to a bit mask. No game resources or recorded mission data are required.
"""
import argparse
import hashlib
from pathlib import Path
import random
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = "1f665dc0a325686ba43ff23dbd99fa4e62009232cdccefe2d70a95854538dfcf"
ACTORS = "4dad9e378752dffd508a6187c92c51f0ec4afc4abbe85eed4e354709b08674f1"
CODE = r"""
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include "bg_cod1_actor_detour14.h"
typedef struct {float x,y,dv,gx,gy;int cat,policy,wait,tail,small,run,hit,cl,other,t,d,points,num,pair,row,back;float look;int flags,pr,pc;} Cue;
typedef struct {int probe,pass;unsigned mask;float a[3],b[3];} Leg;
static Leg legs[32];
static int k,fail;
static int query(void*ctx,int cap,const float*a,const float*b,const float*lo,
 const float*hi,int pass,uint32_t mask,c1mmp14Trace_t*t){
 const Cue*h=ctx;
 assert(cap==1&&lo[0]==-15&&lo[2]==18&&hi[2]==72);
 memset(t,0,sizeof(*t));memcpy(t->end,b,12);t->fraction=1;
 if(a[2]!=b[2]){
  assert(a[2]-b[2]==72);t->fraction=.25f;t->normal[2]=1;t->end[2]=a[2]-18;return 1;
 }
 if(fail)return 0;
 assert(k<32);
 legs[k].probe=h->pc<0?2047:536;legs[k].pass=pass;legs[k].mask=mask;
 memcpy(legs[k].a,a,12);memcpy(legs[k].b,b,12);
 if(!(h->policy&(1<<k))){t->fraction=0;memcpy(t->end,a,12);}
 k++;return 1;
}
static int probe(void*ctx,const float*a,const float*b,const float*lo,const float*hi,int target,int*hit){
 const Cue*h=ctx;
 assert(h->pc>=0&&target==536);*hit=0;return 1;
}
/* The same 5449F clock and 52A30 retirement apply when the
 * obstruction is an allied SP client and has no Actor state. */
static void playerClock(void){
 static const int now[]={37999,38000,38499,38500},mode[]={100,211,214,500};
 static const int category[]={1,7,3,7},cursor[]={0,-1,1,2};
 static const float d[]={29,33.5f,37.4999f,37.5f,59,60,63,79};
 FILE*f=fopen("playerClock.bin","wb");
 assert(f);
 int retired=0;
 for(int i=0;i<8192;i++){
  unsigned char p[C1PF_BYTES]={0},out[C1PF_BYTES];
  C1AF14Frame v={0};
  C1AF14Stage step;
  Cue h={0};
  h.pc=-1;
  for(int j=0;j<C1AF14_ROWS;++j)v.members[j].kind=C1AF14_FREE;
  v.members[0].kind=C1AF14_ACTOR;v.members[0].team=2;v.members[0].slot=537;
  C1AF14Member *r=v.members+1;
  r->kind=C1AF14_OTHER;r->player=1;r->team=2;
  r->trBase[0]=d[i&7];
  v.now=now[i>>11];v.category=category[(i>>3)&3];v.empty778=1;
  v.delta[0]=4;v.velocity[0]=80;v.interval=96;v.mask=0x02820011;
  v.deadline=37500;v.goalRadius=64;v.personalSpace=40;v.goal[0]=(i&24)==24?32.f:320.f;
  for(int j=0;j<2;++j){
   C1PFSetFloat(p,28*j,(float)(320-160*j));C1PFSetFloat(p,28*j+12,1);C1PFSetFloat(p,28*j+20,160);
  }
  C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x388,1);
  C1PFSetShort(p,0x384,cursor[(i>>5)&3]);C1PFSetFloat(p,0x38c,320);
  C1PFSetFloat(p,0x398,1);C1PFSetFloat(p,0x3a4,1);C1PFSetFloat(p,0x3ac,i&256?65.f:9.83f);
  C1PFSetWord(p,0x3b8,16+((i>>9)&3));
  C1PFSetFloat(p,0x3b0,i&128?.001f:400.f);C1PFSetFloat(p,0x3b4,20);C1PFSetFloat(p,0x3c4,160);
  memcpy(out,p,sizeof(p));k=0;fail=0;
  assert(C1AF14Scan(p,&v,&step));
  if(step.classified<0)assert(C1AD14Try(out,p,&v,&step,r->trBase,mode[(i*53>>6)&3],query,probe,&h));
  if(step.retire){
   assert(step.pairedStop&&step.timeout==v.now+500&&step.store774&&!step.deadline);
   assert(C1PFRetire(out,out,v.origin));C1PFSetWord(out,0x380,0);
   ++retired;
  }
  C1AF14WriteTail(out,&step);
  int row[]={step.classified,step.timeout,step.deadline,step.links[0].driver==1,
             step.links[0].blocker==2,k};
  assert(fwrite(row,1,sizeof(row),f)==sizeof(row)&&fwrite(out,1,sizeof(out),f)==sizeof(out));
 }
 assert(!fclose(f));
 printf("clock: %d retired prefixes near the allied player\n",retired);
}
int main(int argc,char**argv){
 if(argc==1){playerClock();return 0;}
 FILE*f=fopen(argv[1],"rb"),*g=fopen(argv[2],"wb");
 Cue h={0};int count=0,picked=0,probes=0,waits=0,actors=argc==4;
 size_t bytes=actors?100:80;
 assert((argc==3||argc==4)&&f&&g&&sizeof(h)==100&&sizeof(Leg)==36&&C1PF_BYTES==984);
 h.pc=-1;
 while(fread(&h,bytes,1,f)==1){
   C1AF14Frame v={0};C1AF14Stage step={0};
   unsigned char p[C1PF_BYTES]={0},out[C1PF_BYTES],before[C1PF_BYTES];
   assert(count++==h.row);
   for(int i=0;i<36;i++)v.members[i].kind=C1AF14_FREE;
   v.members[0].kind=C1AF14_ACTOR;v.members[0].team=2;v.members[0].slot=537;
   C1AF14Member *r=v.members+1;
   r->team=2;
   if(actors){
    r->kind=C1AF14_ACTOR;r->slot=536;r->goalKnown=r->motionKnown=1;r->hit=2047;
    if(h.back)r->link=(C1AF14Link){2,1};
    r->inRange=h.pr;r->category=h.pc;
   }else{
    r->kind=C1AF14_OTHER;r->slot=0;r->player=1;
   }
   r->trBase[0]=h.x;r->trBase[1]=h.y;
   v.delta[0]=h.dv;v.interval=96;v.velocity[0]=20*h.dv;
   v.now=37500;v.category=h.cat;v.empty778=1;v.inRange=h.run;v.mask=0x02820011;
   v.firstSelection=h.cat==0;v.deadline=h.wait;v.goalRadius=64;v.personalSpace=40;
   v.goal[0]=h.gx;v.goal[1]=h.gy;
   for(int i=0;i<2;++i){
    C1PFSetFloat(p,28*i,(float)(320-160*i));C1PFSetFloat(p,28*i+12,1);C1PFSetFloat(p,28*i+20,160);
   }
   C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x388,1);
   C1PFSetShort(p,0x38a,h.tail);C1PFSetFloat(p,0x38c,320);
   C1PFSetFloat(p,0x398,1);C1PFSetFloat(p,0x3a4,1);C1PFSetFloat(p,0x3ac,actors?h.look:140);
   C1PFSetWord(p,0x3b8,h.flags);
   C1PFSetFloat(p,0x3b0,h.small?.001f:400);C1PFSetFloat(p,0x3b4,20);C1PFSetFloat(p,0x3c4,160);
   if(!actors){
    C1AF14Stage prev={0};
    prev.classified=-1;prev.nearIndex=C1AF14_ROWS;
    int team=r->team;
    assert(!C1AF14OpposingTail(&v,&prev));
    r->team=3-v.members[v.owner].team;
    assert(!C1AF14AlliedClient(&v,&prev)&&C1AF14OpposingTail(&v,&prev));
    prev.nearKind=C1AF14_OTHER;assert(!C1AF14OpposingTail(&v,&prev));
    prev.nearKind=0;prev.tail=2047;assert(!C1AF14OpposingTail(&v,&prev));
    prev.tail=0;r->slot=5;assert(!C1AF14OpposingTail(&v,&prev));
    r->slot=0;r->team=team;
   }
   assert(C1AF14Scan(p,&v,&step));
   memcpy(out,p,sizeof(p));k=0;fail=0;
   h.hit=step.nearKind!=0;
   if(step.classified<0){
    C1AF14Stage pending=step;
    picked++;assert(C1AF14AlliedClient(&v,&step)==!actors);
    if(!actors){
     C1AF14Stage neutral;
     v.members[0].team=3;
     assert(C1AF14Scan(p,&v,&neutral)&&neutral.classified<0&&C1AF14ClientObstacle(&v,&neutral));
     assert(C1AD14Try(out,p,&v,&neutral,r->trBase,500,query,probe,&h)&&!neutral.retire);
     v.members[0].team=2;memcpy(out,p,sizeof(p));k=0;
    }
    assert(C1AD14Try(out,p,&v,&step,r->trBase,500,query,probe,&h));
    assert(!step.retire&&(!step.classified||step.pairedStop||C1AF14KeepsPath(&v,&step)));
    if(k){
     C1AF14Stage saved=pending;
     unsigned char scratch[C1PF_BYTES];
     memset(scratch,0xa5,sizeof(scratch));memcpy(before,scratch,sizeof(before));fail=1;
     assert(!C1AD14Try(scratch,p,&v,&pending,r->trBase,500,query,probe,&h));
     assert(!memcmp(&saved,&pending,sizeof(saved))&&!memcmp(scratch,before,sizeof(before)));
    }
   }
   if(step.store6fe)C1PFSetShort(out,0x38a,step.tail);
   h.cl=step.classified;h.other=step.tail;h.t=step.timeout;h.d=step.deadline;
   h.points=C1PFShort(out,0x380);h.num=k;h.pair=step.pairedStop;
   probes+=k;waits+=h.pair;
   assert(fwrite(&h,bytes,1,g)==1&&fwrite(out,984,1,g)==1);
   assert(fwrite(legs,sizeof(Leg),k,g)==(unsigned)k);
 }
 assert(count==8192&&picked==(actors?5327:5207)&&waits==(actors?524:1077)&&!ferror(f));
 assert(!fclose(f)&&!fclose(g));
 printf("Checked %d allies, %d selected, %d probes, %d paired waits\n",count,picked,probes,waits);
}
"""


def write_grid(f, actors):
    rng = random.Random(621703)
    for irow in range(8192):
        cat=rng.choice([0,1,7] if actors else [0,1,7,0,1,7,2,4])
        x=rng.choice([1,10,20,29.99,30,31,37.49,37.5,39.99,40,45,59.9,60,61,72,90,120,139,145,151,160,169,180,189]) if irow%2 else rng.uniform(-130,185)
        y=rng.choice([0,0,0,0,-10,20,30,37.49,37.5,38,53,60]) if irow%2 else rng.uniform(-75,75)
        dv=0 if not cat else rng.choice([.0,4.7,7.,8.75,10.])
        gx=rng.choice([0,0.,320.,320.,120.,93.]);gy=rng.choice([0,22.])
        # Both ordinary travel and the initial visit.
        wait=rng.choice([37500,37501,0]) if cat else 0
        tail=rng.choice([2047,536 if actors else 0]) if cat else 2047
        policy=rng.randrange(256)
        run=rng.randrange(2)
        small=rng.randrange(2)
        f.write(struct.pack("<5f15i", x, y, dv, gx, gy, cat, policy, wait, tail, small, run,
                            0, 0, 0, 0, 0, 0, 0, 0, irow))
        if actors:
            back = rng.randrange(2)
            inside = rng.randrange(2)
            category = 7 if back else rng.choice([0, 1, 7])
            look = rng.choice([7.33, 46.25, 59.99, 60., 140.])
            flags = rng.choice([0, 16, 1, 2, 3])
            f.write(struct.pack("<ifiii", back, look, flags, inside, category))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "obstacle.c").write_text(CODE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        *flags, "obstacle.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "obstacle.exe"], cwd=path, check=True)
        clock = (path / "playerClock.bin").read_bytes()
        digest = hashlib.sha256(clock).hexdigest()
        assert len(clock) == 8192 * 1008 and digest == "5e2d2e180726f83fe661050637a5a08c0e15cd6a18ee4af0e03f7e9b304c2227", digest
        print("PASS 8192 allied client clock decisions with 1330 retired paths", digest)
        del clock
        for name, reference in [("client", REFERENCE), ("actor", ACTORS)]:
            actors = name == "actor"
            with (path / name).open("xb") as f:
                write_grid(f, actors)
            cmd = [path / "obstacle.exe", name, "answers"]
            subprocess.run(cmd + (["actor"] if actors else []), cwd=path, check=True)
            digest = hashlib.sha256((path / "answers").read_bytes()).hexdigest()
            assert digest == reference, (name, digest)
            print(f"PASS 8192 GAME 53500 {name} decisions, complete paths, timers and probe order")


if __name__ == "__main__":
    main()
