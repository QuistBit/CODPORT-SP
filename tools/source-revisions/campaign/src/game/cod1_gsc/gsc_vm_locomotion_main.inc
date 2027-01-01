#include "gsc_map_ordinary_source.h"
#include "gsc_locomotion_owned.h"
/* Reuse the same successful linked-program closure proof already used by
 * push_frame. Runtime token, mask and function identity must still match;
 * controller, map, entity and callback checks below remain per-frame. */
static int locomotion_admission_current(GscRuntime*r,int fn,char*why,size_t size){
 int reusable;
 if(!r||!r->program)return 0;
 reusable=r->started&&r->program->linked&&r->function_admission_token&&
  r->function_admission_token==r->program->function_admission_token&&
  fn>=0&&fn<r->program->func_count&&r->function_admission[fn];
 if(!reusable||!r->verified_function_closure[fn]){
  if(!function_admission_runtime_current(r,fn,why,size))return 0;
  if(reusable)r->verified_function_closure[fn]=1;
 }
 return 1;
}
/* Owned ordinary animation MAIN. Keys name program-bound original sources;
 * they are not native AI categories or movement-ready flags. Existing frame,
 * map, entity, endon and retained-reference services remain authoritative. */
static int locomotion_vm_available(const GscRuntime *r,int source){
 return r&&r->program&&source>=0&&(source<=2||(r->map_actor_animations_enabled&&GscMapControllerSource(source)))&&r->r243_controller_enabled&&
  !r->r243_controller_busy&&!r->r243_controller_capture&&!r237_busy(r)&&r->started&&!r->error[0]&&
  !r->advancing&&!r->executing_task&&!r->entity_entry_depth&&!r->entity_sequence_busy&&
  r237_owner_current(r,r->r237_frame_time_root)&&!r->r237_frame_open&&r237_bucket(r)==r->now_ms;
}
/* A lethal hit after the last scripted update unwinds state 9 before
 * the next selection. It has no same-frame RESUME grant. Only an owned
 * death MAIN can replace that preceding scripted waiter. The selector
 * must still prove SET 6, and r243_replace_main must deliver killanimscript
 * to the exact retained entity task before releasing the old owner. */
static int locomotion_scripted_death(const R243ControllerMainOwner*owner,
 int owned,int mapped,int source,uint64_t frame){
 return owned&&mapped&&source==GSC_MAP_DEATH&&frame>1&&owner->last_frame==frame-1&&
    !owner->ordinary_source&&!owner->initial_stop&&!owner->resumed_generation&&
    owner->selection&&owner->receipt;
}
/* GAME 59614 tests the retained death MAIN. 4C550 sends killanimscript,
 * then 4D66D posts death on the surviving entity after the tree exchange.
 * Self threads subscribed to that death (e.g. facial animation) cannot
 * finish first. Prove the whole family and the exact endon here. Leave
 * cancellation to the VM at delivery, including other entity subscribers. */
static int locomotion_death_returned(const GscRuntime*r,const R243ControllerMainOwner*o,
 int owned,int source,uint64_t frame){
 const Task*t;
 int i;
 if(!r||!o||!owned||!r->map_actor_animations_enabled||source!=GSC_MAP_DEATH||
    !o->used||o->initial_stop||o->ordinary_source!=source||!o->selection||!o->receipt||
    frame<2||o->last_frame!=frame-1||!r243_main_task_owned(r,o->task,o->task_serial))return 0;
 t=o->task;
 if(t->status!=TASK_DEAD||t->context_retired||t->depth||t->host_entry_pins||
    t->retained_owner_refs!=1||t->map_path_main!=t->serial)return 0;
 for(i=0;i<r->task_count;i++){
  const Task*child=task_at(r,i);
  if(!child)return 0;
  if(child==t||child->map_path_main!=t->serial||child->status==TASK_DEAD)continue;
  if(child->host_entry_pins||!r243_map_family_member(t,child)||
     !state_ref_equal(&o->entity,&t->initial_self.entity)||
     !endon_matches_owner(r,child,&o->entity,"death",0))return 0;
 }
 return 1;
}
static int locomotion_end_death(R243ControllerLease*l,R243ControllerMainOwner*o){
 GscRuntime*r=l->r;
 R243ControllerMainOwner seal=*o;
 Task*t=seal.task;
 const int queued=t->r237_enqueued,wake=t->wake_ms;
 const uint64_t stamp=t->r243_time_root_incarnation,insertion=t->r237_insertion;
 int matched;
 if(!r->event_payloads_enabled||!r->endon_enabled||!r->r237_frame_buckets_enabled||
    r->executing_task||r->r237_frame_open||r237_bucket(r)!=l->now||
    !locomotion_death_returned(r,o,1,l->q.locomotion_source,l->q.frame_generation))return 0;
 matched=entity_notify_internal(r,&l->q.entity,"killanimscript");
 if(matched<0||r->error[0]||!r243_controller_scope(l)||memcmp(o,&seal,sizeof(seal))||
    !r243_main_task_owned(r,t,seal.task_serial)||!r243_main_owner_current(l,o)||
    !gsc_session_locomotion_map_matches(r,l->map)||memcmp(o,&seal,sizeof(seal))||
    !locomotion_death_returned(r,o,1,l->q.locomotion_source,l->q.frame_generation)||
    t->r237_enqueued!=queued||t->wake_ms!=wake||t->r243_time_root_incarnation!=stamp||
    t->r237_insertion!=insertion||r237_bucket(r)!=l->now)return 0;
 --t->retained_owner_refs;
 memset(o,0,sizeof(*o));
 return 1;
}
/* Reserving an unused slot does not authorize an entry. Map selection
 * subsequently has to prove first dispatch using the same closed GAME
 * clock, with no replacement service or previous MAIN selection. */
static int locomotion_first_source(int source,int mapped,int owned,uint64_t retainedSelection){
 if(!mapped)return source==1||source==2;
 return owned&&!retainedSelection&&GscMapControllerSource(source)&&
        source!=GSC_MAP_CUSTOM&&source!=GSC_MAP_PAIN&&!GscMapTraverseSource(source);
}
/* Both adapters supply either checked borrowed ranges or their own C locals.
 * The final application still sees the current map and certificate. */
/* Pain and traversal Think read the retained thread before notify, perception or a new
 * selection. A probe cannot advance last_frame or consume an endon. */
static int locomotion_retained_status(const GscRuntime*r,const R243ControllerMainOwner*o,
 int source,uint64_t selection,uint64_t frame){
 const Task*t;
 if(!r||!r->map_actor_animations_enabled||!o||!o->used||o->initial_stop||
    (source!=GSC_MAP_PAIN&&!GscMapTraverseSource(source))||
    !selection||o->selection!=selection||!o->receipt||o->ordinary_source!=source||
    frame<2||o->last_frame!=frame-1||!r243_main_task_owned(r,o->task,o->task_serial))return 0;
 t=o->task;
 if(t->context_retired||t->host_entry_pins||t->retained_owner_refs!=1||t->map_path_main!=t->serial)return 0;
 if(t->status==TASK_SLEEP||t->status==TASK_EVENT)return t->depth?GSC_MAP_MAIN_RUNNING:0;
 if(r243_map_returned_main(r,t,source)||r243_map_overlay_finished(r,t,source))return GSC_MAP_OVERLAY_ENDED;
 return 0;
}
/* The phase-6 hook returns the entry status taken before the animation
 * step. Draining the previous buckets can wake this very same MAIN. */
static int locomotion_custom_status(const GscRuntime*r,const R243ControllerMainOwner*o,uint64_t serial){
 const Task*t;
 if(!r||!r->map_actor_animations_enabled||!o||!o->used||o->initial_stop||
    o->ordinary_source!=GSC_MAP_CUSTOM||!o->selection||!o->receipt||!serial||o->task_serial!=serial||
    !r243_main_task_owned(r,o->task,serial))return 0;
 if(o->sequence_end_receipt)
  return r243_custom_sequence_ended(r,o,r->r237_frame_generation,!!o->resumed_generation,NULL)?
     GSC_ENTITY_ENTRY_RETURNED:0;
 t=o->task;
 if(t->context_retired||t->host_entry_pins||t->retained_owner_refs!=1||t->map_path_main!=serial||
    t->initial_self.kind!=V_ENTITY||!state_ref_equal(&t->initial_self.entity,&o->entity)||
    memcmp(&t->certificate,&o->certificate,sizeof(o->certificate))||
    memcmp(&t->map_certificate,&o->map,sizeof(o->map)))return 0;
 if(t->status==TASK_DEAD)
  return r243_map_overlay_finished(r,t,GSC_MAP_CUSTOM)?GSC_ENTITY_ENTRY_RETURNED:0;
 if(t->depth<=0)return 0;
 return t->status==TASK_SLEEP?GSC_ENTITY_ENTRY_SLEEPING:
        t->status==TASK_EVENT?GSC_ENTITY_ENTRY_WAITING:0;
}
/* A completed custom overlay grants one replacement in this closed
 * frame. The old retained reference stays live through both phases of
 * r243_replace_main. An ordinary call cannot mint that grant. */
static int locomotion_custom_resume(const GscRuntime*r,const R243ControllerMainOwner*o,
 int source,uint64_t frame){
 return o&&frame&&o->resumed_generation==frame&&o->last_frame==frame&&
   GscMapOrdinarySource(source)&&source!=GSC_MAP_DEATH&&source!=GSC_MAP_PAIN&&
   locomotion_custom_status(r,o,o->task_serial)==GSC_ENTITY_ENTRY_RETURNED;
}
/* Damage popped 10 in GAME before this visit. A dead, sleeping or
 * waiting owner can be replaced only on the next frame, never through
 * the ordinary POP grant. Keep the callable for GAME to compare before
 * the two phases of r243_replace_main handle the actual recipients. */
static int locomotion_custom_death(const R243ControllerLease*l,const R243ControllerMainOwner*o,
                                  int owned,uint64_t retained){
 const GscRuntime*r=l->r;
 int status;
 if(!owned||retained||!r->map_actor_animations_enabled||!r->endon_enabled||
    l->q.locomotion_source!=GSC_MAP_DEATH||l->q.frame_generation<2||
    l->q.frame_generation!=r->r237_frame_generation||!o->used||!o->task||
    o->ordinary_source!=GSC_MAP_CUSTOM||o->initial_stop||o->resumed_generation||
    o->sequence_end_receipt||o->last_frame!=l->q.frame_generation-1||
    !o->runtime||o->runtime!=l->q.runtime_identity||o->runtime!=r->array_token||
    !o->actor_serial||o->actor_serial!=l->q.actor_serial||!state_ref_equal(&l->q.entity,&o->entity)||
    memcmp(&l->map,&o->map,sizeof(o->map))||!function_identity_valid(r,&o->custom)||
    !r243_main_task_owned(r,o->task,o->task_serial))return 0;
 if(o->task->status==TASK_DEAD)return r243_map_death_replaces_returned(l,o);
 status=locomotion_custom_status(r,o,o->task_serial);
 return !o->death_endon_receipt&&(status==GSC_ENTITY_ENTRY_SLEEPING||status==GSC_ENTITY_ENTRY_WAITING);
}
/* Resolve the exact main behind a graph entry. A turret handle, text
 * label or other program's matching function number is insufficient. */
static uint32_t locomotion_traverse_main(const GscRuntime*r,int source,GscNodeScriptRef ref){
 char module[128];
 const char *name;
 int m,fn;
 if(!r||!GscMapTraverseSource(source)||GscMapTraverseKey(ref.entry)!=source||
    ref.entry>GSC_NODE_SCRIPT_CAPACITY||!gsc_runtime_node_script_current(r,ref))return 0;
 name=r->node_scripts[(unsigned)ref.entry-1].name;
 if(!gsc_node_script_name_valid(name))return 0;
 snprintf(module,sizeof(module),"animscripts/traverse/%s",name);
 m=find_module(r->program,module);
 if(m<0||m!=r->node_scripts[(unsigned)ref.entry-1].identity.module||
    (fn=find_func(r->program,m,"main"))<0||
    fn!=r->node_scripts[(unsigned)ref.entry-1].identity.function)return 0;
 return (uint32_t)fn+1;
}
static int locomotion_vm_execute(GscRuntime*r,const GscEntityExecutionCertificate*input,
 const GscMapExecutionCertificate*map,int source,GscEntityScriptRun*out,int owned,uint64_t retainedSelection,
 uint32_t turretMain,GscNodeScriptRef traverse,const GscActorCallable*custom){
 R243ControllerCall call;R243ControllerLease*l=&call.lease;R243MainCapture*c=&call.capture;
 R243ControllerMainOwner*owner=NULL;R243MainReplacement replacement={0};
 GscEntityExecutionCertificate cert;GscEntityScriptEntry entry={0};GscEntityScriptRun run={0};
 GscActorControllerSelection selected={0};GscMainReplacementService service={0};
 int i,module,fn,ok=0,ended=0;char why[384];
 cert=*input;if(!cert.serial||!cert.current||!cert.owner.epoch||!cert.owner.generation||
    !map->receipt||!map->current||!r->r237_frame_generation||r->r243_next_main_receipt==UINT64_MAX)return 0;
 uint32_t linkedMain=turretMain;
 if(retainedSelection&&(!owned||(source!=GSC_MAP_PAIN&&!GscMapTraverseSource(source))))return 0;
 if(GscMapTraverseSource(source)){
  if(!owned||!r->map_actor_animations_enabled||
     !(linkedMain=locomotion_traverse_main(r,source,traverse)))return 0;
 }else if(traverse.entry||traverse.cache)return 0;
 if(GscMapTurretSource(source)!=!!turretMain)return 0;
 if(source==GSC_MAP_CUSTOM){
  if(!owned||retainedSelection||!r->map_actor_animations_enabled||!function_identity_valid(r,custom))return 0;
  linkedMain=(uint32_t)custom->function+1;
 }else if(custom)return 0;
 if(source&&!retainedSelection){
  entry.entity=cert.owner;strcpy(entry.function,"main");
  if(linkedMain){
   GscLinkFunctionInfo info;
   if(!owned||!r->map_actor_animations_enabled||(turretMain&&(!r->turrets_enabled||!r->program->map_turret_commands))||
      linkedMain>(uint32_t)r->program->func_count||
      !gsc_program_link_function_get(r->program,(int)linkedMain-1,&info)||info.argc||
      (custom?(info.index!=custom->function||info.module_index!=custom->module||
              !info.name[0]||strlen(info.name)>=sizeof(entry.function)):
             (strcmp(info.name,"main")||strncmp(info.module,"animscripts/",12)))||
      strlen(info.module)>=sizeof(entry.module))return 0;
   if(custom)strcpy(entry.function,info.name);
   strcpy(entry.module,info.module);
  }else{
   const char *name=GscMapOrdinaryModule(source);
   if(!name)return 0;
   strcpy(entry.module,name);
  }
  module=find_module(r->program,entry.module);
  if(module<0||(fn=find_func(r->program,module,entry.function))<0||(linkedMain&&(uint32_t)fn+1!=linkedMain)||
     !locomotion_admission_current(r,fn,why,sizeof(why)))return 0;
 }
 memset(&call,0,sizeof(call));call.copied.entity=cert.owner;call.copied.actor_serial=cert.serial;
 call.copied.runtime_identity=r->array_token;call.copied.catalog_identity=r->animation_namespace.identity;
 call.copied.frame_generation=r->r237_frame_generation;call.copied.now_ms=r->now_ms;call.copied.locomotion_source=source?source:-1;
 if(custom)call.copied.custom=*custom;
 l->r=r;l->host=r->r243_controller;l->select=r->r243_select_with_cleanup;l->q=call.copied;l->input=&call.copied;
 l->map=*map;l->animationMap=r->anim_data;l->instance=r->array_token;l->catalog=r->animation_namespace.identity;
 l->time_root=r->r237_frame_time_root;l->now=r->now_ms;l->bucket=r237_bucket(r);c->lease=l;c->linkedMain=linkedMain;
 r->r243_controller_capture=c;r->r243_controller_capture_bytes=sizeof(call);r->r243_controller_busy=1;r->advancing=1;
 if(!r243_controller_current(l))goto done;
 for(i=0;i<32;i++)if(r->r243_controller_main[i].used&&state_ref_equal(&r->r243_controller_main[i].entity,&cert.owner)){
  owner=r->r243_controller_main+i;break;
 }
 if(owner){
  const int fromCustom=owner->ordinary_source==GSC_MAP_CUSTOM&&owner->resumed_generation;
  const int resumed=owned&&r->map_actor_animations_enabled&&source>0&&
     ((!owner->ordinary_source&&owner->resumed_generation==l->q.frame_generation&&
       owner->last_frame==l->q.frame_generation)||
      (fromCustom&&!retainedSelection&&locomotion_custom_resume(r,owner,source,l->q.frame_generation)));
  const int killedCustom=owner->ordinary_source==GSC_MAP_CUSTOM&&!custom&&
     locomotion_custom_death(l,owner,owned,retainedSelection);
  const int interrupted=killedCustom||locomotion_scripted_death(owner,owned,r->map_actor_animations_enabled,
     source,l->q.frame_generation)||
     (custom&&owned&&r->map_actor_animations_enabled&&l->q.frame_generation>1&&
      owner->last_frame==l->q.frame_generation-1&&!owner->ordinary_source&&!owner->initial_stop&&
      !owner->resumed_generation&&owner->selection&&owner->receipt);
  if(fromCustom||killedCustom){
   if((!killedCustom&&!resumed)||!function_identity_valid(r,&owner->custom))goto done;
   /* Carry the outgoing function only as a readback for GAME. Entry
    * remains bound to the new ordinary module resolved above. */
   l->q.custom=call.copied.custom=owner->custom;
  }else if(owner->ordinary_source==GSC_MAP_CUSTOM&&!custom)goto done;
  if((!resumed&&!interrupted&&((owner->ordinary_source!=1&&owner->ordinary_source!=2&&
     !(r->map_actor_animations_enabled&&GscMapControllerSource(owner->ordinary_source)))||owner->last_frame>=l->q.frame_generation))||
     owner->initial_stop||owner->selection==UINT64_MAX||!r243_main_task_owned(r,owner->task,owner->task_serial)||
     !r243_main_owner_current(l,owner)||memcmp(&owner->certificate,&cert,sizeof(cert)))goto done;
  if((fromCustom&&!locomotion_custom_resume(r,owner,source,l->q.frame_generation))||
     (killedCustom&&!locomotion_custom_death(l,owner,owned,retainedSelection))||
     ((fromCustom||killedCustom)&&memcmp(&owner->custom,&l->q.custom,sizeof(owner->custom))))goto done;
  replacement.lease=l;replacement.owner=owner;replacement.seal=*owner;
  service.context=&replacement;service.run=r243_replace_main;
 }else{
  if(!locomotion_first_source(source,r->map_actor_animations_enabled,owned,retainedSelection))goto done;
  for(i=0;i<32;i++)if(!r->r243_controller_main[i].used){owner=r->r243_controller_main+i;break;}
  if(!owner)goto done;
 }
 if(retainedSelection){
  int state=locomotion_retained_status(r,owner,source,retainedSelection,l->q.frame_generation);
  if(!state||!r243_main_owner_current(l,owner)||!gsc_session_locomotion_map_matches(r,l->map)||
     state!=locomotion_retained_status(r,owner,source,retainedSelection,l->q.frame_generation)||
     memcmp(&replacement.seal,owner,sizeof(*owner))||memcmp(input,&cert,sizeof(cert))||
     memcmp(map,&l->map,sizeof(l->map)))goto done;
  run.entity=owner->entity;run.task_serial=owner->task_serial;
  run.status=state==GSC_MAP_OVERLAY_ENDED?GSC_ENTITY_ENTRY_RETURNED:
             owner->task->status==TASK_EVENT?GSC_ENTITY_ENTRY_WAITING:GSC_ENTITY_ENTRY_SLEEPING;
  *out=run;ok=state;goto done;
 }
 why[0]=0;
 if(!l->select||l->select(l->host.user,&l->q,&selected,why,sizeof(why),r243_controller_current,l,service.run?&service:NULL)!=1){
  rfail(r,0,"ordinary MAIN native selection refused: %s",why);goto done;
 }
 if(!r243_controller_current(l)||!selected.selection_serial||memcmp(&selected.certificate,&cert,sizeof(cert))||
    replacement.failed||replacement.busy||(service.run&&(selected.source_changed?replacement.next!=2:replacement.next!=0)))goto done;
 if(!service.run&&r->map_actor_animations_enabled&&
    (!selected.source_changed||selected.selection_serial!=1))goto done;
 if(!selected.source_changed){
  Task*t=owner->task;
  const int cancelled=custom&&owner->sequence_end_receipt&&
     r243_custom_sequence_ended(r,owner,l->q.frame_generation,0,NULL);
  if(!owner->used||owner->selection!=selected.selection_serial||!r243_main_task_owned(r,t,owner->task_serial)||
     (source&&owner->ordinary_source!=source)||(t->context_retired&&!cancelled)||
     (custom&&memcmp(&owner->custom,custom,sizeof(*custom))))goto done;
  if(t->status!=TASK_EVENT&&t->status!=TASK_SLEEP){
   if(!owned)goto done;
   if(locomotion_death_returned(r,owner,owned,source,l->q.frame_generation))ended=1;
   else if(!cancelled&&!r243_map_returned_main(r,t,owner->ordinary_source)&&
           !(custom&&r243_map_overlay_finished(r,t,source)))goto done;
  }
  run.entity=owner->entity;run.task_serial=t->serial;
  run.status=t->status==TASK_DEAD?GSC_ENTITY_ENTRY_RETURNED:
             t->status==TASK_EVENT?GSC_ENTITY_ENTRY_WAITING:GSC_ENTITY_ENTRY_SLEEPING;
 }else{
  if(!source||owner->used)goto done;
  c->owner=owner;c->selection=selected;c->ordinary_source=source;c->armed=1;
  r->advancing=0;
  i=r243_actor_script_phase6_owned_hook(r,l->q.frame_generation,&entry,&cert,&l->map,
      r243_controller_phase6_step,l,&run,&c->pending,r243_controller_entry_retained,c);
  r->advancing=1;
  if(!i||!c->claimed||c->pending||!r243_controller_current(l)||
     (run.status!=GSC_ENTITY_ENTRY_WAITING&&run.status!=GSC_ENTITY_ENTRY_SLEEPING&&
      (run.status!=GSC_ENTITY_ENTRY_RETURNED||!owned||
       (!r243_map_returned_main(r,owner->task,source)&&!r243_map_overlay_finished(r,owner->task,source)))))goto done;
 }
 if(memcmp(input,&cert,sizeof(cert))||memcmp(map,&l->map,sizeof(*map))||
    (owned&&!gsc_session_locomotion_map_matches(r,l->map))||
    !r243_main_owner_current(l,owner))goto done;
 /* owner_current calls the actor and map services. The Session may have
  * replaced its map binding even when the old provider still answers true. */
 if(owned&&!gsc_session_locomotion_map_matches(r,l->map))goto done;
 if(custom){
  if(!function_identity_valid(r,custom)||owner->ordinary_source!=source||
     memcmp(&owner->custom,custom,sizeof(*custom))||
     memcmp(owner,selected.source_changed?&c->owner_seal:&replacement.seal,sizeof(*owner))||
     owner->selection!=selected.selection_serial)goto done;
  run.status=locomotion_custom_status(r,owner,run.task_serial);
  if(!run.status)goto done;
  if(run.status==GSC_ENTITY_ENTRY_RETURNED){
   owner->resumed_generation=owner->last_frame=l->q.frame_generation;
   *out=run;ok=GSC_MAP_OVERLAY_ENDED;goto done;
  }
 }
 if(ended){
  if(!locomotion_end_death(l,owner))goto done;
  *out=run;ok=GSC_MAP_MAIN_BODY;goto done;
 }
 owner->last_frame=l->q.frame_generation;
 if(selected.source_changed)
 G_Printf("[464 owned MAIN] tick=%d owner=%u source=%s task=%llu selection=%llu receipt=%llu status=%d\n",
  l->now,cert.owner.slot,entry.module,(unsigned long long)run.task_serial,
  (unsigned long long)selected.selection_serial,(unsigned long long)owner->receipt,run.status);
 *out=run;ok=1;
done:
 if(!ok)r243_main_capture_abort(c);
 r->r243_controller_capture=NULL;r->r243_controller_capture_bytes=0;r->r243_controller_busy=0;r->advancing=0;
 return ok;
}

int gsc_runtime_locomotion_main(GscRuntime*r,const GscEntityExecutionCertificate*input,
 const GscMapExecutionCertificate*map,int source,GscEntityScriptRun*out){
 if(!input||!map||!out||!locomotion_vm_available(r,source)||
    !gsc_runtime_r243_controller_storage_separate(r,input,sizeof(*input))||
    !gsc_runtime_r243_controller_storage_separate(r,map,sizeof(*map))||
    !gsc_runtime_r243_controller_storage_separate(r,out,sizeof(*out))||
    Cod1ModelStringOverlap(input,sizeof(*input),out,sizeof(*out))||
    Cod1ModelStringOverlap(map,sizeof(*map),out,sizeof(*out)))return 0;
 GscNodeScriptRef empty={0};
 return locomotion_vm_execute(r,input,map,source,out,0,0,0,empty,NULL);
}

GscLocomotionRun gsc_runtime_owned_locomotion_main(GscRuntime*r){
 GscLocomotionRun result={0};
 GscLocomotionRequest request=gsc_session_take_locomotion(r);
 if(request.actor.serial&&locomotion_vm_available(r,request.source))
  result.ok=locomotion_vm_execute(r,&request.actor,&request.map,request.source,&result.run,1,request.retainedSelection,request.turretMain,request.traverse,
      request.source==GSC_MAP_CUSTOM?&request.custom:NULL);
 return result;
}
