#ifndef BG_COD1_ACTOR_GAIT14_H
#define BG_COD1_ACTOR_GAIT14_H
#include "bg_cod1_path_follow.h"

/* GAME 65482..6552e, nonempty path. Private calculation only.
 * C1AG14Action is not a VM source number. STOP can request category 1 and
 * WALK can request category 7. No animation ownership, path publication
 * or permission to skip Think/STEP is implied. */
typedef enum { C1AG14_STOP, C1AG14_RUN, C1AG14_WALK } C1AG14Action;
typedef struct {
    float origin[3], walkdist;
    float velocity[2];
    int now, inRange, nonzero11d0;
    int classified, stationaryComplete;
} C1AG14Input;
typedef struct {
    C1AG14Action action;
    int category, cell0269, cell0120, farBranch;
} C1AG14Result;

/* 572C0 uses velocity, not the remaining waypoint count. The
 * animation can be WALK while the physics category is still 7. */
static int C1AG14Stationary(int contact,const float velocity[2],C1AG14Action*out){
    if((unsigned)contact>1u||!out)return 0;
    if(contact&&(!velocity||!isfinite(velocity[0])||!isfinite(velocity[1])))return 0;
    *out=contact&&((double)velocity[0]*velocity[0]+(double)velocity[1]*velocity[1]>=1.0)?
        C1AG14_WALK:C1AG14_STOP;
    return 1;
}

/* A canonical path starts at +374. Its retained target is at +700.
 * Under PC53 only the X difference goes through a single-precision
 * store before the square. */
static int C1AG14DistanceInner(const unsigned char *path,const C1AG14Input *in){
    volatile float x=(float)((double)in->origin[0]-C1PFFloat(path,0x38c));
    double y=(double)in->origin[1]-C1PFFloat(path,0x390);
    double z=(double)in->origin[2]-C1PFFloat(path,0x394);
    double squared=(z*z+y*y)+(double)x*x;
    return (double)in->walkdist*in->walkdist<=squared;
}

/* 548c7 consumes the answer from 53500. Code 1 takes the 53330 neighbour
 * path. Its owner must already have staged that work before supplying the
 * post-query values. No fallback from an unknown classification or flag. */
static int C1AG14DecideInner(const unsigned char *path,const C1AG14Input *in,C1AG14Result *out){
    C1AG14Result result;
    uint32_t until,delta;
    float target[3],velocity[3],threshold[3];
    if(in->now<0 || (unsigned)in->classified>2u ||
       in->stationaryComplete!=(in->classified==1) ||
       (unsigned)in->nonzero11d0>1u || (unsigned)in->inRange>1u)return 0;
    memcpy(target,path+0x38c,sizeof(target));
    velocity[0]=in->velocity[0];velocity[1]=in->velocity[1];velocity[2]=0;
    threshold[0]=in->walkdist;threshold[1]=threshold[2]=0;
    if(!C1MMP14_Vec(in->origin)||!C1MMP14_Vec(target)||
       !C1MMP14_Vec(velocity)||!C1MMP14_Vec(threshold)||!C1PFData(path,in->origin))return 0;
    result.farBranch=C1AG14DistanceInner(path,in);
    result.cell0269=0;
    result.cell0120=in->inRange?4:2;
    if(!C1AG14Stationary(in->nonzero11d0,velocity,&result.action))return 0;
    result.category=7;
    if(!in->nonzero11d0&&in->classified!=1){
        /* 57340/57400 use a wrapping 32-bit subtract and a signed test.
         * A zero deadline is special, even when now is past zero. */
        until=C1PFWord(path,0x3d4);
        delta=until-(uint32_t)in->now;
        result.category=1;
        if(!until||(delta>=200u && delta<=INT32_MAX))
            result.action=(!in->classified && result.farBranch)?C1AG14_RUN:C1AG14_WALK;
    }
    *out=result;
    return 1;
}

/* Caller owns the current, immutable post-classification path and actor
 * inputs. Origin, target and walkdist must still match the pre-query values.
 * Invalid data leaves destination and both inputs untouched. */
static int C1AG14Decide(const unsigned char *path,const C1AG14Input *in,C1AG14Result *out){
    int ok;
    if(!path||!in||!out||C1PSOverlap(path,C1PF_BYTES,in,sizeof(*in))||
       C1PSOverlap(path,C1PF_BYTES,out,sizeof(*out))||
       C1PSOverlap(in,sizeof(*in),out,sizeof(*out)))return 0;
#if defined(_MSC_VER) && defined(_M_IX86)
    {
        unsigned char saved[108],discard[108];
        uint32_t mx,nearest=0x1f80;
        const unsigned short cw=0x027f;
        __asm fnsave saved
        __asm stmxcsr mx
        __asm fldcw cw
        __asm ldmxcsr nearest
        ok=C1AG14DecideInner(path,in,out);
        __asm fnsave discard
        __asm ldmxcsr mx
        __asm frstor saved
    }
#else
    ok=C1AG14DecideInner(path,in,out);
#endif
    return ok;
}
#endif
