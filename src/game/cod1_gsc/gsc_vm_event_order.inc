/* Two head insertions in ENGINE. Notify visits the newest subscription
 * first. The bucket then resumes the oldest surviving subscription first.
 * Links exist only inside the callback-free part of one delivery. */
static Task *payload_merge(Task *a,Task *b){
    Task *head=NULL,**out=&head;
    while(a&&b){
        Task **pick=a->blast_wait_serial>b->blast_wait_serial?&a:&b;
        *out=*pick;
        *pick=(*pick)->delivery_next;
        out=&(*out)->delivery_next;
    }
    *out=a?a:b;
    return head;
}
static Task *payload_descending(Task *list){
    /* At most INT_MAX live tasks. One run per bit of the task count. */
    Task *run[sizeof(unsigned)*8]={0},*next,*head=NULL;
    size_t i;
    while(list){
        next=list->delivery_next;list->delivery_next=NULL;
        for(i=0;run[i];++i){
            list=payload_merge(list,run[i]);run[i]=NULL;
        }
        run[i]=list;list=next;
    }
    for(i=0;i<sizeof(run)/sizeof(run[0]);++i)if(run[i])head=payload_merge(head,run[i]);
    return head;
}
static Task *payload_pop(Task **list){
    Task *t=*list;
    *list=t->delivery_next;t->delivery_next=NULL;
    return t;
}
