/* Private conversion plan. No entity free, callback or publication here.
 * Types are port records, not offsets into an Actor. Caller owns live leases. */
#ifndef G_COD1_ACTOR_CONVERSION_H
#define G_COD1_ACTOR_CONVERSION_H
#include "bg_cod1_active_prone14.h"
typedef struct {
    uint32_t saved[6],beforeSupport[6];
    int support;
} C1ConversionPose;
typedef char C1PoseLayout[(offsetof(c1apr14State_t,feetPitch)+sizeof(float)
                         -offsetof(c1apr14State_t,disabled)==24)?1:-1];
static C1ConversionPose C1CapturePose(c1apr14State_t pose,int now,int mode,int flag){
    C1ConversionPose p;
    p.support=!C1APR14_Active(&pose,now) && mode!=8 && !flag;
    memcpy(p.saved,&pose.disabled,sizeof p.saved);
    if(p.support && !pose.disabled){
        pose.disabled=1;
        pose.start=now;
        pose.duration=500;
        pose.bodyPitch=pose.feetPitch=0;
    }
    memcpy(p.beforeSupport,&pose.disabled,sizeof p.beforeSupport);
    return p;
}
/* Numeric identity only. Free rows also own a tree. A full table requires
 * eviction by its real owner before a new plan is made. */
typedef struct { uint32_t tree,entity; } C1BodyRow;
typedef struct { unsigned index;uint32_t actorTree;C1BodyRow body; } C1BodySwap;
static int C1PlanBody(const C1BodyRow *rows,unsigned cap,unsigned entity,
                      uint32_t tree,C1BodySwap *out){
    unsigned i,freeRow=cap;
    if(!rows||!out||!cap||cap>64||entity>=2046||!tree)return 0;
    for(i=0;i<cap;i++){
        if(rows[i].entity==entity||rows[i].tree==tree)return 0;
        if(freeRow==cap && rows[i].entity==UINT32_MAX)freeRow=i;
    }
    if(freeRow==cap || !rows[freeRow].tree)return 0;
    out->index=freeRow;out->actorTree=rows[freeRow].tree;
    out->body.tree=tree;out->body.entity=entity;
    return 1;
}
/* Apply to private projections of validated peers only, before retiring the
 * source Sentient. +34 and +3c still need authoritative producers. */
static int C1TeamExitPeer(cod1ActorRecord_t *a,cod1SentientRecord_t *s,
                          const GscEntityRef *departing,int now,int *deadline,
                          unsigned *enemyCount){
    if(a->activation<0||s->activation<0||!s->enemyKnown||!a->serial||
       a->serial!=s->serial||!ActorRefEqual(&a->owner,&s->owner))return 0;
    if(ActorRefEqual(&s->enemy,departing)){
        if(!*enemyCount||(s->defaults.team==2 && now>INT32_MAX-500))return 0;
        --*enemyCount;
        memset(&s->enemy,0,sizeof s->enemy);
        s->nativeEnemyDeadline38=0;
        if(s->defaults.team==2 && *deadline<now+500)*deadline=now+500;
    }
    if(ActorRefEqual(&a->favoriteEnemy10f8,departing))
        memset(&a->favoriteEnemy10f8,0,sizeof a->favoriteEnemy10f8);
    return 1;
}
/* Distinct later phase. Only interpret raw slot numbers while the exact
 * departing entity is still bound. Require matching typed contact too. */
static int C1ActorExitPeer(cod1ActorRecord_t *a,const GscEntityRef *bound,
                           const GscEntityRef *owner,uint64_t serial){
    uint32_t *path=a->defaults.pathWords+(0x6fc-0x374)/4;
    uint32_t *hit=a->defaults.lifeWords+(0x35c-0x26c)/4;
    int clear=*hit==owner->slot;
    if(a->activation<0||!serial||!owner->epoch||!owner->generation||
       owner->slot>=2046||!ActorRefEqual(bound,owner))return 0;
    if(clear && (!ActorRefEqual(&a->contacts.hit.ref,owner)||
                 a->contacts.hit.actorSerial!=serial))return 0;
    if(((*path)>>16)==owner->slot)*path=(*path&65535u)|0x07ff0000u;
    if(clear){
        *hit=2047;
        memset(&a->contacts.hit,0,sizeof a->contacts.hit);
    }
    if(a->avoidance778.serial==serial && ActorRefEqual(&a->avoidance778.owner,owner))
        memset(&a->avoidance778,0,sizeof a->avoidance778);
    return 1;
}
#endif
