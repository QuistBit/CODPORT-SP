#ifndef BG_COD1_ACTOR_FILTER14_H
#define BG_COD1_ACTOR_FILTER14_H
#include "bg_cod1_path_follow.h"

/* First pass of GAME 53500, supplied interval, nonempty path.
 * All 36 physical Sentient positions are
 * explicit. A zero-initialized row has unknown occupancy, not vacancy.
 * The caller owns liveness, reciprocal links, epoch and the two position
 * sources through the entire transaction. This header touches no live data. */
enum { C1AF14_SOLID=1,C1AF14_SENTIENT=2 };
enum { C1AF14_FREE=-1, C1AF14_ACTOR=1, C1AF14_OTHER=2, C1AF14_ROWS=36 };
/* One-based Sentient rows, zero for an absent +778/+77C pair.
 * The driver is always an Actor. The blocker may be the SP player. */
typedef struct { unsigned char driver,blocker; } C1AF14Link;
typedef struct {
    int kind,slot,team;
    float trBase[3];
    int motionKnown,hit,player,enemy;
    float delta[3];
    int goalKnown,inRange,category,plane;
    int until,scheduled,state,action;
    C1AF14Link link;
} C1AF14Member;
typedef struct {
    int now,owner,category,nonzero11d0,empty778,timeout,deadline;
    uint32_t mask;
    float origin[3],delta[2],interval;
    C1AF14Member members[C1AF14_ROWS];
    int inRange;
    float velocity[3];
    float goal[3],goalRadius,personalSpace;
    int firstSelection,traverseReturn;
} C1AF14Frame;
typedef struct {
    int classified,nearKind,nearIndex;
    float limitSquared,nearSquared,direction[2];
    int timeout,deadline,tail;
    int clearPairs,store770,store6fe,store774,retire,pairedStop,opposing,peerDelay,resetCursor,contact;
    C1AF14Link links[C1AF14_ROWS];
    unsigned char used[C1AF14_ROWS];
} C1AF14Stage;

/* 53F4A retires the route near the selected player and writes a new
 * +770 without setting +778. Carry the deadline across a change of
 * MAIN just like a contact wait. A live driver owns its own wait. */
static int C1AF14SingleWait(const C1AF14Frame*v,const C1AF14Stage*s){
    return s->store770&&!s->links[v->owner].driver&&!s->links[v->owner].blocker;
}

/* 53460 runs before the owner's time check and again for each Actor
 * that passes the physical filters. Follow the actual +778 chain in
 * scan order. Only the root's clock matters. A root keeps its own
 * pair, even on the last tick. No scan writes another row's clock. */
static int C1AF14Normalize(const C1AF14Frame*v,C1AF14Stage*s,int who){
    C1AF14Link empty={0},q=s->links[who];
    int row=who,n,category=who==v->owner?v->category:v->members[who].category;
    s->used[who]=1;
    for(n=0;n<32;n++){
        const C1AF14Member *r=v->members+row;
        if(!q.driver&&!q.blocker)break;
        if(!q.driver||q.driver>C1AF14_ROWS||!q.blocker||q.blocker>C1AF14_ROWS||
           v->members[q.driver-1].kind!=C1AF14_ACTOR||
           (v->members[q.blocker-1].kind!=C1AF14_ACTOR&&!v->members[q.blocker-1].player)||
           q.driver==q.blocker||q.blocker==row+1)return 0;
        s->used[q.driver-1]=1;
        s->used[q.blocker-1]=1;
        if(category!=1&&category!=7)break;
        if(q.driver==row+1){
            if(row!=who){
                int until=row==v->owner?v->timeout:r->until;
                if(until<0||r->scheduled<0)return 0;
                if(v->now>=r->scheduled){
                    if(until>INT32_MAX-50)break;
                    until+=50;
                }
                if(v->now>=until||q.blocker==who+1)break;
            }
            s->links[who]=q;
            return 1;
        }
        row=q.driver-1;
        q=s->links[row];
    }
    if(n==32)return 0;
    s->links[who]=empty;
    return 1;
}
static int C1AF14Begin(const C1AF14Frame*v,C1AF14Stage*s){
    int i;
    for(i=0;i<C1AF14_ROWS;i++)s->links[i]=v->members[i].link;
    return C1AF14Normalize(v,s,v->owner);
}
/* 53500 reads the previous MAIN category, even after changing combat
 * actions. A hold can still select a bend or a stop. A running or
 * stopped Actor alone retains an old +778/+77C pair during +770. */
static int C1AF14HeldPose(const C1AF14Frame*v){
    if(!v->traverseReturn)return v->category>=2&&v->category<=4;
    /* A completed negotiation can still own the slide or no-gravity
     * pose. The host checks the selection across this scan. */
    return v->traverseReturn==1&&(v->category==5||v->category==6)&&
        (unsigned)v->owner<C1AF14_ROWS&&v->members[v->owner].category==v->category;
}
static int C1AF14Validate(const unsigned char *p,const C1AF14Frame *v){
    uint32_t seen[64]={0};
    float movement[3]={v->delta[0],v->delta[1],v->interval};
    unsigned i,actors=0;
    if(v->now<0 || v->timeout<0 || v->deadline<0 ||
       (unsigned)v->owner>=C1AF14_ROWS || v->members[v->owner].kind!=C1AF14_ACTOR ||
       /* Cover holds default to 3. The next 53500 still sees that
        * category before the newly selected travel pose is published. */
       /* A new controller reaches path choice before its first MAIN
        * sets an animation category. Only that visit may carry zero. */
       (v->firstSelection?
           (v->firstSelection!=1||v->traverseReturn||v->category||v->timeout||v->deadline||v->nonzero11d0):
           ((v->traverseReturn||(v->category!=1&&v->category!=7))&&!C1AF14HeldPose(v))) ||
       (unsigned)v->nonzero11d0>1u || v->empty778!=!v->members[v->owner].link.driver ||
       (v->nonzero11d0 && v->timeout<=v->now && v->now>INT32_MAX-50) ||
       !C1MMP14_Vec(movement)||!C1MMP14_Vec(v->origin)||v->interval<0 ||
       !C1PFData(p,v->origin)||C1PFShort(p,0x384)<-1||C1PFShort(p,0x384)>2 ||
       (unsigned)C1PFShort(p,0x38a)>2047u)return 0;
    for(i=0;i<C1AF14_ROWS;i++){
        const C1AF14Member *r=v->members+i;
        unsigned bit,word;
        if(r->kind==C1AF14_FREE)continue;
        if((r->kind!=C1AF14_ACTOR && r->kind!=C1AF14_OTHER) ||
           (unsigned)r->slot>=2046u || (r->enemy&&(r->enemy!=1||!r->player)) ||
           (r->player&&(r->player!=1||r->kind!=C1AF14_OTHER||r->slot||(unsigned)v->inRange>1u)) ||
           /* 53890 still visits a detached actor. Only the living
            * owner indexes the team exclusion table at 536A0. */
           ((unsigned)r->team>=4u&&(r->team!=4||r->kind!=C1AF14_ACTOR||i==(unsigned)v->owner)) ||
           !C1MMP14_Vec(r->trBase))return 0;
        if(r->kind==C1AF14_ACTOR && ++actors>32u)return 0;
        bit=1u<<((unsigned)r->slot&31u);word=(unsigned)r->slot>>5;
        if(seen[word]&bit)return 0;
        seen[word]|=bit;
    }
    return 1;
}

/* A stopped ally may still be waiting for this Actor to pass when
 * the detour expires. Only discard the obstruction after the full
 * 60-unit release distance, with the direct pair still alive and all
 * remaining points on the far side of the separating plane. Leave the
 * actual +6FE release to 53F7D and the waiting Actor's lease untouched. */
static int C1AF14PassedWaiter(const unsigned char*p,const C1AF14Frame*v,const C1AF14Member*r,
    float a,float b,float squared){
    const int count=C1PFShort(p,0x380),tail=C1PFShort(p,0x38a);
    if(squared<3600.f||r->category!=7||r->until<=v->now||r->goalKnown!=1||r->inRange||
       !r->link.driver||r->link.driver>C1AF14_ROWS||r!=v->members+r->link.driver-1||
       r->link.blocker!=v->owner+1||v->members[v->owner].link.driver||
       (tail==2047?v->deadline!=0:(tail!=r->slot||!v->deadline||v->deadline>v->now))||
       count<2||C1PFShort(p,0x386)||C1PFFloat(p,0x3ac)<=0||!C1MMP14_Vec(v->goal)||
       ((double)v->goal[0]-v->origin[0])*a+((double)v->goal[1]-v->origin[1])*b>=0)return 0;
    for(int i=count-2;i>=0;i--){
        const double dx=(double)C1PFFloat(p,i*28)-v->origin[0],dy=(double)C1PFFloat(p,i*28+4)-v->origin[1];
        if(dx*a+dy*b>=0)return 0;
    }
    return 1;
}

/* At the minimum turn budget 61AE0 has discarded the long lookahead.
 * A positive cursor marks an active bend. Once past a stationary peer
 * or the player, a second bend would turn the actor back. Require
 * separation on the actual stride, the current leg and the next tangent.
 * Keep paired waits, close contact and crossing traffic on the normal
 * detour path, including any turn back toward the obstacle. */
static int C1AF14PassedAlly(const unsigned char*p,const C1AF14Frame*v,const C1AF14Member*r,
    float a,float b,float squared,int held){
    const float x=(float)((double)v->delta[0]*20),y=(float)((double)v->delta[1]*20);
    return !held&&v->category==1&&C1PFShort(p,0x384)>0&&squared>=1406.25f&&
        r->team==v->members[v->owner].team&&!r->enemy&&
        (r->player||(r->kind==C1AF14_ACTOR&&!r->delta[0]&&!r->delta[1]&&
           (!r->link.driver||C1AF14PassedWaiter(p,v,r,a,b,squared))))&&
        (double)x*x+(double)y*y>=1.0&&
        (double)a*x+(double)b*y<0&&
        (double)a*C1PFFloat(p,0x398)+(double)b*C1PFFloat(p,0x39c)<0&&
        (double)a*C1PFFloat(p,0x3a4)+(double)b*C1PFFloat(p,0x3a8)<0;
}

/* At the minimum budget the stride can point at a close corner
 * while the route doubles back. A client inside the speed radius can
 * still be outside the whole path. Bound the short leg by the same
 * 60-unit range as the normal corridor, then check every remaining
 * point and the goal against the plane through the Actor facing the
 * client. The segments share the bound because projection is linear. */
static int C1AF14ClientBeyondTurn(const unsigned char*p,const C1AF14Frame*v,const C1AF14Member*r,
    float a,float b,float projection,int held){
    const int count=C1PFShort(p,0x380),next=C1PFShort(p,0x388);
    const double d=C1PFFloat(p,0x3ac);
    const float x=(float)((double)v->delta[0]*20),y=(float)((double)v->delta[1]*20);
    if(held||!r->player||r->enemy||r->team!=v->members[v->owner].team||
       v->category!=1||v->deadline||C1PFShort(p,0x38a)!=2047||
       C1PFShort(p,0x384)||C1PFShort(p,0x386)||count<3||next<0||next>count-2||
       (p[0x3b8]&3)||d<=0||!C1MMP14_Vec(v->goal)||
       ((double)v->goal[0]-v->origin[0])*a+((double)v->goal[1]-v->origin[1])*b>=0)return 0;
    const double u=(double)C1PFFloat(p,0x3c8)-v->origin[0],w=(double)C1PFFloat(p,0x3cc)-v->origin[1];
    const double stride=(double)a*v->delta[0]+(double)b*v->delta[1];
    /* Below unit speed the scan projects the old leg at 190 units/s.
     * Accept only a corner within this last stride and a tangent that
     * has already turned away. A stationary actor cannot pass here. */
    if((double)x*x+(double)y*y<1.0&&
       (projection<=0||u*u+w*w>(double)v->delta[0]*v->delta[0]+(double)v->delta[1]*v->delta[1]||
        (double)a*C1PFFloat(p,0x398)+(double)b*C1PFFloat(p,0x39c)<=0||
        (double)a*C1PFFloat(p,0x3a4)+(double)b*C1PFFloat(p,0x3a8)>=0))return 0;
    if(projection>0){
        if(stride<=0||next!=count-2||d>=60||u*u+w*w>d*d||
           (double)a*a+(double)b*b<(d+60)*(d+60))return 0;
    }else{
        /* Immediately after the turn the retained point can still be
         * behind the stride. Require separation in both path directions. */
        const double leg=sqrt(u*u+w*w);
        if(stride>=0||leg<=0||leg>=60||(double)a*a+(double)b*b<(leg+60)*(leg+60)||
           (double)a*C1PFFloat(p,0x398)+(double)b*C1PFFloat(p,0x39c)>=0||
           (double)a*C1PFFloat(p,0x3a4)+(double)b*C1PFFloat(p,0x3a8)>=0)return 0;
        /* 62520 can still interpolate on this segment after the turn.
         * The stored distance from its start to the target is remaining
         * minus partial. By the triangle inequality it can differ from
         * the look distance by at most the offset from that start.
         * Require the start behind us and the segment facing away. */
        if(next==count-2){
            const double partial=C1PFFloat(p,0x3b4),remaining=C1PFFloat(p,0x3c4);
            const double tx=C1PFFloat(p,28*next+12),ty=C1PFFloat(p,28*next+16);
            if(partial<=0||partial>remaining||remaining>C1PFFloat(p,28*next+20)||
               fabs(remaining-partial-d)>leg||tx*a+ty*b>=0||tx*u+ty*w>=0)return 0;
        }
    }
    for(int i=count-2;i>=0;i--){
        const double dx=(double)C1PFFloat(p,i*28)-v->origin[0],dy=(double)C1PFFloat(p,i*28+4)-v->origin[1];
        if(dx*a+dy*b>=0)return 0;
    }
    return 1;
}

/* A short turn can exhaust the lookahead while several allies are
 * waiting for the same lane. A stationary waiter outside the remaining
 * corridor cannot obstruct this route. Check the bend, every waypoint
 * and the final goal against the same plane. For nearby peers require
 * strict separation on both headings, including the actual stride. */
static int C1AF14WaiterClear(const unsigned char*p,const C1AF14Frame*v,const C1AF14Member*r,
    float a,float b,float squared){
    const C1AF14Member *self=v->members+v->owner;
    const int count=C1PFShort(p,0x380);
    double limit;
    if(v->inRange||r->kind!=C1AF14_ACTOR||r->team!=self->team||r->enemy||
       r->motionKnown!=1||r->delta[0]||r->delta[1]||r->delta[2]||r->category!=7||
       r->goalKnown!=1||r->inRange||r->state!=4||r->action!=500||
       r->until<v->now||r->until-v->now>500||(!r->link.driver&&!self->link.driver)||
       self->state!=4||self->action!=500||squared<1406.25f||
       v->deadline>v->now||count<2||C1PFShort(p,0x384)<0||
       C1PFFloat(p,0x3ac)<=0||!C1MMP14_Vec(v->goal))return 0;
    if(v->category==7){
        if(!v->timeout||v->now<v->timeout||v->delta[0]||v->delta[1])return 0;
    }else if(v->category!=1||((double)v->delta[0]*a+(double)v->delta[1]*b>=0))return 0;
    if(squared<=3600.f){
        if((double)a*C1PFFloat(p,0x398)+(double)b*C1PFFloat(p,0x39c)>=0||
           (double)a*C1PFFloat(p,0x3a4)+(double)b*C1PFFloat(p,0x3a8)>=0)return 0;
        limit=0;
    }else limit=(double)squared-60.0*sqrt((double)squared);
    if(((double)v->goal[0]-v->origin[0])*a+((double)v->goal[1]-v->origin[1])*b>=limit)return 0;
    /* +3C8 is the stored start of the active segment, which can be
     * behind the feet. A projection past the bound is safe only when
     * the interpolation itself and the remaining segment are departing. */
    const double u=(double)C1PFFloat(p,0x3c8)-v->origin[0],w=(double)C1PFFloat(p,0x3cc)-v->origin[1];
    if(u*a+w*b>=limit){
        const int k=(count-2)*28;
        const double tx=C1PFFloat(p,k+12),ty=C1PFFloat(p,k+16);
        const double partial=C1PFFloat(p,0x3b4),remaining=C1PFFloat(p,0x3c4);
        const double d=remaining-partial;
        if(C1PFShort(p,0x388)!=count-2||partial<=0||d<=0||remaining>C1PFFloat(p,k+20)||
           tx*u+ty*w>=0||tx*a+ty*b>=0||(u+tx*d)*a+(w+ty*d)*b>=limit)return 0;
    }
    for(int i=count-2;i>=0;i--){
        const int offset=i*28;
        const double x=(double)C1PFFloat(p,offset)-v->origin[0],y=(double)C1PFFloat(p,offset+4)-v->origin[1];
        if(x*a+y*b>=limit)return 0;
    }
    return 1;
}

/* GAME 53A56 through 53DBC. The client is projected against
 * the Actor motion before the route tangent. A candidate in either
 * corridor can still require the second pass. Only admit a proven skip.
 * The early in-range test includes a retained +778 pair. */
static int C1AF14CorridorClear(const unsigned char*p,const C1AF14Frame*v,const C1AF14Member*r,
    float a,float b,float x,float y,float speed,float projection,float squared,int held){
    float t,lateralX,lateralY,d,dx,dy;
    int first;
    float budget=C1PFFloat(p,0x3b0);
    if(budget<=.001f)return budget==.001f&&
        (C1AF14WaiterClear(p,v,r,a,b,squared)||
         C1AF14PassedAlly(p,v,r,a,b,squared,held)||C1AF14ClientBeyondTurn(p,v,r,a,b,projection,held));
    t=(float)((double)projection*(float)(1.0/speed));
    lateralX=(float)((double)a-(double)t*x);
    lateralY=(float)((double)b-(double)t*y);
    if(C1PFShort(p,0x38a)==r->slot){
        /* GAME 53B61 or 53C8D. Retained Actors and clients use the
         * same progress, bend and following-distance checks. */
        if(held){
            if((C1PFShort(p,0x384)||(p[0x3b8]&2))&&!(p[0x3b8]&1)&&
               sqrt((double)squared)+37.5>C1PFFloat(p,0x3ac))return 0;
        }else if(v->category==1&&v->now<v->deadline&&
            (t<=0||(double)lateralX*lateralX+(double)lateralY*lateralY>=900.0))return 1;
    }
    first=(double)lateralX*lateralX+(double)lateralY*lateralY<1406.25;
    if((!first||t<=0)&&squared>=3600.0f)return 1;
    /* 62700 advances to the bend or at most 60 units. No second
     * segment is a skip only outside the first corridor (53BF5). */
    if(C1PFShort(p,0x380)<=1||(p[0x3b8]&1))return !first;
    d=C1PFFloat(p,0x3ac);
    if(d>60)d=60;
    dx=(float)((double)r->trBase[0]-(float)((double)C1PFFloat(p,0x398)*d+v->origin[0]));
    dy=(float)((double)r->trBase[1]-(float)((double)C1PFFloat(p,0x39c)*d+v->origin[1]));
    if(first&&t>0&&((double)dx*x+(double)dy*y)<=0)return 0;
    x=C1PFFloat(p,0x3a4);y=C1PFFloat(p,0x3a8);
    t=(float)((double)dx*x+(double)dy*y);
    if(t<=0)return 1;
    lateralX=(float)((double)dx-(double)t*x);
    lateralY=(float)((double)dy-(double)t*y);
    return (double)lateralX*lateralX+(double)lateralY*lateralY>=900.0;
}

/* 53A21 checks the Sentient of the entity hit by the candidate.
 * Neither native WORLD (2046) nor NONE (2047) owns one. Keep the
 * physical hit intact. A real slot still needs its separate binding. */
static int C1AF14PossibleContact(const C1AF14Member*r,float squared){
    return squared<900.f&&r->hit!=2046&&r->hit!=2047&&
        ((unsigned)r->hit>=2046u||(r->plane!=C1AF14_SOLID&&r->plane!=C1AF14_SENTIENT));
}

/* 539CE resolves the peer before testing motion. A retained driver
 * suppresses its velocity. An owner driving its own wait proceeds
 * directly to the corridor test at 53B08. */
/* -1 stops the owner immediately, 0 retains a candidate for the
 * second pass and 1 continues the scan. */
static int C1AF14ActorClear(const unsigned char*p,const C1AF14Frame*v,const C1AF14Member*r,
    float a,float b,float x,float y,float speed,float projection,float squared,float margin,float radius,
    C1AF14Link owner,C1AF14Link peer){
    float u,w;
    const float *velocity=v->velocity;
    if(r->motionKnown!=1 || !C1MMP14_Vec(r->delta) || !C1MMP14_Vec(velocity) ||
       (unsigned)v->inRange>1u || C1AF14PossibleContact(r,squared))return 0;
    u=(float)((double)r->delta[0]*20.0);
    w=(float)((double)r->delta[1]*20.0);
    if(!peer.driver&&owner.driver!=v->owner+1&&(double)u*u+(double)w*w>=1.0){
        /* 53AA0 uses the *initial* interval, before the speed maximum. */
        if(squared>=(float)((double)radius*radius))return 1;
        if((double)u*x+(double)w*y>=0){
            if((double)projection+margin<=0)return 1;
            return v->members[v->owner].slot>r->slot && (double)u*a+(double)w*b<margin;
        }
        /* Opposed movement can pause an Actor already in range or
         * one waiting behind another driver. The existing tail,
         * retry and any inherited pair survive this early return. */
        if((v->inRange||owner.driver)&&peer.blocker!=v->owner+1&&r->team==v->members[v->owner].team)return -1;
        if(v->inRange || owner.driver || (squared<900.f &&
           (double)velocity[0]*velocity[0]+(double)velocity[1]*velocity[1]<1.0))return 0;
        if(v->members[v->owner].slot<r->slot)return 1;
    }
    return C1AF14CorridorClear(p,v,r,a,b,x,y,speed,projection,squared,v->inRange||owner.driver);
}

/* Keep the nearest blocker in physical order. A provisional actor
 * requires a second pass before any path or timing update can commit. */
static int C1AF14ScanInner(const unsigned char *p,const C1AF14Frame *v,C1AF14Stage *out){
    static const int excluded[4]={0,2,1,0};
    C1AF14Stage s={0};
    float x,y,speed,radius,margin,look,dirx,diry,nearest;
    int player=0;
    unsigned i;
    if(!C1AF14Validate(p,v)||!C1AF14Begin(v,&s))return 0;
    s.clearPairs=1;s.tail=C1PFShort(p,0x38a);
    s.deadline=v->deadline;s.timeout=v->timeout;
    s.classified=1;s.nearIndex=C1AF14_ROWS;
    if(v->now<v->timeout){*out=s;return 1;}
    if(v->nonzero11d0){
        s.timeout=v->now+50;s.store770=1;
        *out=s;return 1;
    }
    x=(float)((double)v->delta[0]*20.0);
    y=(float)((double)v->delta[1]*20.0);
    speed=(float)((double)y*y+(double)x*x);
    if(speed<1){
        x=C1PFFloat(p,0x398);y=C1PFFloat(p,0x39c);
        if(x==0 && y==0){
/* A pending negotiation edge owns the pause at the end of the approach.
 * Keep the route and its timers through selection. The ordinary zero
 * direction case still requires the separate stationary scan. */
if(!C1PFShort(p,0x386))return 0;
s.classified=0;*out=s;return 1;
}
if(fabsf(x)>1000000||fabsf(y)>1000000)return 0;
        x=(float)((double)x*190.0);y=(float)((double)y*190.0);
        speed=190.0f*190.0f;
    }
    radius=v->interval<30?30:v->interval;
    s.limitSquared=(float)((double)radius*radius);
    if(s.limitSquared<speed)s.limitSquared=speed;
    margin=v->category==1?(float)((double)speed*0.010000000707805157f):0.0f;
    nearest=s.limitSquared;
    look=C1PFFloat(p,0x3b0);
    dirx=C1PFFloat(p,0x3a4);diry=C1PFFloat(p,0x3a8);
    for(i=0;i<C1AF14_ROWS;i++){
        const C1AF14Member *r=v->members+i;
        float a,b,c,squared,projection;
        if(r->kind==C1AF14_FREE || i==(unsigned)v->owner)continue;
        if(r->kind==C1AF14_ACTOR && r->team==excluded[v->members[v->owner].team])continue;
        c=(float)((double)v->origin[2]-r->trBase[2]);
        if((double)c*c>=6400.0)continue;
        a=(float)((double)r->trBase[0]-v->origin[0]);
        b=(float)((double)r->trBase[1]-v->origin[1]);
        squared=(float)((double)b*b+(double)a*a);
        if(squared>=nearest)continue;
        projection=(float)(((double)b*y+(double)a*x)-margin);
        if(projection<=0 && (double)b*diry+(double)a*dirx<=0 && look>0.001f)continue;
        if(r->kind==C1AF14_OTHER && !(v->mask&UINT32_C(0x02000000)))continue;
        /* Scripted neutral runners also meet the player in narrow halls.
         * Select a client only if it intersects the travel corridor. */
        if(r->kind==C1AF14_OTHER &&
           (r->team==excluded[v->members[v->owner].team] ||
            (r->player && (r->team==v->members[v->owner].team || v->members[v->owner].team==3))) &&
           C1AF14CorridorClear(p,v,r,a,b,x,y,speed,projection,squared,v->inRange||s.links[v->owner].driver))continue;
        if(r->kind==C1AF14_ACTOR){
            if(!C1AF14Normalize(v,&s,(int)i))return 0;
            /* 53A11 selects the first near Actor whose own plane
             * hit a Sentient. This precedes both velocity rejection
             * and nearest-blocker selection. Keep the two rows separate. */
            if(!s.contact&&squared<900.f&&r->motionKnown==1&&
               r->plane==C1AF14_SENTIENT&&(unsigned)r->hit<2046u)s.contact=(int)i+1;
            int clear=C1AF14ActorClear(p,v,r,a,b,x,y,speed,projection,squared,margin,radius,s.links[v->owner],s.links[i]);
            if(clear>0)continue;
            if(clear<0){
                if(v->now>INT32_MAX-500)return 0;
                s.nearKind=0;s.nearIndex=C1AF14_ROWS;
                s.timeout=v->now+500;s.store770=1;s.opposing=1;
                *out=s;return 1;
            }
        }
        /* 53DB0 retains the closest blocking candidate. An opposing
         * player outside 37.5 units can complete 53F35 without a stop.
         * A nearer peer still owns the remainder of this decision. */
        if(r->player&&r->team==excluded[v->members[v->owner].team]&&
           (squared>=1406.25f||r->enemy)){
            nearest=squared;player=1;s.nearKind=0;s.nearIndex=C1AF14_ROWS;continue;
        }
        nearest=squared;player=0;s.nearKind=r->kind;s.nearIndex=(int)i;
    }
    /* 53ED1 drops both owner links before the bend and stop decisions. */
    s.links[v->owner].driver=s.links[v->owner].blocker=0;
    if(s.nearKind){
        s.classified=-1;s.nearSquared=nearest;
        s.direction[0]=x;s.direction[1]=y;
        *out=s;return 1;
    }
    s.clearPairs=2;
    if(player){
        if(s.tail!=0){
            s.tail=0;s.store6fe=1;s.deadline=0;s.store774=1;
            s.resetCursor=C1PFShort(p,0x384)<0;
        }
        s.classified=0;
        if(nearest<1406.25f){
            /* 53F4A → 52A30 for the selected enemy. The caller must retire
             * the prefix and finish 53330 before publishing any changes. */
            if(v->now>INT32_MAX-500)return 0;
            s.classified=1;s.retire=1;s.timeout=v->now+500;s.store770=1;
            s.deadline=0;s.store774=1;
        }
        *out=s;return 1;
    }
    if(s.tail!=2047){
        if(C1PFShort(p,0x384)!=0){
            /* The retention distance is measured from the current origin,
             * not trBase. Defer that decision to the owner of the lease. */
            s.classified=-1;*out=s;return 1;
        }
        s.tail=2047;s.store6fe=1;
        if(v->category!=1 && v->now>=v->deadline){*out=s;return 1;}
    }
    s.resetCursor=C1PFShort(p,0x384)<0;
    s.deadline=0;s.store774=1;s.classified=0;
    *out=s;return 1;
}
/* 53F06 and 54862 drop a negative cursor with the old peer. A
 * positive cursor is real progress and survives the same transition. */
static void C1AF14WriteTail(unsigned char*p,const C1AF14Stage*s){
    if(s->resetCursor&&C1PFShort(p,0x384)<0)C1PFSetShort(p,0x384,0);
    if(s->store6fe)C1PFSetShort(p,0x38a,s->tail);
}
static int C1AF14Scan(const unsigned char *p,const C1AF14Frame *v,C1AF14Stage *out){
    int ok;
    if(!p||!v||!out||C1PSOverlap(p,C1PF_BYTES,v,sizeof(*v))||
       C1PSOverlap(p,C1PF_BYTES,out,sizeof(*out))||
       C1PSOverlap(v,sizeof(*v),out,sizeof(*out)))return 0;
#if defined(_MSC_VER) && defined(_M_IX86)
    {
        unsigned char saved[108],discard[108];
        uint32_t mx,nearest=0x1f80;
        const unsigned short cw=0x027f;
        __asm fnsave saved
        __asm stmxcsr mx
        __asm fldcw cw
        __asm ldmxcsr nearest
        ok=C1AF14ScanInner(p,v,out);
        __asm fnsave discard
        __asm ldmxcsr mx
        __asm frstor saved
    }
#else
    ok=C1AF14ScanInner(p,v,out);
#endif
    return ok;
}

/* Resolve the same physical SP client for the selected obstruction
 * or for a retained tail with no new candidate. The host checks its
 * Sentient lease and both position sources around every trace. */
/* A scan that selected the opposing client can leave slot zero in
 * +6FE. When no obstacle wins the next scan, 54862 only measures
 * distance to that retained body. Never treat it as an allied bend. */
static int C1AF14OpposingTail(const C1AF14Frame*v,const C1AF14Stage*s){
    int team,i;
    if((unsigned)v->owner>=C1AF14_ROWS||s->nearKind||s->tail||
       s->classified!=-1||s->nearIndex!=C1AF14_ROWS)return 0;
    team=v->members[v->owner].team;
    if(team!=1&&team!=2)return 0;
    for(i=0;i<C1AF14_ROWS;i++)if(v->members[i].player){
        const C1AF14Member*r=v->members+i;
        return i!=v->owner&&r->kind==C1AF14_OTHER&&!r->slot&&
            r->player==1&&r->team==3-team;
    }
    return 0;
}
static const C1AF14Member*C1AF14PathClient(const C1AF14Frame*v,const C1AF14Stage*s){
    int i=s->nearIndex;
    const C1AF14Member *r;
    if((unsigned)v->owner>=C1AF14_ROWS)return 0;
    if(!s->nearKind&&!s->tail){
        for(i=0;i<C1AF14_ROWS;i++)if(v->members[i].player)break;
    }else if(s->nearKind!=C1AF14_OTHER)return 0;
    if((unsigned)i>=C1AF14_ROWS||i==v->owner)return 0;
    r=v->members+i;
    if(r->kind!=C1AF14_OTHER||r->slot||r->player!=1||r->enemy||(r->team!=1&&r->team!=2))return NULL;
    return r;
}
static int C1AF14AlliedClient(const C1AF14Frame*v,const C1AF14Stage*s){
    const C1AF14Member*r=C1AF14PathClient(v,s);
    return r&&r->team==v->members[v->owner].team;
}
/* A close client can cross the corridor while the Actor is pursuing
 * someone else. The selected enemy uses 53F4A above, and a distant
 * opponent only updates the tail. Neither is a physical bend here. */
static int C1AF14ClientObstacle(const C1AF14Frame*v,const C1AF14Stage*s){
    const C1AF14Member*r=C1AF14PathClient(v,s);
    if(!r)return 0;
    if(r->team==v->members[v->owner].team)return 1;
    /* A neutral actor has no opposing team. A retained client still
     * owns its distance check after the current scan clears. */
    if(v->members[v->owner].team==3)
        return s->nearKind ? (v->mask&UINT32_C(0x02000000))!=0 :
            s->classified==-1&&s->nearIndex==C1AF14_ROWS;
    return s->nearKind==C1AF14_OTHER&&(v->mask&UINT32_C(0x02000000))&&
        s->nearSquared>=0&&s->nearSquared<1406.25f&&r->team==3-v->members[v->owner].team;
}
/* 53500 can return 1 without calling 52A30. The current +770 delay
 * short-circuits the scan, opposing travel sets a fresh pause, or
 * 54877 drops the last peer outside
 * category 1 once +774 expires. Neither operation consumes the path.
 * All still require the independent 53330 check in the caller. */
static int C1AF14KeepsPath(const C1AF14Frame*v,const C1AF14Stage*s){
    if(s->classified!=1 || s->retire || s->pairedStop || v->nonzero11d0)return 0;
    if(s->nearKind==C1AF14_OTHER){
        return C1AF14ClientObstacle(v,s)&&!s->tail&&v->category!=1&&
            !s->store770&&!s->opposing&&!s->peerDelay&&s->clearPairs==2&&
            s->timeout==v->timeout&&v->now>=v->timeout&&s->store774==1&&
            v->now<=INT32_MAX-1000&&s->deadline==v->now+1000;
    }
    if(s->nearKind==C1AF14_ACTOR){
        const C1AF14Member *r;
        int close=s->nearSquared<1406.25f;
        if((v->category!=7&&!v->firstSelection&&!C1AF14HeldPose(v)&&
      !(v->category==1&&close&&s->peerDelay))||
           s->clearPairs!=2||s->opposing||v->now<v->timeout||
           (unsigned)s->nearIndex>=C1AF14_ROWS||s->nearIndex==v->owner)return 0;
        r=v->members+s->nearIndex;
        if(r->kind!=C1AF14_ACTOR||r->slot!=s->tail)return 0;
        /* 543C2 tests a stopped peer in range against the signed
         * cursor. A zero cursor retries, but a bend in progress can
         * reach 5449F and keep both the path and the reverse wait.
         * The detour pass made that decision before staging peerDelay. */
        if(s->peerDelay)return s->peerDelay==1&&s->links[s->nearIndex].blocker==v->owner+1&&
            s->links[s->nearIndex].driver&&!s->links[v->owner].driver&&!s->links[v->owner].blocker&&
            r->goalKnown==1&&(unsigned)r->inRange<=1u&&s->store770==1&&
            v->now<=INT32_MAX-500&&s->timeout==v->now+500;
        return s->store774==1&&!s->store770&&s->timeout==v->timeout&&
               v->now<=INT32_MAX-1000&&s->deadline==v->now+1000;
    }
    if(s->nearKind || s->nearIndex!=C1AF14_ROWS || s->store774 || s->peerDelay)return 0;
    if(s->opposing||s->store770){
        if(s->opposing!=1||s->store770!=1||s->clearPairs!=1||s->store6fe||
           v->now<v->timeout||v->now>INT32_MAX-500||
           s->timeout!=v->now+500||s->deadline!=v->deadline)return 0;
        if(v->inRange==1)return 1;
        /* 53AA0 also tests the inherited +778 after 53460. Recheck
         * the resolved pair, including the driver's scheduled visit.
         * A stale tail alone does not grant another half second. */
        C1AF14Stage first={0};
        C1AF14Link q;
        if(v->inRange||v->empty778||(unsigned)v->owner>=C1AF14_ROWS||
           !C1AF14Begin(v,&first))return 0;
        q=first.links[v->owner];
        return q.driver&&q.driver!=v->owner+1&&q.driver==s->links[v->owner].driver&&
               q.blocker==s->links[v->owner].blocker;
    }
    if(v->now<v->timeout)return s->clearPairs==1 && !s->store6fe && s->timeout==v->timeout;
    return s->clearPairs==2 && s->store6fe && s->tail==2047 &&
           v->category!=1 && v->now>=v->deadline;
}

/* Caller requesting a classification receives nothing on an invalid input
 * or unresolved peer. Class 1 still requires GAME 53330 before selection. */
static int C1AF14Resolve(const unsigned char *p,const C1AF14Frame *v,C1AF14Stage *out){
    C1AF14Stage staged;
    if(!p||!v||!out||C1PSOverlap(p,C1PF_BYTES,out,sizeof(*out))||
       C1PSOverlap(v,sizeof(*v),out,sizeof(*out))||!C1AF14Scan(p,v,&staged)||
       staged.classified<0 || staged.nearKind || staged.nearIndex!=C1AF14_ROWS)return 0;
    *out=staged;
    return 1;
}
#endif
