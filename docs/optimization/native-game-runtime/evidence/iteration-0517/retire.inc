/* Certificate expiry can retire the entire script before an ordinary
 * callback returns. Never convert that retirement into a second script
 * error. A refused command on a still-live task remains a real failure. */
static int map_command_retired(const R232TurretLease*l){
    GscRuntime*r=l->runtime;
    return l->program&&r&&r->array_token==l->instance&&r->program==l->program&&
        l->slot<r->task_count&&l->slot<task_directory_limit(r)&&task_at(r,l->slot)==l->task&&
        l->task->serial==l->serial&&l->task->status==TASK_DEAD;
}
