int gsc_program_select_vehicle_methods(GscProgram*g){if(!g||g->invalid||g->linked||g->vehicle_methods_selected)return 0;g->vehicle_methods_selected=1;return 1;}
int gsc_runtime_select_vehicle_methods(GscRuntime*r,const GscVehicleMethodHost*h){
 if(!r||!h||!h->invoke||r->started||r->advancing||r->error[0]||r->vehicle_methods_enabled||!r->program->vehicle_methods_selected||(r->program->vehicle_reads_selected&&!h->read)||!r->entities_enabled||!r->state_enabled||!r->vehicle_nodes_enabled||runtime_private_overlap(r,h,sizeof(*h)))return 0;
 r->vehicle_methods=*h;r->vehicle_methods_enabled=1;return 1;
}
typedef struct {GscRuntime*r;GscVehicleMethodHost host;uint64_t program;int now;} VehicleMethodLease;
static int vehicle_method_current(void*u){VehicleMethodLease*l=u;GscRuntime*r=l->r;return r->entity_method_busy&&!r->error[0]&&r->now_ms==l->now&&gsc_runtime_program_identity(r)==l->program&&!memcmp(&r->vehicle_methods,&l->host,sizeof(l->host))&&entity_task_current(r);}
static int delete_transaction_call(GscRuntime*,const Value*,int,Value*,int);
int gsc_program_select_vehicle_reads(GscProgram*g){
 if(!g||!g->vehicle_methods_selected||g->linked||g->invalid||g->vehicle_reads_selected)return 0;
 g->vehicle_reads_selected=1;return 1;
}
typedef struct {
 GscRuntime*r;Task*t;
 uint64_t serial,timeRoot,nonce,runtime;
 int slot,depth,fn,pc,line,checking,checked,closed,retired;
 GscVehicleMethodHost host;
 GscVehicleRead q,expected;
 GscVehicleReading value;
} VehicleVMRead;
static VehicleVMRead*vehicleVMRead;
static uint64_t vehicleReadNext;
static int vehicle_read_scope(const VehicleVMRead*c){
 const GscRuntime*r=c->r;Task*t=c->t;
 return r->entity_method_busy&&r->vehicle_methods_enabled&&!r->error[0]&&
  r->now_ms==c->expected.now_ms&&r->array_token==c->runtime&&
  !memcmp(&c->q,&c->expected,sizeof(c->q))&&!memcmp(&c->host,&r->vehicle_methods,sizeof(c->host))&&
  gsc_runtime_program_identity(r)==c->expected.program&&r->program->vehicle_reads_selected&&
  r237_owner_current(r,c->timeRoot)&&r->executing_task==t&&
  c->slot>=0&&c->slot<r->task_count&&task_at(r,c->slot)==t&&
  t->serial==c->serial&&t->status==TASK_READY&&!t->context_retired&&
  t->depth==c->depth&&t->frames[c->depth-1].fn==c->fn&&t->frames[c->depth-1].pc==c->pc;
}
int gsc_vehicle_vm_origin(const GscRuntime*r,const GscVehicleRead*q,uint64_t nonce){
 VehicleVMRead*c=vehicleVMRead;
 return c&&c->r==r&&q==&c->q&&c->nonce==nonce&&!c->checking&&!c->closed&&vehicle_read_scope(c);
}
int gsc_vehicle_vm_validate(const GscRuntime*r,const GscVehicleRead*q,uint64_t nonce,const GscEntityRef*driver){
 VehicleVMRead*c=vehicleVMRead;
 GscEntityRef zero={0},who;
 int ok;
 if(!driver||!gsc_vehicle_vm_origin(r,q,nonce)||c->checked)return 0;
 who=*driver;
 if(q->kind==GSC_VEHICLE_TURRET_READY&&!who.epoch)return 0;
 if(memcmp(&who,&zero,sizeof(zero))&&((q->kind!=GSC_VEHICLE_GET_OWNER&&q->kind!=GSC_VEHICLE_TURRET_READY)||
    who.epoch!=q->owner.epoch||!who.generation||who.slot==q->owner.slot))return 0;
 c->checking=1;
 ok=entity_method_finish(c->r,&c->expected.owner,c->line);
 /* Validate both identities before the second physical sample. A driver
  * callback must not be able to publish a different seat or generation. */
 if(ok==1&&who.epoch&&state_entity_live(c->r,&who)!=1)ok=0;
 c->checking=0;c->retired=ok==-2;
 if(ok!=1||!gsc_vehicle_vm_origin(r,q,nonce)||memcmp(driver,&who,sizeof(who)))return 0;
 c->value.driver=who;c->checked=1;return 1;
}
int gsc_vehicle_vm_finish(const GscRuntime*r,const GscVehicleRead*q,uint64_t nonce,const GscVehicleReading*value){
 VehicleVMRead*c=vehicleVMRead;
 GscEntityRef zero={0};
 if(!value||!gsc_vehicle_vm_origin(r,q,nonce)||!c->checked||
    memcmp(&c->value.driver,&value->driver,sizeof(value->driver)))return 0;
 if(q->kind!=GSC_VEHICLE_TURRET_READY&&value->ready)return 0;
 if(q->kind==GSC_VEHICLE_TURRET_READY){
  if(!value->driver.epoch||value->material[0]||value->speed||(unsigned)value->ready>1u)return 0;
 }else if(q->kind==GSC_VEHICLE_GET_OWNER){
  if(value->material[0]||value->speed)return 0;
  if(memcmp(&value->driver,&zero,sizeof(zero))&&
     (!value->driver.generation||value->driver.epoch!=q->owner.epoch||
      value->driver.slot==q->owner.slot))return 0;
 }else if(memcmp(&value->driver,&zero,sizeof(zero)))return 0;
 else if(q->kind==GSC_VEHICLE_SPEED_MPH){
  if(value->material[0]||(value->speed&0x7fffffffu)>=0x7f800000u)return 0;
 }else if(q->kind!=GSC_VEHICLE_WHEEL_SURFACE||value->speed||!value->material[0]||
          !memchr(value->material,0,sizeof(value->material)))return 0;
 c->value=*value;c->closed=1;return 1;
}
static int vehicle_read_invoke(GscRuntime*r,const Value*self,int d,const Value*args,int argc,int line,Value*out){
 VehicleVMRead c={0};
 Task*t=r->executing_task;
 int accepted,finished;
 if(!vehicle_method_read(d)||!self||self->kind!=V_ENTITY||!entity_method_argc_valid(d,argc)||(argc&&!args)||
    !r->vehicle_methods_enabled||!r->vehicle_methods.read||!r->program->vehicle_reads_selected)
  return rfail(r,line,"vehicle read needs a selected entity provider");
 if(vehicleVMRead||r->entity_method_busy||r->entity_field_busy||r->entity_inheritance_busy||r->entity_prepare_busy||
    r->entity_certificate_busy||r->vehicle_spawn_busy||r->entity_sequence_busy||
    !t||t->depth<1||t->depth>MAX_FRAMES||vehicleReadNext==UINT64_MAX)
  return rfail(r,line,"vehicle read caller unavailable");
 for(c.slot=0;c.slot<r->task_count;c.slot++)if(task_at(r,c.slot)==t)break;
 if(c.slot==r->task_count)return rfail(r,line,"vehicle read lost task");
 c.t=t;c.r=r;c.serial=t->serial;c.depth=t->depth;c.line=line;
 c.fn=t->frames[c.depth-1].fn;c.pc=t->frames[c.depth-1].pc;
 c.runtime=r->array_token;c.host=r->vehicle_methods;c.nonce=++vehicleReadNext;c.timeRoot=r237_owner_stamp(r);
 c.q.owner=self->entity;c.q.program=gsc_runtime_program_identity(r);c.q.kind=vehicle_method_kind(d);c.q.now_ms=r->now_ms;
 /* No valid label is numeric. Preserve bad/missing input until after
  * receiver admission. All arguments have already been evaluated. */
 if(c.q.kind==GSC_VEHICLE_WHEEL_SURFACE&&argc&&args[0].kind==V_STRING&&
    memchr(args[0].str,0,sizeof(c.q.wheel)))strcpy(c.q.wheel,args[0].str);
 c.expected=c.q;r->entity_method_busy=1;vehicleVMRead=&c;
 finished=entity_method_finish(r,&c.expected.owner,line);
 accepted=finished==1&&vehicle_read_scope(&c)&&c.host.read(c.host.user,&c.q,c.nonce)==1&&
          vehicleVMRead==&c&&c.closed&&vehicle_read_scope(&c);
 vehicleVMRead=NULL;r->entity_method_busy=0;
 if(finished==-2||c.retired)return !r->error[0];
 if(!accepted)return rfail(r,line,"vehicle %s read refused or expired",
                  c.expected.kind==GSC_VEHICLE_TURRET_READY?"player turret readiness":
                  c.expected.kind==GSC_VEHICLE_SPEED_MPH?"speed":c.expected.kind==GSC_VEHICLE_GET_OWNER?"owner":"wheel");
 if(out){
  memset(out,0,sizeof(*out));
  if(c.expected.kind==GSC_VEHICLE_TURRET_READY){
   out->kind=V_NUMBER;out->integer=1;out->number=c.value.ready;
  }else if(c.expected.kind==GSC_VEHICLE_GET_OWNER){
   if(c.value.driver.epoch){out->kind=V_ENTITY;out->entity=c.value.driver;}
  }else if(c.expected.kind==GSC_VEHICLE_SPEED_MPH){
   float speed;memcpy(&speed,&c.value.speed,4);out->kind=V_NUMBER;out->number=speed;
  }else{
   out->kind=V_STRING;strcpy(out->str,c.value.material);
  }
 }
 return 1;
}
static int vehicle_fire_invoke(GscRuntime*,const Value*,int);
static int vehicle_method_invoke(GscRuntime*r,const Value*receiver,int descriptor,const Value*args,int argc,int line){
 GscVehicleMethodRequest q,expected;VehicleMethodLease l;char error[384];int kind=vehicle_method_kind(descriptor),k,ok,finished;
 if(!r->vehicle_methods_enabled||!kind||!receiver||receiver->kind!=V_ENTITY||!entity_method_argc_valid(descriptor,argc)||(argc&&!args))return rfail(r,line,"vehicle method receiver/capability/arity unavailable");
 if(vehicle_method_read(descriptor))return vehicle_read_invoke(r,receiver,descriptor,args,argc,line,NULL);
 /* 40750 reads only the receiver. The caller has evaluated every actual. */
 if(kind==GSC_VEHICLE_FIRE)return vehicle_fire_invoke(r,receiver,line);
 if(kind==GSC_VEHICLE_CONVERT){
  if(r->vehicle_spawn_busy)return rfail(r,line,"vehicle conversion during construction");
  return delete_transaction_call(r,receiver,line,NULL,1);
 }
 if(r->entity_method_busy||r->entity_field_busy||r->entity_inheritance_busy||r->entity_prepare_busy||r->entity_certificate_busy||r->vehicle_spawn_busy)return rfail(r,line,"vehicle method callback reentered");
 memset(&q,0,sizeof(q));q.owner=receiver->entity;q.program=gsc_runtime_program_identity(r);q.now_ms=r->now_ms;q.kind=kind;
 r->entity_method_busy=1;finished=entity_method_finish(r,&q.owner,line);if(finished<0){r->entity_method_busy=0;return finished==-2;}
 if(kind==GSC_VEHICLE_JOLT_BODY){
  /* 40170. The optional speed fraction always consumes a deceleration. */
  if(!argc||args[0].kind!=V_VECTOR){rfail(r,line,"joltBody requires a world point");goto failed;}
  memcpy(q.impact,args[0].vector,sizeof(q.impact));
  for(k=0;k<3;k++)if(!isfinite(q.impact[k])){
   rfail(r,line,"joltBody requires a finite point");goto failed;
  }
  if(argc<2){rfail(r,line,"joltBody requires intensity");goto failed;}
  if(!scalar_float(r,args+1,line,&q.intensity))goto failed;
  if(argc>2){
   if(!scalar_float(r,args+2,line,&q.speedFraction))goto failed;
   if(q.speedFraction<0||q.speedFraction>1){
    rfail(r,line,"joltBody speed fraction outside [0,1]");goto failed;
   }
   if(argc<4){rfail(r,line,"joltBody requires deceleration with speed fraction");goto failed;}
   if(!scalar_float(r,args+3,line,&q.deceleration))goto failed;
   if(q.deceleration<0){rfail(r,line,"negative joltBody deceleration");goto failed;}
  }
 }else if(kind==GSC_VEHICLE_SWITCH_NODE){
  /* GAME 3FEA0 reads two class-3 objects, never an entity number. */
  for(k=0;k<2;k++){
   if(k>=argc||args[k].kind!=V_VEHICLE_NODE){
    rfail(r,line,"setSwitchNode argument %d requires a vehicle node",k);goto failed;
   }
   q.switch_nodes[k]=args[k].vehicle_node;
  }
 }else if(kind>=GSC_VEHICLE_ENGINE_ON){
  /* Read the operands in GAME order. Do not lose the prefix committed
   * before a failed vector getter. The receiver checks precede both. */
  if(kind==GSC_VEHICLE_TARGET_ENTITY){
   if(argc<1||args[0].kind!=V_ENTITY)q.bad=1;
   else q.target=args[0].entity;
  }
  if(!q.bad&&(kind==GSC_VEHICLE_TARGET_VECTOR||kind==GSC_VEHICLE_TARGET_ENTITY)){
   int at=kind==GSC_VEHICLE_TARGET_ENTITY;
   if(argc<=at||args[at].kind!=V_VECTOR)q.bad=2;
   else{
    memcpy(q.point,args[at].vector,sizeof(q.point));
    for(k=0;k<3;k++)if(!isfinite(q.point[k]))q.bad=2;
   }
  }
 }else if(kind==1||kind==3){
  if(args[0].kind!=V_VEHICLE_NODE){rfail(r,line,"vehicle path method requires class3 node");goto failed;}
  q.node=args[0].vehicle_node;
 }else if(kind!=2)for(k=0;k<(kind==5?2:1);k++){
  if(args[k].kind!=V_NUMBER||!isfinite(args[k].number)){rfail(r,line,"vehicle speed method requires finite number");goto failed;}
  q.values[k]=(float)args[k].number;if(!isfinite(q.values[k])){rfail(r,line,"vehicle speed getter exceeds binary32");goto failed;}
 }
 expected=q;l.r=r;l.host=r->vehicle_methods;l.program=q.program;l.now=q.now_ms;error[0]=0;
 if(!vehicle_method_current(&l))goto failed;
 ok=l.host.invoke(l.host.user,&q,error,sizeof(error),vehicle_method_current,&l);error[sizeof(error)-1]=0;
 if(ok!=1||memcmp(&q,&expected,sizeof(q))||!vehicle_method_current(&l)){rfail(r,line,"vehicle method refused or expired: %s",error[0]?error:"host boundary");goto failed;}
 finished=entity_method_finish(r,&expected.owner,line);r->entity_method_busy=0;return finished==1||finished==-2;
failed:r->entity_method_busy=0;return 0;
}
