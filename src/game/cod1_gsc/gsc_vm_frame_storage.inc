/* A Frame header is stable for the life of its Task. Only entered frames
 * allocate backing storage. Reserving a physical slot never allocates. */
static void frame_release(Frame *f) {
    int i;
    if(f->compact){
        for(i=0;i<f->local_count;i++)stack_value_clear(f->compact->strings,&f->compact->values[i]);
        GSC_RUNTIME_FREE(f->compact);
    }
    GSC_RUNTIME_FREE(f->classic);
    memset(f,0,sizeof(*f));
}
/* Host callbacks can cancel exactly the task currently borrowing a frame.
 * Stop logical execution now. Reclaim the backing after that call unwinds. */
static void task_retire_frames(Task *t) {
    stack_wait_queue_retire(t);
    if(t->depth){
        int i;
        for(i=0;i<t->depth;i++)t->frames[i].allocation=0;
        t->retired_depth=t->depth;
        t->depth=0;
    }
}
static void task_frames_clear(Task *t) {
    stack_wait_queue_retire(t);
    int i=t->depth>t->retired_depth?t->depth:t->retired_depth;
    while(i>0)frame_release(&t->frames[--i]);
    t->depth=t->retired_depth=0;
}
static int frame_local_read(GscRuntime *r,const Frame *f,int index,Value *out) {
    if(index<0 || index>=f->local_count)return rfail(r,0,"invalid local slot");
    if(f->compact){
        if(stack_value_read(f->compact->strings,&f->compact->values[index],out))return 1;
        return rfail(r,0,"invalid compact local");
    }
    *out=f->classic->locals[index].value;
    return 1;
}
#if defined(GSC_FRAME_ARRAY_ROOTS)
/* Shared by interpreter assignments and the campaign wait payload.
 * Frame release resets the complete header before any subsequent push. */
static void frame_classic_value_store(Frame *f,int index,const Value *value) {
    Value *dest=&f->classic->locals[index].value;
    *dest=*value;
    if((unsigned)index<32u){
        uint32_t bit=(uint32_t)1<<index;
        if(dest->kind==V_ARRAY)f->classic_nonarrays&=~bit;
        else f->classic_nonarrays|=bit;
    }
}
#endif
static int frame_local_store(GscRuntime *r,Frame *f,int index,const Value *value,int line) {
    StackValue fresh={0};
    if(index<0 || index>=f->local_count)return rfail(r,line,"invalid local slot");
#if defined(GSC_FRAME_ARRAY_ROOTS)
    if(value&&value->kind==V_ARRAY)array_task_store(r,f);
#endif
    if(f->compact){
        if(!stack_value_pack(f->compact->strings,value,&fresh))return rfail(r,line,"cannot store compact local");
        stack_value_clear(f->compact->strings,&f->compact->values[index]);
        f->compact->values[index]=fresh;
#if defined(GSC_FRAME_ARRAY_ROOTS)
    }else frame_classic_value_store(f,index,value);
#else
    }else f->classic->locals[index].value=*value;
#endif
    return 1;
}
static int stack_reserve_key(GscRuntime *r,Frame *f,int key,int line) {
    int slot=stack_local_slot(f,key);
    if(slot>=0)return slot;
    if(!f->compact || key<0 || key>=f->compact->layout->count){
        rfail(r,line,"local key outside compiled scope");return -1;
    }
    if(f->local_count>=MAX_LOCALS){rfail(r,line,"local limit");return -1;}
    slot=f->local_count++;
    f->compact->slots[key]=(unsigned char)(slot+1);
    return slot;
}
static int frame_local_reserve(GscRuntime *r,Frame *f,const char *name,int line) {
    int slot;
    if(strlen(name)>=sizeof(((Local*)0)->name)){rfail(r,line,"local name too long");return -1;}
    if(f->compact)return stack_reserve_key(r,f,stack_local_key(f->compact->layout,name),line);
    slot=frame_local_find55(f,name,0);
    if(slot>=0)return slot;
    if(!f->classic || f->local_count>=MAX_LOCALS){rfail(r,line,"local limit");return -1;}
    slot=f->local_count++;
    memcpy(f->classic->locals[slot].name,name,strlen(name)+1);
    return slot;
}
