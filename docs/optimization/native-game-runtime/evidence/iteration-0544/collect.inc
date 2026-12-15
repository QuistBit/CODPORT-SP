/* 4D8B0 scans live entity slots, then 4D96A starts a distinct 32-Actor
 * pass. Keep the latter capacity on placed rows only. Slot order is part
 * of the former contract, regardless of BSP allocation/reuse order. */
static int Cod1ActorHookCountValid(void){
 return cod1ActorPrefix.placedRows<=COD1_ACTOR_CAPACITY&&
  cod1ActorPrefix.placedRows<=COD1_ACTOR_ENTITY_HOOKS_MAX&&
  cod1AiDomain.spawnerRows<=COD1_ACTOR_ENTITY_HOOKS_MAX-cod1ActorPrefix.placedRows;
}
static int Cod1ActorHookCollect(cod1ActorEntityHookPhaseRequest_t*out){
 uint32_t i,n;const GscEntityRef*slots[COD1_ACTOR_ENTITY_HOOKS_MAX]={0};
 if(!out||!Cod1ActorHookCountValid())return 0;
 n=cod1ActorPrefix.placedRows+cod1AiDomain.spawnerRows;
 for(i=0;i<n;++i){
  const GscEntityRef*id=i<cod1ActorPrefix.placedRows?&cod1ActorPrefix.rows[i].entity:
   &cod1AiDomainSpawners[i-cod1ActorPrefix.placedRows].entity;
  if(id->slot<MAX_CLIENTS||id->slot>=ENTITYNUM_MAX_NORMAL||slots[id->slot-MAX_CLIENTS]||
     !G_Cod1EntitySameAllocation(id))return 0;
  slots[id->slot-MAX_CLIENTS]=id;
 }
 memset(out,0,sizeof(*out));
 for(i=0;i<COD1_ACTOR_ENTITY_HOOKS_MAX;++i)
  if(slots[i])out->entities[out->count++]=*slots[i];
 return out->count==n;
}
static int Cod1ActorHookStart(const GscActorBootstrapServices*services,uint32_t*count,char*error,size_t size){
 typedef struct {cod1ActorEntityHookPhaseRequest_t input;cod1ActorEntityHookPhaseResult_t result;} Packet;
 Packet*p=calloc(1,sizeof(*p));int ok=0;
 if(!p)return Cod1ActorPrefixFail(error,size,"actor entity hook storage unavailable");
 if(!Cod1ActorHookCollect(&p->input)){
  Cod1ActorPrefixFail(error,size,"actor entity hook membership changed");goto done;
 }
 if(!G_Cod1ActorRunEntityHookPhaseViaServices(services,&p->input,&p->result,error,size))goto done;
 if(!p->result.phaseInvoked||!p->result.allReturned){
  Cod1ActorPrefixFail(error,size,"constructed-cohort hooks did not return");goto done;
 }
 *count=p->result.hookCount;ok=1;
done:
 free(p);return ok;
}
