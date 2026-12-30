/* Synthetic inputs only. Linked production lookup, BSP intake and visibility. */
#include "witness.inc"
static int alteration,samples,nested;
static int queryMode(void){return alteration==2&&samples==2?42:43;}
static int queryCallback(void){
    if(!alteration||++samples!=2)return 0;
    switch(alteration){
    case 1:return 1;
    case 3:++cod1EntityGeneration[145];break;
    case 4:world->inuse=qfalse;break;
    case 5:++level.num_entities;break;
    case 6:
        strcpy(cod1EntityNativeStatic[145].stored.scriptNoteworthy.text,"gone");
        strcpy(cod1EntityNativeStatic[147].stored.scriptNoteworthy.text,"Group");
        break;
    case 7:{
        GscEntityRef out[3];size_t n=77;
        assert(!EntityLookupArray(NULL,"Group","script_noteworthy",out,3,&n,NULL,0)&&n==77);
        ++nested;break;
    }
    case 8:++cod1EntityEpoch;break;
    case 9:++cod1BspTextReceipt;break;
    case 10:level.restarted=qtrue;break;
    case 11:cod1OrdinaryBsp.consumed=0;break;
    }
    return 0;
}
static char *capture(const char *text){
    char *ptr=level.spawnVarChars+level.numSpawnVarChars;
    size_t n=strlen(text)+1;
    assert(level.numSpawnVarChars+n<=sizeof(level.spawnVarChars));
    memcpy(ptr,text,n);level.numSpawnVarChars+=(int)n;return ptr;
}
static void pair(const char *key,const char *value){
    int i=level.numSpawnVars++;
    assert(i<MAX_SPAWN_VARS);
    level.spawnVars[i][0]=capture(key);level.spawnVars[i][1]=capture(value);
}
static void intake(void){
    char script[]="string test",error[256]={0};
    static cod1BspEntityRecord_t row;
    assert(level.spawning&&!cod1EntityReady&&G_Cod1EntitySelectBspFieldDeclarationText(script,sizeof(script)-1,error,sizeof(error)));
    assert(G_Cod1BspFieldsBegin());
    level.num_entities=149;
    for(int i=145;i<149;i++){
        GscEntityRef ref={77,i,3};
        const char *tag=i==148?"actor-note":i==147?"one":"Group";
        const char *exp=i==148?"actor-exp":i==147?"leaf":"alias";
        gentity_t *ent=g_entities+i;
        memset(ent,0,sizeof(*ent));ent->inuse=qtrue;ent->s.number=i;
        cod1EntityGeneration[i]=3;
        ent->classname=i==148?"actor_test":"script_model";
        ent->s.eType=ET_GENERAL;ent->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
        if(i==147)ent->target="new";
        level.numSpawnVars=level.numSpawnVarChars=0;
        pair("Script_NoteWorthy",tag);pair("export",exp);
        if(i==145||i==148)pair("test","ok");
        assert(G_Cod1BspFieldsStage(&ref,i==148,&row)&&row.count==(i==145));
        memset(level.spawnVarChars,0,level.numSpawnVarChars);
        if(i==148){
            cod1EntityNativeStaticExtras_t extras={0};extras.modelByteAuthoritative=1;
            assert(NativeStaticTextCapture(tag,&extras.scriptNoteworthy)&&NativeStaticTextCapture(exp,&extras.exportName));
            assert(G_Cod1EntityPublishNativeStaticExtras(&ref,&extras,error,sizeof(error)));
            row.scriptNoteworthy.text[0]='Z';
            assert(!G_Cod1BspFieldsCommit(&ref,&row));
            row.scriptNoteworthy.text[0]='a';
        }
        row.owner.generation++;
        assert(!G_Cod1BspFieldsCommit(&ref,&row));
        row.owner.generation--;
        assert(G_Cod1BspFieldsCommit(&ref,&row)&&!G_Cod1BspFieldsCommit(&ref,&row));
        assert(NativeStaticFind(&ref)->extrasPresent==(i==148)&&NativeStaticFind(&ref)->bspNames);
        assert(!G_Cod1EntityNativeStaticInitialAuthorityAvailable(&ref));
    }
    level.numSpawnVars=level.numSpawnVarChars=0;
}
static void originalCases(void){
    unsigned arrays=0,ones=0,ambiguous=0,denied=0;
    char *labels[]={NULL,"A","a","B"};
    const char *fields[]={"classname","target","targetname","export","script_noteworthy","origin","spawnflags"};
    for(unsigned b=0;b<sizeof(witness)/sizeof(*witness);b++){
        for(unsigned j=0;j<witness[b].count;j++){
            unsigned i=64+j;
            gentity_t *e=g_entities+i;
            char *label=labels[witness[b].name[j]];
            GscEntityRef ref={77,i,3};
            e->inuse=witness[b].live[j];e->s.number=i;
            cod1EntityGeneration[i]=3;
            e->classname=e->target=e->targetname=label;
            cod1EntityNativeStaticRecord_t *r=cod1EntityNativeStatic+i;
            r->owner=ref;r->extrasPresent=1;
            assert(NativeStaticTextCapture(label,&r->stored.exportName)&&NativeStaticTextCapture(label,&r->stored.scriptNoteworthy));
        }
        for(unsigned k=0;k<(b?5:7);++k)for(unsigned q=0;q<4;q++){
            const char *name=q?labels[q]:"";
            GscEntityRef list[20],one;
            int found=-1;size_t n=99,at=0;
            int array=EntityLookupArray(NULL,name,fields[k],list,20,&n,NULL,0);
            int single=EntityLookup(NULL,name,fields[k],&one,&found,NULL,0);
            if(k>=5){assert(!single&&!array&&n==99&&found==-1);denied+=2;continue;}
            assert(array);++arrays;
            for(unsigned j=0;j<witness[b].count;j++)if(q&&witness[b].name[j]==q&&witness[b].live[j]){
                assert(at<n&&list[at].slot==j+64&&list[at].epoch==77&&list[at].generation==3);++at;
            }
            assert(n==at);
            if(n>1){assert(!single&&found==-1);++ambiguous;}
            else {assert(single&&found==(int)n&&(!n?!one.epoch:ActorRefEqual(&one,list)));++ones;}
        }
        for(unsigned j=64;j<84;j++){
            memset(g_entities+j,0,sizeof(*g_entities));cod1EntityGeneration[j]=0;
            memset(cod1EntityNativeStatic+j,0,sizeof(*cod1EntityNativeStatic));
        }
    }
    assert(arrays==840&&ones==625&&ambiguous==215&&denied==16);
    printf("fields array=%u one_or_none=%u ambiguous=%u non_string=%u\n",arrays,ones,ambiguous,denied);
}
static void stability(void){
    GscEntityRef out[3],prior[3];size_t n;
    uint64_t receipt=cod1BspTextReceipt;
    memset(prior,0xab,sizeof(prior));
    for(int k=1;k<=12;k++){
        memcpy(out,prior,sizeof(out));n=99;
        samples=0;alteration=k;
        assert(!EntityLookupArray(NULL,"Group","script_noteworthy",out,k==12?1:3,&n,NULL,0));
        assert(n==99&&!memcmp(prior,out,sizeof(out))&&samples==(k==12?0:2));
        alteration=0;
        cod1EntityEpoch=77;cod1EntityGeneration[145]=3;
        world->inuse=qtrue;level.num_entities=149;level.restarted=qfalse;
        cod1BspTextReceipt=receipt;cod1OrdinaryBsp.consumed=1;
        strcpy(cod1EntityNativeStatic[145].stored.scriptNoteworthy.text,"Group");
        strcpy(cod1EntityNativeStatic[147].stored.scriptNoteworthy.text,"one");
        assert(EntityLookupArray(NULL,"Group","script_noteworthy",out,3,&n,NULL,0));
        assert(n==2&&ActorRefEqual(out,&prop)&&out[1].slot==146);
    }
    assert(nested==1);
    cod1EntityGeneration[145]++;
    assert(EntityLookupArray(NULL,"Group","script_noteworthy",out,3,&n,NULL,0)&&n==1&&out->slot==146);
    cod1EntityGeneration[145]--;
    printf("stability reject=12 recovery=12 stale=1 nested=%d\n",nested);
}
void exercise(const GscPlacedInitRun*t){
    static unsigned calls;
    GscBspEntityBatch batch={0};GscEntityRef chosen,second={77,146,3},actor={77,148,3};
    int found=0;char error[256]={0};
    cod1EntityNativeStaticSnapshot_t snap;GscStringCastValue value;
    cod1EntityNativeStaticExtras_t late={0};late.modelByteAuthoritative=1;
    assert(t->entry.task_serial&&t->entry.status==GSC_ENTITY_ENTRY_RETURNED);
    assert(installed==1&&lookCount==1&&cod1EntityReady);
    assert(!EntityLookup(NULL,"one","script_noteworthy",&chosen,&found,NULL,0));
    assert(G_Cod1BspFieldsTake(&batch)&&batch.count==1&&!G_Cod1BspFieldsTake(&batch));
    assert(!G_Cod1EntityPublishNativeStaticExtras(&prop,&late,NULL,0));
    assert(!G_Cod1EntityCaptureNativeStaticSource(&prop,&snap,error,sizeof(error)));
    assert(G_Cod1EntityCaptureNativeStaticSource(&actor,&snap,error,sizeof(error)));
    assert(G_Cod1EntityReadNoteworthy(&prop,&value,error,sizeof(error))&&value.type==1&&!strcmp(value.string,"Group"));
    assert(EntityLookup(NULL,"actor-note","script_noteworthy",&chosen,&found,NULL,0)&&found&&ActorRefEqual(&chosen,&actor));
    if(!calls++){originalCases();stability();}
    if(variant==0||variant==5)assert(EntitySetVisible(NULL,&second,0,error,sizeof(error)));
}
static void verifyHost(void){
    for(int i=145;i<148;i++){
        gentity_t*e=g_entities+i;
        int hidden=!!(e->flags&FL_NODRAW);
        assert(hidden==!!(e->s.eFlags&EF_NODRAW));
        assert(hidden==(i==145?(variant==0||variant==5):i==147&&(variant==1||variant==3||variant==4)));
    }
    assert(!cod1EntityCollectionBusy&&!alteration);
    NativeStaticMapReset();
    memset(g_entities+146,0,sizeof(*g_entities)*3);
}
