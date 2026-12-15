/* Actual GAME dispatch / frame / mover / lifetime units. Only engine
 * services below, with the original BSP model bounds supplied by the fixture. */
#include "g_spawn.c"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
void begin_map(void);
void dllEntry(int (QDECL *)(int,...));
typedef struct {int model,spawn;vec3_t pos,lo,hi;} Sample;
static const Sample samples[]={
#include "samples.inc"
};
enum { OK, NO_BIND, BAD_INDEX, BAD_MASK, BAD_BOUNDS, REUSE_BIND, RENAME, DIRTY_LINK, FAIL_LINK, REUSE_LINK,
    EARLY, WRONG_STAGE, DRIFT_STAGE, RESTARTED, DRIFT_ANGLE, DRIFT_NEXT, STALE_SLOT,
    REUSE_PARENT, REUSE_HELPER, BAD_HELPER, HELPER_FAIL, REUSE_RELINK, DIRTY_HELPER, BAD_RELINK, REUSE_OPEN, REUSE_PORTAL,
    STALE_PARENT, STALE_CHILD, LOST_PARENT, STALE_TOUCH, STALE_MASK, STALE_BOUNDS, STALE_MODEL, STALE_DAMAGE,
    STALE_USE, STALE_CLASS, STALE_FLAGS, STALE_AXIS, STALE_WAIT, STALE_CALLBACK, STALE_OWNER,
    STALE_APOS, STALE_SCHEDULE, MASK_PARENT, MASK_CHILD, MASK_RELINK, LIMIT };
static int fault,ops,links,portals,unlinks,reused,verbose,clockbase;
static const Sample*s;
static gentity_t*e,*h,*replaced,after;
static GscEntityRef ref,child;
static char model[24],position[72];
static void replace(gentity_t*p){
    GscEntityRef cur;
    assert(!reused++&&G_Cod1EntityCapture(p,&cur));
    memset(p,0,sizeof(*p));G_InitGentity(p);p->health=755;p->r.contents=0x613;
    assert(!G_Cod1EntitySameAllocation(&cur));replaced=p;after=*p;
}
static void vec(const float*x){printf(" %.9g %.9g %.9g",x[0],x[1],x[2]);}
static void link(gentity_t*p){
    int i;float rad=0;int rotated=p->r.bmodel&&!VectorCompare(p->r.currentAngles,vec3_origin);
    if(rotated)rad=RadiusFromBounds(p->r.mins,p->r.maxs);
    for(i=0;i<3;i++){
        p->r.absmin[i]=p->r.currentOrigin[i]+(rotated?-rad:p->r.mins[i])-1;
        p->r.absmax[i]=p->r.currentOrigin[i]+(rotated?rad:p->r.maxs[i])+1;
    }
    p->r.linked=qtrue;p->r.linkcount++;p->s.solid=p->r.bmodel?SOLID_BMODEL:0;
    links++;
    if(verbose){
        printf("link %d %u",p!=e,(unsigned)p->r.contents);
        vec(p->r.absmin);vec(p->r.absmax);puts("");
    }
}
static int QDECL engine(int op,...){
    va_list ap;int rc=0;gentity_t*p;va_start(ap,op);
    switch(op){
    case G_CVAR_VARIABLE_INTEGER_VALUE:{
        const char*key=va_arg(ap,const char*);
        if(!strcmp(key,"g_cod1GscTest"))rc=1;
        else if(!strcmp(key,"g_cod1GscEntityTest"))rc=43;
        else if(!strcmp(key,"savegame_loading"))rc=0;
        else {fprintf(stderr,"unexpected cvar %s\n",key);abort();}
        break;}
    case G_MILLISECONDS:rc=31337;break;
    case G_SET_BRUSH_MODEL:
        p=va_arg(ap,gentity_t*);
        assert(p==e&&va_arg(ap,const char*)==model&&ops++==0);
        if(verbose)puts("op 49");
        p->r.bmodel=fault!=NO_BIND;p->s.modelindex=s->model+(fault==BAD_INDEX);
        p->r.contents=fault==BAD_MASK?1:-1;
        VectorCopy(s->lo,p->r.mins);VectorCopy(s->hi,p->r.maxs);
        if(fault==BAD_BOUNDS)p->r.mins[0]=p->r.maxs[0]+5;
        link(p);
        if(fault==REUSE_BIND)replace(p);
        if(fault==RENAME)model[1]='9';
        break;
    case G_LINKENTITY:
        p=va_arg(ap,gentity_t*);assert(p==e||p==h);ops++;
        if(verbose)puts("op 66");
        link(p);
        if(links==2){
            if(fault==DIRTY_LINK)p->r.mins[0]--;
            if(fault==FAIL_LINK)p->r.linked=qfalse;
            if(fault==REUSE_LINK)replace(p);
        }else if(links==3){
            assert(p==h&&p->parent==e&&p->r.contents==CONTENTS_TRIGGER);
            if(fault==REUSE_PARENT)replace(e);
            if(fault==REUSE_HELPER)replace(h);
            if(fault==BAD_HELPER)p->parent=NULL;
            if(fault==HELPER_FAIL)p->r.linked=qfalse;
        }else if(links==4){
            if(fault==REUSE_RELINK)replace(p);
            if(fault==DIRTY_HELPER)h->r.mins[0]--;
            if(fault==BAD_RELINK)p->r.contents=0;
        }else if(links==5&&fault==REUSE_OPEN)replace(p);
        break;
    case G_UNLINKENTITY:
        p=va_arg(ap,gentity_t*);assert(p==h&&!unlinks++);p->r.linked=qfalse;break;
    case G_ADJUST_AREA_PORTAL_STATE:
        assert(va_arg(ap,gentity_t*)==e&&va_arg(ap,int)==1&&!portals++);ops++;
        if(verbose)puts("op 64");
        if(fault==REUSE_PORTAL)replace(e);
        break;
    case G_PRINT:{
        const char*msg=va_arg(ap,const char*);
        assert(strstr(msg,"R86"));break;}
    case G_ERROR:fprintf(stderr,"GAME %s\n",va_arg(ap,const char*));abort();
    default:fprintf(stderr,"unexpected engine op %d stage %d fault %d\n",op,links,fault);abort();
    }
    va_end(ap);return rc;
}
static void snapshot(gentity_t*p,int phase){
    GscEntityRef*id=p==e?&ref:&child;
    uint32_t f=9;
    assert(G_Cod1PathEntityRead(id,&f)&&f==(p==e?0x1000u:0));
    if(!verbose)return;
    printf("snap %d",phase);
    vec(p->r.currentOrigin);vec(p->r.currentAngles);vec(p->s.apos.trBase);
    vec(p->r.mins);vec(p->r.maxs);vec(p->r.absmin);vec(p->r.absmax);
    printf(" %d %d %u %u %u %d %d %d %d %d %d %d %d %d %d %d %.9g %.9g %.9g",
        p->r.linked,p->r.bmodel,(unsigned)p->r.contents,(unsigned)p->r.svFlags,
        f|((p->flags&FL_TOGGLE)?128:0),p->spawnflags,p->key,p->s.eType==ET_MOVER?4:p->s.eType==ET_GENERAL?0:-1,
        p==h?0:p->moverState==MOVER_POS1ROTATE?7:p->moverState==MOVER_POS2ROTATE?8:-1,p->takedamage,p->nextthink,
        !p->think?0:p->think==finishSpawningKeyedMover?7:p->think==Think_MatchTeam?24:p->think==ReturnToPos1Rotate?18:-1,
        !p->blocked?0:p->blocked==Blocked_DoorRotate?2:-1,!p->touch?0:p->touch==Touch_DoorTrigger?8:-1,
        !p->use?0:p->use==Use_BinaryMover?5:-1,p->parent==e,p->wait,p->speed,p->angle);
    vec(p->rotate);printf(" %d\n",p->s.apos.trDuration);
}
static void reject(void){
    uint32_t f=9;uint64_t token=0;
    assert(!G_Cod1PathEntityRead(&ref,&f)&&f==9);
    assert(!G_Cod1PathSpawnWorldReady()&&!G_Cod1PathNodeWorldBegin(&token)&&!token);
    if(reused)assert(!memcmp(replaced,&after,sizeof(after)));
}
static void admit(int stage){
    uint64_t token=0;uint32_t flag=0;gentity_t a=*e,b=*h;
    assert(G_Cod1PathEntityRead(&ref,&flag)&&flag==0x1000u);
    assert(e->r.contents==-1&&e->r.bmodel&&e->r.linked);
    assert(cod1PathEntities[144].doorStage==stage);
    assert(G_Cod1PathSpawnWorldReady());
    assert(!G_Cod1PathNodeWorldBegin(&token)&&!token);
    assert(G_Cod1PathWorldBegin(&token)==1&&G_Cod1PathWorldCurrent(token));
    assert(!e->r.contents&&!G_Cod1PathSpawnWorldReady());
    if(stage==3)assert(h->r.contents==0x1c0000&&G_Cod1PathDoorTouchCurrent(h));
    assert(G_Cod1PathWorldEnd(token)&&!G_Cod1PathWorldCurrent(token));
    assert(!memcmp(&a,e,sizeof(a))&&!memcmp(&b,h,sizeof(b)));
    assert(G_Cod1PathSpawnWorldReady());
}
static void run(int elapsed){
    level.previousTime=level.time;level.time=clockbase+elapsed;level.framenum++;
    G_RunMover(e);
}
static void exercise(int row,int t,int which){
    gentity_t old;uint64_t token=0;uint32_t f=9;
    fault=which;clockbase=t;verbose=!fault&&t==5000;
    ops=links=portals=unlinks=reused=0;
    begin_map();g_cod1MapEntities=qtrue;level.time=clockbase;level.previousTime=t-50;
    G_Cod1RngOwnerBegin(0);assert(G_Cod1RngOwnerReady());
    e=g_entities+144;h=g_entities+MAX_CLIENTS;
    G_InitGentity(e);assert(G_Cod1EntityCapture(e,&ref));Cod1PathEntityMapBirth(e);
    s=samples+row;sprintf(model,"*%d",s->model);
    e->classname="func_door_rotating";e->model=model;e->spawnflags=s->spawn;VectorCopy(s->pos,e->s.origin);
    level.numSpawnVars=2;level.spawnVars[0][0]="classname";level.spawnVars[0][1]=e->classname;
    level.spawnVars[1][0]="model";level.spawnVars[1][1]=model;
    if(s->spawn){
        level.numSpawnVars++;level.spawnVars[2][0]="spawnflags";level.spawnVars[2][1]="3";
    }
    if(!VectorCompare(s->pos,vec3_origin)){
        level.numSpawnVars++;level.spawnVars[level.numSpawnVars-1][0]="origin";
        sprintf(position,"%g %g %g",s->pos[0],s->pos[1],s->pos[2]);
        level.spawnVars[level.numSpawnVars-1][1]=position;
    }
    if(verbose)printf("case %d\n",row);
    assert(G_CallSpawn(e));level.spawning=qfalse;
    if(fault&&fault<=REUSE_LINK){reject();return;}
    assert(ops==2&&links==2&&e->nextthink==t+100&&!h->inuse);
    admit(1);snapshot(e,0);run(99);
    assert(e->nextthink==t+100&&G_Cod1PathDoorScheduled(e)&&!h->inuse);
    if(fault==EARLY){e->nextthink=0;finishSpawningKeyedMover(e);reject();return;}
    if(fault==WRONG_STAGE){e->nextthink=0;Think_MatchTeam(e);reject();return;}
    if(fault==DRIFT_STAGE)e->r.absmax[1]++;
    if(fault==RESTARTED)level.restarted=qtrue;
    run(100);
    if(fault==DRIFT_STAGE||fault==RESTARTED){reject();return;}
    assert(e->nextthink==t+200&&links==2&&!h->inuse);
    admit(2);snapshot(e,1);run(199);
    assert(e->nextthink==t+200&&links==2&&!h->inuse);
    if(fault==DRIFT_ANGLE)e->angle=1;
    if(fault==DRIFT_NEXT){e->nextthink++;reject();return;}
    if(fault==STALE_SLOT){replace(e);reject();return;}
    run(200);
    if(fault>=DRIFT_ANGLE&&fault<=REUSE_PORTAL){
        reject();assert(h->inuse==(fault==REUSE_HELPER));
        if(fault>=REUSE_PARENT&&fault!=REUSE_HELPER)assert(unlinks==1);
        return;
    }
    assert(G_Cod1EntityCapture(h,&child)&&h->parent==e&&G_Cod1PathDoorTouchCurrent(h));
    assert(links==(s->spawn?5:4)&&ops==links+portals&&portals==!!s->spawn);
    assert(!unlinks&&!e->nextthink);
    admit(3);snapshot(e,2);snapshot(h,3);
    old=*e;run(250);assert(!memcmp(e,&old,sizeof(old)));
    if(!fault){
        if(verbose)printf("done %d %d %d\n",links,portals,ops);
        return;
    }
    if(fault>=MASK_PARENT){
        assert(G_Cod1PathWorldBegin(&token)==1&&G_Cod1PathWorldCurrent(token));
        if(fault==MASK_PARENT)replace(e);
        if(fault==MASK_CHILD)replace(h);
        if(fault==MASK_RELINK)e->r.linkcount++;
        assert(!G_Cod1PathWorldCurrent(token)&&G_Cod1PathWorldEnd(token));
        assert(e->r.contents==(fault==MASK_PARENT?0x613:-1));reject();return;
    }
    switch(fault){
    case STALE_PARENT:replace(e);break;
    case STALE_CHILD:replace(h);break;
    case LOST_PARENT:h->parent=NULL;break;
    case STALE_TOUCH:h->touch=NULL;break;
    case STALE_MASK:h->r.contents=0;break;
    case STALE_BOUNDS:h->r.maxs[2]++;break;
    case STALE_MODEL:model[1]='9';break;
    case STALE_DAMAGE:e->takedamage=qfalse;break;
    case STALE_USE:e->use=NULL;break;
    case STALE_CLASS:h->classname="other";break;
    case STALE_FLAGS:e->flags=0;break;
    case STALE_AXIS:e->rotate[0]=1;break;
    case STALE_WAIT:e->wait=0;break;
    case STALE_CALLBACK:e->blocked=NULL;break;
    case STALE_OWNER:e->teamchain=h;break;
    case STALE_APOS:e->s.apos.trBase[2]++;break;
    case STALE_SCHEDULE:e->nextthink=9;break;
    default:assert(0);
    }
    reject();assert(!G_Cod1PathEntityRead(&child,&f)&&f==9);
    if(fault!=STALE_CHILD)assert(!G_Cod1PathDoorTouchCurrent(h));
}
int main(void){
    int i;setvbuf(stdout,NULL,_IONBF,0);dllEntry(engine);
    for(i=0;i<13;i++)exercise(i,5000,OK);
    for(i=0;i<13;i++)exercise(i,16777217,OK);
    for(i=0;i<13;i++)exercise(i,INT_MAX-250,OK);
    for(i=1;i<LIMIT;i++){printf("guard %d\n",i);exercise(0,5000,i);}
    printf("PASS registered=13 clock=26 guard=%d\n",LIMIT-1);return 0;
}
