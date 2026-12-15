/* The current script frame is part of a map command's authority. Only the
 * actual endon primitive can transfer its continuation to the native tail. */
static int native_turret_invocation(const NativeTurretOperation*l){
 const GscRuntime*r=l->r;const Task*t=l->task;
 if(!l->map_program)return 1;
 return r->program==l->program&&r->program->map_turret_events&&
    gsc_program_identity(l->program)==l->map_program&&l->slot>=0&&l->slot<r->task_count&&
    l->slot<task_directory_limit(r)&&task_at(r,l->slot)==t&&
    (l->own_cancelled||(t->status==TASK_READY&&!t->context_retired&&t->depth==l->depth&&
     t->frames[l->depth-1].fn==l->fn&&t->frames[l->depth-1].pc==l->pc));
}
