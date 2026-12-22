/* Friendly-chain selection for a Sentient goal. Physical slots start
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

/* 716F0. A terminal branch may continue along another branch. Stop
 * immediately at a real child even if it is occupied. Draw order matters
 * for earlier same-depth candidates examined before that child. */
static int C1FollowAlternate(const C1FollowPoint *p,unsigned end,unsigned root,
                             int low,int high,C1FollowDraw draw,void *user,unsigned *out){
    C1FollowBranch b={0};
    unsigned i;
    for(i=root+1;i<=end&&p[i].depth<=high;i++){
        if(p[i].parent==root){*out=0;return 1;}
        if(p[i].depth>=low&&p[i].available&&!C1FollowOffer(p,&b,i,draw,user))return 0;
    }
    *out=b.best;
    return 1;
}

static unsigned C1FollowBehind(const C1FollowPoint *p,unsigned slot,int low,int high){
    for(;slot&&p[slot].depth>=low;slot=p[slot].parent)
        if(p[slot].depth<=high&&p[slot].available)return slot;
    return 0;
}

/* 71A60. A previous order in the same group has priority. The argument
 * from Actor+78c controls whether a follower can back up to a parent.
 * On a group change only unused points may replace the old destination. */
static int C1FollowSelect(const C1FollowPoint *p,unsigned start,unsigned end,unsigned anchor,
                           int minimum,int maximum,unsigned previous,int back,
                           C1FollowDraw draw,void *user,unsigned *out){
    unsigned i,chosen=0;
    int low,high,prior=previous>=start&&previous<=end;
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
    if(prior){
        int depth=p[previous].depth,available=p[previous].available;
        if(available&&depth==high)chosen=previous;
        if(depth<high){
            if(!C1FollowForward(p,end,previous,low,high,draw,user,&chosen))return 0;
            if(!chosen&&!C1FollowAlternate(p,end,previous,low,high,draw,user,&chosen))return 0;
            if(!chosen&&available&&depth>=low)chosen=previous;
        }
        if(!chosen&&!back)chosen=previous;
        if(!chosen&&depth>=low)chosen=C1FollowBehind(p,previous,low,high);
    }
    if(!chosen&&maximum>0&&!C1FollowForward(p,end,anchor,low,high,draw,user,&chosen))return 0;
    if(!chosen&&minimum<=0)chosen=C1FollowBehind(p,anchor,low,high);
    if(!chosen&&p[start].depth<high&&!C1FollowForward(p,end,start,low,high,draw,user,&chosen))return 0;
    if(!chosen&&prior&&p[previous].available)chosen=previous;
    if(!chosen)chosen=C1FollowFallback(p,start,end,low,high,0);
    if(!chosen&&!previous)chosen=C1FollowFallback(p,start,end,low,high,1);
    *out=chosen;
    return 1;
}
#endif
