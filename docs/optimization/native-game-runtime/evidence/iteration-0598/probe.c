/* Real GAME owner, field namespace, allocation lifecycle, VM and queries.
 * The world inputs and map cvars are controlled. No live engine or clock. */
#include "gsc_host/g_cod1_entity_host.c"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
#include <fcntl.h>
#include <io.h>
extern void dllEntry(int (QDECL *)(int,...));
extern GscEntityFieldHost campaign(void);
extern void select_world(void);
static GscEntityFieldHost fields;
static char error[1024];
static int direct,queries,rejects,contexts,output,saved,old;
static char code[8192];
static int QDECL engine(int op,...) {
    va_list ap;
    int result=0;
    va_start(ap,op);
    if(op==G_CVAR_VARIABLE_INTEGER_VALUE) {
        const char *name=va_arg(ap,const char*);
        if(!strcmp(name,"g_cod1GscEntityTest"))result=43;
        else if(!strcmp(name,"g_cod1GscTest")||!strcmp(name,"g_cod1GscNativeThreads"))result=1;
        else if(strcmp(name,"savegame_loading")){fprintf(stderr,"unexpected cvar %s\n",name);abort();}
    } else {
        if(op==G_ERROR||op==G_PRINT)fprintf(stderr,"unexpected print %s\n",va_arg(ap,const char*));
        fprintf(stderr,"unexpected trap %d\n",op);
        abort();
    }
    va_end(ap);
    return result;
}
static GscEntityRef birth(int index,const char *classname,const char *name,const char *target) {
    gentity_t *e=&g_entities[index];
    GscEntityRef ref;
    if(index>=level.num_entities)level.num_entities=index+1;
    e->s.number=index;
    e->inuse=qtrue;
    G_Cod1EntityBorn(e);
    e->classname=(char*)classname;
    e->targetname=(char*)name;
    e->target=(char*)target;
    assert(G_Cod1EntityCapture(e,&ref));
    return ref;
}
static void start(void) {
    dllEntry(engine);
    select_world();
    g_gametype.integer=GT_SINGLE_PLAYER;
    memset(g_entities,0,sizeof(*g_entities)*MAX_GENTITIES);
    memset(&level,0,sizeof(level));
    level.maxclients=1;
    level.clients=g_clients;
    level.gentities=g_entities;
    level.num_entities=MAX_CLIENTS;
    level.time=5000;
    level.previousTime=4950;
    level.framenum=100;
    G_Cod1EntityMapBegin();
    G_Cod1EntityMapReady();
    assert(cod1EntityReady);
    fields=campaign();
    contexts++;
}
static void stop(void) {
    assert(level.time==5000&&level.previousTime==4950&&level.framenum==100);
    G_Cod1EntityMapEnd();
    assert(!cod1EntityActive);
}
static int fog(void *u,const GscFogEvent *e){abort();}
static int inspect(int ok,const char *label){
    if(!ok){fprintf(stderr,"failed %s %s\n",label,error);abort();}
    return ok;
}
static GscRuntime *runtime(const char *text,int stack,int host,GscProgram **program){
    GscProgram *p=gsc_program_create_with_structs();
    GscRuntime *r;
    assert(p);
    error[0]=0;
    inspect(gsc_module_compile(p,"maps/field",text,error,sizeof(error)),"compile");
    inspect(gsc_program_link_with_structs(p,"maps/field",error,sizeof(error)),"link");
    r=gsc_runtime_new_with_structs(p,fog,NULL,G_Cod1EntityHost(),G_Cod1ActorConstructorAccessHost(),
        G_Cod1EntityControlHost(),G_Cod1EntityCollectionHost(),
        NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
        NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
        error,sizeof(error));
    inspect(r!=NULL,"runtime");
    if(host)inspect(gsc_runtime_select_entity_fields(r,&fields),"fields");
    if(stack)inspect(gsc_runtime_select_stack_vm(r,error,sizeof(error)),"stack");
    *program=p;
    return r;
}
static int lookup(const char *field,const char *name,int slot){
    GscEntityRef value,list[10];
    size_t count=100;
    int found=-1;
    error[0]=0;
    inspect(EntityLookup(NULL,name,field,&value,&found,error,sizeof(error)),"getent");
    assert(found==(slot!=0));
    if(found)assert(value.slot==slot&&EntityValidate(NULL,&value));
    inspect(EntityLookupArray(NULL,name,field,list,10,&count,error,sizeof(error)),"getentarray");
    assert(count==found);
    if(found)assert(ActorRefEqual(&value,&list[0]));
    queries+=2;
    return found;
}
static void test_vm(int stack,int host,int variant) {
    int woken=-1,ok;
    GscProgram *program=NULL;
    GscRuntime *r;
    GscEntityRef gate,trigger;
    const char *snippet=code;
    start();
    gate=birth(94,"trigger_once","gate","wired");
    trigger=birth(103,"trigger_multiple","wired","crowd");
    birth(113,"script_origin","crowd",NULL);
    birth(114,"script_origin","crowd",NULL);
    if(!host)snippet="main(){ e=getent(\"gate\",\"targetname\"); e.target=\"null\"; }";
    if(variant==1)snippet="main(){ e=getent(\"gate\",\"targetname\"); e.target[0]=3; }";
    if(variant==2)snippet="main(){ e=getent(\"gate\",\"targetname\"); e.TARGETNAME=23; e.TaRgEt=(1.25,-2,3); }";
    if(variant==3)snippet="main(){ e=getent(\"gate\",\"targetname\"); e.target=[ ]; }";
    if(variant==4)snippet="main(){ e=getent(\"gate\",\"targetname\"); level.target=\"levelValue\"; st=spawnstruct(); st.target=\"objectValue\"; e.targetname=level.target; e.target=st.target; }";
    r=runtime(snippet,stack,host,&program);
    ok=gsc_start(r);
    const char *why=gsc_runtime_error(r);
    printf("vm stack=%d host=%d case=%d ok=%d active=%d reason=%s\n",stack,host,variant,ok,gsc_active_threads(r),why?why:"");
    if(!host||old){
        assert(!ok&&why&&(!host||strstr(why,"2519"))&&strstr(why,"read-only"));
        assert(!strcmp(g_entities[103].target,"crowd")&&!strcmp(g_entities[94].target,"wired"));
        saved++;
    }else if(!variant){
        assert(ok&&gsc_active_threads(r)==1);
        assert(!strcmp(g_entities[103].target,"null")&&!strcmp(g_entities[103].targetname,"wired"));
        lookup("target","crowd",0);
        lookup("target","null",103);
        assert(gsc_notify_entity(r,&trigger,"trigger",&woken)&&!woken);
        assert(gsc_advance(r,50)&&gsc_active_threads(r)==1&&!strcmp(g_entities[94].targetname,"gate"));
        assert(gsc_notify_entity(r,&gate,"trigger",&woken)&&woken==1);
        assert(gsc_advance(r,100)&&gsc_active_threads(r)==0&&!strcmp(g_entities[94].targetname,"awake"));
        assert(gsc_notify_entity(r,&gate,"trigger",&woken)&&!woken);
        lookup("targetname","awake",94);
        lookup("targetname","gate",0);
        output++;
    }else if(variant==1||variant==3){
        assert(!ok&&why&&*why);
        assert(!strcmp(g_entities[94].target,"wired")&&!strcmp(g_entities[94].targetname,"gate"));
        rejects++;
    }else{
        assert(ok&&!gsc_active_threads(r));
        lookup("targetname",variant==2?"23":"levelValue",94);
        lookup("target",variant==2?"(1.25, -2.00, 3.00)":"objectValue",94);
    }
    gsc_runtime_free(r);
    gsc_program_free(program);
    stop();
}
static void verify_read(const GscEntityRef *q,const char *field,const char *expected){
    GscStringCastValue value;
    GscEntityRef kept=*q;
    char buffer[128]={0};
    int found=-1;
    error[0]=0;
    assert(fields.classify(fields.user,q,field,error,sizeof(error))==GSC_ENTITY_FIELD_VALUE);
    memset(&value,0xa5,sizeof(value));
    assert(fields.read(fields.user,q,field,&value,error,sizeof(error)));
    assert(value.type==(expected?1:0)&&(!expected||!strcmp(value.string,expected)));
    assert(!error[0]&&ActorRefEqual(&kept,q));
    assert(EntityGetString(NULL,q,field,buffer,sizeof(buffer),&found,error,sizeof(error)));
    assert(found==(expected!=NULL)&&!strcmp(buffer,expected?expected:""));
}
static void write_one(const GscEntityRef *q,const char *field,const GscStringCastValue *v,const char *expected){
    GscStringCastValue kept=*v;
    GscEntityRef backup=*q;
    gentity_t oldEntity=g_entities[q->slot];
    cod1EntityNativeStaticRecord_t oldRecord=cod1EntityNativeStatic[q->slot];
    int ok;
    error[0]=0;
    ok=fields.write(fields.user,q,field,v,error,sizeof(error));
    assert(!memcmp(&kept,v,sizeof(kept))&&ActorRefEqual(q,&backup));
    if(!expected){
        assert(!ok&&!memcmp(&g_entities[q->slot],&oldEntity,sizeof(oldEntity)));
        assert(!memcmp(&cod1EntityNativeStatic[q->slot],&oldRecord,sizeof(oldRecord)));
        ++rejects;
        return;
    }
    if(!ok||error[0]){fprintf(stderr,"unexpected refusal %s %s\n",field,error);abort();}
    cod1EntityNativeStaticRecord_t *row=NativeStaticFind(q);
    assert(row&&row->everChanged);
    oldRecord.owner=*q;oldRecord.stored.entity=*q;oldRecord.everChanged=1;
    if(!strcmp(field,"target")){
        oldEntity.target=row->stored.target.text;
        assert(NativeStaticTextCapture(expected,&oldRecord.stored.target));
    }else{
        assert(!strcmp(field,"targetname"));
        oldEntity.targetname=row->stored.targetname.text;
        assert(NativeStaticTextCapture(expected,&oldRecord.stored.targetname));
    }
    assert(!memcmp(&oldRecord,row,sizeof(oldRecord)));
    assert(!memcmp(&g_entities[q->slot],&oldEntity,sizeof(oldEntity)));
    verify_read(q,field,expected);
    ++direct;
}
static void replay(void){
    static const char *names[]={"target","targetname"};
    static const char *sequence[]={"spawn_A","null","null","","NULL","SpAwN_A","spawn_B"};
    static const char *typed[]={"3","-37","1.25","(1.25, -2.00, 3.00)"};
    const char *present[2]={NULL,NULL};
    int before=queries,first=direct;
    GscEntityRef ref=birth(107,"trigger_multiple",NULL,NULL);
    verify_read(&ref,names[0],NULL);
    verify_read(&ref,names[1],NULL);
    for(int round=0;round<4;++round){
        int which=1-(round&1),peer=1-which;
        for(int i=0;i<7;++i){
            const char *s=sequence[i];
            const char *look[]={present[which]?present[which]:"missing",s,"null","","NULL","spawn_A"};
            GscStringCastValue value={0};
            value.type=1;
            strcpy(value.string,s);
            write_one(&ref,names[which],&value,s);
            memset(&value,0x55,sizeof(value));
            present[which]=s;
            verify_read(&ref,names[which],s);
            verify_read(&ref,names[peer],present[peer]);
            for(int j=0;j<6;++j){
                int k=0;
                for(;k<j;++k)if(!strcmp(look[j],look[k]))break;
                if(k==j)lookup(names[which],look[j],!strcmp(look[j],s)?107:0);
            }
            lookup(names[peer],s,present[peer]&&!strcmp(present[peer],s)?107:0);
        }
    }
    for(int which=0;which<2;which++){
        GscStringCastValue value={0};
        for(int n=0;n<4;++n){
            value.type=n==3?3:n==2?4:5;
            value.integer=n?-37:3;
            value.number=1.25f;
            value.vector[0]=1.25f;value.vector[1]=-2;value.vector[2]=3;
            write_one(&ref,names[which],&value,typed[n]);
            lookup(names[which],typed[n],107);
        }
        for(int kind=0;kind<=2;kind+=2){
            value.type=kind;
            strcpy(value.string,"localized");
            write_one(&ref,names[which],&value,NULL);
            assert(strstr(error,"cannot cast"));
        }
    }
    assert(queries-before==328&&direct-first==36);
    printf("matched strings=28 conversions=8 queries=328 unsupported=4\n");
}
static void test_direct(void) {
    GscEntityRef q,sibling,prior;
    GscStringCastValue value={0},found;
    cod1EntityNativeStaticExtras_t extras={0};
    cod1EntityNativeStaticSnapshot_t snap={0};
    char txt[128]={0};
    start();
    replay();
    q=birth(151,"script_origin","shared","shared");
    sibling=birth(152,"trigger_multiple","shared","shared");
    assert(fields.classify(fields.user,&q,"target2",error,sizeof(error))==GSC_ENTITY_FIELD_DYNAMIC);
    assert(fields.classify(fields.user,&q,"classname",error,sizeof(error))==GSC_ENTITY_FIELD_VALUE);
    extras.modelByteAuthoritative=1;extras.modelByte=7;extras.maxhealth=13;
    assert(NativeStaticTextCapture("preserve",&extras.scriptNoteworthy));
    assert(NativeStaticTextCapture("also_keep",&extras.exportName));
    assert(G_Cod1EntityPublishNativeStaticExtras(&q,&extras,error,sizeof(error)));
    value.type=1;
    strcpy(value.string,"renamed");
    write_one(&q,"targetname",&value,"renamed");
    verify_read(&q,"target","shared");
    verify_read(&sibling,"targetname","shared");
    lookup("targetname","shared",152);
    lookup("targetname","renamed",151);
    memset(txt,'x',sizeof(txt)-1);
    strcpy(value.string,txt);
    write_one(&q,"target",&value,txt);
    lookup("target",txt,151);
    assert(G_Cod1EntityCaptureNativeStaticSource(&q,&snap,error,sizeof(error)));
    assert(snap.modelByte==7&&snap.maxhealth==13&&!strcmp(snap.exportName.text,"also_keep")&&
           !strcmp(snap.scriptNoteworthy.text,"preserve")&&!strcmp(snap.target.text,txt)&&
           !strcmp(snap.targetname.text,"renamed"));
    value.string[127]='x';
    write_one(&q,"target",&value,NULL);
    value.string[127]=0;
    for(int k=0;k<2;k++){
        value.type=k?9:7;
        write_one(&q,"target",&value,NULL);
    }
    value.type=4;
    value.number=NAN;
    write_one(&q,"target",&value,NULL);
    value.type=1;
    strcpy(value.string,"null");
    level.restarted=qtrue;
    write_one(&q,"targetname",&value,NULL);
    level.restarted=qfalse;level.spawning=qtrue;
    write_one(&q,"target",&value,NULL);
    level.spawning=qfalse;
    assert(!fields.write(NULL,&q,"target",&value,value.string,sizeof(value.string)));
    assert(!fields.read(NULL,&q,"targetname",&found,(char*)&g_entities[q.slot],32));
    assert(!fields.write(NULL,&q,"targetname",&value,(char*)&cod1EntityNativeStatic[q.slot],32));
    assert(!strcmp(value.string,"null"));
    verify_read(&q,"target",txt);
    assert(G_Cod1EntityFree(&q));
    g_entities[q.slot].inuse=qfalse;
    assert(!g_entities[q.slot].target&&!g_entities[q.slot].targetname&&!cod1EntityNativeStatic[q.slot].owner.epoch);
    write_one(&q,"target",&value,NULL);
    prior=q;q=birth(151,"trigger_multiple",NULL,NULL);
    assert(prior.epoch==q.epoch&&prior.generation!=q.generation);
    write_one(&prior,"targetname",&value,NULL);
    assert(fields.classify(NULL,&prior,"target",error,sizeof(error))<0);
    assert(!fields.read(NULL,&prior,"target",&found,error,sizeof(error)));
    verify_read(&q,"target",NULL);
    verify_read(&q,"targetname",NULL);
    lookup("targetname","renamed",0);
    assert(G_Cod1EntityNativeStaticInitialAuthorityAvailable(&q));
    write_one(&q,"target",&value,"null");
    assert(!G_Cod1EntityNativeStaticInitialAuthorityAvailable(&q));
    assert(!G_Cod1EntityCaptureNativeStaticSource(&q,&snap,error,sizeof(error)));
    stop();
    assert(!g_entities[q.slot].target&&!cod1EntityNativeStatic[q.slot].owner.epoch);
    write_one(&q,"target",&value,NULL);
    start();
    prior=q;q=birth(151,"trigger_multiple",NULL,NULL);
    assert(prior.epoch!=q.epoch);
    write_one(&prior,"target",&value,NULL);
    verify_read(&q,"target",NULL);
    write_one(&q,"target",&value,"null");
    stop();
    printf("guards epochs=2 stale=1 reused=1 alias=3 shared=1 source=1 bound=127\n");
}
int main(int argc,char **argv){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    assert(argc==2);
    old=!strcmp(argv[1],"base");
    _setmode(_fileno(stdin),_O_BINARY);
    size_t n=fread(code,1,sizeof(code)-1,stdin);
    assert(feof(stdin)&&n>2503&&strstr(code,"preSpawnAlive"));
    for(int stack=0;stack<2;++stack){
        test_vm(stack,1,0);
        if(!old){
            test_vm(stack,0,0);
            for(int i=1;i<=4;++i)test_vm(stack,1,i);
        }
    }
    if(!old)test_direct();
    printf("PASS previous=%d worlds=%d readonly=%d waits=%d writes=%d queries=%d refusals=%d\n",old,contexts,saved,output,direct,queries,rejects);
}
