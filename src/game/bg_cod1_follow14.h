/* Friendly-chain selection for a new Sentient goal. Physical slots start
 * at one. Zero is the absence of a link, anchor or destination. */
#ifndef BG_COD1_FOLLOW14_H
#define BG_COD1_FOLLOW14_H

#include <float.h>
#include <limits.h>
#include <math.h>
#include <stdint.h>

enum { C1FOLLOW_LIMIT=2048 };
typedef struct {
    unsigned short parent,depth;
    unsigned char available,delayed;
} C1FollowPoint;

typedef struct {
    unsigned short parent,next,best,ties;
} C1FollowBranch;

typedef int (*C1FollowDraw)(void *,int *);

/* 714A0 compares an extended squared length against a single-precision
 * running minimum. Keep the order of the three additions and rounding. */
static int C1FollowNear(const float *position,const float *target,float *best){
    double x=(double)position[0]-target[0];
    double y=(double)position[1]-target[1];
    double z=(double)position[2]-target[2];
    double d=(z*z+y*y)+x*x;
    if(d>=*best)return 0;
    *best=(float)d;
    return 1;
}

static int C1FollowOffer(const C1FollowPoint *p,C1FollowBranch *b,unsigned slot,
                         C1FollowDraw draw,void *user){
    if(!b->best||p[slot].depth>p[b->best].depth){
        b->best=(unsigned short)slot;
        b->ties=1;
    }else if(p[slot].depth==p[b->best].depth){
        int value;
        if(!draw||!draw(user,&value)||value<0||value>32767)return 0;
        if((unsigned)value*++b->ties<=32767)b->best=(unsigned short)slot;
    }
    return 1;
}

/* 71570 visits a child subtree before testing the child itself. Each
 * fork has its own tie count. A single flat list would change both the
 * distribution and the order of the game's random draws. */
static int C1FollowForward(const C1FollowPoint *p,unsigned end,unsigned root,
                           int low,int high,C1FollowDraw draw,void *user,unsigned *out){
    C1FollowBranch stack[C1FOLLOW_LIMIT];
    unsigned used=1;
    stack[0]=(C1FollowBranch){(unsigned short)root,(unsigned short)(root+1),0,0};
    while(used){
        C1FollowBranch *b=stack+used-1;
        unsigned i=b->next;
        if(i<=end&&p[i].depth<=high&&p[i].depth<=p[b->parent].depth+1){
            ++b->next;
            if(p[i].parent!=b->parent)continue;
            if(p[i].depth<high){
                if(used==C1FOLLOW_LIMIT)return 0;
                stack[used++]=(C1FollowBranch){(unsigned short)i,(unsigned short)(i+1),0,0};
                continue;
            }
        }else{
            unsigned choice=b->best;
            i=b->parent;
            if(!--used){*out=choice;return 1;}
            --b;
            if(choice&&!C1FollowOffer(p,b,choice,draw,user))return 0;
        }
        if((p[i].depth==high||(!b->best&&p[i].depth>=low))&&p[i].available&&
           !C1FollowOffer(p,b,i,draw,user))return 0;
    }
    return 0;
}

/* 71890 searches outside the requested interval. If there is no free
 * destination, 71980 also considers delayed nodes with no squad member
 * targeting them. Both searches prefer the later slot on the low side. */
static unsigned C1FollowFallback(const C1FollowPoint *p,unsigned start,unsigned end,
                                  int low,int high,int delayed){
    unsigned i,choice=0;
    int64_t best=INT64_MAX;
    for(i=start;i<=end;i++){
        int depth=p[i].depth;
        int64_t gap=depth<low?(int64_t)low-depth:depth>high?(int64_t)depth-high:0;
        if(gap>best)continue;
        if(delayed?!p[i].delayed:(!gap||!p[i].available))continue;
        choice=i;best=gap;
        if(depth>high)break;
    }
    return choice;
}

/* 71A60, first assignment only. Traverse the actual parents when
 * following behind, then the branches from the root, then the nearest
 * permitted rank. An exhausted group can legitimately yield slot zero. */
static int C1FollowFirst(const C1FollowPoint *p,unsigned start,unsigned end,unsigned anchor,
                         int minimum,int maximum,C1FollowDraw draw,void *user,unsigned *out){
    unsigned i,chosen=0;
    int low,high;
    if(!p||!out||!start||end>C1FOLLOW_LIMIT||anchor<start||anchor>end||minimum>maximum||
       p[start].parent||p[start].depth!=1||maximum>INT_MAX-p[anchor].depth)return 0;
    for(i=start;i<=end;i++){
        const C1FollowPoint *v=p+i;
        if(v->available>1||v->delayed>1)return 0;
        if(i>start&&(v->parent<start||v->parent>=i||v->depth!=p[v->parent].depth+1||
           v->depth<p[i-1].depth))return 0;
    }
    low=p[anchor].depth+minimum;
    high=p[anchor].depth+maximum;
    if(maximum>0&&!C1FollowForward(p,end,anchor,low,high,draw,user,&chosen))return 0;
    if(!chosen&&minimum<=0){
        for(i=anchor;i&&p[i].depth>=low;i=p[i].parent){
            if(p[i].depth<=high&&p[i].available){chosen=i;break;}
        }
    }
    if(!chosen&&p[start].depth<high&&!C1FollowForward(p,end,start,low,high,draw,user,&chosen))return 0;
    if(!chosen)chosen=C1FollowFallback(p,start,end,low,high,0);
    if(!chosen)chosen=C1FollowFallback(p,start,end,low,high,1);
    *out=chosen;
    return 1;
}
#endif
