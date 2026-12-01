static int stack_local_key(const StackLocalLayout *layout,const char *name){
    int i;
    for(i=0;i<layout->count;i++)if(!strcmp(layout->names[i],name))return i;
    return -1;
}
static int stack_local_slot(const Frame *f,int key){
    if(!f->compact || key<0 || key>=f->compact->layout->count)return -1;
    return (int)f->compact->slots[key]-1;
}
static size_t stack_local_cell_capacity(const StackLocalLayout *layout){
    return layout->count<MAX_LOCALS?(size_t)layout->count:MAX_LOCALS;
}
static size_t stack_local_storage_bytes(const StackLocalLayout *layout){
    return sizeof(StackLocalFrame)+stack_local_cell_capacity(layout)*sizeof(StackValue)+(size_t)layout->count;
}
static void stack_local_init_storage(StackLocalFrame *storage,const StackLocalLayout *layout,StackStrings *strings){
    storage->layout=layout;
    storage->strings=strings;
    storage->slots=(unsigned char *)(storage->values+stack_local_cell_capacity(layout));
}
static size_t stack_local_frame_bytes(const Frame *f){
    return f->compact ? stack_local_storage_bytes(f->compact->layout) : 0;
}
static int frame_local_find55(const Frame *f,const char *name,int reverse){
    if(f->compact)return stack_local_slot(f,stack_local_key(f->compact->layout,name));
    return f->classic?frame_classic_find55(f->classic->locals,f->local_count,name,reverse):-1;
}
