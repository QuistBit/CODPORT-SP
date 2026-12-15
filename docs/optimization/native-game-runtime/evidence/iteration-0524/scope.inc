 if(r->program->map_turret_commands){
  Task*t=l.task;
  if(!r->program->map_turret_events||!(l.map_program=gsc_program_identity(r->program))||
     t->depth<1||t->depth>MAX_FRAMES||r->task_count<1||r->task_count>task_directory_limit(r))
   return rfail(r,line,"map event invocation unavailable");
  while(l.slot<r->task_count&&task_at(r,l.slot)!=t)++l.slot;
  if(l.slot==r->task_count)return rfail(r,line,"map event task outside directory");
  l.depth=t->depth;l.fn=t->frames[t->depth-1].fn;l.pc=t->frames[t->depth-1].pc;
 }
