/* Diagnostic only. The arena is full. Mark the committed state in private
 * storage and attach counts to the original failure. No collection/remap,
 * VM mutation, external callback, retry or change to the commit boundary. */
static int r238_capacity_report550(GscRuntime*r,const R238ArrayStage*s,int line){
 ArrayCollection c;
 int n,roots,live,used=0,links=0,vectors=0,fields,locals,suspended,waits=0,pins=0;
 if(r->array_count<0||r->array_count>GSC_ARRAY_CONTAINER_CAPACITY||
    r->array_entry_count<0||r->array_entry_count>GSC_ARRAY_ENTRY_CAPACITY)goto invalid;
 memset(&c,0,sizeof(c));array_collect_roots(r,&c);roots=c.count;
 array_collect_mark_graph(r,&c);if(c.failed)goto invalid;live=c.count;
 for(n=0;n<r->array_entry_count;n++){
  ArrayEntry *member=r->array_entries+n;
  if(member->owner<1||member->owner>r->array_count)goto invalid;
  if(!c.marked[member->owner-1])continue;
  ++used;links+=member->value.kind==V_ARRAY;vectors+=member->value.kind==V_VECTOR;
 }
 memset(&c,0,sizeof(c));
 if(r->game_array_enabled)array_collect_value(r,&c,&r->game_array_root);
 for(n=0;n<r->state_field_capacity;n++)if(r->state_fields[n].used)
  array_collect_value(r,&c,&r->state_fields[n].value);
 array_collect_mark_graph(r,&c);if(c.failed)goto invalid;fields=c.count;
 memset(&c,0,sizeof(c));
 for(n=0;n<r->task_count;n++){
  Task*t=task_at(r,n);
  pins+=t->host_entry_pins!=0;
  if(t->status==TASK_DEAD)continue;
  waits+=t->status==TASK_EVENT;
  if(!array_task_handles(r,t,array_collect_handle,&c))goto invalid;
 }
 array_collect_mark_graph(r,&c);if(c.failed)goto invalid;locals=c.count;
 memset(&c,0,sizeof(c));
 if(!stack_wait_archive_handles(r,array_collect_handle,&c))goto invalid;
 array_collect_mark_graph(r,&c);if(c.failed)goto invalid;suspended=c.count;
 return rfail(r,line,"R238 array COW container capacity E0552 a=%d/%d/%d m=%d/%d/%d root=%d owners=%d/%d/%d kinds=%d/%d event=%d barrier=%d/%d/%d",
  live,r->array_count,s->arrays,used,r->array_entry_count,s->entries,roots,fields,locals,suspended,links,vectors,waits,
  (int)r->r243_thread_start_depth,pins,r->array_dispatch_root==r->executing_task);
invalid:
 return rfail(r,line,"R238 array COW container capacity E0552 invalid census");
}
