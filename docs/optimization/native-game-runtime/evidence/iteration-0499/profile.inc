/* v29 and v25 share the model slot. Only a fixed presentation requires
 * the complete fixed bank. Source poses bind their own decoded leaves. */
static int CGFA4_PrepareProfile(const cgfa4Lease_t *lease,cgfa4Resource_t *r,int wire){
    const c1ad14Resource_t *model=r->resource;
    const int face=wire==COD1_FACE_UNMOUNTED_ACTOR_WIRE_VERSION;
    unsigned required=face?47:C1ASB14_LEAVES;
    unsigned bones=r->bank.bones;
    if(!model || !model->assembly || !bones || bones!=model->assembly->topology.boneCount)return 0;
    if(wire==COD1_SOURCE_POSE_WIRE_VERSION)
        return r->version==COD1_SCRIPTED_ACTOR_WIRE_VERSION &&
               (!r->bank.count || r->bank.count==C1ASB14_LEAVES);
    if((!face && wire!=COD1_SCRIPTED_ACTOR_WIRE_VERSION) || r->version!=wire)return 0;
    if(r->bank.count)return r->bank.count==required;
    if(!CGFA4_LoadClips(lease))return 0;
    if(!face && !C1ASB14_Ready(&scriptedClips)){
        c1asb14Bank_t staged={0};
        unsigned i;
        for(i=0;i<C1ASB14_COUNT;i++){
            char path[128];int size=0;void *data;int decoded;
            snprintf(path,sizeof(path),"xanim/%s",c1asb14Names[i]);
            data=CGFA4_Read(lease,path,&size);
            decoded=data && C1ASB14_Add(&staged,i,data,size);
            free(data);
            if(!decoded || !CGFA4_Current(lease)){C1ASB14_Free(&staged);return 0;}
        }
        scriptedClips=staged;
    }
    /* The builders publish only after every required map succeeds. A
     * rejected upgrade must leave a cached source composition usable. */
    if(!CGFA4_Current(lease) || r->resource!=model || r->version!=wire ||
       r->bank.count || r->bank.bones!=bones || model->assembly->topology.boneCount!=bones)return 0;
    if(face)return C1AFU14_Bank(model,&cgfa4Clips,&r->bank);
    return C1ASB14_Bank(model,&cgfa4Clips,&scriptedClips,&r->bank);
}
