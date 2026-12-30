/* The published node graph and the cover ledger live in the same GAME
 * translation unit. Read them together without calling a gameplay host. */
#include "g_cod1_follow.h"
#include "bg_cod1_follow14.h"

static int Cod1FollowRandom(void *context,int *out){
    (void)context;
    *out=rand();
    return 1;
}

static int Cod1FollowGroup(const C1DPGraphCandidate *g,const cod1FollowRequest_t *q,
                           C1FollowDraw draw,void *user,cod1FollowResult_t *out){
    C1FollowPoint points[C1FOLLOW_LIMIT+1];
    cod1FollowResult_t v={0};
    unsigned char taken[C1FOLLOW_LIMIT+1]={0};
    unsigned first,last,group,i;
    float best=FLT_MAX;
    if(!g||!g->records||!g->count||g->count>C1FOLLOW_LIMIT||
       !q||!out||!q->graph||!q->serial||q->now<=0||
       !q->anchor||q->anchor>g->count||q->count>COD1_FOLLOW_OCCUPANTS||
       !isfinite(q->target[0])||!isfinite(q->target[1])||!isfinite(q->target[2])||
       (q->refresh!=0&&q->refresh!=1))return 0;
    for(i=0;i<q->count;i++){
        unsigned slot=q->occupied[i];
        if(!slot||slot>g->count)return 0;
        taken[slot]=1;
    }
    if(q->previous){
        const unsigned char *r;
        Cod1CoverEntry cover;
        if(q->previous>g->count||!isfinite(q->origin[0])||!isfinite(q->origin[1])||
           !isfinite(q->origin[2]))return 0;
        r=g->records+116*(q->previous-1);
        cover=Cod1CoverRead(q->graph,q->previous-1,r);
        if(!cover.valid)return 0;
        if(q->sameTick&&!taken[q->previous]&&(cover.owner==q->serial||q->now>cover.globalUntil)){
            v.anchor=q->anchor;v.destination=q->previous;v.kept=1;
        }
    }
    group=C1NQU16(g->records+116*(q->anchor-1)+0x50);
    if(!group||group>32767)return 0;
    first=last=q->anchor;
    while(first>1&&C1NQU16(g->records+116*(first-2)+0x50)==group)--first;
    while(last<g->count&&C1NQU16(g->records+116*last+0x50)==group)++last;
    v.anchor=v.kept||!q->refresh?q->anchor:0;
    for(i=first;i<=last;i++){
        const unsigned char *r=g->records+116*(i-1);
        Cod1CoverEntry cover=Cod1CoverRead(q->graph,i-1,r);
        C1FollowPoint *point=points+i;
        int pred=C1NAV14_SortS16(C1NQU16(r+0x54));
        float xyz[3];
        memcpy(xyz,r+0x38,sizeof(xyz));
        if(!cover.valid||pred< -1||!isfinite(xyz[0])||!isfinite(xyz[1])||
           !isfinite(xyz[2])||!isfinite(C1NQFloat(r+0x48)))return 0;
        if(q->refresh&&!v.kept&&C1FollowNear(xyz,q->target,&best))v.anchor=i;
        point->depth=C1NQU16(r+0x52);
        point->parent=(unsigned short)(pred+1);
        /* 71E60 uses the shared timer or the same claimant. The
         * per-team cover rejection timer is not a follow restriction. */
        point->available=!taken[i]&&(cover.owner==q->serial||q->now>cover.globalUntil);
        point->delayed=!taken[i]&&q->now<=cover.globalUntil;
    }
    if(!v.anchor||q->minimum>q->maximum)return 0;
    /* 73515. An available order within the new rank interval is held
     * when the observer is already within 64 units of it, including Z. */
    if(!v.kept&&q->previous>=first&&q->previous<=last&&points[q->previous].available){
        int delta=(int)points[q->previous].depth-points[v.anchor].depth;
        if(delta>=q->minimum&&delta<=q->maximum){
            float xyz[3];
            double x,y,z;
            memcpy(xyz,g->records+116*(q->previous-1)+0x38,12);
            x=(double)xyz[0]-q->origin[0];y=(double)xyz[1]-q->origin[1];z=(double)xyz[2]-q->origin[2];
            if(x*x+y*y+z*z<=4096.0){v.destination=q->previous;v.kept=1;}
        }
    }
    if(!v.kept&&!C1FollowSelect(points,first,last,v.anchor,q->minimum,q->maximum,
                                 q->previous,q->back,draw,user,&v.destination))return 0;
    if(v.destination){
        const unsigned char *r=g->records+116*(v.destination-1);
        memcpy(v.position,r+0x38,sizeof(v.position));
        if(!isfinite(v.position[0])||!isfinite(v.position[1])||!isfinite(v.position[2]))return 0;
        if(!v.kept)v.radius=C1NQFloat(r+0x48);
        if(v.radius!=0){
            if(v.radius<4.0f)v.radius=4.0f;
            v.square=v.radius*v.radius;
            if(!isfinite(v.square))return 0;
        }
    }
    *out=v;
    return 1;
}
int G_Cod1FollowSelect(const cod1FollowRequest_t *q,cod1FollowResult_t *out){
    if(!q||!q->epoch||!q->graph||q->now!=level.time||level.spawning||level.restarted||
       q->graph!=G_Cod1PositionGoalGraph(q->epoch))return 0;
    return Cod1FollowGroup(cod1GraphStaged,q,Cod1FollowRandom,NULL,out);
}
