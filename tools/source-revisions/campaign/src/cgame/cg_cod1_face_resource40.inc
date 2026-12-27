/* Configstrings are not entity numbers. The immutable map catalog has
 * both wire ranges, independent of the recyclable jumper and the legacy
 * turret cache. v29 and scripted actors use the same compatible resource.
 * Allocate a large animation bank only for a composition actually loaded. */
typedef struct {
    cgfa4Resource_t *entry[MAX_COD1_ACTOR_CONFIGS];
    cgfa4Resource_t *recent[MAX_CONFIGSTRINGS];
    unsigned count;
} cgfa4Catalog_t;
static cgfa4Catalog_t cgfa4Catalogs[2];
static unsigned cgfa4Refusals[3];

static void CGFA4_ClearCatalogs(void){
    unsigned i,j;
    for(i=0;i<2;i++)for(j=0;j<cgfa4Catalogs[i].count;j++){
        cgfa4Resource_t *r=cgfa4Catalogs[i].entry[j];
        C1AD14_Free(r->resource);
        free(r);
    }
    memset(cgfa4Catalogs,0,sizeof(cgfa4Catalogs));
    memset(cgfa4Refusals,0,sizeof(cgfa4Refusals));
}
static void CGFA4_ReportResource(const cgfa4Lease_t *l,unsigned reason){
    static const char *why[]={"full","allocation failed","registration failed"};
    unsigned n=++cgfa4Refusals[reason];
    if(n && !(n&(n-1)))CG_Printf("[378 cache %s] owner=%d version=%d config=%d slots=%d failures=%u\n",
        why[reason],l->actor.number,l->actor.cod1TurretActorVersion,
        l->actor.cod1TurretActorConfig,MAX_COD1_ACTOR_CONFIGS,n);
}
static cgfa4Resource_t *CGFA4_Resource(const cgfa4Lease_t *l){
    cgfa4Resource_t *staged,*slot=NULL;
    cgfa4Catalog_t *catalog=NULL;
    cod1TurretActorResourceState_t def;
    c1at14Input_t inputs[8];
    void *models[8]={0},*parts[8]={0};
    char names[8][128],path[128];
    unsigned i,expected=0;
    int n,hit=0,ok=0;
    const char *composition=l->config;
    int config=l->actor.cod1TurretActorConfig,wire=l->actor.cod1TurretActorVersion;
    int version=wire==COD1_SOURCE_POSE_WIRE_VERSION?COD1_SCRIPTED_ACTOR_WIRE_VERSION:wire;
    if(config==CS_COD1_JUMPER){
        char prefix[64];
        int count=snprintf(prefix,sizeof(prefix),"j:%u:%u:%u:%u|",(unsigned)l->actor.cod1TurretEpochLo,
            (unsigned)l->actor.cod1TurretEpochHi,(unsigned)l->actor.number,(unsigned)l->actor.cod1TurretActorGeneration);
        if(count<=0||(size_t)count>=sizeof(prefix)||strncmp(composition,prefix,count))return NULL;
        composition+=count;
    }else{
        if(!C1TAW_ConfigValid(config))return NULL;
        catalog=cgfa4Catalogs+(version==COD1_FACE_UNMOUNTED_ACTOR_WIRE_VERSION);
    }
    if(!C1TAW_Composition(composition,&def)||!CGFA4_Current(l))return NULL;
    if(!catalog){
        slot=CGFA4_RecyclableSlot(&def,version,&hit);
        if(hit)return CGFA4_PrepareProfile(l,slot,wire)?slot:NULL;
    }else{
        /* A config index is only a hint. Older snapshots must still find
         * their exact composition, even if this index has since changed. */
        slot=catalog->recent[config];
        if(!slot || memcmp(&slot->definition,&def,sizeof(def))){
            slot=NULL;
            for(i=0;i<catalog->count;i++)if(!memcmp(&catalog->entry[i]->definition,&def,sizeof(def))){
                slot=catalog->entry[i];break;
            }
        }
        if(slot){
            if(slot->version!=version||!slot->handle||!CGFA4_PrepareProfile(l,slot,wire))return NULL;
            catalog->recent[config]=slot;
            return slot;
        }
        if(catalog->count>=MAX_COD1_ACTOR_CONFIGS){
            CGFA4_ReportResource(l,0);
            return NULL;
        }
        expected=catalog->count;
    }
    staged=calloc(1,sizeof(*staged));
    if(!staged){CGFA4_ReportResource(l,1);return NULL;}
    memset(inputs,0,sizeof(inputs));
    staged->definition=def;
 for(i=0;i<(unsigned)def.partCount;i++){c1mrModelHeader_t model;snprintf(path,sizeof(path),"xmodel/%s",def.model[i]);models[i]=CGFA4_Read(l,path,&n);if(!models[i]||!C1MR_DecodeModel(models[i],n,&model)||!C1TAW_Name(model.lodName[0]))goto done;inputs[i].model=models[i];inputs[i].modelBytes=n;inputs[i].modelName=def.model[i];strcpy(names[i],model.lodName[0]);inputs[i].partsName=names[i];inputs[i].tag=def.tag[i];snprintf(path,sizeof(path),"xmodelparts/%s",names[i]);parts[i]=CGFA4_Read(l,path,&n);if(!parts[i])goto done;inputs[i].parts=parts[i];inputs[i].partsBytes=n;}
    if(!C1AD14_Create(inputs,def.partCount,&staged->resource))goto done;
    staged->version=version;
    staged->bank.bones=staged->resource->assembly->topology.boneCount;
    if(!CGFA4_PrepareProfile(l,staged,wire)||!CGFA4_Current(l))goto done;
    staged->handle=trap_R_RegisterCod1TurretActor(&def);
    if(!CGFA4_Current(l))goto done;
    if(!staged->handle){CGFA4_ReportResource(l,2);goto done;}
    if(catalog){
        if(catalog->count!=expected)goto done;
        slot=staged;staged=NULL;
        catalog->entry[catalog->count++]=slot;
        catalog->recent[config]=slot;
    }else{
        C1AD14_Free(slot->resource);
        *slot=*staged;staged->resource=NULL;
        CGFA4_RecyclablePublished(slot);
    }
    ok=1;
done:
    for(i=0;i<8;i++){free(models[i]);free(parts[i]);}
    if(staged){C1AD14_Free(staged->resource);free(staged);}
    return ok?slot:NULL;
}
