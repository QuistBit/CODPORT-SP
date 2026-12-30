#ifndef G_COD1_BULLET_BRUSH_H
#define G_COD1_BULLET_BRUSH_H

#include "../g_cod1_r200_collision.h"
#include "../bg_cod1_impact.h"

/* A point trace may finish on the inline model of a moving script brush.
 * It has no sentient or damage owner. Pin the collision pose, not just
 * the slot, across trigger dispatch and temporary event allocation. */
typedef struct {
 GscEntityRef owner;
 entityShared_t shape;
 int model,time;
} C1BulletBrush;

static int BulletBrushCurrent(const C1BulletBrush *b){
 const gentity_t *e;
 if(!b->owner.epoch||b->owner.slot>=ENTITYNUM_WORLD||
    b->owner.slot>=(unsigned)level.num_entities||b->time!=level.time||
    !G_Cod1EntitySameAllocation(&b->owner))return 0;
 e=g_entities+b->owner.slot;
 return R200BrushShape(e)&&e->s.number==(int)b->owner.slot&&e->r.linked&&
     e->r.contents==CONTENTS_SOLID&&e->s.solid==SOLID_BMODEL&&
     !(e->s.eFlags&EF_NONSOLID_BMODEL)&&!e->takedamage&&!e->item&&!e->aiCharacter&&
     e->s.modelindex==b->model&&!memcmp(&b->shape,&e->r,sizeof(b->shape));
}

static int BulletBrushRead(C1BulletBrush *out,const GscEntityRef *ref,
                           const cod1LocationTraceResult_t *hit,unsigned mask){
 const trace_t *tr=&hit->trace;
 const cod1LocationPart_t empty={0};
 C1BulletBrush b={0};
 if(ref->slot>=ENTITYNUM_WORLD||ref->slot>=(unsigned)level.num_entities||
    tr->entityNum!=(int)ref->slot||!(tr->fraction>=0&&tr->fraction<1)||
    tr->startsolid||tr->allsolid||!(mask&CONTENTS_SOLID)||!(mask&tr->contents)||
    memcmp(&hit->part,&empty,sizeof(empty)))return 0;
 b.owner=*ref;b.time=level.time;
 b.model=g_entities[ref->slot].s.modelindex;b.shape=g_entities[ref->slot].r;
 if(!BulletBrushCurrent(&b))return 0;
 *out=b;return 1;
}

/* Same moving-brush convention as Bullet_Fire_Extended. A decal in
 * fixed world coordinates would hang in midair when the brush moves. */
static void BulletBrushEvent(entityState_t *event,const C1BulletBrush *b){
 event->time2|=CI_NOMARKS;
 event->otherEntityNum2=(int)b->owner.slot;
}
#endif
