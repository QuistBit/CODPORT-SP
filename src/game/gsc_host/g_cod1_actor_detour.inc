/* GAME 53500 and 63140. The selected neighbour's trajectory, physical
 * bounds and Sentient lease must all come from the same world visit. */
#include "../bg_cod1_actor_detour14.h"
#include "../../qcommon/cod1_path_sight.h"
typedef struct {
 C1MapPathOperation *operation;
 cod1ActorPathView_t peer;
 cod1ActorLease_t player;
 entityShared_t bounds;
 unsigned serverFlags;
 float base[3],origin[3];
 int now,falling,playerTeam;
} C1MapDetour;

/* 53500 can still read the same Actor's origin through +6FE after
 * 59693 relinks it. This is a contents transition, not the 4C5FE free.
 * The current path view and bounds have to match on every read. */
static int ActorMapDetourPeer(const cod1ActorRecord_t*a,unsigned contents,int falling){
 if(!ActorBspLinkedOwner(a))return 0;
 if(!falling)return a->alive!=0&&contents!=CONTENTS_CORPSE;
 if(a->alive||falling!=a->turretMount.currentStack[0])return 0;
 if(contents==COD1_SPATIAL_ACTOR_CONTENTS)return 1;
 return contents==CONTENTS_CORPSE&&falling==6&&ActorMapDeathSource(a)&&
    level.time>=0&&a->scriptedController.base_entered_ms>=0&&
    level.time-a->scriptedController.base_entered_ms>=500;
}

static int ActorMapDetourCurrent(const C1MapDetour*w){
 const cod1ActorLease_t*l=w->player.serial?&w->player:&w->peer.lease;
 const cod1ActorLease_t*owner=&w->operation->frame.clock.owner.lease;
 const gentity_t*e=g_entities+l->entity.slot;
 cod1ActorPathView_t peer;
 if(level.time!=w->now||!ActorMapPathPlanning(w->operation)||!ActorLeaseValid(owner)||
    memcmp(g_entities[owner->entity.slot].r.currentOrigin,w->origin,12)||
    memcmp(&w->bounds,&e->r,sizeof(w->bounds))||memcmp(w->base,e->s.pos.trBase,12))return 0;
 if(w->player.serial)
  return !w->peer.lease.serial&&!w->falling&&ActorMapPlayerObstacle(l)&&
   (w->playerTeam==1||w->playerTeam==2)&&
   cod1Sentients[l->sentientIndex].defaults.team==w->playerTeam;
 /* Two reads can have different padding after the x86 lease or view.
  * Keep every named field, including the independent native flags. */
 return G_Cod1ActorPathRead(&l->entity,&peer)&&ActorSameSenseOwner(&peer.lease,l)&&
    peer.flags==w->peer.flags&&peer.contents==w->peer.contents&&peer.linked==w->peer.linked&&
  ActorMapDetourPeer(cod1Actors+l->actorIndex,peer.contents,w->falling)&&
  cod1Actors[l->actorIndex].nativeData.entity.nativeServerFlags==w->serverFlags;
}

/* The probe in GAME 61B84 uses mask -1. The ordinary path service
 * checks the registered binding but filters on the floor mask. Use
 * the shared target-only hull test for the remaining Actor contents. */
static int ActorMapDetourValid(void*);
static int ActorMapBoundProbe(void*,int(*)(void*),const cod1ActorPathView_t*,const entityShared_t*,
 unsigned,const float*,const float*,const float*,const float*,int,int*);
static int ActorMapDetourProbe(void*ctx,const float*a,const float*b,const float*mins,
 const float*maxs,int probe,int*hit){
 C1MapDetour*w=ctx;
 return !w->player.serial&&ActorMapBoundProbe(ctx,ActorMapDetourValid,&w->peer,&w->bounds,
  w->serverFlags,a,b,mins,maxs,probe,hit);
}
static int ActorMapBoundProbe(void*ctx,int(*current)(void*),const cod1ActorPathView_t*peer,
 const entityShared_t*r,unsigned serverFlags,const float*a,const float*b,const float*mins,
 const float*maxs,int probe,int*hit){
 const cod1ActorLease_t*l=&peer->lease;
 C1PathSight t;
 cod1PathSightQuery_t q={0},sent;
 int value=0,i;
 float enter,leave;
 if(probe!=(int)l->entity.slot||!current(ctx)||!hit||
    mins[0]!=-15||mins[1]!=-15||mins[2]!=18||maxs[0]!=15||maxs[1]!=15||maxs[2]!=72)return 0;
 q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 q.slot=l->entity.slot;q.actor=ActorSpatialKey(l);q.expectedContents=peer->contents;
 memcpy(q.start,a,12);memcpy(q.end,b,12);sent=q;
 if(trap_Cod1PathSight(&sent,&value)!=COD1_SPATIAL_OK||memcmp(&sent,&q,sizeof(q))||
    (value&&value!=-1)||!current(ctx))return 0;
 if(!q.expectedContents||(q.expectedContents&COD1_SPATIAL_FLOOR_MASK)){
  *hit=value!=0;return 1;
 }
 if(r->bmodel||(serverFlags&COD1_SPATIAL_NATIVE_CAPSULE_FLAG)||
    !C1MMP14_Vec(r->mins)||!C1MMP14_Vec(r->maxs))return 0;
 for(i=0;i<3;i++){
  double lo=(a[i]<b[i]?a[i]:b[i])+(double)mins[i]-1.0;
  double hi=(a[i]>b[i]?a[i]:b[i])+(double)maxs[i]+1.0;
  if(r->mins[i]>r->maxs[i])return 0;
  if(i){lo=C1PS_Store(lo);hi=C1PS_Store(hi);}
  if(hi<r->absmin[i]||lo>r->absmax[i]){*hit=0;return 1;}
 }
 C1PS_Prepare(&t,a,b,mins,maxs,r->currentOrigin);
 *hit=C1PS_Axes(&t,r->mins,r->maxs,&enter,&leave)!=0;
 return 1;
}

static int ActorMapDetourTrace(void*,int,const float*,const float*,const float*,
 const float*,int,uint32_t,c1mmp14Trace_t*);
static int ActorMapDetourFailure(const cod1ActorLease_t*l,const C1AF14Frame*v,
 const C1AF14Stage*step,const C1AF14Member*m,const char*phase){
 G_Printf("[map detour] refused owner=%u/%u tick=%d phase=%s peer=%d team=%d motion=%d hit=%d "
          "distance2=%.6g category=%d tail=%d delay=%d retry=%d\n",
          l->entity.slot,l->entity.generation,v->now,phase,m?m->slot:-1,m?m->team:-1,
          m?m->motionKnown:0,m?m->hit:-1,step->nearSquared,v->category,
          step->tail,v->timeout,v->deadline);
 return 0;
}
static int ActorMapDetour(C1MapPathOperation*operation,const cod1ActorLease_t*l,
 const C1AF14Frame*v,C1AF14Stage*step,unsigned char*out){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const C1AF14Member*m;
 cod1ActorLease_t peer;
 C1MapDetour w={0};
 const int player=C1AF14ClientObstacle(v,step)||C1AF14OpposingTail(v,step);
 int row=step->nearIndex;
 if(!operation||!ActorLeaseValid(l)||!ActorSameSenseOwner(l,&operation->frame.clock.owner.lease)||
    step->classified!=-1||!ActorMapPathOwner(operation))
  return ActorMapDetourFailure(l,v,step,NULL,"owner");
 /* Both scripted nodes and following a live target use 53500.
  * Require the graph and destination that produced this path. */
 if(!a->combat.active&&(!a->positionPostinit||!a->goalGraphReceipt||
    a->pathGraphReceipt!=a->goalGraphReceipt||!ActorMapRouteGoal(l,a)))
  return ActorMapDetourFailure(l,v,step,NULL,"route");
 if(!step->nearKind){
  if(step->tail==2047)return ActorMapDetourFailure(l,v,step,NULL,"tail");
  for(row=0;row<C1AF14_ROWS;row++)
   if(v->members[row].slot==step->tail&&
      (player?v->members[row].player:v->members[row].kind==C1AF14_ACTOR))break;
 }
 if((unsigned)row>=C1AF14_ROWS||row==v->owner)return ActorMapDetourFailure(l,v,step,NULL,"row");
 m=v->members+row;
 if(!ActorPerceptionMemberLease(cod1Sentients+row,&peer)||peer.sentientIndex!=(unsigned)row||
    peer.entity.slot!=(unsigned)m->slot)return ActorMapDetourFailure(l,v,step,m,"peer");
 if(player){
  if(!m->player||!ActorMapPlayerObstacle(&peer))return ActorMapDetourFailure(l,v,step,m,"player");
  w.player=peer;w.playerTeam=m->team;
 }else{
  if(m->kind!=C1AF14_ACTOR||peer.kind!=COD1_ACTOR_LEASE_ACTOR||
     !G_Cod1ActorPathRead(&peer.entity,&w.peer)||!w.peer.linked||
     !ActorSameSenseOwner(&peer,&w.peer.lease))return ActorMapDetourFailure(l,v,step,m,"actor");
  if(!cod1Actors[peer.actorIndex].alive)w.falling=cod1Actors[peer.actorIndex].turretMount.currentStack[0];
  w.serverFlags=cod1Actors[peer.actorIndex].nativeData.entity.nativeServerFlags;
 }
 w.operation=operation;w.bounds=g_entities[m->slot].r;w.now=v->now;
 memcpy(w.base,m->trBase,12);memcpy(w.origin,v->origin,12);
 memcpy(&operation->actor,a,sizeof(*a));
 memcpy(&operation->sentient,cod1Sentients+l->sentientIndex,sizeof(operation->sentient));
 if(!w.bounds.linked||!ActorMapDetourCurrent(&w))return ActorMapDetourFailure(l,v,step,m,"before");
 if(!C1AD14Try(out,p,v,step,w.bounds.currentOrigin,a->scriptedController.timer28,
               ActorMapDetourTrace,ActorMapDetourProbe,&w))
  return ActorMapDetourFailure(l,v,step,m,"path");
 if(!ActorMapDetourCurrent(&w))return ActorMapDetourFailure(l,v,step,m,"after");
 if(g_debugMove.integer>1&&C1PFShort(out,0x380)!=C1PFShort(p,0x380))
  G_Printf("[map detour] owner=%u tick=%d peer=%u points=%d/%d retry=%d\n",
   l->entity.slot,v->now,peer.entity.slot,C1PFShort(p,0x380),C1PFShort(out,0x380),step->deadline);
 return 1;
}
