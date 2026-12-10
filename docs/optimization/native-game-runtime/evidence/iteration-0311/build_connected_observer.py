"""Build the E0312 candidate with private connected-client observation."""
import importlib.util
import json
from pathlib import Path
import sys
import types

ROOT = Path.cwd()
DOCS = ROOT / "docs/optimization/native-game-runtime/evidence"
previous = DOCS / "iteration-0310/proposal_sources.py"
spec = importlib.util.spec_from_file_location("e0312_proposal", previous)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
change = prior.change
HOST = "src/game/gsc_host/"


def overlay(init_row=False, diagnose=False, completion=False):
    if init_row:
        import proposal_sources as repair
        if completion:
            import completion_sources as handoff
            files = handoff.all_sources()
        else:
            files = repair.all_sources()
        path = repair.POSE
        text = files[path]
        files[path] = change(text, " if(!ActorPoseReadRowAllowed(r,now,&read,&read.phase,spatial!=NULL))return 0;",
            """ if(!ActorPoseReadRowAllowed(r,now,&read,&read.phase,spatial!=NULL))return 0;
 if(spatial&&!read.frame)G_Printf("[E0313 INIT_ROW] slot=%u tick=%d tree_tick=%d init_task=%llu vm_frame=%llu\\n",
  entity->slot,now,r->tick,(unsigned long long)cod1Actors[lease.actorIndex].scriptedController.initTask,
  (unsigned long long)read.phase.generation);""".replace("\\\\n","\\n"))
    else:
        files = prior.all_sources()
    path = "src/ui/ui_main.c"
    text = (ROOT / path).read_text(encoding="utf-8")
    files[path] = change(text, "void _UI_Refresh( int realtime ) {\n\tstatic int index;",
        """/* One diagnostic acknowledgement via the UI's existing close route.
 * The launch must opt in and the local client must already be active. */
static void UI_E0313ObservePause(void){
 static int attempted;
 uiClientState_t client;
 uiMenuCommand_t menu;
 const menuDef_t*focused;
 if(attempted||!trap_Cvar_VariableValue("ui_e0313AcknowledgePause")||
    !(trap_Key_GetCatcher()&KEYCATCH_UI)||!trap_Cvar_VariableValue("cl_paused")||
    !trap_Cvar_VariableValue("sv_running"))return;
 trap_GetClientState(&client);
 if(client.connState!=CA_ACTIVE)return;
 menu=_UI_GetActiveMenu();
 focused=Menu_GetFocused();
 if(menu!=UIMENU_INGAME&&menu!=UIMENU_BRIEFING&&menu!=UIMENU_PREGAME&&
    (!focused||!focused->window.name||Q_stricmp(focused->window.name,"main")))return;
 attempted=1;
 trap_Print(va("[E0313 UI] active=%d menu=%d focused=%s pause=1\\n",
    client.connState,menu,focused&&focused->window.name?focused->window.name:"none"));
 _UI_KeyEvent(K_ESCAPE,qtrue);
 if(trap_Cvar_VariableValue("cl_paused")){
  trap_Print("[E0313 UI] Escape left pause active; using the native menu close handler\\n");
  _UI_SetActiveMenu(UIMENU_NONE);
 }
 trap_Print(va("[E0313 UI] pause=%d catcher=%d\\n",
    (int)trap_Cvar_VariableValue("cl_paused"),trap_Key_GetCatcher()));
}

void _UI_Refresh( int realtime ) {
\tstatic int index;""")
    files[path] = change(files[path], "\tUI_UpdateCvars();\n\n\tif ( Menu_Count() > 0 ) {",
                            "\tUI_UpdateCvars();\n\tUI_E0313ObservePause();\n\n\tif ( Menu_Count() > 0 ) {")
    path = HOST + "g_cod1_actor_controller_animation.inc"
    text = change(files[path], " if(!ActorControllerPreparedInvoke(o))goto done;", """ if(!ActorControllerPreparedInvoke(o))goto done;
 G_Printf("[E0313 PREPARED] slot=%u generation=%u lease=%llu frame=%llu tick=%d\\n",
  owner.slot,owner.generation,(unsigned long long)o->lease.serial,
  (unsigned long long)o->q.frame_generation,o->now);""")
    text = change(text, "   o->readIteration=iterations;", """   const C1FaceFrame*read=cod1FaceFrames+o->lease.actorIndex;
   G_Printf("[E0313 PARTIAL] slot=%u frame=%llu tick=%d iteration=%d open=%d done=%d pending=%u next=%u permit=%d\\n",
    owner.slot,(unsigned long long)read->frame,o->now,iterations,read->open,read->done,read->count,read->nextNote,o->framePermit);
   o->readIteration=iterations;""")
    files[path] = change(text, "   o->readIteration=0;\n   if(!ok||!ActorControllerAnimationCurrent(o))goto done;",
        """   o->readIteration=0;
   if(!ok||!ActorControllerAnimationCurrent(o))goto done;
   G_Printf("[E0313 RESUME] slot=%u frame=%llu iteration=%d\\n",
    owner.slot,(unsigned long long)o->q.frame_generation,iterations);""")
    path = HOST + "g_cod1_actor_look_host.inc"
    text = change(files[path], "    ActorRefEqual(&c->entity,&controller.controller.owner)){",
        """    ActorRefEqual(&c->entity,&controller.controller.owner)){
  G_Printf("[E0313 QUERY] slot=%u frame=%llu tick=%d\\n",
   c->entity.slot,(unsigned long long)controller.generation,c->now);""")
    files[path] = change(text, "  cod1ActorEyes[lease->actorIndex]=s->cache;\n  ok=1;",
        """  cod1ActorEyes[lease->actorIndex]=s->cache;
  if(read->readIteration)G_Printf("[E0313 COMMIT] slot=%u frame=%llu tick=%d iteration=%d\\n",
   lease->entity.slot,(unsigned long long)read->controller.generation,s->cache.tick,read->readIteration);
  ok=1;""")

    if diagnose:
        path = HOST + "g_cod1_actor_look_host.inc"
        text = files[path]
        text = change(text, " free(s);\n return ok;\n}", """ G_Printf("[E0313 EYE_COMPLETE] slot=%u tick=%d reply=%d ok=%d\\n",
   lease->entity.slot,s->cache.tick,reply!=NULL,ok);
 free(s);
 return ok;
}""")
        text = change(text, '  if(!ActorLookTagMatrix(&c,"BIP01 HEAD",matrix)||!ActorEyeMatrixOrigin(matrix,reply.vector))goto done;', """  if(!ActorLookTagMatrix(&c,"BIP01 HEAD",matrix)){
   G_Printf("[E0313 EYE] slot=%u stage=tag\\n",q.receiver.slot);goto done;
  }
  if(!ActorEyeMatrixOrigin(matrix,reply.vector)){
   G_Printf("[E0313 EYE] slot=%u stage=translation\\n",q.receiver.slot);goto done;
  }""")
        text = change(text, " if(!ActorLookFence(&c)||!ActorEyeSnapshots(&c,s))goto done;", """ if(!ActorLookFence(&c)||!ActorEyeSnapshots(&c,s)){
  G_Printf("[E0313 EYE] slot=%u stage=fence\\n",q.receiver.slot);goto done;
 }""")
        text = change(text, "   if(!G_Cod1GscSpatialStageCompletion(input,current,ctx,ActorEyeComplete,s,sizeof(*s)))goto done;", """   if(!G_Cod1GscSpatialStageCompletion(input,current,ctx,ActorEyeComplete,s,sizeof(*s))){
    G_Printf("[E0313 EYE] slot=%u stage=completion_registration\\n",q.receiver.slot);goto done;
   }
   G_Printf("[E0313 EYE] slot=%u stage=staged\\n",q.receiver.slot);""")
        files[path] = text
        path = HOST + "g_cod1_actor_face_tags.inc"
        text = files[path]
        text = change(text, "int bone,ok=0;unsigned i,bones=0;", 'int bone,ok=0;unsigned i,bones=0;const char *trace="alloc";')
        for landmark, state in (
            (" if(c->sourcePose<0", "source_selection"),
            (" if(!c->sourcePose){\n if(!(c->scripted?", "wire"),
            (" r=ActorFaceTagResource(c);", "binding_or_bone"),
            (" if(cod1NativeDObjEnabled){\n  if(!ActorFaceQueryBones", "matrix"),
            (" if(!ActorFaceTagFence(c)||!ActorGoalBuffers(actor", "publish"),
        ):
            text = change(text, landmark, f' trace="{state}";\n' + landmark)
        files[path] = change(text, "done:\n if(c){for", """done:
 if(read&&read->spatial&&!ok)G_Printf("[E0313 TAG] slot=%u stage=%s\\n",actor->slot,trace);
 if(c){for""")
        path = HOST + "g_cod1_actor_face_frame.inc"
        text = files[path]
        text = change(text, " if(!ActorPoseReadAllowed(r,now,read))return NULL;\n c=ActorFaceFrameBorrow(input,now,current,ctx);\n if(!c||ActorPoseReadAllowed(r,now,read))return c;", """ if(!ActorPoseReadAllowed(r,now,read)){
  G_Printf("[E0313 WIRE] slot=%u stage=before\\n",input->slot);return NULL;
 }
 c=ActorFaceFrameBorrow(input,now,current,ctx);
 if(!c){G_Printf("[E0313 WIRE] slot=%u stage=borrow\\n",input->slot);return NULL;}
 if(ActorPoseReadAllowed(r,now,read))return c;
 G_Printf("[E0313 WIRE] slot=%u stage=after\\n",input->slot);""")
        files[path] = text
    if init_row:
        del files["src/ui/ui_main.c"]
    return files


def build(init_row=False, diagnose=False, completion=False):
    source = DOCS / "iteration-0308/build_candidate.py"
    selected=overlay(init_row, diagnose, completion)
    sys.modules["proposal_sources"] = types.SimpleNamespace(ROOT=ROOT, all_sources=lambda:selected)
    if init_row:
        exec(compile(source.read_text(encoding="utf-8"), str(source), "exec"), {"__name__":"__main__"})
        return
    script = change(source.read_text(encoding="utf-8"), "    existing.main()",
        """    template = path.read_text(encoding="utf-8")
    template = template.replace('if name not in ("game",): continue',
                                'if name not in ("game","ui"): continue')
    exec(compile(template, str(path), "exec"), existing.__dict__)
    existing.shutil = types.SimpleNamespace(which=shutil.which, copyfile=shutil.copyfile,
                                            copytree=copy_game_sources, ignore_patterns=shutil.ignore_patterns)
    existing.main()""")
    exec(compile(script, str(source), "exec"), {"__name__":"__main__"})


if __name__ == "__main__":
    if len(sys.argv)>1 and sys.argv[1] in ("build","build-init-row","build-diagnostic","build-completion"):
        init_row=sys.argv[1]!="build"
        completion=sys.argv[1]=="build-completion"
        diagnose=completion or sys.argv[1]=="build-diagnostic"
        del sys.argv[1]
        build(init_row, diagnose, completion)
    else:
        completion=len(sys.argv)>2 and sys.argv[2]=="completion"
        diagnose=completion or (len(sys.argv)>2 and sys.argv[2]=="diagnostic")
        prior.prior.prior.write_patch(Path(sys.argv[1]), overlay(diagnose, diagnose, completion))
