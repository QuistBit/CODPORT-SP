/* Entity field 2 (type 12) is a read of the current model namespace.
 * Only route actual script_model bodies here. Their model registration is
 * independent of the Actor table. No registration or write is performed. */
static int cod1MapModelReading;
static int Cod1MapModelPrivate(const void *p,size_t n){
    return n&&(!p||n>UINTPTR_MAX-(uintptr_t)p||
        Cod1AiOverlap(p,n,&cod1MapModelReading,sizeof(cod1MapModelReading))||
        Cod1ActorPrefixPrivate(p,n)||Cod1AiPrivate(p,n)||G_Cod1EntityStorageProtected(p,n));
}
static int Cod1MapModelCurrent(GscMapExecutionCertificate *map,const GscEntityRef *input,
    const GscEntityRef *ref,const gentity_t *snapshot,int now){
    const gentity_t *e=&g_entities[ref->slot];
    /* The existing pure non-Actor predicate checks both reservation tables. */
    return cod1MapModelReading==1&&Cod1CampaignFieldCurrent(map)&&cod1MapModelReading==1&&
        level.time==now&&!level.restarted&&!memcmp(input,ref,sizeof(*ref))&&
        G_Cod1EntitySameAllocation(ref)&&G_Cod1EntityHost()->validate(NULL,ref)==1&&
        !memcmp(e,snapshot,sizeof(*e))&&e->classname&&!strcmp(e->classname,"script_model")&&
        G_Cod1ScriptBlastNonActor(e);
}
static int Cod1MapModelRead(const GscEntityRef *input,GscStringCastValue *out,char *error,size_t size){
    GscMapExecutionCertificate map=cod1ActorPrefixHost.map_certificate;
    GscEntityRef ref;
    GscStringCastValue value={0};
    gentity_t snapshot;
    int now=level.time,ok;
    if(cod1MapModelReading){cod1MapModelReading=-1;return 0;}
    if(Cod1MapModelPrivate(input,sizeof(*input))||Cod1MapModelPrivate(out,sizeof(*out))||
       Cod1MapModelPrivate(error,size)||Cod1AiOverlap(input,sizeof(*input),out,sizeof(*out))||
       Cod1AiOverlap(error,size,input,sizeof(*input))||Cod1AiOverlap(error,size,out,sizeof(*out))||
       !G_Cod1EntitySameAllocation(input))return 0;
    ref=*input;snapshot=g_entities[ref.slot];cod1MapModelReading=1;
    ok=Cod1MapModelCurrent(&map,input,&ref,&snapshot,now)&&
        G_Cod1EntityReadModelField(input,&value,error,size)&&
        Cod1MapModelCurrent(&map,input,&ref,&snapshot,now)&&value.type==1;
    cod1MapModelReading=0;
    if(ok)*out=value;
    return ok;
}
