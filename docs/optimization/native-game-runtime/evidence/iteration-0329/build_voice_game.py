"""Build the active GAME with voice-identity and stock Look observation."""
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
earlier=DOCS/"iteration-0328/build_gate_game.py"
code=earlier.read_text(encoding="utf-8").split('sys.modules["proposal_sources"]',1)[0]
namespace={}
exec(compile(code,str(earlier),"exec"),namespace)
replace=namespace["replace"]
updates=namespace["updates"]

sound="gsc_host/g_cod1_script_sound_notify_host.inc"
replace(sound,
    'GscSoundVoiceStop(side);C1N_Reset(pending);GscTestError(error,cap,"streamed voice duration/drain timed out; no dialog_done generated")',
    '''G_Printf("[E0331 GAME_TIMEOUT] owner=%u generation=%u sequence=%llu tick=%d start=%d duration=%d drained=%d\\n",
    (unsigned)pending->identity.entity,(unsigned)pending->identity.generation,
    (unsigned long long)pending->identity.sequence,now,pending->start,pending->duration,side->voiceDrained);
    GscSoundVoiceStop(side);C1N_Reset(pending);GscTestError(error,cap,"streamed voice duration/drain timed out; no dialog_done generated")''')
replace(sound,
    'ops=GscSoundNotifyOps();(void)C1N_Report(&gscSoundOwners[report.identity.entity].pending,&report.identity,report.duration,level.time,&ops);',
    '''ops=GscSoundNotifyOps();
 {const int admitted=C1N_Report(&gscSoundOwners[report.identity.entity].pending,&report.identity,report.duration,level.time,&ops);
  G_Printf("[E0331 GAME_DURATION] owner=%u generation=%u sequence=%llu duration=%d admitted=%d tick=%d\\n",
   (unsigned)report.identity.entity,(unsigned)report.identity.generation,
   (unsigned long long)report.identity.sequence,report.duration,admitted,level.time);}''')
replace(sound,
    'side->voiceActive=0;side->voiceDrained=1;',
    '''side->voiceActive=0;side->voiceDrained=1;
 G_Printf("[E0331 GAME_DRAIN] owner=%u generation=%u sequence=%llu duration=%d tick=%d\\n",
  (unsigned)report.identity.entity,(unsigned)report.identity.generation,
  (unsigned long long)report.identity.sequence,report.duration,level.time);''')
replace(sound,
    'side->voiceFailed=1;C1N_Reset(&side->pending);return;',
    '''G_Printf("[E0331 GAME_VOICE_FAILED] owner=%u generation=%u sequence=%llu tick=%d\\n",
   (unsigned)report.identity.entity,(unsigned)report.identity.generation,
   (unsigned long long)report.identity.sequence,level.time);
  side->voiceFailed=1;C1N_Reset(&side->pending);return;''')

event="cod1_gsc/gsc_vm_event_payloads.inc"
replace(event,
    '        task->status=TASK_READY;stack_event_delivery_commit(r,task);awakened++;',
    '''        task->status=TASK_READY;stack_event_delivery_commit(r,task);awakened++;
        if (owner && (!strcmp(event,"look now") || !strcmp(event,"dialog_done"))) {
            const Func *root=r->program->funcs + task->frames[0].fn;
            fprintf(stderr,"[E0331 WAKE] owner=%u/%u task=%llu root=%s::%s frame=%llu tick=%d open=%d event=%s\\n",
                owner->slot,owner->generation,(unsigned long long)task->serial,
                r->program->modules[root->module],root->name,
                (unsigned long long)r->r237_frame_generation,r->now_ms,
                r->r237_frame_open,event);
            fflush(stderr);
        }''')
replace(event,
    '        return matched >= 0;',
    '''        if (owner && !strcmp(event,"look now") && task->depth>0) {
            const Func *root=r->program->funcs + task->frames[0].fn;
            const Func *sender=r->program->funcs + frame->fn;
            fprintf(stderr,"[E0331 LOOK] owner=%u/%u task=%llu root=%s::%s sender=%s::%s line=%d frame=%llu tick=%d open=%d woken=%d\\n",
                owner->slot,owner->generation,(unsigned long long)task->serial,
                r->program->modules[root->module],root->name,r->program->modules[sender->module],sender->name,line,
                (unsigned long long)r->r237_frame_generation,r->now_ms,r->r237_frame_open,
                matched);
            fflush(stderr);
        }
        return matched >= 0;''')
replace("cod1_gsc/gsc_vm_r243_thread_start.inc",
    ' joined=configured_precache_child_begin(r,parent,child);',
    ''' if (!strcmp(r->program->modules[r->program->funcs[fn].module],"animscripts/look") &&
     !strcmp(r->program->funcs[fn].name,"lookAtTarget")){
  fprintf(stderr,"[E0331 CHILD] parent=%llu child=%llu owner=%u/%u frame=%llu tick=%d open=%d\\n",
   (unsigned long long)parent_serial,(unsigned long long)child_serial,
   child->certificate.owner.slot,child->certificate.owner.generation,
   (unsigned long long)r->r237_frame_generation,r->now_ms,r->r237_frame_open);
  fflush(stderr);
 }
 joined=configured_precache_child_begin(r,parent,child);''')
eye="cod1_gsc/gsc_vm_spatial_natives.inc"
replace(eye,
    '    if(out)*out=staged;return 1;',
    '''    if(kind==GSC_SPATIAL_GET_EYE && r->executing_task && r->executing_task->depth>0){
        const Task *task=r->executing_task;
        const Func *fn=r->program->funcs + task->frames[task->depth-1].fn;
        if(!strcmp(r->program->modules[fn->module],"animscripts/look") && r->now_ms%500==0){
            fprintf(stderr,"[E0331 EYE_COMMIT] receiver=%u/%u task=%llu owner=%u/%u line=%d frame=%llu tick=%d open=%d\\n",
                expected.receiver.slot,expected.receiver.generation,(unsigned long long)task->serial,
                task->certificate.owner.slot,task->certificate.owner.generation,line,
                (unsigned long long)r->r237_frame_generation,r->now_ms,r->r237_frame_open);
            fflush(stderr);
        }
    }
    if(out)*out=staged;return 1;''')
sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:updates)
runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
