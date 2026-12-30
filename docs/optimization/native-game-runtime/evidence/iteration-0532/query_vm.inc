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
int gsc_vehicle_vm_validate(const GscRuntime*r,const GscVehicleRead*q,uint64_t nonce){
 VehicleVMRead*c=vehicleVMRead;
 int ok;
 if(!gsc_vehicle_vm_origin(r,q,nonce)||c->checked)return 0;
 c->checking=1;
 ok=entity_method_finish(c->r,&c->expected.owner,c->line);
 c->checking=0;c->retired=ok==-2;
 if(ok!=1||!gsc_vehicle_vm_origin(r,q,nonce))return 0;
 c->checked=1;return 1;
}
int gsc_vehicle_vm_finish(const GscRuntime*r,const GscVehicleRead*q,uint64_t nonce,const GscVehicleReading*value){
 VehicleVMRead*c=vehicleVMRead;
 if(!value||!gsc_vehicle_vm_origin(r,q,nonce)||!c->checked)return 0;
 if(q->kind==GSC_VEHICLE_SPEED_MPH){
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
                  c.expected.kind==GSC_VEHICLE_SPEED_MPH?"speed":"wheel");
 if(out){
  memset(out,0,sizeof(*out));
  if(c.expected.kind==GSC_VEHICLE_SPEED_MPH){
   float speed;memcpy(&speed,&c.value.speed,4);out->kind=V_NUMBER;out->number=speed;
  }else{
   out->kind=V_STRING;strcpy(out->str,c.value.material);
  }
 }
 return 1;
}
