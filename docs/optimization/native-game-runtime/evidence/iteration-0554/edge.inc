/* Original opcode 3B checks elapsed ticks on a loop transfer. The port
 * cannot compare emulated cycles to host time. Bound loop transfers and
 * internal work separately during the initial composed invocation. Use
 * the existing step count for the loop guard. The independent work guard
 * allows two transitions per slot of the instruction/expression tables.
 * These are deterministic port bounds, not original clock values. */
enum { MAP_START_WORK = 2 * (MAX_CODE + MAX_EXPR) };
static int flow_map_edge(GscRuntime *r,int *budget,int line) {
    if(!r->map_start_loop_limit)return 1;
    if(r->execution_budget!=budget||!r->advancing||!r->r237_start_draining||
       r->r237_frame_open||!r->map_model_start_root||!r->executing_task)
        return rfail(r,line,"map loop outside shared initial dispatch");
    if(r->map_start_loop_count>=r->map_start_loop_limit)
        return rfail(r,line,"map initial loop budget exceeded");
    ++r->map_start_loop_count;
    return 1;
}
