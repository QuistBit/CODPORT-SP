/* V7 placement against GAME allocations, models, real mover/frame functions
 * and receipt code. Only engine services and prepared test records supplied. */
#include "g_spawn.c"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
void begin_map(void);
void dllEntry(int (QDECL *)(int,...));
enum {OK, CHANGE_DYNAMIC, CHANGE_NORMAL, DIRTY_HELPER, DIRTY_DOOR, REUSE_DYNAMIC, REUSE_DOOR, REUSE_NORMAL,
    REUSE_CHILD, NEW_ENTITY, LOST_ENTITY, MOVE_TIME, RESTART, RENAME, CHANGE_MODEL, CHANGE_FLAGS,
    CHANGE_LINK, CHANGE_ANGLE, CHANGE_OWNER, CHANGE_TYPE, CHANGE_CALLBACK, FAIL_FIRST, FAIL_NEXT,
    QUERY_DRIFT, WRONG_RECEIPT, CANCEL, RESET, FORCE_END, RESET_MAP, DIRTY_LAST, BAD_HULL,
    BAD_PASS, BAD_MASK, DRIFT_BEFORE, EARLY_STOP, BAD_LUMP, BAD_KEYS, BAD_NEIGHBORS, LIMIT };
static int fault,startCase,count,calls,enters,leaves;
static uint64_t world;
static gentity_t *d,*b,*c,*other,*child,*retired,saved;
static char model[32];
static GscEntityRef door,brush;
static void replace(gentity_t*p){
    GscEntityRef id;
    assert(!retired&&G_Cod1EntityCapture(p,&id));
    memset(p,0,sizeof(*p));G_InitGentity(p);p->r.contents=0x613;p->health=621;
    assert(!G_Cod1EntitySameAllocation(&id));retired=p;saved=*p;
}
static void link(gentity_t*p){
    int i;
    for(i=0;i<3;i++){
        p->r.absmin[i]=p->r.currentOrigin[i]+p->r.mins[i]-1;
        p->r.absmax[i]=p->r.currentOrigin[i]+p->r.maxs[i]+1;
    }
    p->r.linked=qtrue;p->r.linkcount++;p->s.solid=p->r.bmodel?SOLID_BMODEL:0;
}
static void vec(const float*x){printf(" %.9g %.9g %.9g",x[0],x[1],x[2]);}
static void current(int placing){
    uint32_t v=1;
    assert((!!cod1PlacementReceipt)==placing&&cod1PathWorldPhase==(placing?C1_NODE_PLACING:0));
    assert(d->r.contents==(placing?0:-1)&&b->r.contents==(placing?0:1)&&c->r.contents==1&&other->r.contents==1);
    assert(g_entities[149].r.contents==0x17&&!g_entities[149].inuse&&child->r.contents==0x1c0000);
    assert(G_Cod1PathEntityRead(&door,&v)&&v==0x1000&&G_Cod1PathDoorTouchCurrent(child));
    assert(G_Cod1PathEntityRead(&brush,&v)&&v==0x3000);
    assert(!!G_Cod1PathSpawnWorldReady()==!placing);
}
static int service(cod1SpatialTraceQuery_t*q,trace_t*out){
    cod1SpatialTraceQuery_t input=*q;
    int i=(int)q->start[0]-100,tall=(q->maxs[2]==72),why=(startCase+i)%5,hit=0;
    uint64_t fresh=0;trace_t unused;uint32_t flag=0;float z=10.0f+i;
    assert(i>=0&&i<count&&cod1SpawnTraceBusy&&world&&world==cod1PlacementReceipt);
    assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
    assert(q->contentsMask==0x00820011u&&q->passEntity[0]==ENTITYNUM_NONE&&q->passEntity[1]==ENTITYNUM_NONE);
    assert(!calls||fault!=FAIL_FIRST);calls++;current(1);
    assert(!G_Cod1PathWorldBegin(&fresh)&&!fresh&&!G_Cod1PathNodeWorldBegin(&fresh)&&!fresh);
    assert(!Cod1PlacementFence(world,0)&&!Cod1NodeWorldCapture(&fresh,1)&&!fresh);
    assert(!G_Cod1PathNodePlaceTrace(&input,&unused)&&!Cod1PlacementTrace(world,&input,&unused));
    assert(!G_Cod1PathSight(&brush,q->start,q->end,&hit));
    assert(G_Cod1PathNodeWorldCurrent(world)&&G_Cod1ContactFlags(&door,&flag)&&!flag);
    if(!fault){
        printf("trace %d",i);vec(q->start);vec(q->mins);vec(q->maxs);vec(q->end);
        printf(" %u %u %u %u %u %u\n",(unsigned)d->r.contents,(unsigned)b->r.contents,
            (unsigned)c->r.contents,(unsigned)other->r.contents,(unsigned)g_entities[149].r.contents,(unsigned)child->r.contents);
    }
    memset(out,0,sizeof(*out));
    out->fraction=(!tall&&why==1)?1.0f:.5f;
    VectorSet(out->endpos,q->start[0],q->start[1],tall?z-7:z-8);
    out->allsolid=(tall&&why==4)||(!tall&&why==2);out->startsolid=!tall&&why==3;
    if(fault==FAIL_NEXT&&calls==2)return -1;
    if(fault==DIRTY_LAST&&i==count-1){d->r.contents=8;return COD1_SPATIAL_OK;}
    if(calls!=1)return COD1_SPATIAL_OK;
    switch(fault){
    case CHANGE_DYNAMIC:b->r.contents=7;break;
    case CHANGE_NORMAL:c->r.contents=9;break;
    case DIRTY_HELPER:child->r.contents=8;break;
    case DIRTY_DOOR:d->r.contents=9;break;
    case REUSE_DYNAMIC:replace(b);break;
    case REUSE_DOOR:replace(d);break;
    case REUSE_NORMAL:replace(c);break;
    case REUSE_CHILD:replace(child);break;
    case NEW_ENTITY:G_InitGentity(g_entities+149);g_entities[149].r.contents=13;break;
    case LOST_ENTITY:c->inuse=qfalse;break;
    case MOVE_TIME:level.time++;break;
    case RESTART:level.restarted=qtrue;break;
    case RENAME:b->classname="other";break;
    case CHANGE_MODEL:model[1]='9';break;
    case CHANGE_FLAGS:b->spawnflags=0;break;
    case CHANGE_LINK:c->r.linkcount++;break;
    case CHANGE_ANGLE:d->r.currentAngles[0]+=1;break;
    case CHANGE_OWNER:child->parent=b;break;
    case CHANGE_TYPE:b->s.eType=ET_GENERAL;break;
    case CHANGE_CALLBACK:d->use=NULL;break;
    case FAIL_FIRST:return -1;
    case QUERY_DRIFT:q->end[1]+=1;break;
    case WRONG_RECEIPT:assert(!Cod1PlacementFence(world+1,0));return -1;
    case CANCEL:
        c->r.linkcount++;
        assert(!G_Cod1PathNodeWorldCurrent(world));c->r.linkcount--;
        assert(!G_Cod1PathNodeWorldCurrent(world));break;
    case RESET:Cod1PathEntitiesReset();break;
    case FORCE_END:G_Cod1PathNodeWorldEnd(world);break;
    case RESET_MAP:
        begin_map();G_InitGentity(d);d->r.contents=71;saved=*d;retired=d;break;
    }
    return COD1_SPATIAL_OK;
}
static int QDECL engine(int op,...){
    int rc=0;gentity_t*p;va_list ap;va_start(ap,op);
    switch(op){
    case G_CVAR_VARIABLE_INTEGER_VALUE:{
        const char*key=va_arg(ap,const char*);
        if(!strcmp(key,"g_cod1GscTest"))rc=1;
        else if(!strcmp(key,"g_cod1GscEntityTest"))rc=43;
        else if(!strcmp(key,"savegame_loading")||!strcmp(key,"g_cod1OptNavProfile"))rc=0;
        else{fprintf(stderr,"unexpected cvar %s\n",key);abort();}break;}
    case G_MILLISECONDS:rc=31337;break;
    case G_SET_BRUSH_MODEL:{
        const char*k;
        p=va_arg(ap,gentity_t*);k=va_arg(ap,const char*);
        assert(p->model==k&&*k=='*');p->s.modelindex=atoi(k+1);p->r.bmodel=qtrue;p->r.contents=-1;
        VectorSet(p->r.mins,-20,-2,-60);VectorSet(p->r.maxs,20,2,60);link(p);break;}
    case G_LINKENTITY:link(va_arg(ap,gentity_t*));break;
    case G_COD1_SPATIAL_CAPSULE_TRACE:{
        cod1SpatialTraceQuery_t*q=va_arg(ap,cod1SpatialTraceQuery_t*);
        rc=service(q,va_arg(ap,trace_t*));break;}
    case G_PRINT:assert(strstr(va_arg(ap,const char*),"R86"));break;
    case G_ERROR:fprintf(stderr,"GAME %s\n",va_arg(ap,const char*));abort();
    default:fprintf(stderr,"unexpected engine op %d fault %d\n",op,fault);abort();
    }
    va_end(ap);return rc;
}
static void spawn(gentity_t*p,char*name,char*key,int flags){
    G_InitGentity(p);Cod1PathEntityMapBirth(p);
    p->classname=name;p->model=key;p->spawnflags=flags;
    level.numSpawnVars=2;level.spawnVars[0][0]="classname";level.spawnVars[0][1]=name;
    level.spawnVars[1][0]="model";level.spawnVars[1][1]=key;
    assert(G_CallSpawn(p));
}
static int fence(void*ctx,int enter){
    int accepted;uint64_t token=*(const uint64_t*)ctx;
    assert(token==world);
    if(enter){assert(!enters++);current(0);}
    else assert(!leaves++);
    accepted=Cod1PlacementFence(token,enter);
    if(accepted){
        current(enter);
        if(enter)assert(!Cod1PlacementFence(token,1));
        else assert(!Cod1PlacementFence(token,0));
    }
    return accepted;
}
static int trace(void*ctx,const float*a,const float*lo,const float*hi,const float*z,unsigned pass,unsigned mask,C1DPPlaceTrace*out){
    float mins[3];uint64_t token=*(const uint64_t*)ctx;
    assert(token==world);VectorCopy(lo,mins);
    if(fault==BAD_HULL)mins[0]=-17;
    if(fault==BAD_PASS)pass=1;
    if(fault==BAD_MASK)mask=3;
    if(fault==EARLY_STOP)return 0;
    return Cod1NodePlaceTraceWithWorld(token,a,mins,hi,z,pass,mask,out);
}
static void exercise(int n,int start,int which){
    unsigned char lump[14]={7},records[348]={0},old[348];
    int i;uint64_t temp=0;C1DPGraphFailure failed;C1DPGraphCandidate*g;
    calls=enters=leaves=0;world=0;fault=which;count=n;startCase=start;retired=NULL;
    if(!fault)printf("case %d %d\n",n,start);
    begin_map();g_cod1MapEntities=qtrue;level.num_entities=150;G_Cod1RngOwnerBegin(0);assert(G_Cod1RngOwnerReady());
    d=g_entities+144;b=d+1;c=d+2;other=d+3;child=g_entities+MAX_CLIENTS;strcpy(model,"*29");
    spawn(d,"func_door_rotating","*28",0);spawn(b,"script_brushmodel",model,1);
    spawn(c,"script_brushmodel","*30",0);spawn(other,"script_brushmodel","*31",0);
    g_entities[149].r.contents=0x17;
    level.spawning=qfalse;level.time=5100;G_RunMover(d);level.time=5200;G_RunMover(d);
    assert(G_Cod1EntityCapture(d,&door)&&G_Cod1EntityCapture(b,&brush)&&child->parent==d);
    current(0);assert(!G_Cod1PathNodeWorldBegin(&temp)&&!temp);
    assert(!Cod1NodeWorldCapture(&cod1NodeWorldSerial,1)&&!Cod1NodeWorldCapture((uint64_t*)d,1));
    if(fault==DRIFT_BEFORE){
        b->spawnflags=0;assert(!Cod1NodeWorldCapture(&temp,1)&&!temp&&!cod1PathWorldPhase);
        b->spawnflags=1;current(0);return;
    }
    assert(Cod1NodeWorldCapture(&world,1)&&world&&G_Cod1PathNodeWorldCurrent(world));
    assert(!Cod1PlacementFence(world+1,1)&&!Cod1PlacementFence(world,0));
    C1NS_Put16(lump+4,n);
    for(i=0;i<n;i++){
        unsigned char*r=records+116*i;float xyz[3]={100.0f+i,20.0f-i,10.0f+i};
        if(fault==BAD_NEIGHBORS){xyz[0]=100;xyz[1]=20;}
        r[0x24]=(unsigned char)(i+1);C1NS_Put16(r+0x28,i);memcpy(r+0x38,xyz,12);
    }
    if(fault==BAD_LUMP)lump[0]=6;
    if(fault==BAD_KEYS)records[0x50]=1;
    memcpy(old,records,sizeof(records));
    g=C1DP_GraphLoadV7Scoped(records,(size_t)n*116,n,lump,n==1?8:14,trace,&world,&failed,fence);
    assert(!memcmp(old,records,sizeof(old))&&!cod1PathWorldPhase&&!cod1PlacementReceipt);
    assert(!cod1SpawnTraceBusy&&enters==leaves);
    if(fault==BAD_LUMP||fault==BAD_KEYS)assert(!enters&&!calls);
    else assert(enters==1);
    if(fault==BAD_NEIGHBORS)assert(failed.stage==10&&failed.startup.duplicate);
    if(fault==FAIL_NEXT)assert(calls==2);
    if(fault==DIRTY_LAST)assert(calls==4);
    if(fault==EARLY_STOP||fault==BAD_MASK||fault==BAD_PASS||fault==BAD_HULL)assert(!calls);
    if(fault)assert(!g);
    else{
        assert(g&&g->count==(unsigned)n&&!g->ownerCount&&g->visibility);
        assert(G_Cod1PathNodeWorldCurrent(world));current(0);
        for(i=0;i<n;i++){
            int phys=C1NS_Get16(g->authoredToPhysical+2*i);
            assert(phys>=0&&phys<n);
            printf("node %d %u",i,g->physical[phys].type);vec(g->physical[phys].origin);puts("");
        }
        printf("done %d %d %d\n",calls,enters,leaves);
    }
    C1DP_GraphDestroy(g);
    G_Cod1PathNodeWorldEnd(world);assert(!G_Cod1PathNodeWorldCurrent(world)&&!cod1NodeWorldReceipt);
    if(retired)assert(!memcmp(retired,&saved,sizeof(saved)));
    if(fault==RESET_MAP)return;
    if(retired!=d)assert(d->r.contents==-1);
    if(retired!=b)assert(b->r.contents==1);
    if(retired!=c)assert(c->r.contents==1);
    if(retired!=child)assert(child->r.contents==0x1c0000);
    assert(other->r.contents==1&&g_entities[149].r.contents==(fault==NEW_ENTITY?13:0x17));
}
int main(void){
    int i;setvbuf(stdout,NULL,_IONBF,0);dllEntry(engine);
    for(i=0;i<5;i++)exercise(1,i,0);
    for(i=0;i<5;i++)exercise(3,i,0);
    for(i=1;i<LIMIT;i++){printf("guard %d\n",i);exercise(3,0,i);}
    printf("PASS registered=10 guard=%d\n",LIMIT-1);return 0;
}
