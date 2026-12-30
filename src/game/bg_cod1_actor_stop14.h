#ifndef BG_COD1_ACTOR_STOP14_H
#define BG_COD1_ACTOR_STOP14_H
#include "bg_cod1_actor_filter14.h"

/* Closed ordinary Think. At zero path direction the slow branch of
 * 53500 discards both counts, then 53330 walks the physical Actor pool.
 * This pass uses current positions, irrespective of team and trBase. */
enum { C1AS14_FREE=-1, C1AS14_LIVE=1, C1AS14_ROWS=32 };
typedef struct {
    int state,excluded;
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
       C1PFFloat(p,0x398)!=0||C1PFFloat(p,0x39c)!=0||C1PFShort(p,0x386))return 0;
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
        if((unsigned)r->excluded>1u)return -1;
        if(first!=C1AS14_ROWS||r->excluded)continue;
        z=(float)((double)o[2]-r->position[2]);
        if((double)z*z>=6400.0)continue;
        x=(float)((double)o[0]-r->position[0]);y=(float)((double)o[1]-r->position[1]);
        if((double)x*x+(double)y*y<900.0)first=i;
    }
    return first;
}

/* 4E187 runs after the state queue, before the next dispatch.
 * Acquisition uses a double sum, release compares a float store.
 * A reciprocal clear belongs only to the far branch. */
enum {
    C1AS14_INVALID=-1, C1AS14_RETAIN=0,
    C1AS14_RESUME=1, C1AS14_RELEASE=2
};
static int C1AS14Dispatch(const float*self,const float*other,int chain,
                          int category,const unsigned char*path){
    volatile float x,y,d;
    float dx,dy;
    if(!self||!other||!C1MMP14_Vec(self)||!C1MMP14_Vec(other))return C1AS14_INVALID;
    x=(float)((double)self[0]-other[0]);
    y=(float)((double)self[1]-other[1]);
    d=(float)((double)x*x+(double)y*y);
    if(!isfinite(d))return C1AS14_INVALID;
    if(d>=1406.25f)return C1AS14_RELEASE;
    if(d<900.f)return C1AS14_RETAIN;
    if((unsigned)chain>1u)return C1AS14_INVALID;
    if(chain||(category!=1&&category!=7))return C1AS14_RETAIN;
    if(!path)return C1AS14_INVALID;
    if(C1PFShort(path,0x380)<=0)return C1AS14_RETAIN;
    dx=C1PFFloat(path,0x398);dy=C1PFFloat(path,0x39c);
    if(!isfinite(dx)||!isfinite(dy))return C1AS14_INVALID;
    return (double)x*dx>-(double)y*dy?C1AS14_RESUME:C1AS14_RETAIN;
}

/* 532A0 uses a different, much smaller radius from the arrival test.
 * A restricted owner needs a real Sentient hit on the candidate. */
static int C1AS14AtClaim(const float*self,const float*node){
    volatile float x,y,z;
    if(!self||!node||!C1MMP14_Vec(self)||!C1MMP14_Vec(node))return -1;
    x=(float)((double)self[0]-node[0]);y=(float)((double)self[1]-node[1]);
    z=(float)((double)self[2]-node[2]);
    return (double)z*z<6400.0&&(double)x*x+(double)y*y<4.0;
}

/* 0E0C0 stores the squared length, length, reciprocal and both unit
 * components as floats. A single stride / length product loses an
 * intermediate rounding and can change the next slide plane. */
static float C1AS14Direction(float*x,float*y){
 volatile float squared=(float)((double)(*x)*(*x)+(double)(*y)*(*y));
 volatile float length=(float)sqrt((double)squared);
 if(length>0){
  volatile float scale=(float)(1.0/length);
  *x=(float)((double)*x*scale);*y=(float)((double)*y*scale);
 }
 return length;
}
typedef int (*C1AS14Draw)(void*);
/* 50AF0 uses two CRT draws only when the stored horizontal distance
 * is zero. Even the pair (16384,16384) is consumed once. 50C43 uses
 * the first float above 2.25 as its minimum squared root interval. */
static int C1AS14Separate(const float*self,const float*other,const float*root,
 int msec,float*delta,C1AS14Draw draw,void*context){
 float x,y,out[3]={0};
 volatile float squared,stride;
 if(!self||!other||!root||!delta||msec!=50||
    C1PSOverlap(self,12,delta,12)||C1PSOverlap(other,12,delta,12)||
    C1PSOverlap(root,12,delta,12)||!C1MMP14_Vec(self)||
    !C1MMP14_Vec(other)||!C1MMP14_Vec(root))return 0;
 x=(float)((double)self[0]-other[0]);y=(float)((double)self[1]-other[1]);
 if(!C1AS14Direction(&x,&y)){
  int first,second;
  if(!draw||(unsigned)(first=draw(context))>32767u||(unsigned)(second=draw(context))>32767u)return 0;
  x=(float)((double)first/16384.0-1.0);
  y=(float)((double)second/16384.0-1.0);
  C1AS14Direction(&x,&y);
 }
 squared=(float)((double)root[0]*root[0]+(double)root[1]*root[1]);
 if(squared<0x1.200002p+1f)squared=0x1.200002p+1f;
 stride=(float)sqrt((double)squared);
 out[0]=(float)((double)x*stride);out[1]=(float)((double)y*stride);
 if(!C1MMP14_Vec(out))return 0;
 memcpy(delta,out,sizeof(out));
 return 1;
}

/* After a combat selection, 530C0 does not replace the rotated root
 * with a neighbour step except on the category-7 branch to 50AF0. */
static int C1AS14CombatDelta(int category,const float*self,const float*other,const float*root,
                            int msec,float*world,C1AS14Draw draw,void*context){
 if(category==7)return C1AS14Separate(self,other,root,msec,world,draw,context);
 return category>=2&&category<=6&&world&&C1MMP14_Vec(world);
}

#endif
