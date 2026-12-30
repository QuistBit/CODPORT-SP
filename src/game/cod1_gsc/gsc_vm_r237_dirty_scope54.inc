/* The legacy VM uses only the optional diagnostic observer. */
#include "gsc_vm_r237_dirty_observer54.inc"
static void r54_dirty_mark_task(GscRuntime *r,const Task *task){
    r54_dirty_observe_task(r,task);
}
