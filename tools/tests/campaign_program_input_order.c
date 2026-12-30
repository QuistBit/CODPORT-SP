/* This translation unit contains the old Cvar fixture and active code. */
#include "engine-base.inc"
typedef struct {
    cvarReadBucket_t buckets[256];
    cvarReadHash_t keys[16];
} C1TestCache;
static C1TestCache initial,reference;
static cvar_t *reserved,*developer,*save,*mapControl,*randomControl,*treeControl;
static char *heldName,*heldMap;
static const char *aliasName="developer_script";
static int collision(const char *const *names){
    int i;
    for(i=1;i<5;i++)if(Cvar_ProgramBucket(names[i])==Cvar_ProgramBucket(names[0]))return 1;
    return 0;
}
static void capture(C1TestCache *copy){
    memcpy(copy->buckets,cvarReadLookups,sizeof(copy->buckets));
    memcpy(copy->keys,cvarReadHashes,sizeof(copy->keys));
}
void CacheBegin(int wrap){
    assert(!cvarOpenProgramOrder);
    memset(cvarReadLookups,0,sizeof(cvarReadLookups));memset(cvarReadHashes,0,sizeof(cvarReadHashes));
    if(wrap)for(int i=0;i<256;i++)cvarReadLookups[i].next=~0u-2;
    capture(&initial);
}
void CacheSave(void){
    assert(!cvarOpenProgramOrder);
    capture(&reference);
    memcpy(cvarReadLookups,initial.buckets,sizeof(cvarReadLookups));
    memcpy(cvarReadHashes,initial.keys,sizeof(cvarReadHashes));
}
void CacheCheck(void){
    assert(!cvarOpenProgramOrder);
    assert(!memcmp(reference.buckets,cvarReadLookups,sizeof(cvarReadLookups)));
    assert(!memcmp(reference.keys,cvarReadHashes,sizeof(cvarReadHashes)));
}
void InstallControls(int present){
    Cvar_Restart_f();
    reserved=Cvar_Get("r_ext_NV_fog_dist","17",CVAR_USER_CREATED);
    heldName=reserved->name;
    assert(generateHashValue(aliasName)==generateHashValue(heldName));
    developer=present?Cvar_Get(present==2?"DEVELOPER_SCRIPT":"developer_script","1",CVAR_USER_CREATED):NULL;
    save=Cvar_Get("savegame_loading","0",CVAR_USER_CREATED);
    mapControl=Cvar_Get("mapname","pathfinder",CVAR_USER_CREATED);
    randomControl=Cvar_Get("g_cod1GscFloat32RandomFloat","1",CVAR_USER_CREATED);
    treeControl=Cvar_Get("g_cod1GscDeclarationTrees","1",CVAR_USER_CREATED);
    heldMap=Cvar_VariableString("mapname");
    assert(heldMap==mapControl->string);
}
void EngineWriter(int mode){
    assert(!cvarOpenProgramOrder);
    switch(mode){
    case 0:break;
    case 1:heldMap[0]='P';break;
    case 2:heldMap[0]='p';break;
    case 3:save->integer=66;break;
    case 4:save->integer=0;break;
    case 5:reserved->name=(char*)aliasName;break;
    case 6:reserved->name=heldName;break;
    case 7:developer->integer=123;break;
    case 8:developer->integer=1;break;
    case 9:Cvar_Set("g_cod1GscDeclarationTrees","0");break;
    case 10:Cvar_Set("g_cod1GscDeclarationTrees","1");break;
    case 11:Cvar_Get("developer_script","1",CVAR_USER_CREATED);break;
    case 12:Cvar_Restart_f();break;
    case 13:randomControl->flags|=CVAR_LATCH;Cvar_Set2("g_cod1GscFloat32RandomFloat","0",qfalse);break;
    case 14:Cvar_Get("g_cod1GscFloat32RandomFloat","1",CVAR_USER_CREATED);break;
    default:assert(0);
    }
}
int ColdShape(int present){
    const char *const *keys;
    assert(Cvar_Cod1ProgramControlRead(present?"1":"","0","pathfinder","1","1",NULL,&keys,NULL));
    return collision(keys);
}
int CheckOrder(void){
    const char *const *keys;
    cod1ProgramInput_t out,saved;
    unsigned order;
    int checks=0;
    InstallControls(0);CacheBegin(1);
    memset(&out,0xbe,sizeof(out));saved=out;
    assert(Cvar_Cod1ProgramInput("","0","pathfinder","1","1",&out,sizeof(out)-1)==-1);
    assert(Cvar_Cod1ProgramInput("","0","pathfinder","1","1",NULL,sizeof(out))==-1);
    assert(!Cvar_Cod1ProgramInput("missing","0","pathfinder","1","1",&out,sizeof(out)));
    assert(!memcmp(&out,&saved,sizeof(out)));checks+=3;
    assert(Cvar_Cod1ProgramControlRead("","0","pathfinder","1","1",NULL,&keys,NULL));
    for(int k=0;k<8;k++){
        int reply=Cvar_Cod1ProgramInput("","0","pathfinder","1","1",&out,sizeof(out));
        if(reply==C1PI_SINGLE){assert(!out.order);continue;}
        assert(reply==C1PI_READ && out.order);
        assert(!Cvar_Cod1ProgramAccount(out.order+1,19));
        assert(!Cvar_Cod1ProgramAccount(0,19));
        if(k==0){
            (void)Cvar_VariableIntegerValue("slippage");
            assert(!Cvar_Cod1ProgramAccount(out.order,3));
        }else if(k==1){
            Cvar_Set("savegame_loading","0");
            assert(!Cvar_Cod1ProgramAccount(out.order,2));
        }else{
            assert(Cvar_Cod1ProgramAccount(out.order,k));
            assert(!Cvar_Cod1ProgramAccount(out.order,k));
        }
        checks+=3;
    }
    /* Every uncertain replacement order must be a single, complete read.
     * Construct all possible collision and non-canonical spelling shapes
     * independent of the addresses chosen by the executable linker. */
    {
        static char spelling[80000];
        const char *artificial[5]={0};
        unsigned cursor=0;
        cvar_t *selected[5];
        for(int i=0;i<5;i++){
            int n=0;
            while(cursor<sizeof(spelling)-128 && Cvar_ProgramBucket(spelling+cursor)!=
                  (i==1?4u:(unsigned)i+4))++cursor;
            assert(cursor<sizeof(spelling)-128);
            strcpy(spelling+cursor,keys[i]);artificial[i]=spelling+cursor;cursor+=128;
        }
        for(int i=0;i<4;i++)assert(Cvar_Cod1ProgramControlRead("","0","pathfinder","1","1",NULL,NULL,NULL));
        for(int n=0;n<3;n++)for(int i=0;i<5;i++)selected[i]=Cvar_QueryRecord(artificial[i],1);
        order=0;
        assert(Cvar_ProgramInputOrder(artificial,selected,&order)==C1PI_SINGLE&&!order);
        ++checks;
        /* Two earlier lookups, an intervening replacement, then the
         * original spelling restored. The first lookup in this group
         * consumes way 0. The second evicts it. The next group would
         * read way 1 instead, without a setter between these groups. */
        for(int variant=0;variant<2;variant++){
            const char *filler[2];
            int integer=0;
            char *kept,*value;
            InstallControls(1);
            CacheBegin(0);
            kept=developer->name;
            value=reserved->string;
            if(variant)reserved->string=developer->string;
            reserved->name=(char*)aliasName;
            developer->name=heldName;
            assert(Cvar_QueryRecord(artificial[0],1)==reserved);
            developer->name=kept;
            reserved->name=heldName;
            assert(Cvar_QueryRecord(artificial[0],1)==developer);
            reserved->name=(char*)aliasName;
            for(int i=0;i<2;++i){
                while(cursor<sizeof(spelling)-128 && Cvar_ProgramBucket(spelling+cursor)!=4u)++cursor;
                assert(cursor<sizeof(spelling)-128);
                strcpy(spelling+cursor,"unregistered_name");
                filler[i]=spelling+cursor;cursor+=128;
                assert(!Cvar_QueryRecord(filler[i],1));
            }
            assert(cvarReadLookups[4].next==4);
            assert(Cvar_ProgramTextMatches(artificial[0],variant?"1":"17",MAX_CVAR_VALUE_STRING,&integer,selected));
            assert(integer==17&&selected[0]==reserved);
            for(int i=1;i<5;i++)selected[i]=Cvar_QueryRecord(artificial[i],1);
            order=0;
            assert(Cvar_ProgramInputOrder(artificial,selected,&order)==C1PI_SINGLE&&!order);
            assert(Cvar_ProgramTextMatches(artificial[0],"1",MAX_CVAR_VALUE_STRING,&integer,selected));
            assert(integer==1&&selected[0]==developer);
            assert(Cvar_ProgramInputOrder(artificial,selected,&order)==C1PI_READ&&!order);
            reserved->name=heldName;
            reserved->string=value;
            checks+=5;
        }
    }
    return checks;
}
