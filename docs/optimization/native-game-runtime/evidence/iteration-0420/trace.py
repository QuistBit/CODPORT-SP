"""Add observations only to the same diagnostic GAME as the E0338 archive."""
from pathlib import Path
import runpy,sys,types,hashlib
ROOT=Path.cwd()
DOCS=ROOT/'docs/optimization/native-game-runtime/evidence'
BASE=ROOT/'build/native-game-runtime'
work=BASE/'iteration-0420'
old=BASE/'iteration-0334/course-retirement-game/obj/inputs'
def trace(overlay):
    def edit(file,anchor,add):
        path='src/game/cod1_gsc/gsc_vm_'+file+'.inc'
        src=overlay.get(path,(ROOT/path).read_text(encoding="utf-8"))
        assert src.count(anchor)==1,(file,anchor)
        overlay[path]=src.replace(anchor,anchor+'\n'+add)
    edit('results','i=&g->code[p->instruction];status=1;',r'''
        if(i->line>=1053&&i->line<=1234&&f->self.kind==V_ENTITY&&
          (!_stricmp(fun->name,"CrouchRunToProne")||!_stricmp(fun->name,"PlayTransitionAnimation")||!_stricmp(fun->name,"waitSetStates"))){
          fprintf(stderr,"[E0422] row %d %u %u %llu %llu %llu %d %s %d %d %llu %d\n",r->now_ms,
            f->self.entity.slot,f->self.entity.generation,(unsigned long long)f->self.entity.epoch,
            (unsigned long long)task->serial,(unsigned long long)f->allocation,task->depth,
            fun->name,i->line,p->instruction,(unsigned long long)r->r237_frame_generation,r->r237_frame_open);
        }''')
    edit('r232_actor_look','scalar_integer(&value,reply.boolean);',r'''
        if(kind==GSC_ACTOR_LOOK_MAY_MOVE)
          fprintf(stderr,"[E0422] move %d %u %u %llu %llu %d %d %08x %08x %08x\n",r->now_ms,q.entity.slot,q.entity.generation,(unsigned long long)q.entity.epoch,(unsigned long long)r->executing_task->serial,line,reply.boolean,q.vector_bits[0],q.vector_bits[1],q.vector_bits[2]);''')
    edit('r232_actor_animations','\n    if(source){int accepted=r243_source_end(r,&dispatch,1);source=0;if(!accepted)goto refused;}',r'''
    if(kind==GSC_ACTOR_ANIMATION_UPDATE_PRONE||!_stricmp(original.notify,"transAnimDone2"))
      fprintf(stderr,"[E0422] anim %d %u %u %llu %llu %d %d %u %u %s\n",r->now_ms,original.entity.slot,original.entity.generation,(unsigned long long)original.entity.epoch,(unsigned long long)l.serial,line,kind,original.animation[0].ordinal,original.animation[1].ordinal,original.notify[0]?original.notify:"-");''')
    for key,anchor in [('wait','str_copy(task->event,sizeof(task->event),event);task->status=TASK_EVENT;if(r->precache_string_enabled)precache_string_wait_boundary(r,task);'),('wake','task->status=TASK_READY;stack_event_delivery_commit(r,task);awakened++;')]:
        edit('event_payloads',anchor,r'''
        if(owner&&!_stricmp(event,"transAnimDone2")){
            fprintf(stderr,"[E0422] KEY %d %u %u %llu %llu %llu %d %d %llu %d\n",r->now_ms,owner->slot,owner->generation,(unsigned long long)owner->epoch,(unsigned long long)task->serial,(unsigned long long)frame->allocation,task->depth,line,(unsigned long long)r->r237_frame_generation,r->r237_frame_open);
            fflush(stderr);
        }'''.replace('KEY',key))
script=(DOCS/'iteration-0334/build_course_retirement.py').read_text(encoding='utf-8')
assert script.count('    sys.argv=')==1
script=script.replace('    sys.argv=','    trace(overlay)\n    sys.argv=')
sys.argv=[sys.argv[0],'--output',str(work/'trace-game')]
exec(compile(script,'E0336','exec'),dict(__name__='__main__',trace=trace))
