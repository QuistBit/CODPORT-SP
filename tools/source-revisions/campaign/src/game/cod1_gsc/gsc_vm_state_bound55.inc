/* Encoded high-water bound: zero means unknown (full reference scan).
 * All committed StateField publications use this helper. Holes are legal;
 * neither publication nor collection may move an existing field index. */
static int state_fields_scan_end(const GscRuntime*r){
    int encoded=r->state_field_scan_end_plus1;
    return encoded>0&&encoded-1<=r->state_field_capacity?encoded-1:r->state_field_capacity;
}

/* Index only slots published into a known-empty private arena. A zero
 * high-water disables the index on release or with external storage.
 * Growth preserves slot numbers. GC rewrites values, never field keys.
 * The first publish after a new allocation resets the directory. */
_Static_assert(GSC_STATE_FIELD_OWNED_LIMIT<=UINT16_MAX,"one-based field slots");
static int state_fields_indexed(const GscRuntime *r){
    int bound=r->state_field_scan_end_plus1;
    return bound>1 && bound==r->field_index_end_plus1 &&
           bound-1<=r->state_field_capacity && r->state_field_capacity<=GSC_STATE_FIELD_OWNED_LIMIT;
}
/* Lower bound on the first unoccupied field in the same private
 * directory. No field pointer or value survives a reserve. In a sparse
 * arena the bound may be below the first hole but never above it.
 * Unindexed or external storage always starts from physical slot zero. */
static int state_fields_search_start(const GscRuntime *r){
    if(!state_fields_indexed(r))return 0;
    return (unsigned)r->field_dense_prefix<(unsigned)r->field_index_end_plus1?r->field_dense_prefix:0;
}
/* Controls can be enabled by BSP promotion. A prefix folded the same
 * way as control_field_equal groups candidates for both policies.
 * The caller still compares the entire name and owner, including the
 * generation and epoch. Never treat a bucket hit as a match. */
static unsigned state_field_bucket(int kind,uint32_t owner,const char *name){
    unsigned key=(unsigned)kind*37u+owner,n;
    for(n=0;n<16&&name[n];n++){
        unsigned c=(unsigned char)name[n];
        if(c>='A'&&c<='Z')c+='a'-'A';
        key=key*33u+c;
    }
    return (key^(key>>11))%GSC_STATE_FIELD_BUCKET_COUNT;
}
static unsigned state_field_slot_bucket(const StateField *field){
    int kind=field->owner_kind;
    return state_field_bucket(kind,kind==V_LEVEL?0:
        kind==V_HUDELEM?field->hud_owner.index:
        kind==V_VEHICLE_NODE?field->vehicle_owner.index:
        kind==V_NODE?field->node_owner.index:
        (kind==V_STRUCT||kind==V_ANIM)?field->struct_owner:field->owner.slot,field->name);
}
/* Ascending chains preserve the first matching slot even after a hole
 * is reused below an existing match. Unexpected metadata abandons this
 * accelerator for the rest of the arena lifetime. */
static uint16_t *state_field_link(GscRuntime *r,unsigned bucket,int index){
    uint16_t *link=r->field_heads+bucket;
    int previous=0;
    while(*link){
        int slot=*link;
        if(slot<=previous||slot>=r->state_field_scan_end_plus1)return NULL;
        if(slot>index)break;
        previous=slot;link=r->field_next+slot-1;
    }
    return link;
}
static int state_field_reindex(GscRuntime *r,int index,const StateField *next){
    const StateField *old=r->state_fields+index;
    uint16_t *link;
    unsigned bucket=next&&next->used?state_field_slot_bucket(next):GSC_STATE_FIELD_BUCKET_COUNT;
    if(r->state_field_scan_end_plus1==1&&r->state_field_capacity<=GSC_STATE_FIELD_OWNED_LIMIT){
        memset(r->field_array_bits,0,sizeof(r->field_array_bits));
        r->field_dense_prefix=0;
        memset(r->field_heads,0,sizeof(r->field_heads));
        memset(r->field_next,0,sizeof(r->field_next));
    }else if(!state_fields_indexed(r))return 0;
    if(old->used){
        unsigned prior=state_field_slot_bucket(old);
        link=state_field_link(r,prior,index);
        if(!link||*link!=index+1)return 0;
        if(prior==bucket)return 1;
        *link=r->field_next[index];r->field_next[index]=0;
    }
    if(bucket!=GSC_STATE_FIELD_BUCKET_COUNT){
        link=state_field_link(r,bucket,index);
        if(!link||*link==index+1)return 0;
        r->field_next[index]=*link;*link=(uint16_t)(index+1);
    }
    return 1;
}
static void state_field_publish(GscRuntime*r,int index,const StateField*field){
    int indexed=state_field_reindex(r,index,field);
    r->state_fields[index]=*field;
    /* Use the same ownership gate as ordered field lookup. The private
     * arena preserves slot numbers through growth. GC remaps array IDs
     * in place but cannot add a handle or change a value's kind. */
    if(indexed){
        uint32_t bit=(uint32_t)1<<(index&31);
        /* For out-of-order bulk publications extend by at most one.
         * Do not turn repeated reuse of a low slot into a tail scan. */
        if(!field->used){
            if(index<r->field_dense_prefix)r->field_dense_prefix=index;
        }else if(index==r->field_dense_prefix)r->field_dense_prefix=index+1;
        if(field->used&&field->value.kind==V_ARRAY)r->field_array_bits[index>>5]|=bit;
        else r->field_array_bits[index>>5]&=~bit;
    }
    if(r->state_field_scan_end_plus1>0&&index>=r->state_field_scan_end_plus1-1)
        r->state_field_scan_end_plus1=index+2;
    r->field_index_end_plus1=indexed?r->state_field_scan_end_plus1:0;
}
static void state_field_erase(GscRuntime*r,int index){
    if(!state_field_reindex(r,index,NULL))r->field_index_end_plus1=0;
    else r->field_array_bits[index>>5]&=~((uint32_t)1<<(index&31));
    if(state_fields_indexed(r)&&index<r->field_dense_prefix)r->field_dense_prefix=index;
    memset(r->state_fields+index,0,sizeof(*r->state_fields));
}
/* Ascending physical order is significant for root traversal and diagnostics.
 * Only call on the same indexed arena, between callbacks. Storage without
 * that proof continues to use the complete field walk. */
static int state_array_field_next(const GscRuntime *r,int n,int end){
    while(n<end){
        uint32_t bits=r->field_array_bits[n>>5]>>(n&31);
        if(bits){
            while(!(bits&1u)){bits>>=1;n++;}
            return n<end?n:end;
        }
        n=(n|31)+1;
    }
    return end;
}
