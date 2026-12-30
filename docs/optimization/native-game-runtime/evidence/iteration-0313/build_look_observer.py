"""Trace authored Look notifications from the script sender to spatial dispatch."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
previous=DOCS/"iteration-0312/build_partial_observer.py"
spec=importlib.util.spec_from_file_location("e0314_observer",previous)
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
VM="src/game/cod1_gsc/"


def all_sources():
    files=prior.all_sources()
    def replace(name,before,after):
        files[name]=prior.change(files.get(name,(ROOT/name).read_text(encoding="utf-8")),before,after)
    replace(VM+"gsc_vm_event_payloads.inc",
        "    if(descriptor!=ENTITY_EVENT_NOTIFY)return rfail(r,line,\"invalid payload event descriptor\");\n    return payload_deliver_owner(r,owner,event,values+1,argc-1,line,NULL,object)>=0;",
        """    if(descriptor!=ENTITY_EVENT_NOTIFY)return rfail(r,line,"invalid payload event descriptor");
    {
        const int matched=payload_deliver_owner(r,owner,event,values+1,argc-1,line,NULL,object);
        if(owner&&(!strcmp(event,"look now")||!strcmp(event,"eyes look now"))&&task->depth>0){
            const Func *root=r->program->funcs+task->frames[0].fn;
            const Func *sender=r->program->funcs+frame->fn;
            fprintf(stderr,"[E0315 NOTIFY] owner=%u/%u task=%llu root=%s::%s sender=%s::%s line=%d frame=%llu tick=%d bucket=%d open=%d controller=%d event=%s woken=%d\\n",
              owner->slot,owner->generation,(unsigned long long)task->serial,r->program->modules[root->module],root->name,
              r->program->modules[sender->module],sender->name,line,(unsigned long long)r->r237_frame_generation,
              r->now_ms,r237_bucket(r),r->r237_frame_open,r->r243_spatial_bucket_step!=NULL,event,matched);
            fflush(stderr);
        }
        return matched>=0;
    }""")
    replace(VM+"gsc_vm_event_payloads.inc",
        "        task->status=TASK_READY;stack_event_delivery_commit(r,task);awakened++;",
        """        task->status=TASK_READY;stack_event_delivery_commit(r,task);awakened++;
        if(owner&&(!strcmp(event,"look now")||!strcmp(event,"eyes look now"))){
            fprintf(stderr,"[E0315 WAKE] owner=%u/%u task=%llu cert_owner=%u/%u frame=%llu tick=%d bucket=%d event=%s\\n",
              owner->slot,owner->generation,(unsigned long long)task->serial,task->certificate.owner.slot,task->certificate.owner.generation,
              (unsigned long long)r->r237_frame_generation,r->now_ms,r237_bucket(r),event);
            fflush(stderr);
        }""")
    replace(VM+"gsc_vm_spatial_natives.inc",
        "    dispatch.receipt.request=request;r->spatial_dispatch=&dispatch;",
        """    if(kind==GSC_SPATIAL_GET_EYE&&r->now_ms<=7000&&dispatch.task->depth>0){
        const Func *root=r->program->funcs+dispatch.task->frames[0].fn;
        const Func *fn=r->program->funcs+dispatch.task->frames[dispatch.task->depth-1].fn;
        if(!strcmp(r->program->modules[fn->module],"animscripts/look")){
            fprintf(stderr,"[E0315 EYE] receiver=%u/%u task=%llu cert_owner=%u/%u root=%s::%s call=%s line=%d frame=%llu tick=%d bucket=%d open=%d controller=%d\\n",
              request.receiver.slot,request.receiver.generation,(unsigned long long)dispatch.task->serial,
              dispatch.task->certificate.owner.slot,dispatch.task->certificate.owner.generation,
              r->program->modules[root->module],root->name,fn->name,line,(unsigned long long)r->r237_frame_generation,
              r->now_ms,r237_bucket(r),r->r237_frame_open,dispatch.receipt.controller.actor_serial!=0);
            fflush(stderr);
        }
    }
    dispatch.receipt.request=request;r->spatial_dispatch=&dispatch;""")
    replace(VM+"gsc_vm_r243_thread_start.inc",
        " joined=configured_precache_child_begin(r,parent,child);\n child->initial_thread_result=initial_result;",
        """ if(!strcmp(r->program->modules[r->program->funcs[fn].module],"animscripts/look")&&
    !strcmp(r->program->funcs[fn].name,"lookAtTarget")&&parent->depth>0){
  const Func *caller=r->program->funcs+parent->frames[parent->depth-1].fn;
  fprintf(stderr,"[E0315 CHILD] parent=%llu child=%llu caller=%s::%s line=%d cert_owner=%u/%u frame=%llu tick=%d bucket=%d open=%d controller=%d\\n",
    (unsigned long long)parent_serial,(unsigned long long)child_serial,r->program->modules[caller->module],caller->name,line,
    child->certificate.owner.slot,child->certificate.owner.generation,(unsigned long long)r->r237_frame_generation,
    r->now_ms,r237_bucket(r),r->r237_frame_open,r->r243_spatial_bucket_step!=NULL);
  fflush(stderr);
 }
 joined=configured_precache_child_begin(r,parent,child);
 child->initial_thread_result=initial_result;""")
    return files


if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="build":
        del sys.argv[1]
        selected=all_sources()
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        prior.previous.prior.prior.prior.write_patch(Path(sys.argv[1]),all_sources())
