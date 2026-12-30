"""Issue an authored notetrack on a real ordinary MAIN before its stock Step."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
spec=importlib.util.spec_from_file_location("e0320_observer",DOCS/"iteration-0318/observe_asb_window.py")
parent=importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
VM="src/game/cod1_gsc/"


def all_sources():
    files=parent.all_sources()

    def change(name,before,after):
        old=files.get(name)
        if old is None:
            old=(ROOT/name).read_text(encoding="utf-8")
        files[name]=parent.parent.earlier.previous.change(old,before,after)

    change(parent.LOOK,'return trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==5;',
        'return trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==7;')
    change(VM+"gsc_session.c",'            "probe(target){ source = self geteye(); chosen = target geteye(); again = target geteye(); return again; }";',
        r'''            "#using_animtree(\"generic_human\"); "
            "probe(target){ source = self geteye(); chosen = target geteye(); again = target geteye(); return again; } "
            "arm(){ self setflaggedanimknobrestart(\"diag_asb_note\", %Training_facial_Elder_001_goodtoseeyou, 1, 0, 4); "
            "self waittill(\"diag_asb_note\", payload); }";''')
    change(VM+"gsc_vm_r243_actor_script_context.inc",
        """    if(entered_task&&!stack_wait_queue_suspend(r,entered_task,scope.time_root))goto done;
    if(actor_step&&actor_step(actor_context,r243_actor_script_run_current,&scope)!=1){""",
        """    if(entered_task&&!stack_wait_queue_suspend(r,entered_task,scope.time_root))goto done;
    {
        extern int G_Cod1DiagPartialEyeEnabled(void);
        static uint64_t armed_runtime;
        if(G_Cod1DiagPartialEyeEnabled()&&generation==2&&!strcmp(entry.module,"animscripts/stop")&&
           armed_runtime!=r->array_token){
            GscEntityScriptEntry arm={0};
            GscEntityScriptRun arm_run={0};
            int armed;
            armed_runtime=r->array_token;
            arm.entity=scope.certificate.owner;
            strcpy(arm.module,"diag/partial_eye");strcpy(arm.function,"arm");
            /* Same scoped entry service and actual certificate/map as the
             * stock MAIN. The already retained MAIN stays parked. */
            r->execution_budget=NULL;r->advancing=0;
            armed=execute_entity_values_owned_map_r243(r,&arm,&scope.certificate,map,NULL,0,&arm_run,NULL,NULL);
            r->advancing=1;r->execution_budget=&r->r237_frame_budget;
            G_Printf("[E0321 ARM] owner=%u frame=%llu tick=%d bucket=%d accepted=%d task=%llu status=%d\\n",
             arm.entity.slot,(unsigned long long)generation,r->now_ms,r237_bucket(r),armed,
             (unsigned long long)arm_run.task_serial,arm_run.status);
            if(!armed||arm_run.status!=GSC_ENTITY_ENTRY_WAITING||!r243_actor_script_scope_current(&scope))goto done;
        }
    }
    if(actor_step&&actor_step(actor_context,r243_actor_script_run_current,&scope)!=1){""")
    return files


if __name__=="__main__":
    selected=all_sources()
    if len(sys.argv)>1 and sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        parent.parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)
