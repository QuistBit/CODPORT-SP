"""Run world, empty and entity contacts through the campaign slide and publish gate."""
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
#include "bg_cod1_actor_slide.h"
enum { COD1_ACTOR_LEASE_PLAYER=1 };
typedef struct { unsigned slot,generation; } Ref;
typedef struct { Ref ref; } Owner;
static int ActorRefEqual(const Ref*x,const Ref*y){return x->slot==y->slot&&x->generation==y->generation;}
static int ActorMapEnemyPlane(const int*active,unsigned hit,const Owner*contact){
 return *active&&hit==0&&contact->ref.slot==hit;
}
static int ActorMapPlayerPlane(unsigned hit,const Owner*contact){
 return hit==0&&contact->ref.slot==hit&&contact->ref.generation==3;
}
#define G_Printf(...) ((void)0)
static int move_publish(unsigned hit,unsigned ground,int aiming,int player,unsigned generation,int active,int motion){
 const int dying=motion==1,pain=motion==2;
 struct { unsigned ground;struct { Owner hit; } contacts; } s={ground};
 struct { struct { int kind;Ref entity; } target; } c={0};
 struct { int integer; } g_debugMove={0};
 const int *a=&active;
 s.contacts.hit.ref.slot=hit;s.contacts.hit.ref.generation=generation;
 c.target.entity.generation=3;c.target.kind=player?COD1_ACTOR_LEASE_PLAYER:0;
 /* map contact gate */
 return 1;
fail:
 return 0;
}
static int publish(unsigned hit,unsigned ground,int aiming,int player,unsigned generation,int active){
 return move_publish(hit,ground,aiming,player,generation,active,0);
}
static int may_write(unsigned hit,unsigned ground){return publish(hit,ground,0,0,0,0);}
typedef struct {int entity, axis, sign, attempts, blocked;} Plane;
static int plane(void *ctx,const float*a,const float*b,const float*lo,const float*hi,
                 int pass,uint32_t mask,C1APTrace*t){
 Plane*p=ctx;
 assert(pass==27&&mask==0x2820011);
 memset(t,0,sizeof(*t));
 t->fraction=1;
 t->entity=2047;
 if(p->attempts++==0&&p->entity!=2047){
  t->entity=p->entity;
  t->fraction=p->blocked?0:.5f;
  t->startsolid=p->blocked;
  t->normal[p->axis]=(float)-p->sign;
 }
 for(int i=0;i<3;i++)t->end[i]=a[i]+t->fraction*(b[i]-a[i]);
 return 1;
}
static void check(int entity,int axis,int sign,int blocked){
 unsigned char p[C1AP_BYTES]={0},l[C1AP_LOCAL_BYTES]={0};
 int transverse=1-axis;
 Plane c={entity,axis,sign,0,blocked};
 C1APSetF(l,0,.125f);
 C1APSetU(l,0x58,0x2820011);
 C1APSetU(p,0x3c,27);
 C1APSetU(p,0xf0,2047);
 C1APSetF(p,12+4*axis,64.0f*sign);
 C1APSetF(p,12+4*transverse,16.0f);
 int result=C1APSlideInner(p,l,0,plane,&c);
 unsigned hit=C1APU(p,0xf0);
 assert(hit==(unsigned)entity);
 assert(result==(entity!=2047));
 assert(may_write(hit,2046)==(entity>=2046));
 assert(may_write(hit,2047)==(entity>=2046));
  /* Pain and death root motion retains the slide against the player without
   * an active target. Never admit a stale or unrelated contact. */
  for(int ground=2046;ground<=2047;ground++){
   assert(move_publish(hit,ground,0,0,3,0,1)==(entity==0||entity>=2046));
   assert(move_publish(hit,ground,0,0,2,0,1)==(entity>=2046));
   assert(move_publish(hit,ground,0,0,3,1,2)==(entity==0||entity>=2046));
   assert(move_publish(hit,ground,0,0,2,1,2)==(entity>=2046));
  }
  assert(!move_publish(hit,0,0,0,3,0,1));
  assert(!move_publish(hit,0,0,0,3,1,2));
 assert(!may_write(hit,2045));
 assert(!may_write(2048,2046));
 if(entity==2047){
  assert(C1APF(p,4*axis)==8.0f*sign&&c.attempts==1&&!p[0x104]);
 }else if(blocked){
  assert(p[0x104]&&c.attempts==1&&C1APF(p,4*axis)==0);
 }else{
  assert(c.attempts==2&&!p[0x104]&&p[0x105]);
  assert(C1APF(p,0xf4+4*axis)==4.0f*sign);
  assert(C1APF(p,0xf4+4*transverse)==1.0f);
  assert(C1APF(p,0xfc+4*axis)==-sign);
  assert(C1APF(p,4*axis)*sign>3.9f&&C1APF(p,4*axis)*sign<=4.0f);
  assert(C1APF(p,4*transverse)==2.0f&&C1APF(p,12+4*transverse)==16.0f);
  assert(C1APU(p,0x6c)==(unsigned)(entity!=2046));
  if(entity!=2046)assert(C1APU(p,0x70)==entity);
 }
}
int main(void){
 int count=0;
 assert(publish(0,2046,1,1,3,1)&&publish(0,2047,1,1,3,1));
 assert(!publish(0,2046,0,1,3,1)&&!publish(0,2046,1,0,3,1));
 assert(!publish(0,2046,1,1,2,1)&&!publish(0,2046,1,1,3,0));
 assert(!publish(1,2046,1,1,3,1)&&!publish(0,1,1,1,3,1));
 for(int i=0;i<=2047;i++)for(int a=0;a<2;a++)for(int s=-1;s<=1;s+=2)
 for(int b=0;b<=1;b++){check(i,a,s,b);count++;}
 printf("PASS %d slide results, combat and death player planes, stale generations\n",count);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    step = (ROOT / "src/game/gsc_host/g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
    gate = step.split(" stage=6;\n", 1)[1].split(" stage=9;\n", 1)[0]
    code = CHECK.replace("/* map contact gate */", gate)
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
