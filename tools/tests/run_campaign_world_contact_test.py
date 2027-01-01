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
#include "bg_cod1_actor_move_api.h"
#include "bg_cod1_actor_path_wall.h"
#include "bg_cod1_actor_path_step14.h"
enum { COD1_ACTOR_LEASE_PLAYER=1, COD1_ACTOR_LEASE_ACTOR=2, ENTITYNUM_WORLD=1022, ENTITYNUM_NONE=1023 };
typedef struct {uint64_t epoch;unsigned slot,generation;} Ref;
typedef struct {Ref ref;uint64_t actorSerial;} C1ContactOwner;
typedef struct {uint64_t serial;Ref entity;unsigned kind,actorIndex,sentientIndex;} cod1ActorLease_t;
typedef struct {int linked;float currentOrigin[3],mins[3],maxs[3];int bmodel;} entityShared_t;
typedef struct {entityShared_t r;} gentity_t;
typedef struct {cod1ActorLease_t lease;unsigned flags,contents;int linked;} cod1ActorPathView_t;
typedef struct {struct {struct {cod1ActorLease_t lease;} owner;} clock;struct {int now;} request;} C1MapPoseCall;
typedef struct {
 C1MapPoseCall*owner;
 struct {float origin[3];struct {C1ContactOwner hit;} contacts;} fields;
 unsigned char path[C1PF_BYTES];
 C1PathHeading history;
 uint64_t world,graph;
 unsigned flags;
 cod1ActorLease_t target;
} C1MapMovement;
typedef struct {
 unsigned ground,flags;int changed;
 struct {unsigned physics;}motion;
 C1APMovement move;
 struct {C1ContactOwner hit,ground;} contacts;
} C1PredictionStep;
typedef struct {
 int built;
 struct {struct {int nearestFallback;} path;} plan;
} C1MapReplan;
static struct {int integer;} g_debugMove;
static struct {struct {int cell0774;}defaults;struct {struct {unsigned nativeServerFlags;}entity;}nativeData;} cod1Actors[3];
static struct {int observation59;} cod1Sentients[3];
static gentity_t g_entities[1024];
static unsigned cod1SentientByEntity[1024],generation[1024];
static cod1ActorLease_t player,ally;
static int moves,change,shrink;
static cod1PathContact_t physical;
static int ActorRefEqual(const Ref*x,const Ref*y){return x->epoch==y->epoch&&x->slot==y->slot&&x->generation==y->generation;}
static int ActorSameSenseOwner(const cod1ActorLease_t*x,const cod1ActorLease_t*y){
 return x->serial==y->serial&&ActorRefEqual(&x->entity,&y->entity)&&x->kind==y->kind&&
  x->actorIndex==y->actorIndex&&x->sentientIndex==y->sentientIndex;
}
static int ActorMapEnemyPlane(const int*active,unsigned hit,const C1ContactOwner*contact){
 return *active&&hit==0&&contact->ref.slot==hit;
}
static int ActorMapPlayerPlane(unsigned hit,const C1ContactOwner*contact){
 return hit==0&&contact->ref.slot==hit&&contact->ref.generation==3;
}
static int ActorContactBind(unsigned slot,C1ContactOwner*out){
 *out=(C1ContactOwner){0};
 if(slot>=2046)return slot<=2047;
 if(slot>=ENTITYNUM_WORLD||!generation[slot])return 0;
 out->ref=(Ref){19,slot,generation[slot]};
 if(slot==31)out->actorSerial=ally.serial;
 return 1;
}
static int ActorContactCurrent(unsigned slot,const C1ContactOwner*out){
 C1ContactOwner v;
 return ActorContactBind(slot,&v)&&ActorRefEqual(&out->ref,&v.ref)&&out->actorSerial==v.actorSerial;
}
static int SentientLeaseForEntity(const Ref*r,cod1ActorLease_t*out){
 if(r->slot&&r->slot!=31)return 0;
 *out=r->slot?ally:player;
 return 1;
}
static int ActorMapPlayerObstacle(const cod1ActorLease_t*l){return l->kind==1&&l->serial&&!l->entity.slot;}
static int ActorMapContactPeer(const cod1ActorLease_t*l,const cod1ActorLease_t*t){
 return t->kind==2&&t->serial&&t->entity.slot!=l->entity.slot&&t->actorIndex!=l->actorIndex;
}
static cod1PathContact_t G_Cod1PathPhysicalContact(const Ref*r){
 return r->slot==70?physical:(cod1PathContact_t){.valid=r->slot==71};
}
static int ActorMapMovementCurrent(const C1MapMovement*c){return c->world==73;}
static int worldStep(C1APMovement*out,const unsigned char*input){
 memset(out,0,sizeof(*out));memcpy(out->physics,input,C1AP_BYTES);
 ++moves;
 out->result=1;C1APSetU(out->physics,0xf0,71);out->physics[0x104]=1;
 if(change==1)generation[70]++;
 if(change==2)physical.time++;
 return 1;
}
static int ActorMapWallPlan(C1MapReplan*c,C1MapMovement*move,unsigned char*p){
 c->built=1;
 if(shrink)C1PFSetShort(p,0x380,1);
 if(change==3)generation[71]++;
 if(change==4)physical.revision++;
 return 1;
}
#define C1APMove(out,input,...) worldStep(out,input)
#define G_Printf(...) ((void)0)
static int rays,probes,sabotage;static unsigned mask,peerFlags;
static int G_Cod1ActorPathRead(const Ref*r,cod1ActorPathView_t*out){
 if(!ActorRefEqual(&ally.entity,r))return 0;
 *out=(cod1ActorPathView_t){ally,peerFlags,17,g_entities[31].r.linked};return 1;
}
static int ActorMapBoundProbe(void*ctx,int(*current)(void*),const cod1ActorPathView_t*peer,
 const entityShared_t*r,unsigned flags,const float*a,const float*b,const float*mins,
 const float*maxs,int probe,int*hit){
 assert(current(ctx)&&peer->lease.serial==ally.serial&&probe==31);
 assert(peer->contents==17&&r->linked&&flags==2&&mins[0]==-15&&maxs[2]==72);
 *hit=0;probes++;
 if(sabotage==1)peerFlags++;
 if(sabotage==2)g_entities[31].r.bmodel++;
 if(sabotage==3)ally.sentientIndex++;
 if(sabotage==4)cod1Actors[1].nativeData.entity.nativeServerFlags++;
 return current(ctx);
}
static int ActorMapReachTrace(void*ctx,int(*current)(void*),int capsule,const float*a,const float*b,
 const float*mins,const float*maxs,int pass,uint32_t contents,c1mmp14Trace_t*t){
 assert(current(ctx)&&capsule==1&&contents==mask&&pass==2047);
 assert(mins[0]==-15&&maxs[2]==72);rays++;
 memset(t,0,sizeof(*t));t->fraction=1;memcpy(t->end,b,12);
 if(a[2]!=b[2]){
  assert(a[2]-b[2]==72);t->fraction=.25f;t->normal[2]=1;t->end[2]=a[2]-18;
 }
 if(sabotage==5)generation[70]++;
 if(sabotage==6)physical.revision++;
 if(sabotage==7)physical.time++;
 if(sabotage==8)physical.flags++;
 if(sabotage==9)cod1Actors[0].defaults.cell0774++;
 if(sabotage==10)g_entities[70].r.linked=0;
 if(sabotage==11)g_entities[31].r.currentOrigin[1]++;
 return sabotage!=12&&current(ctx);
}
@GAME@
static C1MapPoseCall frame={0};
static void setup(void){
 frame.clock.owner.lease=(cod1ActorLease_t){11,{19,27,3},2,0,0};frame.request.now=1000;
 player=(cod1ActorLease_t){12,{19,0,3},1,0,1};
 ally=(cod1ActorLease_t){13,{19,31,3},2,1,2};
 physical=(cod1PathContact_t){501,54,0,300,1};
 generation[0]=generation[27]=generation[31]=generation[70]=generation[71]=3;
 g_entities[0].r.linked=g_entities[27].r.linked=g_entities[31].r.linked=g_entities[70].r.linked=g_entities[71].r.linked=1;
 cod1SentientByEntity[0]=2;cod1SentientByEntity[31]=3;
 moves=change=shrink=0;
}
static int move_publish(unsigned hit,unsigned g,int aiming,int playerFlag,unsigned gen,int active,int motion){
 const int dying=motion==1,pain=motion==2,rootMotion=motion!=0,stopped=!motion;
 C1PredictionStep s={0};
 C1MapMovement c={.owner=&frame,.graph=501};
 C1MapWallHits planes={0};
 const int *a=&active;
 const cod1ActorLease_t*l=&frame.clock.owner.lease;
 int ground;
 s.ground=g;
 if(!ActorContactBind(g,&s.contacts.ground)||!ActorContactBind(hit,&s.contacts.hit))return 0;
 if(hit<2046&&!ActorMapWallRemember(&c,&planes,hit))return 0;
 if(hit<2046)s.contacts.hit.ref.generation=gen;
 c.target.entity=(Ref){19,0,3};c.target.kind=playerFlag;
 if(playerFlag==COD1_ACTOR_LEASE_ACTOR)c.target=ally;
 if(!ActorContactCurrent(hit,&s.contacts.hit))return 0;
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
  assert(!move_publish(hit,27,0,0,3,0,1));
  assert(!move_publish(hit,27,0,0,3,1,2));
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
static void sequences(void){
 C1MapMovement c={.owner=&frame,.graph=501,.world=73};
 for(int k=0;k<14;k++){
  C1MapWallHits w={0};
  setup();
  assert(ActorMapWallRemember(&c,&w,31)&&ActorMapWallRemember(&c,&w,0)&&
     ActorMapWallRemember(&c,&w,70)&&ActorMapWallCurrent(&c,&w));
  assert(!ActorMapWallRemember(&c,&w,2046));
  switch(k){
   case 0:generation[70]++;break;
   case 1:g_entities[0].r.linked=0;break;
   case 2:physical.valid=0;break;
   case 3:physical.receipt++;break;
   case 4:physical.revision++;break;
   case 5:physical.flags=0x4000;break;
   case 6:physical.time++;break;
   case 7:player.serial++;break;
   case 8:ally.serial++;break;
   case 9:ally.sentientIndex++;break;
   case 10:g_entities[31].r.mins[0]++;break;
   case 11:g_entities[70].r.maxs[2]++;break;
   case 12:g_entities[31].r.currentOrigin[1]++;break;
   case 13:cod1SentientByEntity[31]=0;break;
  }
  assert(!ActorMapWallCurrent(&c,&w));
 }
 for(int k=0;k<11;k++){
  unsigned char p[C1PF_BYTES]={0},life[C1AP_BYTES]={0};
  C1PredictionStep s={0};C1MapWallHits w={0};C1MapReplan route={0};
  unsigned char*body=s.move.physics;
  setup();change=k;shrink=k==5;
  C1PFSetShort(p,0x380,2);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x38a,2047);
  C1PFSetFloat(p,12,1);C1PFSetFloat(p,0x3b0,84);C1PFSetWord(p,0x3bc,400);
  C1APSetF(body,0x2c,8);C1APSetF(body,0xf8,3);C1APSetF(body,0x100,1);
  C1APSetS(life,0x18,2046);C1APSetS(body,0x18,2046);
  s.move.result=1;
  C1APSetU(body,0xf0,k>=9?31:70);
  if(k==6)physical.flags=0x4000;
  if(k==7)physical.time=400;
  if(k==8)physical.time=401;
  if(k==10)C1APSetF(body,0,8);
  int ok=ActorMapWallTurn(&c,&s,p,life,&w);
  if(k==1||k==2){assert(!ok&&moves==1);continue;}
  assert(ok&&moves==(k<6));
  assert(ActorContactBind(C1APU(body,0xf0),&s.contacts.hit));
  ok=ActorMapWallFinish(&route,&c,&s,p,&w);
  if(k==3||k==4){assert(!ok);continue;}
  assert(ok&&ActorMapWallCurrent(&c,&w));
  unsigned actual=C1APU(body,0xf0);
  assert(ActorContactCurrent(actual,&s.contacts.hit));
  assert(actual==(k==0?71:k<9?70:k==9?31:2047));
  if(k>=9)assert(!route.built&&C1PFShort(p,0x384)==-1&&C1PFShort(p,0x38a)==31);
  else assert(route.built&&C1PFShort(p,0x380)==(shrink?1:2));
 }
 puts("PASS three live planes, 14 stale owners or hulls, 11 retry, replan and Sentient transitions");
}
static void travel(void){
 int total=0;
 const unsigned first[]={2047,2046,70,70,70,70,0,0,31,31,70,70,70,70};
 const int targets[]={2047,31,31,31,31,0,0,0,31,31,31,2047,70,31};
 for(int k=0;k<14;k++)for(int fail=0;fail<=(k==3?12:0);fail++){
  C1MapMovement c={.owner=&frame,.graph=501,.world=73};
  unsigned char*p=c.path,saved[C1PF_BYTES];
  float origin[3]={0},root[3]={8,0,0};
  C1PathStep next,before;
  setup();rays=probes=0;sabotage=fail;
  cod1Actors[1].nativeData.entity.nativeServerFlags=2;
  cod1Actors[0].defaults.cell0774=k==7||k==9?1001:1000;
  if(k==4||k==5||k>=10)physical.flags=0x4000;
  assert(ActorContactBind(first[k],&c.fields.contacts.hit));
  if(k==13)c.fields.contacts.hit.ref.generation++;
  for(int j=0;j<2;j++){
   C1PFSetFloat(p,28*j,320.f-160*j);C1PFSetFloat(p,28*j+12,1);C1PFSetFloat(p,28*j+20,160);
  }
  C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x384,k==10?0:-1);
  C1PFSetShort(p,0x388,1);C1PFSetShort(p,0x38a,targets[k]);
  C1PFSetFloat(p,0x38c,320);C1PFSetFloat(p,0x398,1);C1PFSetFloat(p,0x3a4,1);
  C1PFSetFloat(p,0x3ac,140);C1PFSetFloat(p,0x3b0,400);C1PFSetFloat(p,0x3c4,160);
  C1PFSetFloat(p,0x3b4,20);C1PFSetWord(p,0x3bc,k==3?300:301);
  memcpy(saved,p,sizeof(saved));mask=targets[k]?0x820011u:0x2820011u;
  memset(&next,0x55,sizeof(next));before=next;
  int ok=ActorMapPrepareTravel(&c,&next,origin,root,first[k]);
  assert(!memcmp(p,saved,sizeof(saved))&&!c.history.next);
  assert(ok==(!fail&&k<12));
  assert(probes==(k==3||k==4||k==8));
  if(ok){
   assert(next.step==8&&next.history.next==1);
   assert((rays!=0)==(k>=3&&k!=7&&k!=9));
  }else assert(!memcmp(&next,&before,sizeof(next)));
  total++;
 }
 printf("PASS %d previous hit, independent tail, deadline and provider ownership cases\n",total);
}
int main(void){
 sequences();
 travel();
 int count=0;
 setup();
 generation[31]=generation[70]=generation[71]=0;
 assert(publish(0,2046,1,1,3,1)&&publish(0,2047,1,1,3,1));
 assert(publish(0,2046,0,0,3,0)&&publish(0,2047,0,1,3,1));
 assert(!publish(0,2046,1,0,3,1)&&!publish(0,2046,0,0,2,0));
 assert(move_publish(0,2046,1,COD1_ACTOR_LEASE_ACTOR,3,1,3));
 assert(!move_publish(0,2046,1,COD1_ACTOR_LEASE_ACTOR,2,1,3));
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
    resources = (GAME / "gsc_host/g_cod1_actor_locomotion_resources.inc").read_text(encoding="utf-8")
    fields = (GAME / "g_cod1_path_entity_host.h").read_text(encoding="utf-8")
    fields = fields[fields.index("/* A value copy of the horizontal plane"):fields.index("cod1PathContact_t G_Cod1NodeGraphContact(")]
    start = resources.index("static int ActorMovementGround(")
    ground = resources[start:resources.index("\n}", start) + 2] + "\n"
    wall = step[step.index("/* A step can touch three different surfaces"):step.index("/* 572C0 leaves the GSC orientation")]
    travel = (ROOT / "src/game/gsc_host/g_cod1_actor_reacquire.inc").read_text(encoding="utf-8")
    travel = travel[travel.index("/* 52E37 uses"):travel.index("static int ActorMapSideReach(")]
    # These contact fixtures have complete paths. No graph lookup is
    # legal here. The route-value test exercises the extension callback.
    travel = (travel[:travel.index("static int ActorMapExtendTravel(")]
              + "static int ActorMapExtendTravel(void*c,const unsigned char*p,const float*x,unsigned char*o){abort();return 0;}\n"
              + travel[travel.index("static int ActorMapPrepareTravel("):])
    code = (CHECK.replace("/* map contact gate */", gate).replace("@GAME@", ground + wall + travel)
            .replace("static cod1PathContact_t physical;", fields + "static cod1PathContact_t physical;"))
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
