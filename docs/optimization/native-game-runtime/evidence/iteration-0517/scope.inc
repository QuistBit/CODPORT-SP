    if(l->program){
        Task*t=l->task;
        if(!r||!r->started||!r->advancing||r->program!=l->program||!r->program->map_turret_commands||
           l->token!=r->program->function_program_token||!r237_owner_current(r,l->timeRoot)||
           !t||l->slot>=r->task_count||l->slot>=task_directory_limit(r)||task_at(r,l->slot)!=t||
           t->status!=TASK_READY||t->context_retired||t->depth!=l->depth||
           t->frames[l->depth-1].fn!=l->fn||t->frames[l->depth-1].pc!=l->pc||
           memcmp(l->request,l->seal,sizeof(*l->request)))return 0;
    }
