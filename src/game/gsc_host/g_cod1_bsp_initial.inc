/* GAME 40F70 selects a native key before consulting radiant/keys.
 * The declared kind alone decides the 40EF0 conversion. Keep the CRT
 * prefix semantics used by ordinary BSP entities, including numeric zero. */
static int PlacedDeclaredValue(unsigned type,const char *text,GscStringCastValue *out){
    GscStringCastValue value={0};
    value.type=type;
    switch(type){
    case 1:
        if(strlen(text)>=sizeof(value.string))return 0;
        strcpy(value.string,text);break;
    case 4:
        value.number=(float)atof(text);if(!isfinite(value.number))return 0;
        break;
    case 5:
        value.integer=atoi(text);break;
    default:return 0;
    }
    *out=value;return 1;
}
static int PlacedCollectFields(Cod1PlacedActorRecord *r){
    uint32_t i,d,n;
    if(r->snapshot.rawFieldCount>MAX_SPAWN_VARS||r->snapshot.rawBytes>sizeof(r->raw)||
       r->snapshot.privateFieldCount||!cod1BspDeclarations.receipt)return 0;
    r->declarationReceipt=cod1BspDeclarations.receipt;
    for(i=0;i<r->snapshot.rawFieldCount;++i){
        const char *key,*value;
        GscStringCastValue initial;
        if(r->keyOffset[i]>=r->snapshot.rawBytes||r->valueOffset[i]>=r->snapshot.rawBytes)return 0;
        key=r->raw+r->keyOffset[i];value=r->raw+r->valueOffset[i];
        if(!memchr(key,0,r->snapshot.rawBytes-r->keyOffset[i])||
           !memchr(value,0,r->snapshot.rawBytes-r->valueOffset[i]))return 0;
        if(PlacedNativeKey(key))continue;
        for(d=0;d<cod1BspDeclarations.count;d++)if(PlacedTextEqual(key,cod1BspDeclarations.fields[d].name))break;
        if(d==cod1BspDeclarations.count)continue;
        if(!PlacedPlainText(value)||!PlacedDeclaredValue(cod1BspDeclarations.fields[d].type,value,&initial))return 0;
        for(n=0;n<r->snapshot.privateFieldCount;n++)if(r->privateDecl[n]==d)break;
        if(n==r->snapshot.privateFieldCount){
            if(n>=GSC_ENTITY_INITIAL_FIELDS_MAX)return 0;
            r->snapshot.privateFieldCount++;
        }
        r->privateDecl[n]=(unsigned short)d;r->privateValue[n]=r->valueOffset[i];
    }
    return 1;
}
/* Only copied raw spans survive construction. Rebuild the same typed
 * request for immediate construction, late entry and Session adoption. */
static int PlacedActorInitialFields(const Cod1PlacedActorRecord *record,GscPreparedEntityEntry *entry){
    uint32_t i,count=record->snapshot.privateFieldCount;
    if(!record->snapshot.privateFieldsAvailable||count>GSC_ENTITY_INITIAL_FIELDS_MAX||
       count>record->snapshot.rawFieldCount||count>MAX_SPAWN_VARS||
       record->snapshot.rawBytes>sizeof(record->raw)||
       !record->declarationReceipt||record->declarationReceipt!=cod1BspDeclarations.receipt)return 0;
    for(i=0;i<count;i++){
        unsigned decl=record->privateDecl[i],at=record->privateValue[i];
        const cod1BspFieldDeclaration_t *key;
        GscEntityInitialField *dst=entry->fields+i;
        GscStringCastValue value;
        if(decl>=cod1BspDeclarations.count||at>=record->snapshot.rawBytes||
           !memchr(record->raw+at,0,record->snapshot.rawBytes-at))return 0;
        key=cod1BspDeclarations.fields+decl;
        if(strlen(key->name)>=sizeof(dst->name)||
           !PlacedDeclaredValue(key->type,record->raw+at,&value))return 0;
        memset(dst,0,sizeof(*dst));
        strcpy(dst->name,key->name);
        dst->type=value.type;dst->integer=value.integer;dst->number=value.number;
        strcpy(dst->string,value.string);
    }
    entry->field_count=count;return 1;
}
