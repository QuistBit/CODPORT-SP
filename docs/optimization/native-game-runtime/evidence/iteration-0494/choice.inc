/* Entity membership ends before the allocation is cleared. The retained
 * record and its tree can outlive that membership until the reader phase. */
static int BodyAllocationHeld(const GscEntityRef*ref){
 /* A stale index must also block a new reservation. */
 return ref&&ref->slot<MAX_GENTITIES&&cod1MapTrees.bodyByEntity[ref->slot]!=0;
}
static int BodyMemberAt(unsigned i,const GscEntityRef*ref){
 const C1GARecord*r=cod1MapTrees.body+i;
 return ref->slot<MAX_GENTITIES&&cod1MapTrees.bodyByEntity[ref->slot]==i+1&&
        r->used&&!cod1MapTrees.detached[i]&&ActorRefEqual(&r->lease.entity,ref);
}
static int BodyAllocationDetach(const GscEntityRef*ref){
 unsigned i;
 const C1BodyModel*b;
 if(!ref||ref->slot>=MAX_GENTITIES)return 0;
 i=cod1MapTrees.bodyByEntity[ref->slot];
 if(!i)return 1;
 if(i>C1MAP_BODY_COUNT)return 0;
 --i;
 if(!BodyMemberAt(i,ref))return 0;
 b=cod1MapTrees.models+i;
 if(!cod1MapTrees.closed[i]||b->key.lease||(b->busy&&!(b->busy==1&&b->cancelled)))return 0;
 cod1MapTrees.detached[i]=1;
 cod1MapTrees.bodyByEntity[ref->slot]=0;
 return 1;
}
int G_Cod1BodyBeforeClear(const GscEntityRef*ref){
 if(!ref||ref->slot>=MAX_GENTITIES)return 0;
 if(!cod1MapTrees.bodyByEntity[ref->slot])return 1;
 return G_Cod1EntitySameAllocation(ref)&&!g_entities[ref->slot].neverFree&&BodyAllocationDetach(ref);
}
typedef struct {
 unsigned index;
 int retained;
 GscEntityRef previous;
} C1MapBodyChoice;
/* No callback or release here. A detached row has no entity, but its tree
 * remains reserved. The first such row must not be skipped for another. */
static int BodyMapSelect(unsigned capacity,const GscEntityRef*player,C1MapBodyChoice*out){
 C1MapBodyChoice choice={0};
 unsigned i;
 float best=-1.0f;
 if(!out||!capacity||capacity>C1MAP_BODY_COUNT||!player||player->slot||
    !cod1MapTrees.ready||cod1MapTrees.closing||!G_Cod1EntitySameAllocation(player)||
    !level.clients||level.maxclients<1||g_entities[0].client!=level.clients)return 0;
 for(i=0;i<capacity;i++){
  const C1GARecord*r=cod1MapTrees.body+i;
  const GscEntityRef*ref=&r->lease.entity;
  const C1BodyModel*m=cod1MapTrees.models+i;
  float score;
  if(m->busy)return 0;
  if(!r->used||cod1MapTrees.detached[i]){
   if(m->key.lease||!!r->used!=!!cod1MapTrees.detached[i]||
      !!r->used!=!!cod1MapTrees.closed[i])return 0;
   memset(&choice,0,sizeof(choice));choice.index=i;choice.retained=!!r->used;
   break;
  }
  if(cod1MapTrees.closed[i]||!BodyMemberAt(i,ref)||ref->slot<MAX_CLIENTS||
     ref->slot>=ENTITYNUM_MAX_NORMAL||!G_Cod1EntitySameAllocation(ref)||
     !C1BodyDistance(g_entities[0].r.currentOrigin,g_entities[ref->slot].r.currentOrigin,&score))return 0;
  if(score>best){best=score;choice.index=i;choice.previous=*ref;choice.retained=1;}
 }
 *out=choice;return 1;
}
