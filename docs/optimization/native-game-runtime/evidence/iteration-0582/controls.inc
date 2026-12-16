/* Each view below is a real g_spawn.c BSP dispatch and constructor.
 * Engine services deliberately supply a replacement during two callbacks. */
void mapBirth(int k);
int placedRow(void);
int projected(void);
void mapRetire(void);
static int setup;
static GscEntityExecutionCertificate saved;
static void configRead(void){
    if(setup==16)cod1EntityGeneration[prop.slot]++;
    if(setup==17)world->spawnflags++;
}
static void linkService(gentity_t*ent){
    assert(ent==world);links++;
    if(setup!=15)ent->r.linked=qtrue;
    if(setup==18)cod1EntityGeneration[prop.slot]++;
    if(setup==19)ent->s.density=0;
}
static void constructProp(int k,int gen){
    setup=k;
    level.spawning=qtrue;level.num_entities=146;
    cod1EntityGeneration[145]=gen;
    memset(world,0,sizeof(*world));world->s.number=145;world->inuse=qtrue;
    memset(target,0,sizeof(*target));
    mapBirth(k);level.spawning=qfalse;setup=0;
}
static GscEntityExecutionCertificate certificate(int expected){
    char e[256]={0};GscEntityExecutionCertificate c={0};
    const GscThreadEntityAuthorityHost *host=G_Cod1ScriptThreadAuthorityHost();
    assert(host->resolve==ScriptThreadResolve);
    int ok=host->resolve(host->user,&prop,&c,e,sizeof(e));
    if(ok!=expected)printf("wanted=%d actual=%d row=%d reason=%s\n",expected,ok,placedRow(),e);
    assert(ok==expected);
    if(expected){
        assert(c.current==G_Cod1PlacedModelThreadCurrent&&!memcmp(&c.owner,&prop,sizeof(prop))&&c.serial==prop.generation);
        assert(c.current(&c.owner,c.serial));
    }else assert(!c.current&&!c.serial);
    return c;
}
static void controlCases(void){
    int acceptedCases=0,deniedCases=0;
    for(int k=0;k<20;k++){
        constructProp(k,3);
        int expected=!k||k==8||k==10||k==11;
        printf("constructor=%d lifetime=%d projection=%d\n",k,placedRow(),projected());
        if(!k||k==12)assert(projected()&&world->s.modelindex==1);
        else assert(!projected());
        if(k==8)assert(world->s.angles2[0]==2.5f);
        if(k==10)assert(!world->s.modelindex);
        if(k>=16&&k<=17)assert(!world->s.density&&!world->r.linked);
        if(k==16||k==18)assert(cod1EntityGeneration[prop.slot]==4);
        if(!expected)assert(placedRow()!=1);
        if(k==12||k==13||k==14||k==19){world->neverFree=world->r.bmodel=qfalse;world->use=NULL;world->s.density=COD1_SCRIPT_MODEL_NET_MARKER;}
        certificate(expected);acceptedCases+=expected;deniedCases+=!expected;
        assert(!ScriptModelThreadCurrent(&prop,3)&&!target->born&&!target->tree.key.lease);
    }
    for(int k=0;k<12;k++){
        constructProp(0,3);
        GscEntityExecutionCertificate c=certificate(1);
        gentity_t old=*world;
        switch(k){
        case 0:world->s.eType=ET_MOVER;break;
        case 1:world->r.bmodel=1;break;
        case 2:world->r.contents=1;break;
        case 3:world->classname="script_origin";break;
        case 4:world->classname=NULL;break;
        case 5:world->s.density++;break;
        case 6:world->neverFree=1;break;
        case 7:world->client=(void*)world;break;
        case 8:world->aiName="ai";break;
        case 9:world->r.svFlags|=SVF_CASTAI;break;
        case 10:world->aiCharacter=1;break;
        case 11:world->aiInactive=1;break;
        }
        assert(!c.current(&prop,3));*world=old;
        assert(!c.current(&prop,3)&&placedRow()==-1);certificate(0);
    }
    constructProp(0,3);
    GscEntityExecutionCertificate c=certificate(1);GscEntityRef stale=prop;
    stale.epoch++;assert(!c.current(&stale,3));stale=prop;stale.generation++;
    assert(!c.current(&stale,4)&&!c.current(&prop,4)&&!c.current(NULL,3));
    level.spawning=qtrue;assert(!c.current(&prop,3));level.spawning=qfalse;
    assert(c.current(&prop,3));level.restarted=1;assert(!c.current(&prop,3));level.restarted=0;
    assert(c.current(&prop,3));mapRetire();assert(!c.current(&prop,3));
    constructProp(1,3);
    assert(!placedRow());ScriptModelThreadBorn(&prop);
    assert(ScriptModelThreadCurrent(&prop,3)&&!G_Cod1PlacedModelThreadCurrent(&prop,3));
    GscEntityExecutionCertificate dynamic={0};
    assert(ScriptThreadResolve(NULL,&prop,&dynamic,NULL,0)&&dynamic.current==ScriptModelThreadCurrent);
    printf("birth accepted=%d refused=%d role=12 stale=4 dynamic=1\n",acceptedCases,deniedCases);
}
void exercise(const GscPlacedInitRun*t){
    static unsigned calls;
    assert(t->entry.task_serial&&t->entry.status==GSC_ENTITY_ENTRY_RETURNED);
    assert(installed==1&&lookCount==1);
    if(!calls++){
        for(unsigned i=1;i<=12;i++)sprintf(names[i],"xmodel/test_%02u",i);
        controlCases();
    }
    int k=variant==1?8:variant==2?10:variant==5?1:0;
    constructProp(k,3);saved=certificate(variant!=5);
}
int checkpoint(int after){
    const GscEntityControlHost *h=G_Cod1EntityControlHost();
    assert(h->setvisible==EntitySetVisible);
    int hidden=(world->flags&FL_NODRAW)!=0;
    assert(hidden==!!(world->s.eFlags&EF_NODRAW)&&!target->born&&!target->tree.key.lease);
    if(after==2){assert(hidden);level.time+=50;level.framenum++;return 1;}
    if(after){
        assert(hidden==(variant==3||variant==4));
        if(variant==3){GscEntityRef other=prop;other.generation=4;assert(saved.current(&other,4));}
        return 1;
    }
    assert(hidden&&saved.current(&prop,saved.serial));
    if(variant==1){
        char err[128]={0};
        assert(EntitySetModel(NULL,&prop,names[2],err,sizeof(err))&&world->s.modelindex==2);
        assert(!projected()&&saved.current(&prop,3));
    }
    if(variant==3){
        constructProp(0,4);
        GscEntityRef other={77,145,4};char err[256]={0};
        assert(!saved.current(&prop,3)&&saved.current(&other,4));
        assert(EntitySetVisible(NULL,&other,0,err,sizeof(err)));
    }
    if(variant==4){
        world->s.density++;assert(!saved.current(&prop,3));world->s.density--;
        assert(!saved.current(&prop,3));
    }
    level.time+=50;level.framenum++;
    return 1;
}
