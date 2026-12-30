/* Map-to-map transport for the R173 graph. This is a private port wire
 * format, not a saved VM. Only root-reachable, portable Values cross a GAME
 * unload. IDs in the stream are one-based local graph indices.
 *
 * GSG1 | array count u16 | entry count u16 | entries in insertion order
 * entry = owner u16, key type u8, key, value type u8, value
 * numeric key u8, text length u8 then bytes, array u16, scalars LE32.
 * Counts, reachability, uniqueness and acyclicity are checked before commit. */
typedef struct {
    unsigned char *out;
    const unsigned char *in;
    size_t size,at;
} GameWire;

static int game_wire_bytes(GameWire *w,void *p,size_t n) {
    if(n>w->size-w->at)return 0;
    if(w->in)memcpy(p,w->in+w->at,n);
    else if(w->out)memcpy(w->out+w->at,p,n);
    w->at+=n;
    return 1;
}
static int game_wire_int(GameWire *w,int *value,int width) {
    unsigned char bytes[2];
    if(!w->in){
        if(*value<0||*value>(width==1?255:65535))return 0;
        bytes[0]=(unsigned char)*value;bytes[1]=(unsigned char)(*value>>8);
    }
    if(!game_wire_bytes(w,bytes,(size_t)width))return 0;
    if(w->in)*value=bytes[0]+(width==2?256*bytes[1]:0);
    return 1;
}
static int game_wire_bits(GameWire *w,void *scalar) {
    uint32_t v;
    unsigned char bytes[4];int i;
    _Static_assert(sizeof(float)==sizeof(v),"binary32 storage");
    if(!w->in){
        memcpy(&v,scalar,4);
        for(i=0;i<4;i++)bytes[i]=(unsigned char)(v>>(i*8));
    }
    if(!game_wire_bytes(w,bytes,4))return 0;
    if(w->in){
        v=0;
        for(i=0;i<4;i++)v|=(uint32_t)bytes[i]<<(i*8);
        memcpy(scalar,&v,4);
    }
    return 1;
}
static int game_wire_text(GameWire *w,char *s,size_t cap) {
    int len=0;
    if(!w->in){
        const char *end=memchr(s,0,cap);
        if(!end)return 0;
        len=(int)(end-s);
    }
    if(!game_wire_int(w,&len,1)||(size_t)len>=cap||!game_wire_bytes(w,s,(size_t)len))return 0;
    if(w->in){
        if(memchr(s,0,(size_t)len))return 0;
        s[len]=0;
    }
    return 1;
}
static int game_wire_entry(GameWire *w,GamePortableEntry *e) {
    GamePortableValue *v=&e->value;
    int i,k=e->key.kind==V_STRING,child=(int)v->array;
    if(!game_wire_int(w,&e->owner,2)||!game_wire_int(w,&k,1)||k>1)return 0;
    if(w->in)e->key.kind=k?V_STRING:V_NUMBER;
    if(k){
        if(!game_wire_text(w,e->key.string,sizeof(e->key.string)))return 0;
    }else if(!game_wire_int(w,&e->key.number,1))return 0;
    if(!game_wire_int(w,&v->kind,1))return 0;
    switch(v->kind){
    case GAME_PORTABLE_INT:return game_wire_bits(w,&v->integer);
    case GAME_PORTABLE_FLOAT:return game_wire_bits(w,&v->number);
    case GAME_PORTABLE_VECTOR:
        for(i=0;i<3;i++)if(!game_wire_bits(w,&v->vector[i]))return 0;
        return 1;
    case GAME_PORTABLE_STRING:case GAME_PORTABLE_LOCALIZED:
        return game_wire_text(w,v->string,sizeof(v->string));
    case GAME_PORTABLE_ARRAY:
        if(!game_wire_int(w,&child,2))return 0;
        if(w->in)v->array=(uint32_t)child;
        return 1;
    default:return 0;
    }
}
static int game_wire_graph(GameWire *w,GamePortableGraph *g) {
    unsigned char tag[4]={'G','S','G',1};
    int i;
    if(!game_wire_bytes(w,tag,4)||memcmp(tag,"GSG\1",4)||
       !game_wire_int(w,&g->array_count,2)||!game_wire_int(w,&g->entry_count,2)||
       g->array_count<1||g->array_count>GSC_ARRAY_CONTAINER_CAPACITY||
       g->entry_count>GSC_GAME_TRANSFER_ENTRIES)return 0;
    for(i=0;i<g->entry_count;i++){
        GamePortableEntry *e=g->entries+i;
        if(!game_wire_entry(w,e)||e->owner<1||e->owner>g->array_count)return 0;
        if(w->in){
            GamePortableArray *a=g->arrays+e->owner-1;
            a->count++;
            if(e->key.kind==V_NUMBER)a->numeric_count++;
        }
    }
    return !w->in||(w->at==w->size&&game_portable_graph_valid(g));
}
size_t gsc_runtime_game_pack(const GscRuntime *r,unsigned char *out,size_t cap) {
    GscGameArrayOwner owner={0};
    GameWire w={NULL,NULL,GSC_GAME_TRANSFER_MAX,0};
    size_t bytes=0;
    if(!r||!r->started||!out||cap<8||runtime_private_overlap(r,out,cap)||
       !gsc_game_array_owner_capture(&owner,r,NULL,0))return 0;
    if(game_wire_graph(&w,owner.graph)&&w.at<=cap){
        w.at=0;w.out=out;
        if(game_wire_graph(&w,owner.graph))bytes=w.at;
    }
    gsc_game_array_owner_clear(&owner);
    return bytes;
}
/* BSP actor construction can already own fields and arrays. Reuse the
 * selected empty game root and append its children, without disturbing
 * earlier arena IDs or allowing an old map to supply runtime tokens. */
static int game_wire_ready(const GscRuntime *r) {
    const ArrayContainer *a;
    if(!r||r->game_imported||!r->game_array_enabled||r->started||r->advancing||
       r->executing_task||r->entity_entry_depth||r->error[0]||r->bsp_construction_only||
       r->entity_sequence_busy||r->entity_prepare_busy||r->entity_certificate_busy||
       r->entity_field_busy||r->entity_method_busy||r->entity_inheritance_busy||
       r->array_count<1||r->array_count>array_container_limit(r)||
       r->array_entry_count<0||r->array_entry_count>GSC_ARRAY_ENTRY_CAPACITY||
       !game_array_value_valid(r,&r->game_array_root))return 0;
    a=&r->arrays[r->game_array_root.array-1];
    return !a->count&&!a->numeric_count&&!a->keybinding;
}
static uint32_t game_wire_id(const GscRuntime *r,uint32_t local) {
    return local==1?r->game_array_root.array:(uint32_t)r->array_count+local-1;
}
int gsc_runtime_game_unpack(GscRuntime *r,const unsigned char *data,size_t bytes) {
    GamePortableGraph *g;
    GameWire w={NULL,data,bytes,0};
    int i;
    if(!data||bytes<8||bytes>GSC_GAME_TRANSFER_MAX||!game_wire_ready(r)||
       runtime_private_overlap(r,data,bytes))return 0;
    g=GSC_RUNTIME_CALLOC(1,sizeof(*g));
    if(!g)return 0;
    if(!game_wire_graph(&w,g)||g->array_count-1>array_container_limit(r)-r->array_count||
       g->entry_count>GSC_ARRAY_ENTRY_CAPACITY-r->array_entry_count){
        GSC_RUNTIME_FREE(g);return 0;
    }
    for(i=0;i<g->array_count;i++){
        ArrayContainer *a=&r->arrays[game_wire_id(r,(uint32_t)i+1)-1];
        a->count=g->arrays[i].count;a->numeric_count=g->arrays[i].numeric_count;a->keybinding=0;
    }
    for(i=0;i<g->entry_count;i++){
        const GamePortableEntry *p=g->entries+i;
        ArrayEntry *e=&r->array_entries[r->array_entry_count+i];
        e->owner=(int)game_wire_id(r,(uint32_t)p->owner);e->key=p->key;
        game_portable_restore_value(&p->value,r->array_token,&e->value);
        if(e->value.kind==V_ARRAY)e->value.array=game_wire_id(r,e->value.array);
    }
    r->array_count+=g->array_count-1;r->array_entry_count+=g->entry_count;
    array_index_rebuild55(r);r->game_imported=1;
    GSC_RUNTIME_FREE(g);
    return 1;
}
uint64_t gsc_runtime_game_item(GscRuntime *r){
    if(!r||!r->game_imported||!r->game_array_enabled||!r->precache_item_enabled||
       r->started||r->advancing||r->executing_task||r->error[0]||
       !r->next_precache_item_operation||r->next_precache_item_operation==UINT64_MAX)return 0;
    return r->next_precache_item_operation++;
}
