#ifndef G_COD1_PLAYER_TRAIL_H
#define G_COD1_PLAYER_TRAIL_H
#include "bg_cod1_lean.h"
#include <stddef.h>
#include <stdint.h>
#include <math.h>

/* GAME instance history, not the current sentient eye cache. The older
 * row is deliberately zero until the second successful sample. */
typedef struct {
    int last,head;
    vec3_t eye[2];
    int stamp[2];
} c1PlayerTrail_t;
_Static_assert(sizeof(c1PlayerTrail_t)==40 && offsetof(c1PlayerTrail_t,stamp)==32,
               "player trail record");
typedef struct {
    uint64_t epoch;
    c1PlayerTrail_t record;
} c1TrailOwner_t;

static int C1TrailAdvance(c1TrailOwner_t *owner,uint64_t epoch,int now,int interval,
                          const float *origin,const playerState_t *ps,int boundDeath){
    vec3_t eye;
    c1PlayerTrail_t *r;
    unsigned next;
    if(!owner || !epoch || !origin || !ps)return -1;
    r=&owner->record;
    if(owner->epoch!=epoch){
        memset(r,0,sizeof(*r));
        owner->epoch=epoch;
    }
    if((unsigned)r->head>1)return -1;
    if((int32_t)((uint32_t)now-(uint32_t)r->last)<=interval)return 0;
    /* GAME 0863D / 73F80 samples the eye after the final movement step.
     * Free PM_DEAD has cleared the stance. A dead passenger still has
     * an active stance and a descending eye in the bound command. */
    if(ps->pm_type==PM_DEAD){
        if(ps->viewheight!=ps->deadViewHeight)return -1;
        if(boundDeath){
            if(!ps->cod1EyeTarget||!BG_Cod1LeanActive(ps)||ps->cod1EyeStart)return -1;
        }else if(ps->cod1EyeTarget)return -1;
    }else if(boundDeath||!ps->cod1EyeTarget||!BG_Cod1LeanActive(ps))return -1;
    VectorCopy(origin,eye);
    eye[2]+=BG_Cod1LeanEyeHeight(ps);
    COD1_LeanOffset(eye,ps->viewangles[YAW],ps->leanf,16.0f,20.0f);
    if(!isfinite(eye[0])||!isfinite(eye[1])||!isfinite(eye[2]))return -1;
    next=(unsigned)r->head^1u;
    VectorCopy(eye,r->eye[next]);
    r->stamp[next]=now;
    r->last=now;r->head=(int)next;
    return 1;
}
static int C1TrailPrevious(const c1TrailOwner_t *owner,uint64_t epoch,vec3_t out,int *stamp){
    unsigned prior;
    if(!owner || !epoch || owner->epoch!=epoch || !out || !stamp ||
       (unsigned)owner->record.head>1)return 0;
    prior=(unsigned)owner->record.head^1u;
    VectorCopy(owner->record.eye[prior],out);
    *stamp=owner->record.stamp[prior];
    return 1;
}
#endif
