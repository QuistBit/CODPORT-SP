    if(r->program->map_turret_commands){
        Task*t=lease.task;
        if(!t||r->task_count<1||r->task_count>task_directory_limit(r)||!map_turret_command(kind))
            return rfail(r,line,"map Actor command requires its current task");
        /* Resolve membership once. Every subsequent check uses the slot,
         * pointer AND serial. The task directory may grow or reuse a slot. */
        while(lease.slot<r->task_count&&task_at(r,lease.slot)!=t)++lease.slot;
        if(lease.slot>=r->task_count||t->depth<1||t->depth>MAX_FRAMES)
            return rfail(r,line,"map Actor command requires its current frame");
        lease.request=&request;lease.seal=&original;lease.timeRoot=r237_owner_stamp(r);
        lease.program=r->program;lease.token=r->program->function_program_token;
        lease.depth=t->depth;lease.fn=t->frames[t->depth-1].fn;lease.pc=t->frames[t->depth-1].pc;
    }
