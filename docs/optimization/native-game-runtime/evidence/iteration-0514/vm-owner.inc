/* Map callbacks must still refer to the VM's actual invocation. This is
 * an identity check only; validating the task can call the entity host. */
int GscCriticalVMOwner(const GscRuntime*r,uint64_t program,uint64_t instance,int logical,
 const GscEntityRef*e,const GscActorCriticalCall*q){
 R243CriticalVMCall*c=r243CriticalVMActive;
 return c&&c->r==r&&c->programToken==program&&c->instance==instance&&c->now==logical&&
  e==&c->borrowed&&q==&c->call&&c->program->map_actor_animations_selected&&
  !c->program->turret_animations_selected&&r243_critical_vm_scope(c);
}
