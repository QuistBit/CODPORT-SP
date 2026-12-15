/* One field namespace, different native owners. The Session guards the
 * invocation. Carry the selected map certificate through any callbacks
 * inside the player transaction, including warnings before returning. */
static const char *Cod1CampaignPlayerHealthName(const GscEntityRef *ref,const char *name){
    if(!ref||ref->slot>=MAX_CLIENTS||!name)return NULL;
    if(!Q_stricmp(name,"health"))return "health";
    if(!Q_stricmp(name,"maxhealth"))return "maxhealth";
    return NULL;
}
static int Cod1CampaignFieldCurrent(void *user){
    const GscMapExecutionCertificate *pin=user;
    const GscMapExecutionCertificate *map=&cod1ActorPrefixHost.map_certificate;
    if(!pin||!pin->receipt||!pin->current||map->receipt!=pin->receipt||map->current!=pin->current)return 0;
    return pin->current(pin->receipt)==1&&map->receipt==pin->receipt&&map->current==pin->current;
}
static int Cod1CampaignFieldRead(void *user,const GscEntityRef *ref,const char *name,
    GscStringCastValue *out,char *error,size_t size){
    const char *field=Cod1CampaignPlayerHealthName(ref,name);
    if(field){
        GscMapExecutionCertificate map=cod1ActorPrefixHost.map_certificate;
        return G_Cod1PlayerHealthFieldRead(ref,field,out,error,size,Cod1CampaignFieldCurrent,&map);
    }
    return G_Cod1ActorTrainingFieldHost()->read(user,ref,name,out,error,size);
}
static int Cod1CampaignFieldWrite(void *user,const GscEntityRef *ref,const char *name,
    const GscStringCastValue *value,char *error,size_t size){
    const char *field=Cod1CampaignPlayerHealthName(ref,name);
    if(field){
        GscMapExecutionCertificate map=cod1ActorPrefixHost.map_certificate;
        return G_Cod1PlayerHealthFieldWrite(ref,field,value,error,size,Cod1CampaignFieldCurrent,&map);
    }
    return G_Cod1ActorTrainingFieldHost()->write(user,ref,name,value,error,size);
}
static GscEntityFieldHost Cod1CampaignFields(void){
    GscEntityFieldHost fields=*G_Cod1ActorTrainingFieldHost();
    fields.read=Cod1CampaignFieldRead;
    fields.write=Cod1CampaignFieldWrite;
    return fields;
}
