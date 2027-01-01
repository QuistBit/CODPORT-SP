#ifndef BG_COD1_ACTOR_DETOUR14_H
#define BG_COD1_ACTOR_DETOUR14_H
#include "bg_cod1_actor_filter14.h"
#include "bg_cod1_path_goal.h"

/* GAME 63140 stores a rounded X before using the wider Y for the norm.
 * The current route runs from the highest live record toward record zero. */
static int C1AD14Segment(unsigned char *p,int i,const float *from,const float *to){
    float x=(float)((double)from[0]-to[0]);
    double y=(double)from[1]-to[1],length=sqrt((double)x*x+y*y),scale;
    if(!(length>0)||length>1000000||i<0||i>=31)return 0;
    scale=1.0/length;
    C1PFSetFloat(p,28*i+12,(float)(x*scale));
    C1PFSetFloat(p,28*i+16,(float)((float)y*scale));
    C1PFSetFloat(p,28*i+20,(float)length);
    memcpy(p+28*(i+1),to,12);
    C1PFSetWord(p,28*(i+1)+24,UINT32_MAX);
    return 1;
}
static double C1AD14Dist(const float *origin,const float *other){
    float x=(float)((double)origin[0]-other[0]),y=(float)((double)origin[1]-other[1]);
    return (double)x*x+(double)y*y;
}
/* GAME 54544..54645. For a short turn the selected peer can already
 * occupy the owner's destination. Use the peer's current position here
 * even though the preceding corridor test used its trajectory base.
 * Return -1 for missing input, 0 to resume 53FEB, 1 for the paired stop. */
static int C1AD14GoalRadius(const C1AF14Frame*v,const float*other){
    float z,radius,distance,settings[3]={v->goalRadius,v->personalSpace,0};
    if(!C1MMP14_Vec(v->goal)||!C1MMP14_Vec(settings)||v->goalRadius<0||v->personalSpace<0)return -1;
    z=(float)((double)other[2]-v->goal[2]);
    if((double)z*z>=6400.0)return 0;
    radius=v->goalRadius<v->personalSpace?v->goalRadius:v->personalSpace;
    if(radius<30)radius=30;
    distance=(float)C1AD14Dist(v->goal,other);
    return distance<(float)((double)radius*radius);
}
static int C1AD14YieldGoal(const C1AF14Frame*v,const C1AF14Member*r,const float*other){
    int inside;
    if(r->goalKnown!=1||(unsigned)r->inRange>1u)return -1;
    if(!r->inRange)return 0;
    inside=C1AD14GoalRadius(v,other);
    if(inside!=1)return inside;
    return C1AD14Dist(v->goal,v->origin)>(float)C1AD14Dist(v->goal,other);
}
typedef struct {
    int pass,probe;
    uint32_t mask;
    c1mmp14Query_t query;
    C1PRContact contact;
    void *ctx;
} C1AD14World;
static int C1AD14Reach(const C1AD14World *w,const float *a,const float *b,C1PRResult *out){
    return C1PRApply(a,b,w->pass,w->probe,w->mask,w->query,w->contact,w->ctx,out);
}
/* One side of the obstruction. A blocked leg is a valid result, while
 * loss of a trace owner invalidates the entire attempt. The caller only
 * publishes this scratch copy after path carry and gait have succeeded. */
static int C1AD14Side(unsigned char *p,const float *origin,const float *first,
    const float *second,int i,int fallback,const C1AD14World *world,int *changed){
    C1PRResult hit;
    float end[3],point[3];
    int joined=0;
    *changed=0;
    if(!C1AD14Reach(world,origin,first,&hit))return 0;
    if(!hit.reachable)return 1;
    if(!C1AD14Reach(world,first,second,&hit))return 0;
    memcpy(end,hit.end,12);
    if(!hit.reachable){
        float v[2]={(float)((double)second[0]-first[0]),(float)((double)second[1]-first[1])};
        if((float)sqrt((double)(float)((double)v[0]*v[0]+(double)v[1]*v[1]))<=15)return 1;
        C1PFNormalize2(v);
        end[0]=(float)((double)end[0]-(double)v[0]*15);
        end[1]=(float)((double)end[1]-(double)v[1]*15);
    }
    if(i>=C1PFShort(p,0x386)){
        memcpy(point,p+28*i,12);
        if(!C1AD14Reach(world,end,point,&hit))return 0;
        joined=hit.reachable;
    }
    if(joined){
        if(i>29){C1PGShift(p,i-29);i=29;}
    }else{
        float look,partial,length,z;
        int off;
        if(!fallback)return 1;
        i=C1PFShort(p,0x388);
        if(i<0||i+1>=C1PFShort(p,0x380))return 0;
        look=C1PFFloat(p,0x3ac);
        partial=C1PFFloat(p,0x3b4);
        point[0]=(float)((double)C1PFFloat(p,0x398)*look+origin[0]);
        point[1]=(float)((double)C1PFFloat(p,0x39c)*look+origin[1]);
        point[2]=C1PFFloat(p,28*i+8);
        if(!C1AD14Reach(world,end,point,&hit))return 0;
        if(!hit.reachable)return 1;
        if(i>28){C1PGShift(p,i-28);i=28;}
        off=i*28;
        length=C1PFFloat(p,off+20);z=C1PFFloat(p,off+8);
        if(!(length>0))return 0;
        C1PFSetFloat(p,off+28,(float)((double)C1PFFloat(p,off)-(double)partial*C1PFFloat(p,off+12)));
        C1PFSetFloat(p,off+32,(float)((double)C1PFFloat(p,off+4)-(double)partial*C1PFFloat(p,off+16)));
        C1PFSetFloat(p,off+36,(float)((double)z-(((double)z-C1PFFloat(p,off+36))/length)*partial));
        C1PFSetFloat(p,off+20,partial);
        C1PFSetShort(p,0x388,++i);
        C1PFSetWord(p,0x3b4,0);
        C1PFSetWord(p,28*i+24,UINT32_MAX);
    }
    memcpy(point,p+28*i,12);
    if(point[0]!=end[0]||point[1]!=end[1]){
        if(!C1AD14Segment(p,i,point,end))return 0;
        ++i;
    }
    if(!C1AD14Segment(p,i,end,first))return 0;
    C1PFSetWord(p,0x3c4,C1PFWord(p,i*28+20));
    ++i;
    memcpy(p+0x3c8,first,12);
    memset(p+i*28+12,0,12);
    C1PFSetWord(p,0x3b8,C1PFWord(p,0x3b8)&~0x43u);
    C1PFSetShort(p,0x380,i+1);C1PFSetShort(p,0x382,i+1);
    C1PFSetShort(p,0x384,2);
    if(C1PFCarry(p,p,origin,world->probe!=2047,world->query,world->contact,world->ctx)!=1)return 0;
    *changed=1;
    return 1;
}
/* 53FBB chooses when to check the destination. 54544 can also
 * run on the long retry after both bends fail. */
static int C1AD14BeforeBend(const C1AF14Frame*v,const unsigned char*p,float look){
    unsigned flags=p[0x3b8];
    if(v->category==1)return !(flags&3)&&look<60;
    return !(flags&2)||(!(flags&1)&&look<60);
}
/* 5468F inherits the two resolved references, even outside the close
 * running corridor. 54645 instead binds the owner to the peer in its
 * goal. In both cases +6FE still names the immediate obstruction. */
static int C1AD14Yield(unsigned char*p,const C1AF14Frame*v,C1AF14Stage*s,
    const C1AF14Member*r,const float*other,int player){
    C1AF14Link peer=s->links[s->nearIndex];
    if(!player&&peer.blocker==v->owner+1)return 0;
    if(!player&&peer.driver&&peer.driver!=v->owner+1&&v->members[v->owner].state!=5)
        s->links[v->owner]=peer;
    else{
        int occupied;
        if(v->category==1&&s->nearSquared>=1406.25f)return 0;
        occupied=player?C1AD14GoalRadius(v,other):C1AD14YieldGoal(v,r,other);
        if(occupied!=1)return occupied;
    }
    if(v->now>INT32_MAX-500)return -1;
    if(C1PFShort(p,0x384)<0)C1PFSetShort(p,0x384,0);
    s->classified=1;s->pairedStop=1;
    s->store6fe=s->tail!=r->slot;s->tail=r->slot;
    s->deadline=0;s->store774=1;
    s->timeout=v->now+500;s->store770=1;
    return 1;
}

/* GAME 53F7D..543B3, running Actors. A retained peer is measured at
 * r.currentOrigin. The nearer blocker came from the trajectory base.
 * Both are supplied by the caller under the same allocation. */
static int C1AD14Inner(unsigned char *p,const C1AF14Frame *v,C1AF14Stage *s,
    const float *other,int action,c1mmp14Query_t query,C1PRContact contact,void *ctx){
    const C1AF14Member *r;
    C1AD14World w;
    int count=C1PFShort(p,0x380),cursor=C1PFShort(p,0x384);
    int upper=C1PFShort(p,0x388),lower=C1PFShort(p,0x386);
    int i,partial,side,changed;
    float look=C1PFFloat(p,0x3ac),origin[3],dir[2],first[3],second[3],shift[2];
    const int player=C1AF14ClientObstacle(v,s);
    /* The scan validated the prior pose. Categories 2, 3 and 4 can
  * enter from cover before the new movement pose has been selected. */
 if(s->classified!=-1||!C1MMP14_Vec(other))return 0;
    if(!s->nearKind){
        if(!cursor||s->tail==2047)return 0;
        if(C1AD14Dist(v->origin,other)>=3600){
            if(cursor<0)C1PFSetShort(p,0x384,0);
            s->tail=2047;s->store6fe=1;
            if(v->category!=1&&v->now>=v->deadline){
                s->clearPairs=2;s->classified=1;
                return 1;
            }
            s->deadline=0;s->store774=1;
        }
        s->classified=0;
        return 1;
    }
    if((!player&&s->nearKind!=C1AF14_ACTOR)||(unsigned)s->nearIndex>=C1AF14_ROWS)return 0;
    r=v->members+s->nearIndex;
    /* 53890 already excluded the opposing team in C1AF14Scan. 53FEB
     * uses the remaining physical obstruction, including a detached
     * Actor that still owns a death controller and linked bounds. */
    if(!player&&(r->kind!=C1AF14_ACTOR||r->motionKnown!=1||
       (r->team==4&&(r->state!=6||r->action!=401))||
       !C1MMP14_Vec(r->delta)||!C1MMP14_Vec(v->velocity)||(unsigned)v->inRange>1u||
       C1AF14PossibleContact(r,s->nearSquared)))return 0;
    if(C1AD14BeforeBend(v,p,look)){
        int yield=C1AD14Yield(p,v,s,r,other,player);
        if(yield)return yield>0;
    }
    /* At the end of a travel pause the feet can still be stopped.
     * Retry the same obstruction in category 7. A live deadline for
     * that same peer releases the gait before either leg is queried. */
    if(!player&&v->category!=1&&((action!=500&&action!=100&&action!=211&&action!=214&&action!=215)||
       r->goalKnown!=1||(unsigned)r->inRange>1u))return 0;
    if(s->tail!=r->slot){
        if(cursor<0){cursor=0;C1PFSetShort(p,0x384,0);}
        s->tail=r->slot;s->store6fe=1;s->store774=1;s->deadline=0;
    }
    s->classified=0;s->clearPairs=2;
    if(v->now<s->deadline)return 1;
    if(upper<0||upper>=count||v->now>INT32_MAX-1000)return 0;
    i=count-cursor-1;
    if(i>upper)i=upper;
    while(i>=lower){
        float point[3];
        memcpy(point,p+(i==count-1?0x3c8:i*28),12);
        if(C1AD14Dist(v->origin,point)>=s->nearSquared)break;
        --i;
    }
    partial=C1PFFloat(p,0x3b4)!=0&&
        (double)(float)sqrt((double)s->nearSquared)+37.5<=look;
    if(i<lower&&!partial)goto blocked;
    /* GAME 61B30 tests a client in the capsule's collision mask.
     * Only an Actor gets a separate targeted probe. The carried path
     * has its own mask and retains the actual client slot (zero). */
    w.pass=v->members[v->owner].slot;w.probe=player?2047:r->slot;
    w.mask=v->mask|(player?0x4004u:4u);
    w.query=query;w.contact=contact;w.ctx=ctx;
    memcpy(origin,v->origin,12);
    memcpy(dir,s->direction,8);C1PFNormalize2(dir);
    shift[0]=(float)((double)dir[1]*75);
    shift[1]=(float)(-(double)dir[0]*75);
    first[0]=(float)((double)(float)((double)other[0]-(double)dir[0]*37.5)+(float)((double)dir[1]*37.5));
    first[1]=(float)((double)(float)((double)other[1]-(float)((double)dir[1]*37.5))-(double)dir[0]*37.5);
    second[0]=(float)((double)first[0]+(double)dir[0]*75);
    second[1]=(float)((double)first[1]+shift[0]);
    first[2]=second[2]=other[2];
    if(s->nearSquared<1406.25f){
        float v2[2]={(float)((double)other[0]-origin[0]),(float)((double)other[1]-origin[1])};
        if((float)sqrt((double)(float)((double)v2[0]*v2[0]+(double)v2[1]*v2[1]))<37.5f){
            float target[3];
            C1PRResult hit;
            C1PFNormalize2(v2);
            target[0]=(float)((double)other[0]-(double)v2[0]*37.5);
            target[1]=(float)((double)other[1]-(double)v2[1]*37.5);
            target[2]=other[2];
            if(!C1AD14Reach(&w,origin,target,&hit))return 0;
            memcpy(origin,hit.end,12);
        }
    }
    C1PFSetShort(p,0x38a,s->tail);
    for(side=0;side<2;side++){
        if(side){
            int k;
            for(k=0;k<2;k++){
                first[k]=(float)((double)first[k]-shift[k]);
                second[k]=(float)((double)second[k]-shift[k]);
            }
        }
        if(!C1AD14Side(p,origin,first,second,i,partial,&w,&changed))return 0;
        if(changed){
            s->deadline=v->now+1000;s->store774=1;
            if(v->category!=1)s->classified=1;
            return 1;
        }
    }
blocked:
    /* 543C2 tests both actions. A second 214/215 can still wait
     * behind the first, while other peers take the long retry. */
    if(action==214||action==215||action==500||action==100||action==211){
        const int reverse=s->links[s->nearIndex].blocker==v->owner+1;
        const int shortTurn=!(p[0x3b8]&1)&&look<60;
        const int special=r->state==9||r->state==10;
        if(!player&&(action==214||action==215)&&r->action!=214&&r->action!=215)goto retry;
        if(v->category==1&&s->nearSquared>=1406.25f)return 1;
        if(!player&&(r->goalKnown!=1||(unsigned)r->inRange>1u))return 0;
        if(s->nearSquared>=3600.f&&!shortTurn)goto retry;
        /* 5449F uses the level clock in 500 ms intervals. In the
         * first interval of each two seconds, 546EC restarts the
         * cursor if the path still has a budget and no progress.
         * Otherwise 52A30 retires it before the normal +770 wait. */
        const int reset=((v->now/500)&3)==0;
        if(!player&&!cursor&&((r->category==7&&r->inRange)||special))goto retry;
        if(cursor<0&&(shortTurn||reset)){
            if(!player&&(r->category==1||r->category==7||special))goto retry;
            C1PFSetShort(p,0x384,0);
        }else if(reset){
            if(!cursor&&C1PFFloat(p,0x3b0)>.001f)C1PFSetShort(p,0x384,-1);
            else{s->retire=1;s->store774=1;s->deadline=0;}
        }
        s->classified=1;s->timeout=v->now+500;s->store770=1;
        s->pairedStop=!reverse;s->peerDelay=reverse;
        return 1;
retry:
        s->classified=v->category!=1;
        s->deadline=v->now+1000;s->store774=1;
        if(s->classified&&!C1AD14BeforeBend(v,p,look)&&C1AD14Yield(p,v,s,r,other,player)<0)return 0;
        return 1;
    }
    return s->nearSquared>=1406.25f;
}
/* The scan and this second pass operate on private state. No external
 * callback may commit the path or its delay before the final owner check. */
static int C1AD14Try(unsigned char *out,const unsigned char *p,const C1AF14Frame *v,
    C1AF14Stage *step,const float *other,int action,c1mmp14Query_t query,C1PRContact contact,void *ctx){
    unsigned char copy[C1PF_BYTES];
    C1AF14Stage s;
    int ok;
    if(!out||!p||!v||!step||!other||!C1PFData(p,v->origin)||
       (out!=p&&C1PSOverlap(out,C1PF_BYTES,p,C1PF_BYTES))||
       C1PSOverlap(out,C1PF_BYTES,v,sizeof(*v))||C1PSOverlap(out,C1PF_BYTES,step,sizeof(*step))||
       C1PSOverlap(out,C1PF_BYTES,other,12)||!C1AF14Scan(p,v,&s)||s.classified!=-1||
       memcmp(&s,step,sizeof(s)))return 0;
    memcpy(copy,p,sizeof(copy));
#if defined(_MSC_VER) && defined(_M_IX86)
    {
        unsigned char saved[108],discard[108];
        uint32_t mx,nearest=0x1f80;
        const unsigned short cw=0x027f;
        __asm fnsave saved
        __asm stmxcsr mx
        __asm fldcw cw
        __asm ldmxcsr nearest
        ok=C1AD14Inner(copy,v,&s,other,action,query,contact,ctx);
        __asm fnsave discard
        __asm ldmxcsr mx
        __asm frstor saved
    }
#else
    ok=C1AD14Inner(copy,v,&s,other,action,query,contact,ctx);
#endif
    if(!ok||!C1PFData(copy,v->origin))return 0;
    if(s.pairedStop&&!s.links[v->owner].driver){
        s.links[v->owner].driver=(unsigned char)(v->owner+1);
        s.links[v->owner].blocker=(unsigned char)(s.nearIndex+1);
    }
    C1PFSetShort(copy,0x38a,s.tail);
    memcpy(out,copy,sizeof(copy));*step=s;
    return 1;
}
#endif
