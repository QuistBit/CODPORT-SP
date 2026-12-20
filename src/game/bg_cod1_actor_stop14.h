#ifndef BG_COD1_ACTOR_STOP14_H
#define BG_COD1_ACTOR_STOP14_H
#include "bg_cod1_actor_filter14.h"

/* Closed ordinary Think. At zero path direction the slow branch of
 * 53500 discards both counts, then 53330 walks the physical Actor pool.
 * This pass uses current positions, irrespective of team and trBase. */
enum { C1AS14_FREE=-1, C1AS14_LIVE=1, C1AS14_ROWS=32 };
typedef struct {
    int state;
    float position[3];
} C1AS14Member;
typedef struct {
    int owner;
    C1AS14Member actors[C1AS14_ROWS];
} C1AS14Pool;

/* Preserve all bytes including the path cursor when retiring the counts.
 * The caller commits only after validating the second pass. */
static int C1AS14Discard(const unsigned char*p,const C1AF14Frame*v){
    float x,y;
    if(!p||!v||!C1AF14Validate(p,v)||v->now<v->timeout||v->nonzero11d0||
       C1PFFloat(p,0x398)!=0||C1PFFloat(p,0x39c)!=0)return 0;
    x=(float)((double)v->delta[0]*20.0);
    y=(float)((double)v->delta[1]*20.0);
    return (float)((double)y*y+(double)x*x)<1.0f;
}

/* Return 32 on a complete clear scan, or the first Actor index. */
static int C1AS14Scan(const C1AS14Pool*p){
    const float*o;
    int i,first=C1AS14_ROWS;
    if(!p||(unsigned)p->owner>=C1AS14_ROWS||p->actors[p->owner].state!=C1AS14_LIVE)return -1;
    o=p->actors[p->owner].position;
    if(!C1MMP14_Vec(o))return -1;
    for(i=0;i<C1AS14_ROWS;i++){
        const C1AS14Member*r=p->actors+i;
        float x,y,z;
        if(i==p->owner||r->state==C1AS14_FREE)continue;
        if(r->state!=C1AS14_LIVE||!C1MMP14_Vec(r->position))return -1;
        if(first!=C1AS14_ROWS)continue;
        z=(float)((double)o[2]-r->position[2]);
        if((double)z*z>=6400.0)continue;
        x=(float)((double)o[0]-r->position[0]);y=(float)((double)o[1]-r->position[1]);
        if((double)x*x+(double)y*y<900.0)first=i;
    }
    return first;
}
#endif
