/* Real GAME map dispatch and think. Only engine services supply replies. */
#include "g_spawn.c"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
#include <math.h>
void begin_map(void);
void reset_items(void);
int registered(gentity_t*);
void dllEntry(int (QDECL *)(int,...));
void G_InitGentity(gentity_t*);
enum { BASE, BAD_REG, NAME_REG, NAME_PENDING, NAME_FINISH, NAME_TRACE, NAME_LINK, NAME_AFTER, REUSED_TRACE, REUSED_LINK, REUSED_CONFIG, QUERY, BAD_STATUS, BAD_FRAC, BAD_ANGLE, BAD_POINT, BAD_GROUND, BAD_POSE, BAD_LINK, BAD_ITEM, BAD_CONFIG, BAD_MODEL, BAD_CLASS, EARLY, UNKNOWN_FLAG, REBORN, HIDDEN, BAD_COUNT };
static int fault,pattern,links,unlinks,prints,traces,gets,sets,mutation,total,negative;
static char resource[256],target[128];
static gentity_t*e;
static gentity_t replacement;
static GscEntityRef ref;
static const float normals[][3]={{0,0,1},{0,0,1},{0,0,1},{0,0,1},{.6f,0,.8f},{0,-.8f,.6f},{-.36f,.48f,.8f}};
static const float poses[][3]={{0,47,0},{-12,179,13},{27,315,-16}};
static char*classes[]={"item_health_small","item_health","item_health_large"};
static char*models[]={"xmodel/health_small","xmodel/health_medium","xmodel/health_large"};
static char*names[]={NULL,"auto1636","other_marker"};
static void alter(void){assert(!mutation++);target[0]='?';}
static void reuse(void){
    assert(!mutation++);memset(e,0,sizeof(*e));G_InitGentity(e);e->health=734;
    assert(!G_Cod1EntitySameAllocation(&ref));
    replacement=*e;
}
static int trace_reply(cod1SpatialTraceQuery_t*q,trace_t*r){
    assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
    assert(q->passEntity[0]==144&&q->passEntity[1]==ENTITYNUM_NONE&&q->contentsMask==0x411);
    assert(q->mins[0]==-1&&q->mins[1]==-1&&q->mins[2]==0);
    assert(q->maxs[0]==1&&q->maxs[1]==1&&q->maxs[2]==2);
    assert(q->start[0]==224&&q->start[1]==-64&&q->start[2]==2304-15*traces);
    assert(q->end[0]==224&&q->end[1]==-64&&q->end[2]==-1792&&traces<2);
    ++traces;memset(r,0,sizeof(*r));
    r->startsolid=(pattern==2&&traces==1)||pattern==3;
    r->entityNum=pattern==1?ENTITYNUM_NONE:ENTITYNUM_WORLD;
    r->fraction=pattern==1?1.0f:r->startsolid?0.0f:.5f;
    VectorCopy(q->start,r->endpos);
    r->endpos[2]+=r->fraction*(q->end[2]-q->start[2]);
    VectorCopy(normals[pattern],r->plane.normal);
    if(fault==NAME_TRACE)alter();
    if(fault==REUSED_TRACE)reuse();
    if(fault==QUERY)q->start[2]++;
    if(fault==BAD_STATUS)return COD1_SPATIAL_OK+1;
    if(fault==BAD_FRAC)r->fraction=1.1f;
    if(fault==BAD_ANGLE)r->plane.normal[1]=NAN;
    if(fault==BAD_POINT)r->endpos[1]=NAN;
    if(fault==BAD_GROUND)r->entityNum=-1;
    if(fault==BAD_POSE)e->r.currentOrigin[1]++;
    return COD1_SPATIAL_OK;
}
static int QDECL engine(int op,...){
    va_list ap;int rc=0;va_start(ap,op);
    switch(op){
    case G_CVAR_UPDATE:
        assert(fault==HIDDEN&&va_arg(ap,vmCvar_t*)==&g_scriptDebug);break;
    case G_GET_CONFIGSTRING:{
        int index=va_arg(ap,int);char*out=va_arg(ap,char*);int max=va_arg(ap,int);
        assert(index==CS_MODELS+1&&max>256);
        ++gets;strcpy(out,resource);
        if(fault==NAME_REG&&!sets&&!mutation)alter();
        if(level.time==5200&&!mutation){
            if(fault==NAME_FINISH)alter();
            if(fault==REUSED_CONFIG)reuse();
        }
        break;}
    case G_SET_CONFIGSTRING:{
        int index=va_arg(ap,int);char*path=va_arg(ap,char*);
        assert(index==CS_MODELS+1&&strlen(path)<sizeof(resource)&&!sets++);
        strcpy(resource,path);if(fault==BAD_REG)resource[1]='?';
        break;}
    case G_COD1_SPATIAL_CAPSULE_TRACE:{
        cod1SpatialTraceQuery_t*q=va_arg(ap,cod1SpatialTraceQuery_t*);
        rc=trace_reply(q,va_arg(ap,trace_t*));break;}
    case G_LINKENTITY:
        assert(va_arg(ap,gentity_t*)==e&&!links++);
        e->r.linked=qtrue;e->r.linkcount++;e->s.solid=0;
        if(fault==NAME_LINK)alter();
        if(fault==BAD_LINK)e->s.modelindex2++;
        if(fault==REUSED_LINK)reuse();
        break;
    case G_UNLINKENTITY:
        assert(va_arg(ap,gentity_t*)==e);e->r.linked=qfalse;++unlinks;break;
    case G_PRINT:
        assert(strstr(va_arg(ap,const char*),"startsolid"));++prints;break;
    case G_ERROR:fprintf(stderr,"GAME %s\n",va_arg(ap,const char*));abort();
    default:fprintf(stderr,"unexpected engine call %d\n",op);abort();
    }
    va_end(ap);return rc;
}
static void rejected(void){
    uint32_t flags=0x5a5a;uint64_t token=0;
    assert(!G_Cod1PathEntityRead(&ref,&flags)&&flags==0x5a5a);
    assert(!G_Cod1PathNodeWorldBegin(&token)&&!token);
    assert(!G_Cod1PathSpawnWorldReady());
}
static uint64_t valid(int phase){
    uint32_t flags=0x5a5a;uint64_t token=0;
    C1PathEntityRecord*r=cod1PathEntities+144;
    assert(cod1HealthMasks[144].phase==phase&&r->kind==8&&r->present&&r->birth==3);
    assert(r->nativeContents==0x407c0108u&&G_Cod1PathEntityRead(&ref,&flags)&&!flags);
    flags=1;assert(G_Cod1ContactFlags(&ref,&flags)&&!flags);
    assert(G_Cod1PathSpawnWorldReady());
    assert(G_Cod1PathNodeWorldBegin(&token)&&token&&G_Cod1PathNodeWorldCurrent(token));
    return token;
}
static void bounds(void){
    assert(e->r.mins[0]==-1&&e->r.mins[1]==-1&&e->r.mins[2]==0);
    assert(e->r.maxs[0]==1&&e->r.maxs[1]==1&&e->r.maxs[2]==2);
}
static void sample(int k,int t,int i,int flag,int f,int mode){
    uint64_t token;
    begin_map();reset_items();g_cod1MapEntities=mode!=HIDDEN;
    e=g_entities+144;G_InitGentity(e);assert(G_Cod1EntityCapture(e,&ref));
    Cod1PathEntityMapBirth(e);
    fault=mode;pattern=f;links=unlinks=prints=traces=gets=sets=mutation=0;
    resource[0]=0;if(t)strcpy(target,names[t]);
    e->classname=classes[k];e->model=models[k];e->spawnflags=flag;
    e->targetname=t?target:NULL;
    VectorSet(e->s.origin,224,-64,2304);
    VectorCopy(poses[i],e->s.angles);VectorCopy(e->s.origin,e->s.pos.trBase);VectorCopy(e->s.origin,e->r.currentOrigin);
    if(fault==UNKNOWN_FLAG)e->spawnflags=32;
    if(fault==BAD_MODEL)e->model="other";
    assert(G_CallSpawn(e)&&registered(e)&&!links&&!traces&&sets==1);
    level.spawning=qfalse;
    if(mode)++negative;
    if(mode==HIDDEN){
        level.time=5200;G_RunThink(e);
        assert(!links&&!traces&&e->flags&FL_NODRAW&&!e->r.contents);return;
    }
    if(mode==BAD_MODEL||mode==BAD_REG||mode==NAME_REG||mode==UNKNOWN_FLAG){rejected();return;}
    assert(!e->r.linked&&!e->r.contents&&e->nextthink==5200&&e->think==FinishSpawningItem&&e->s.modelindex2==1);
    assert(!strcmp(resource,models[k])&&gets>=2);
    bounds();token=valid(2);G_Cod1PathNodeWorldEnd(token);
    level.time=5199;G_RunThink(e);
    assert(e->nextthink==5200&&!links&&!traces);
    token=valid(2);G_Cod1PathNodeWorldEnd(token);
    if(mode==NAME_PENDING)alter();
    if(mode==BAD_CONFIG)resource[1]='?';
    if(mode==BAD_CLASS)e->classname=classes[0];
    if(mode==BAD_ITEM)e->item=bg_itemlist+1;
    if(mode==EARLY){e->nextthink=0;FinishSpawningItem(e);}
    else {level.time=5200;G_RunThink(e);}
    if(mode==REUSED_CONFIG||mode==REUSED_TRACE||mode==REUSED_LINK){
        assert(mutation&&!memcmp(&replacement,e,sizeof(replacement)));
        assert(links==(mode==REUSED_LINK));
        assert(!G_Cod1EntitySameAllocation(&ref));
        assert(G_Cod1EntityCapture(e,&ref));rejected();return;
    }
    if(mode&&mode!=NAME_AFTER&&mode!=REBORN){
        assert(links==(mode==BAD_LINK||mode==NAME_LINK));
        assert(!unlinks&&!prints&&traces==(mode==NAME_LINK||mode==BAD_LINK||mode==NAME_TRACE||(mode>=QUERY&&mode<=BAD_POSE)));
        rejected();return;
    }
    if(f==3){
        uint32_t flags=3;assert(!e->inuse&&!links&&unlinks==1&&traces==2&&prints==1);
        assert(!G_Cod1PathEntityRead(&ref,&flags)&&flags==3);
    }else{
        assert(e->inuse&&links==1&&e->r.linked&&e->r.linkcount==1&&!prints&&!unlinks);
        assert(e->r.contents==(CONTENTS_TRIGGER|CONTENTS_ITEM)&&e->s.eType==ET_ITEM&&!e->nextthink);
        assert(e->targetname==(t?target:NULL)&&(!t||!strcmp(e->targetname,names[t])));
        assert(!(e->flags&FL_NODRAW)&&traces==(flag?0:f==2?2:1));
        assert(!memcmp(e->s.pos.trBase,e->r.currentOrigin,12)&&!memcmp(e->s.apos.trBase,e->r.currentAngles,12));
        bounds();token=valid(4);
        if(mode==NAME_AFTER||mode==REBORN){
            if(mode==NAME_AFTER)alter();else reuse();
            assert(!G_Cod1PathNodeWorldCurrent(token));
            if(mode==NAME_AFTER){rejected();strcpy(target,names[t]);}
            assert(!G_Cod1PathNodeWorldCurrent(token));return;
        }
        G_Cod1PathNodeWorldEnd(token);
        assert(!G_Cod1PathNodeWorldCurrent(token));G_RunThink(e);
        token=valid(4);G_Cod1PathNodeWorldEnd(token);
    }
    printf("case %d %d %d %d %d %d %d %d %d %d %.9g %.9g %.9g %.9g %.9g %.9g\n",
        k+67,t,i,flag,f,traces,links,unlinks,prints,
        e->s.groundEntityNum==ENTITYNUM_NONE?2047:e->s.groundEntityNum==ENTITYNUM_WORLD?2046:e->s.groundEntityNum,
        e->r.currentOrigin[0],e->r.currentOrigin[1],e->r.currentOrigin[2],
        e->r.currentAngles[0],e->r.currentAngles[1],e->r.currentAngles[2]);
    ++total;
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);dllEntry(engine);
    for(int k=0;k<3;k++)for(int t=0;t<3;t++)for(int i=0;i<3;i++){
        sample(k,t,i,1,0,BASE);
        for(int f=0;f<7;f++)sample(k,t,i,0,f,BASE);
    }
    for(int x=1;x<BAD_COUNT;x++){
        printf("negative %d\n",x);
        sample(1,1,0,x==HIDDEN,0,x);
    }
    printf("PASS delayed=%d adversarial=%d\n",total,negative);
    return 0;
}
