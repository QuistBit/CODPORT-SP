#ifndef GSC_ACTOR_HIT14_H
#define GSC_ACTOR_HIT14_H

/* Internal tagged reply to the synchronous look command. Epoch and
 * shooter come from the checked request. Session copies the reply by
 * value. No GSC script return value, pointer or public game ABI change. */
enum { GSC_ACTOR_LOOK_RESULT_DAMAGE=GSC_ACTOR_LOOK_RESULT_FLOAT+1,
       GSC_ACTOR_LOOK_RESULT_LETHAL };
typedef struct {
 uint32_t kind;
 int amount;
 uint32_t slot,generation,reserved;
} GscActorHit14;
typedef char GscActorHit14Size[sizeof(GscActorHit14)==sizeof(GscActorLookReply)?1:-1];

static void GscActorHit14Write(GscActorLookReply*out,const GscEntityRef*victim,int amount,int lethal){
 GscActorHit14 v={lethal?GSC_ACTOR_LOOK_RESULT_LETHAL:GSC_ACTOR_LOOK_RESULT_DAMAGE,amount,victim->slot,victim->generation,0};
 memcpy(out,&v,sizeof(v));
}

static int GscActorHit14Read(const GscActorLookReply*reply,const GscEntityRef*shooter,
 GscEntityRef*victim,int*amount){
 GscActorHit14 v;
 memcpy(&v,reply,sizeof(v));
 if((v.kind!=GSC_ACTOR_LOOK_RESULT_DAMAGE&&v.kind!=GSC_ACTOR_LOOK_RESULT_LETHAL)||v.amount<=0||v.reserved||
    !shooter->epoch||!shooter->generation||shooter->slot==v.slot||!v.generation||
    v.slot!=0)return 0;
 victim->epoch=shooter->epoch;victim->slot=v.slot;victim->generation=v.generation;
 *amount=v.amount;
 return 1;
}
#endif
