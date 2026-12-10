"""Observe the actual notetrack and VM tasks within a native partial step."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT = Path.cwd()
DOCS = ROOT / "docs/optimization/native-game-runtime/evidence"
PREVIOUS = DOCS / "iteration-0311"
sys.path.insert(0, str(PREVIOUS))
spec = importlib.util.spec_from_file_location("e0313_observer",PREVIOUS/"build_connected_observer.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
change = previous.change
VM = "src/game/cod1_gsc/"
HOST = "src/game/gsc_host/"


def all_sources():
    files = previous.overlay(True, True, True)
    def replace(name, before, after):
        files[name] = change(files.get(name, (ROOT/name).read_text(encoding="utf-8")), before, after)

    replace(VM+"gsc_vm_r243_controller_driver.inc",
            " count=payload_deliver_selected(r,owner,name,&v,1,0,NULL);\n return count>=0", """ count=payload_deliver_selected(r,owner,name,&v,1,0,NULL);
 fprintf(stderr,"[E0314 NOTIFY] slot=%u frame=%llu tick=%d bucket=%d event=%s payload=%s woken=%d\\n",
   owner->slot,(unsigned long long)s->lease->q.frame_generation,s->lease->now,r237_bucket(r),name,v.str,count);
 fflush(stderr);
 return count>=0""")
    replace(VM+"gsc_vm_r243_actor_script_context.inc",
            "    r->r243_spatial_bucket_step=step;\n    ok=r237_drain_bucket(r,&r->r237_frame_budget);\n    r->r243_spatial_bucket_step=NULL;",
            """    r->r243_spatial_bucket_step=step;
    if(step){
      fprintf(stderr,"[E0314 BEGIN] slot=%u frame=%llu bucket=%d\\n",s->certificate.owner.slot,
        (unsigned long long)s->frame,r237_bucket(r));
      fflush(stderr);
    }
    ok=r237_drain_bucket(r,&r->r237_frame_budget);
    if(step){
      fprintf(stderr,"[E0314 END] slot=%u frame=%llu bucket=%d ok=%d\\n",s->certificate.owner.slot,
        (unsigned long long)s->frame,r237_bucket(r),ok);
      fflush(stderr);
    }
    r->r243_spatial_bucket_step=NULL;""")
    replace(VM+"gsc_vm_r237_frame_buckets.inc",
            "   r->executing_task=chosen;\n   configured_precache_dispatch_begin(r,chosen);",
            """   r->executing_task=chosen;
   if(r->r243_spatial_bucket_step&&chosen->depth>0){
    const Func *root=r->program->funcs+chosen->frames[0].fn;
    const Frame *top=chosen->frames+chosen->depth-1;
    const Func *current=r->program->funcs+top->fn;
    fprintf(stderr,"[E0314 TASK] frame=%llu bucket=%d serial=%llu root=%s::%s current=%s::%s pc=%d\\n",
      (unsigned long long)r->r237_frame_generation,r237_bucket(r),(unsigned long long)chosen->serial,
      r->program->modules[root->module],root->name,r->program->modules[current->module],current->name,top->pc);
    fflush(stderr);
   }
   configured_precache_dispatch_begin(r,chosen);""")
    replace(VM+"gsc_vm_spatial_natives.inc",
            "    if(kind==GSC_SPATIAL_GET_EYE&&r->r243_spatial_bucket_step)\n        (void)r243_spatial_controller_read(r,&dispatch.receipt.controller);",
            """    if(kind==GSC_SPATIAL_GET_EYE&&r->r243_spatial_bucket_step){
        int issued=r243_spatial_controller_read(r,&dispatch.receipt.controller);
        fprintf(stderr,"[E0314 VM_EYE] slot=%u frame=%llu bucket=%d serial=%llu issued=%d owner=%u\\n",
          request.receiver.slot,(unsigned long long)r->r237_frame_generation,r237_bucket(r),
          (unsigned long long)dispatch.task->serial,issued,dispatch.receipt.controller.owner.slot);
        fflush(stderr);
    }""")
    replace(HOST+"g_cod1_actor_look_host.inc",
            " if(hit)memcpy(reply.vector,cache->origin,12);", """ if(cod1ControllerAnimation.readIteration){
  cod1SpatialControllerRead_t issued;
  int owned=G_Cod1GscSpatialControllerRead(input,current,ctx,&issued);
  G_Printf("[E0314 GAME_EYE] slot=%u frame=%llu tick=%d iteration=%d issued=%d hit=%d\\n",
    q.receiver.slot,(unsigned long long)cod1ControllerAnimation.q.frame_generation,c.now,
    cod1ControllerAnimation.readIteration,owned,hit);
 }
 if(hit)memcpy(reply.vector,cache->origin,12);""")
    return files


if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="build":
        del sys.argv[1]
        selected=all_sources()
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        previous.prior.prior.prior.write_patch(Path(sys.argv[1]),all_sources())
