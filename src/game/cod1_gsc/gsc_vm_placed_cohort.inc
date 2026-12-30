/* A same-allocation continuation witness, not a serialization or a scheduler.
 * Only real canonical INIT/pop + released entry + synchronous native return
 * can publish it. Generic entry, factory and final nochild gates stay separate. */
#include "gsc_postcohort_private.h"
#include "../../qcommon/cod1_exact_bytes_r242.h"
#include "gsc_vm_cohort_storage.inc"
enum {PLACED_COHORT_READY=1,PLACED_COHORT_AITYPED,PLACED_COHORT_BUSY,PLACED_COHORT_FAILED,PLACED_COHORT_POST,PLACED_COHORT_LATE,PLACED_COHORT_LATE_DONE};
typedef struct {void *bytes;size_t size;int held;} PlacedFrameImage;
typedef struct {int slot;Task*allocation;unsigned char*task_bytes;unsigned char*results_bytes;
 StackTask *stack_state; StackValue *operands; int operands_held;
 PlacedFrameImage frames[MAX_FRAMES];
} PlacedCohortMember;
typedef struct {GscMapExecutionCertificate map;GscEntityExecutionCertificate actor;} PlacedCohortReader;
struct PlacedCohortWitness {
 int reader_count;PlacedCohortReader*readers;
 int phase,count,checking,now,bucket,cadence,frame_open,frame_target,start_draining,frame_budget,late_call;
 uint32_t row;uint64_t owner,instance,program_id,catalog,next_serial,insertion,frame_generation,time_root;
 const GscProgram*program;GscMapExecutionCertificate map,anim_map;
 GscEntityRef entity;GscEntityExecutionCertificate certificate;
 uint64_t aitype_serial;PlacedCohortMember*members;PlacedCohortWitness*pending;PlacedCohortStorage*storage;
};
static int placed_cohort_directory_valid(const GscRuntime *r){
 return r->extra_capacity>=0&&r->extra_capacity<=INT_MAX-GSC_LIFETIME_TASK_CAPACITY&&
  !!r->extra_tasks==!!r->extra_capacity&&(!r->extra_capacity||r->lifetime_enabled)&&
  r->task_count>=0&&r->task_count<=task_directory_limit(r);
}
struct PlacedCohortPost {
 GscRuntime*r;PlacedCohortWitness*prior,*candidate;int active,checking;
 const GscPlacedInitRun*run;GscPlacedInitRun seal;
 GscEntityExecutionCertificate certificate;GscPlacedCohortPostHost host;
 const GscPlacedCohortPostHost*input;const void*authority;
};
/* A byte image alone cannot witness string identity. An atom slot can be
 * reused between two callbacks. Hold a reference for each active string
 * in the image, including suspended operands above a caller's base. */
static int placed_copy_cells(StackStrings *pool,StackValue *to,const StackValue *from,int count,int *held){
 int i;
 for(i=0;i<count;i++){
  memset(to+i,0,sizeof(*to));
  if(!stack_value_copy(pool,to+i,from+i))return 0;
  ++*held;
 }
 return 1;
}
static void placed_release_cells(StackStrings *pool,StackValue *cells,int count){
 int i;for(i=0;i<count;i++)stack_value_clear(pool,cells+i);
}
static void placed_cohort_free(GscRuntime*r,PlacedCohortWitness*w){int n,f;if(!w)return;
 placed_cohort_free(r,w->pending);w->pending=NULL;cohort_storage_free(r,w->storage);w->storage=NULL;
 for(n=0;n<w->count;n++){PlacedCohortMember *m=w->members+n;
  for(f=0;f<MAX_FRAMES;f++){
   PlacedFrameImage *image=m->frames+f;
   if(image->held)placed_release_cells(&r->stack_strings,((StackLocalFrame*)image->bytes)->values,image->held);
   GSC_RUNTIME_FREE(image->bytes);
  }
  placed_release_cells(&r->stack_strings,m->operands,m->operands_held);
  GSC_RUNTIME_FREE(m->task_bytes);GSC_RUNTIME_FREE(m->results_bytes);
  GSC_RUNTIME_FREE(m->stack_state);GSC_RUNTIME_FREE(m->operands);}
 GSC_RUNTIME_FREE(w->readers);GSC_RUNTIME_FREE(w->members);GSC_RUNTIME_FREE(w);
}
static int placed_cohort_destructing(GscRuntime*r){
 if(r->placed_cohort_post||(r->placed_cohort&&(r->placed_cohort->phase==PLACED_COHORT_BUSY||r->placed_cohort->phase==PLACED_COHORT_LATE))){
  rfail(r,0,"placed cohort runtime destruction during transaction");return 1;}return 0;
}
/* Conservative address envelope of every frame/operand allocation ever
 * attached to this runtime. Actual ownership in its holes is determined
 * from live pointers. No allocator/generation callbacks occur here. */
static void stack_owners_track(GscRuntime*r,const void*p,size_t bytes){
 uintptr_t start=(uintptr_t)p,end;
 if(!start||!bytes)return;
 end=bytes-1>UINTPTR_MAX-start?UINTPTR_MAX:start+bytes-1;
#if defined(C1_VM_STACK_OWNER_GAP) && C1_VM_STACK_OWNER_GAP
 /* Split the historical envelope at a fixed object in this translation
  * unit. Its address only selects the split. Every actual owner narrows
  * the open interval, including synthetic or image-backed allocations.
  * A pre-populated envelope without tracked endpoints stays disabled. */
 {
  const uintptr_t split=(uintptr_t)&r243_time_root_registry;
  if(!r->stack_owners_lo&&!r->stack_owners_hi)r->stack_gap_right=UINTPTR_MAX;
  if(bytes>UINTPTR_MAX-start||(start<=split&&end>=split))r->stack_gap_right=0;
  else if(end<split){
   if(end>r->stack_gap_left)r->stack_gap_left=end;
  }else if(start<r->stack_gap_right)r->stack_gap_right=start;
 }
#endif
 if(!r->stack_owners_lo||start<r->stack_owners_lo)r->stack_owners_lo=start;
 if(end>r->stack_owners_hi)r->stack_owners_hi=end;
}
/* A retired task can still have frame storage pinned by a synchronous host
 * callback. These frames remain private until the actual teardown. */
static int placed_owned_depth(const Task *t){
 return t->depth>t->retired_depth?t->depth:t->retired_depth;
}
/* -1 always private, 0 outside the historical envelope, 1 needs
 * a live walk. A retired address in a hole still checks Task depth. */
static GSC_STATE_INLINE int stack_owner_query(const GscRuntime*r,const void*p,size_t size){
 uintptr_t start=(uintptr_t)p;
 if(!p||!size)return 0;
 if(stack_wait_archive_private(r,p,size))return -1;
 if(stack_strings_private(&r->stack_strings,p,size))return -1;
 if(start>UINTPTR_MAX-size)return -1;
 if(!r->stack_owners_lo||start>r->stack_owners_hi||
    (start<r->stack_owners_lo&&size<=r->stack_owners_lo-start))return 0;
 return 1;
}
static GSC_STATE_INLINE int stack_owner_hits(const void*p,size_t n,const void*q,size_t m,
 const void*owned,size_t bytes){
 return Cod1ModelStringOverlap(p,n,owned,bytes)||(q&&Cod1ModelStringOverlap(q,m,owned,bytes));
}
#if defined(C1_VM_STACK_OWNER_GAP) && C1_VM_STACK_OWNER_GAP
/* Positive answers are a proof of disjointness only for the allocations
 * sent through stack_owners_track. The ordinary gate still owns archives,
 * strings and overflow. Check each range separately, never the gap between
 * query arguments. A zero upper bound always forces the exact walk. */
static GSC_STATE_INLINE int stack_owner_gap_contains(const GscRuntime*r,const void*p,size_t n){
 const uintptr_t a=(uintptr_t)p;
 return a>r->stack_gap_left&&a<r->stack_gap_right&&n<=r->stack_gap_right-a;
}
/* A query in the old envelope must still refuse malformed depths, even
 * with no overlapping frame. Re-read all tasks, including retired slots.
 * No frame, operand or Task pointer survives the call. */
static int stack_owner_depth_invalid(const GscRuntime*r){
 int i;
 for(i=0;i<r->task_count;i++){
  const Task*t=task_at(r,i);
  if(t&&(unsigned)placed_owned_depth(t)>MAX_FRAMES)return 1;
 }
 return 0;
}
#endif
/* p and optional q have independently passed the same envelope gate.
 * While visiting each owner compare both ranges, never their hull. */
static GSC_STATE_INLINE int stack_owner_walk(const GscRuntime*r,const void*p,size_t size,
 const void*q,size_t bytes){
 int n,f;
#if defined(C1_VM_STACK_OWNER_GAP) && C1_VM_STACK_OWNER_GAP
 if(stack_owner_gap_contains(r,p,size)&&(!q||stack_owner_gap_contains(r,q,bytes)))
  return stack_owner_depth_invalid(r);
#endif
 for(n=0;n<r->task_count;n++){
  const Task *t=task_at(r,n);int owned;
  if(!t)continue;
  owned=placed_owned_depth(t);if(owned<0||owned>MAX_FRAMES)return 1;
  if(t->stack&&(stack_owner_hits(p,size,q,bytes,t->stack,sizeof(*t->stack))||
      stack_owner_hits(p,size,q,bytes,t->stack->values,(size_t)t->stack->capacity*sizeof(*t->stack->values))))return 1;
  for(f=0;f<owned;f++){
   const Frame *frame=t->frames+f;
   if(frame->compact&&stack_owner_hits(p,size,q,bytes,frame->compact,stack_local_frame_bytes(frame)))return 1;
   if(frame->classic&&stack_owner_hits(p,size,q,bytes,frame->classic,sizeof(*frame->classic)))return 1;
  }
 }
 return 0;
}
static int stack_frame_owners_private(const GscRuntime*r,const void*p,size_t size){
 int gate=stack_owner_query(r,p,size);
 return gate<0||(gate&&stack_owner_walk(r,p,size,NULL,0));
}
static int placed_cohort_witness_private(const PlacedCohortWitness*w,const void*p,size_t size){int n,f;
 if(!w)return 0;if(cohort_storage_private(w->storage,p,size)||Cod1ModelStringOverlap(p,size,w,sizeof(*w))||
  Cod1ModelStringOverlap(p,size,w->readers,(size_t)w->count*sizeof(*w->readers))||
  Cod1ModelStringOverlap(p,size,w->members,(size_t)w->count*sizeof(*w->members)))return 1;
 for(n=0;n<w->count;n++)if(Cod1ModelStringOverlap(p,size,w->members[n].allocation,sizeof(Task))||
  (w->members[n].task_bytes&&((const Task*)w->members[n].task_bytes)->results&&Cod1ModelStringOverlap(p,size,((const Task*)w->members[n].task_bytes)->results,sizeof(ResultsTask)))||
  (w->members[n].stack_state &&
   (Cod1ModelStringOverlap(p,size,w->members[n].stack_state,sizeof(StackTask)) ||
    Cod1ModelStringOverlap(p,size,((const Task*)w->members[n].task_bytes)->stack,sizeof(StackTask)) ||
    Cod1ModelStringOverlap(p,size,w->members[n].stack_state->values,(size_t)w->members[n].stack_state->capacity*sizeof(StackValue)) ||
    Cod1ModelStringOverlap(p,size,w->members[n].operands,(size_t)w->members[n].stack_state->count*sizeof(StackValue)))) ||
  Cod1ModelStringOverlap(p,size,w->members[n].task_bytes,sizeof(Task))||
  (w->members[n].results_bytes&&Cod1ModelStringOverlap(p,size,w->members[n].results_bytes,sizeof(ResultsTask))))return 1;
 for(n=0;n<w->count;n++){
  const PlacedCohortMember *m=w->members+n;const Task *saved=(const Task*)m->task_bytes;
  if(!saved)continue;
  for(f=0;f<placed_owned_depth(saved);f++){
   const Frame *frame=saved->frames+f;const PlacedFrameImage *image=m->frames+f;
   const void *previous=frame->compact?(const void*)frame->compact:(const void*)frame->classic;
   if(Cod1ModelStringOverlap(p,size,image->bytes,image->size)||
      Cod1ModelStringOverlap(p,size,previous,image->size))return 1;
  }
 }
 return placed_cohort_witness_private(w->pending,p,size);
}
static int placed_cohort_private(const GscRuntime*r,const void*p,size_t size){return r&&
 (placed_cohort_witness_private(r->placed_cohort,p,size)||
  (r->placed_cohort_post&&Cod1ModelStringOverlap(p,size,r->placed_cohort_post,sizeof(*r->placed_cohort_post))));}
static int placed_cohort_quiet(GscRuntime*r){return r&&r->started&&!r->error[0]&&!r->bsp_construction_only&&r->lifetime_enabled&&
 !r->advancing&&!r->executing_task&&!r->entity_entry_depth&&!r->execution_budget&&!r->entity_sequence_busy&&
 !r->entity_prepare_busy&&!r->entity_certificate_busy&&!r->entity_inheritance_busy&&!r->entity_field_busy&&!r->entity_method_busy&&
 (!r->r243_controller_enabled||placed_controller_idle(r))&&!r->placed_return&&!r->placed_init_initial_scope;}
static void placed_cohort_clock(GscRuntime*r,PlacedCohortWitness*w){
 w->instance=r->array_token;w->program=r->program;w->program_id=gsc_runtime_program_identity(r);w->catalog=r->animation_namespace.identity;
 w->now=r->now_ms;w->bucket=r237_bucket(r);w->cadence=r->cadence_drain_ms;w->next_serial=r->next_serial;
 w->insertion=r->r237_next_insertion;w->frame_generation=r->r237_frame_generation;w->time_root=r->r237_frame_time_root;
 w->frame_open=r->r237_frame_open;w->frame_target=r->r237_frame_target_ms;w->start_draining=r->r237_start_draining;w->frame_budget=r->r237_frame_budget;
 w->anim_map=r->anim_data;
}
static int placed_frame_snapshot(GscRuntime *r,const Frame *frame,PlacedFrameImage *image){
 const void *allocation;
 if(!!frame->compact==!!frame->classic||frame->local_count<0||frame->local_count>MAX_LOCALS)return 0;
 if(frame->compact){
  if(!frame->compact->layout||frame->local_count>frame->compact->layout->count||
     frame->compact->strings!=&r->stack_strings)return 0;
  allocation=frame->compact;image->size=stack_local_frame_bytes(frame);
 }
 else{allocation=frame->classic;image->size=sizeof(*frame->classic);}
 if(!image->size)return 0;
 image->bytes=GSC_RUNTIME_CALLOC(1,image->size);if(!image->bytes)return 0;
 memcpy(image->bytes,allocation,image->size);
 return !frame->compact||placed_copy_cells(&r->stack_strings,((StackLocalFrame*)image->bytes)->values,
                                        frame->compact->values,frame->local_count,&image->held);
}
/* No foreign callbacks here. Compare Task first; a retired task may have freed
 * its Results allocation. Never dereference a saved Results pointer. */
static int placed_cohort_same(GscRuntime*r,const PlacedCohortWitness*w,int extras,int births){int n,k,live=0;
 if(!r||!w||r->error[0]||(w->storage&&!cohort_storage_same(r,w->storage))||r->array_token!=w->instance||r->program!=w->program||gsc_runtime_program_identity(r)!=w->program_id||
  r->animation_namespace.identity!=w->catalog||r->now_ms!=w->now||r237_bucket(r)!=w->bucket||r->cadence_drain_ms!=w->cadence||
  r->r237_frame_generation!=w->frame_generation||r->r237_frame_time_root!=w->time_root||r->r237_frame_open!=w->frame_open||
  r->r237_frame_target_ms!=w->frame_target||r->r237_start_draining!=w->start_draining||r->r237_frame_budget!=w->frame_budget||
  memcmp(&r->anim_data,&w->anim_map,sizeof(w->anim_map))||
  (births&&(r->next_serial!=w->next_serial||r->r237_next_insertion!=w->insertion))||
  !placed_cohort_directory_valid(r)||w->count<0||w->count>r->task_count||
  (w->count&&!w->members))return 0;
 for(n=0;n<w->count;n++){const PlacedCohortMember*m=&w->members[n];Task*t;
  if(m->slot<0||m->slot>=r->task_count||(t=task_at(r,m->slot))!=m->allocation||!t||
   !R242ExactATRBytesEqual(t,m->task_bytes,sizeof(*t))||t->status==TASK_DEAD)return 0;
  /* The task header includes the allocation generation and pointer for each
   * frame. A cancelled, popped or reused frame cannot reach this dereference. */
  for(k=0;k<placed_owned_depth(t);k++){
   const Frame *frame=t->frames+k;const PlacedFrameImage *image=m->frames+k;
   if(frame->compact&&frame->compact->layout!=((const StackLocalFrame*)image->bytes)->layout)return 0;
   if(!R242ExactATRBytesEqual(frame->compact?(const void*)frame->compact:(const void*)frame->classic,
                              image->bytes,image->size))return 0;
  }
  if(t->stack && (!m->stack_state || memcmp(t->stack,m->stack_state,sizeof(*t->stack)) ||
     (t->stack->count && memcmp(t->stack->values,m->operands,(size_t)t->stack->count*sizeof(*m->operands)))))return 0;
  if(t->results&&(!m->results_bytes||!R242ExactATRBytesEqual(t->results,m->results_bytes,sizeof(*t->results))))return 0;
 }
 /* Snapshot members are appended in slot order. Every one was just
  * checked above, and no callback can change the directory between scans. */
 for(n=0,k=0;n<r->task_count;n++){Task*t=task_at(r,n);if(!t)return 0;if(t->status==TASK_DEAD)continue;live++;
  if(k<w->count&&w->members[k].slot==n)k++;
  else if(!extras||t->serial<w->next_serial)return 0;
 }
 return extras?live>=w->count:live==w->count;
}
/* Store a dense program of distinct checks with each immutable snapshot.
 * Each row preserves the first original slot for both kinds of owner.
 * The primary map is always read first. A zero receipt/serial has no call.
 * No successful read or permission survives a callback. */
static int placed_cohort_index(PlacedCohortWitness*w){
 int i,k;
 if(!w->count)return 1;
 if((size_t)w->count>SIZE_MAX/sizeof(*w->readers))return 0;
 w->readers=GSC_RUNTIME_CALLOC((size_t)w->count,sizeof(*w->readers));
 if(!w->readers)return 0;
 for(i=0;i<w->count;i++){
  const Task*t=(const Task*)w->members[i].task_bytes;
  int map=t->map_certificate.receipt&&memcmp(&t->map_certificate,&w->map,sizeof(w->map));
  int actor=t->certificate.serial!=0;
  for(k=0;k<w->reader_count&&(map||actor);k++){
   const PlacedCohortReader*old=w->readers+k;
   if(map&&!memcmp(&t->map_certificate,&old->map,sizeof(old->map)))map=0;
   if(actor&&!memcmp(&t->certificate,&old->actor,sizeof(old->actor)))actor=0;
  }
  if(map||actor){
   PlacedCohortReader*next=w->readers+w->reader_count++;
   if(map)memcpy(&next->map,&t->map_certificate,sizeof(next->map));
   if(actor)memcpy(&next->actor,&t->certificate,sizeof(next->actor));
  }
 }
 return 1;
}
static PlacedCohortWitness*placed_cohort_snapshot(GscRuntime*r,uint64_t owner,uint32_t row,const GscEntityExecutionCertificate*c,const GscMapExecutionCertificate*map){
 PlacedCohortWitness*w;int n,f,k=0,count=0;
 if(!placed_cohort_directory_valid(r)||r->next_serial==UINT64_MAX)return NULL;
 for(n=0;n<r->task_count;n++){
  const Task*t=task_at(r,n);if(!t)return NULL;
  if(t->status!=TASK_DEAD)count++;
 }
 if((size_t)count>SIZE_MAX/sizeof(*w->members))return NULL;
 w=GSC_RUNTIME_CALLOC(1,sizeof(*w));if(!w)return NULL;w->count=count;w->owner=owner;w->row=row;w->entity=c->owner;w->certificate=*c;w->map=*map;
 placed_cohort_clock(r,w);
 if(count){w->members=GSC_RUNTIME_CALLOC((size_t)count,sizeof(*w->members));if(!w->members){w->count=0;placed_cohort_free(r,w);return NULL;}}
 for(n=0;n<r->task_count;n++){Task*t=task_at(r,n);PlacedCohortMember*m;if(t->status==TASK_DEAD)continue;
  if(k>=count||t->depth<0||t->retired_depth<0||placed_owned_depth(t)>MAX_FRAMES)goto fail;m=&w->members[k++];m->slot=n;m->allocation=t;m->task_bytes=GSC_RUNTIME_CALLOC(1,sizeof(*t));if(!m->task_bytes)goto fail;
  memcpy(m->task_bytes,t,sizeof(*t));
  for(f=0;f<placed_owned_depth(t);f++)if(!placed_frame_snapshot(r,t->frames+f,m->frames+f))goto fail;
  if(t->stack){
   if(t->stack->count<0||t->stack->count>t->stack->capacity||
      (t->stack->count&&(!t->stack->values||t->stack->strings!=&r->stack_strings)))goto fail;
   m->stack_state=GSC_RUNTIME_CALLOC(1,sizeof(*m->stack_state));
   if(!m->stack_state)goto fail;
   *m->stack_state=*t->stack;
   if(t->stack->count){
    size_t count=(size_t)t->stack->count;
    m->operands=GSC_RUNTIME_CALLOC(count,sizeof(*m->operands));
    if(!m->operands)goto fail;
    if(!placed_copy_cells(&r->stack_strings,m->operands,t->stack->values,(int)count,&m->operands_held))goto fail;
   }
  }
  if(t->results){m->results_bytes=GSC_RUNTIME_CALLOC(1,sizeof(*t->results));if(!m->results_bytes)goto fail;memcpy(m->results_bytes,t->results,sizeof(*t->results));}
 }
 if(k!=count||!placed_cohort_same(r,w,0,1)||!placed_cohort_index(w))goto fail;return w;
fail:placed_cohort_free(r,w);return NULL;
}
/* An external entry must compare the complete continuation before any
 * callback. An unclassified callback must compare it again before the
 * next one, even if a subsequent provider might undo the mutation.
 * Neither GAME selector below enters Session or retains VM state. */
#if (defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP) || defined(COD1_PLACED_NATIVE_READERS)
extern int G_Cod1PlacedMapRead(GscMapExecutionCertificate);
extern int G_Cod1PlacedActorReader(const GscEntityExecutionCertificate*);
#endif
static int placed_cohort_after(GscRuntime*r,PlacedCohortWitness*w,int extras,int births,int native){
#if defined(COD1_VERIFY_COHORT) && COD1_VERIFY_COHORT
 (void)native;
#else
 if(native)return !r->error[0];
#endif
 return placed_cohort_same(r,w,extras,births);
}
static int placed_cohort_map(GscRuntime*r,PlacedCohortWitness*w,GscMapExecutionCertificate map,
 int extras,int births){
 int native=0,ok;
 r->entity_certificate_busy=1;
#if (defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP) || defined(COD1_PLACED_NATIVE_READERS)
 /* A plan hit is this exact map read. A miss can rebuild the plan and
  * cannot establish purity for its own return. */
 native=G_Cod1PlacedMapRead(map)==1;
#endif
 ok=(native||(map.current&&map.current(map.receipt)==1))&&r->entity_certificate_busy==1;
 r->entity_certificate_busy=0;
 return ok&&placed_cohort_after(r,w,extras,births,native);
}
static int placed_cohort_entity(GscRuntime*r,PlacedCohortWitness*w,const GscEntityExecutionCertificate*input,
 int extras,int births){
 GscEntityExecutionCertificate q;
 int native=0,ok;
 memcpy(&q,input,sizeof(q));
#if (defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP) || defined(COD1_PLACED_NATIVE_READERS)
 /* Read the reservation now, not at snapshot construction. An intervening
  * foreign map or entity reader can change the allocation or its route. */
 native=G_Cod1PlacedActorReader(&q)==1;
#endif
 r->entity_certificate_busy=1;
 ok=q.current&&q.current(&q.owner,q.serial)==1&&r->entity_certificate_busy==1;
 r->entity_certificate_busy=0;
 return ok&&!memcmp(&q,input,sizeof(q))&&placed_cohort_after(r,w,extras,births,native);
}
static int placed_cohort_liveness(GscRuntime*r,PlacedCohortWitness*w,int extras,int births){
 int n,ok,count;
 const PlacedCohortReader*readers;
 uint64_t serial,insertion;
 if(!placed_cohort_same(r,w,extras,births))return 0;
 if(w->checking||r->entity_certificate_busy)return rfail(r,0,"placed cohort allocation query reentered");
 readers=w->readers;count=w->reader_count;
 if(count<0||count>w->count||(count&&!readers))return rfail(r,0,"placed cohort lost readers");
 w->checking=1;serial=r->next_serial;insertion=r->r237_next_insertion;
 ok=placed_cohort_map(r,w,w->map,extras,births)&&r->next_serial==serial&&r->r237_next_insertion==insertion;
 for(n=0;ok&&n<count;n++){
  const PlacedCohortReader*read=readers+n;
  if(read->map.receipt)ok=placed_cohort_map(r,w,read->map,extras,births)&&
     r->next_serial==serial&&r->r237_next_insertion==insertion;
  if(ok&&read->actor.serial)ok=placed_cohort_entity(r,w,&read->actor,extras,births)&&
     r->next_serial==serial&&r->r237_next_insertion==insertion;
 }
 ok=ok&&w->checking==1&&w->readers==readers&&w->reader_count==count;
 w->checking=0;
 if(!ok)return rfail(r,0,"placed cohort retained allocation retired or callback mutated tasks");
 return 1;
}
static int placed_cohort_buffers(GscRuntime*r,const void**p,const size_t*s,int count){int i,j;
 for(i=0;i<count;i++){if(s[i]&&(!p[i]||!gsc_runtime_storage_separate(r,p[i],s[i])))return 0;
  for(j=0;j<i;j++)if(Cod1ModelStringOverlap(p[i],s[i],p[j],s[j]))return 0;}return 1;
}
static int placed_cohort_fail(GscRuntime*r,char*error,size_t cap,const char*why){
 if(r&&r->placed_cohort)r->placed_cohort->phase=PLACED_COHORT_FAILED;
 if(r&&!r->error[0])rfail(r,0,"%s",why);
 return inherited_entry_error(error,cap,r&&r->error[0]?r->error:why);
}
int gsc_placed_cohort_current(GscRuntime*r,uint64_t owner){PlacedCohortWitness*w=r?r->placed_cohort:NULL;
 if(!w||!owner||owner!=w->owner)return 0;
 if(w->phase==PLACED_COHORT_POST)return 0;
 if(w->phase==PLACED_COHORT_BUSY)return w->pending?placed_cohort_same(r,w->pending,0,1):placed_cohort_same(r,w,1,0);
 return (w->phase==PLACED_COHORT_READY||w->phase==PLACED_COHORT_AITYPED||w->phase==PLACED_COHORT_LATE||w->phase==PLACED_COHORT_LATE_DONE)&&placed_cohort_quiet(r)&&placed_cohort_same(r,w,0,1);
}
int gsc_execute_placed_cohort_aitype(GscRuntime*r,const void*authorityGrant,uint64_t owner,uint32_t row,const GscEntityScriptEntry*input,const GscEntityExecutionCertificate*authority,GscEntityScriptRun*out,char*error,size_t cap){
 PlacedCohortWitness*w=r?r->placed_cohort:NULL;GscEntityScriptEntry entry;GscEntityExecutionCertificate cert;GscEntityScriptRun result;uint64_t birth;int ok;
 const void*p[]={input,authority,out,error};size_t sizes[]={sizeof(*input),sizeof(*authority),sizeof(*out),cap};
 if(!r||!input||!authority||!out||!placed_cohort_buffers(r,p,sizes,4))return 0;
 if(!w||w->phase!=PLACED_COHORT_READY||w->owner!=owner||w->row==UINT32_MAX||row!=w->row+1||
  !placed_cohort_quiet(r)||!placed_cohort_same(r,w,0,1)||!w->next_serial||w->next_serial>=UINT64_MAX-1)
  return placed_cohort_fail(r,error,cap,"next placed aitype lacks exact prior task witness");
 if(!gsc_session_placed_cohort_admit(authorityGrant,r,owner,row,2,input,authority,NULL,NULL,NULL)||!placed_cohort_same(r,w,0,1))
  return placed_cohort_fail(r,error,cap,"next placed aitype has no actual Session row grant");
 entry=*input;cert=*authority;birth=w->next_serial;
 if(!cert.serial||!cert.current||!state_ref_equal(&entry.entity,&cert.owner)||state_ref_equal(&entry.entity,&w->entity))return placed_cohort_fail(r,error,cap,"next placed aitype allocation invalid");
 w->phase=PLACED_COHORT_BUSY;if(!placed_cohort_liveness(r,w,0,1))return placed_cohort_fail(r,error,cap,"prior placed task owner retired");memset(&result,0,sizeof(result));
 ok=execute_entity_values_owned_map_r243(r,&entry,&cert,&w->map,NULL,0,&result,NULL,NULL);*out=result;
 if(!ok||result.status!=GSC_ENTITY_ENTRY_RETURNED||result.task_serial!=birth||r->next_serial!=birth+1||
  !placed_cohort_quiet(r)||!placed_cohort_liveness(r,w,0,0)||
  !gsc_session_placed_cohort_scope(authorityGrant,r,owner,row,2)||r->next_serial!=birth+1||r->r237_next_insertion!=w->insertion||
  memcmp(input,&entry,sizeof(entry))||memcmp(authority,&cert,sizeof(cert)))
  return placed_cohort_fail(r,error,cap,"next placed aitype changed retained tasks or birth counter");
 w->next_serial=r->next_serial;w->row=row;w->entity=entry.entity;w->certificate=cert;w->aitype_serial=result.task_serial;w->phase=PLACED_COHORT_AITYPED;return 1;
}
/* This bridge checks private Session lease data and pointers only.
 * Retained tasks are fenced once on the external entry and immediately
 * after every non-native provider inside placed_cohort_liveness. */
static int placed_cohort_post_scope(const PlacedCohortPost*l,const PlacedCohortPost*entry){
 GscRuntime*r;
 if(!l||!l->active||!l->prior||!l->candidate||!l->run||!l->input)return 0;
 if(entry&&(l->r!=entry->r||l->prior!=entry->prior||l->candidate!=entry->candidate||
    l->authority!=entry->authority||l->run!=entry->run||l->input!=entry->input||
    memcmp(&l->certificate,&entry->certificate,sizeof(l->certificate))))return 0;
 r=l->r;
 return r&&r->placed_cohort_post==l&&r->placed_cohort==l->prior&&
    l->prior->phase==PLACED_COHORT_BUSY&&l->prior->pending==l->candidate&&
    l->candidate->phase==PLACED_COHORT_POST&&
    gsc_session_placed_cohort_scope(l->authority,r,l->candidate->owner,l->candidate->row,1)&&
    placed_cohort_quiet(r)&&!memcmp(l->run,&l->seal,sizeof(l->seal))&&
    !memcmp(l->input,&l->host,sizeof(l->host));
}
static int placed_cohort_post_current(void*ctx){
 PlacedCohortPost*l=ctx,entry;
 int ok,n,covered=0;
 if(!placed_cohort_post_scope(l,NULL))return 0;
 if(l->checking)return rfail(l->r,0,"placed cohort post-entry current reentered");
 memcpy(&entry,l,sizeof(entry));l->checking=1;
 ok=placed_cohort_liveness(entry.r,entry.candidate,0,1)&&placed_cohort_post_scope(l,&entry);
 for(n=0;ok&&n<entry.candidate->reader_count;n++)
  if(!memcmp(&entry.candidate->readers[n].actor,&entry.certificate,sizeof(entry.certificate))){covered=1;break;}
 if(ok&&!covered)ok=placed_cohort_entity(entry.r,entry.candidate,&entry.certificate,0,1);
 ok=ok&&l->checking==1;
 l->checking=0;
 return ok&&placed_cohort_post_scope(l,&entry);
}
int gsc_execute_placed_cohort_init(GscRuntime*r,const void*authorityGrant,uint64_t owner,uint32_t row,const GscEntityRef*input,const GscEntityExecutionCertificate*authority,const GscMapExecutionCertificate*mapInput,const GscPlacedInitReturnHost*popHost,const GscPlacedCohortPostHost*postHost,GscPlacedInitRun*out,char*error,size_t cap){
 PlacedCohortWitness*w=r?r->placed_cohort:NULL,*candidate=NULL;PlacedCohortPost post;GscEntityRef entity;GscEntityExecutionCertificate cert;GscMapExecutionCertificate map;
 GscPlacedInitReturnHost popCopy;GscPlacedCohortPostHost postCopy;GscPlacedInitRun result;int ok;
 const void*p[]={input,authority,mapInput,popHost,postHost,out,error};size_t sizes[]={sizeof(*input),sizeof(*authority),sizeof(*mapInput),sizeof(*popHost),sizeof(*postHost),sizeof(*out),cap};
 if(!r||!owner||!input||!authority||!mapInput||!popHost||!postHost||!out||!placed_cohort_buffers(r,p,sizes,7))return 0;
 if(!placed_cohort_quiet(r)||r->placed_cohort_post||!popHost->invoke||!postHost->invoke||!mapInput->receipt||!mapInput->current||
  !authority->serial||!authority->current||!state_ref_equal(input,&authority->owner))return placed_cohort_fail(r,error,cap,"placed cohort INIT scope or providers invalid");
 entity=*input;cert=*authority;map=*mapInput;popCopy=*popHost;postCopy=*postHost;memset(&result,0,sizeof(result));*out=result;
 if(!w){
  if(row||gsc_active_threads(r))return placed_cohort_fail(r,error,cap,"first cohort INIT must precede retained children");
  w=placed_cohort_snapshot(r,owner,row,&cert,&map);if(!w)return placed_cohort_fail(r,error,cap,"placed cohort initial witness allocation failed");r->placed_cohort=w;
 }else if(w->phase!=PLACED_COHORT_AITYPED||w->owner!=owner||w->row!=row||!w->aitype_serial||
  !state_ref_equal(&w->entity,&entity)||memcmp(&w->certificate,&cert,sizeof(cert))||memcmp(&w->map,&map,sizeof(map))||!placed_cohort_same(r,w,0,1))
  return placed_cohort_fail(r,error,cap,"placed cohort INIT lacks its actual ordered aitype");
 if(!gsc_session_placed_cohort_admit(authorityGrant,r,owner,row,1,NULL,&cert,&map,popHost,postHost))return placed_cohort_fail(r,error,cap,"cohort INIT has no actual Session native grant");
 w->phase=PLACED_COHORT_BUSY;
 if(!placed_cohort_liveness(r,w,0,1))return placed_cohort_fail(r,error,cap,"placed INIT prior allocation retired");
 ok=execute_placed_init_selected(r,&entity,&cert,&map,&popCopy,1,&result,error,cap);*out=result;
 if(!ok||!result.root_pop_observed||!result.entry_scope_released||result.entry.status!=GSC_ENTITY_ENTRY_RETURNED||
  result.entry.task_serial!=w->next_serial||r->next_serial<=w->next_serial||!placed_cohort_quiet(r)||!placed_cohort_liveness(r,w,1,0))
  return placed_cohort_fail(r,error,cap,"placed cohort INIT lost prior task continuation or genuine pop");
 /* All previous tasks and the INIT return have just been validated.
  * Remap reachable handles once, before taking the next immutable image.
  * No host runs between validation, collection and that new snapshot. */
 if(r->r238_array_value_cow_enabled&&!array_collect_safe_point(r))
  return placed_cohort_fail(r,error,cap,"placed INIT array collection failed");
 candidate=placed_cohort_snapshot(r,owner,row,&cert,&map);if(!candidate)return placed_cohort_fail(r,error,cap,"placed cohort extension allocation failed");
 candidate->phase=PLACED_COHORT_POST;w->pending=candidate;
 memset(&post,0,sizeof(post));post.r=r;post.prior=w;post.candidate=candidate;post.active=1;post.run=&result;post.seal=result;post.certificate=cert;post.host=postCopy;post.input=postHost;post.authority=authorityGrant;r->placed_cohort_post=&post;
 ok=placed_cohort_post_current(&post);
 if(ok)ok=postCopy.invoke(postCopy.user,&result,error,cap,placed_cohort_post_current,&post);
 if(error&&cap)error[cap-1]=0;
 if(!placed_cohort_post_current(&post)||memcmp(input,&entity,sizeof(entity))||memcmp(authority,&cert,sizeof(cert))||
  memcmp(mapInput,&map,sizeof(map))||memcmp(popHost,&popCopy,sizeof(popCopy))||memcmp(postHost,&postCopy,sizeof(postCopy)))ok=0;
 post.active=0;r->placed_cohort_post=NULL;w->pending=NULL;
 if(ok!=1){placed_cohort_free(r,candidate);return placed_cohort_fail(r,error,cap,"placed cohort native return or post-entry owner failed");}
 candidate->phase=PLACED_COHORT_READY;r->placed_cohort=candidate;placed_cohort_free(r,w);
 result.currentstate_completed=1;*out=result;return 1;
}

#include "gsc_vm_postcohort.inc"
