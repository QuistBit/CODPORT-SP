#ifndef G_COD1_BULLET_BRUSH_H
#define G_COD1_BULLET_BRUSH_H

#include "../g_cod1_r200_collision.h"
#include "../bg_cod1_impact.h"
#include "../bg_cod1_script_entity.h"

/* A point trace may finish on the inline model of a moving script brush.
 * It has no sentient or damage owner. Pin the collision pose, not just
 * the slot, across trigger dispatch and temporary event allocation. */
typedef struct {
 GscEntityRef owner;
 entityShared_t shape;
 int model,time,drone;
} C1BulletBrush;

/* makeFakeAI creates a moving script_model box. It remains a script
 * object, with its own scripted death and no Sentient damage handler. */
static int BulletDroneBody(const gentity_t*e){
 return e->inuse&&e->r.linked&&C1SM_DroneShape(e)&&!e->client&&!e->aiCharacter&&
     e->classname&&!strcmp(e->classname,"script_model")&&!e->item&&!e->takedamage;
}

static int BulletBrushCurrent(const C1BulletBrush *b){
 const gentity_t *e;
 if(!b->owner.epoch||b->owner.slot>=ENTITYNUM_WORLD||
    b->owner.slot>=(unsigned)level.num_entities||b->time!=level.time||
    !G_Cod1EntitySameAllocation(&b->owner))return 0;
 e=g_entities+b->owner.slot;
 if(b->drone)return BulletDroneBody(e)&&e->s.number==(int)b->owner.slot&&
     e->s.modelindex==b->model&&!memcmp(&b->shape,&e->r,sizeof(b->shape));
 return R200BrushShape(e)&&e->s.number==(int)b->owner.slot&&e->r.linked&&
     e->r.contents==CONTENTS_SOLID&&e->s.solid==SOLID_BMODEL&&
     !(e->s.eFlags&EF_NONSOLID_BMODEL)&&!e->takedamage&&!e->item&&!e->aiCharacter&&
     e->s.modelindex==b->model&&!memcmp(&b->shape,&e->r,sizeof(b->shape));
}

/* CM returns the particular BSP brush contents, while a solid inline
 * mover publishes SOLID at link time. DETAIL is a compile-time brush
 * classification and does not change the solid face into a window. */
static int BulletBrushSolidFace(int contents){
 return contents==CONTENTS_SOLID||contents==(CONTENTS_SOLID|CONTENTS_DETAIL);
}

/* A solid script mover can contain a separate projectile clip brush.
 * CM reports that face's contents, even if a different box contributed
 * startsolid. Only the exact clip pair qualifies for a terminal impact. */
static int BulletBrushInlineFace(int contents){
 return BulletBrushSolidFace(contents)||contents==(CONTENTS_MISSILECLIP|CONTENTS_CLIPSHOT);
}

static int BulletBrushRead(C1BulletBrush *out,const GscEntityRef *ref,
                           const cod1LocationTraceResult_t *hit,unsigned mask){
 const trace_t *tr=&hit->trace;
 const cod1LocationPart_t empty={0};
 C1BulletBrush b={0};
 if(ref->slot>=ENTITYNUM_WORLD||ref->slot>=(unsigned)level.num_entities||
    tr->entityNum!=(int)ref->slot||!(tr->fraction>=0&&tr->fraction<1)||
     tr->allsolid||!(mask&tr->contents)||memcmp(&hit->part,&empty,sizeof(empty)))return 0;
 b.drone=tr->contents==C1SM_DRONE_CONTENTS;
 /* ActorBulletLocation checks the exact endpoint of a later solid
  * entry. A through-window trace cannot use this overlap case. */
 if(tr->startsolid&&(tr->startsolid!=qtrue||tr->fraction<=0||
     (!b.drone&&!BulletBrushInlineFace(tr->contents))))return 0;
 if(!b.drone&&!(mask&CONTENTS_SOLID))return 0;
 b.owner=*ref;b.time=level.time;
 b.model=g_entities[ref->slot].s.modelindex;b.shape=g_entities[ref->slot].r;
 if(!BulletBrushCurrent(&b))return 0;
 *out=b;return 1;
}

/* A breakable window has an inline collision model and a separate
 * damage trigger. Its contents select the through-shot branch. Do
 * not give a synthetic hull, a world brush or a body that behavior.
 * The detail and clip flags on the pane are orthogonal to the ray. */
static int BulletWindowTrace(const cod1LocationTraceRequest_t *q,const cod1LocationTraceResult_t *hit){
 const trace_t *t=&hit->trace;
 const int n=t->entityNum;
 double progress=0;
 if(!(q->mask&0x10u)||((unsigned)t->contents&~0x08030000u)!=0x10u||
    n<MAX_CLIENTS||n>=ENTITYNUM_WORLD||n>=level.num_entities||n==q->owner||
    n==q->suppressedEntity||t->startsolid||t->allsolid||hit->part.kind||
    !(t->fraction>0&&t->fraction<1)||!isfinite(t->plane.dist)||
    !R200BrushShape(g_entities+n))return 0;
 for(int i=0;i<3;i++){
  if(!isfinite(t->endpos[i])||!isfinite(t->plane.normal[i]))return 0;
  progress+=((double)t->endpos[i]-q->start[i])*((double)q->end[i]-q->start[i]);
 }
 return isfinite(progress)&&progress>0;
}

/* Retain each displaced brush, independently of any terminal hit. */
typedef struct {unsigned count;C1BulletBrush panes[13];} C1BulletWindows;
static int BulletWindowsCurrent(const C1BulletWindows *w){
 if(w->count>13)return 0;
 for(unsigned i=0;i<w->count;i++)
  if(w->panes[i].drone||!BulletBrushCurrent(w->panes+i))return 0;
 return 1;
}
static int BulletWindowEnter(C1BulletWindows *w,const GscEntityRef *ref,
                              const cod1LocationTraceRequest_t *q,const cod1LocationTraceResult_t *hit){
 C1BulletBrush b;
 if(w->count>=13||!BulletWindowTrace(q,hit)||!BulletBrushRead(&b,ref,hit,q->mask)||b.drone)return 0;
 for(unsigned i=0;i<w->count;i++)
  if(w->panes[i].owner.slot==ref->slot)return 0;
 w->panes[w->count++]=b;
 return 1;
}

/* Same moving-brush convention as Bullet_Fire_Extended. A decal in
 * fixed world coordinates would hang in midair when the brush moves. */
static void BulletBrushEvent(entityState_t *event,const C1BulletBrush *b){
 event->time2|=CI_NOMARKS;
 event->otherEntityNum2=(int)b->owner.slot;
}
#endif
