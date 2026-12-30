"""Build the scoped script animation admission change, optionally observed."""
from pathlib import Path
import argparse
import difflib
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
HOST="src/game/gsc_host/"
CORE=HOST+"g_cod1_actor_generic_host.inc"
PRONE=HOST+"g_cod1_actor_active_prone.inc"
AIM=HOST+"g_cod1_actor_aim_at_pos.inc"
IMMEDIATE=HOST+"g_cod1_actor_immediate_host.inc"


def all_sources(observe=False):
    selected={}

    def change(path,old,new):
        text=selected.get(path)
        if text is None:
            text=(ROOT/path).read_text(encoding="utf-8")
        assert text.count(old)==1,(path,old[:150],text.count(old))
        selected[path]=text.replace(old,new)

    change(CORE,
       ' int (*mutate)(C1GARecord*,void*),void *user) {\n cod1ActorLease_t lease,after;',
       ' int (*mutate)(C1GARecord*,void*),void *user,int vmAnimationCommand) {\n cod1ActorLease_t lease,after;')
    change(CORE,
       ''' /* These typed adapters own command semantics on an unpublished tree. Their
  * mutators validate methods/resources/registration; phase admission must not
  * maintain a second method list. Clock/pose/other mutators do not acquire this
  * operation class merely because they share the transaction implementation. */
 const int animationCommand=user&&(mutate==ActorGenericMutate||mutate==ActorScriptedMutate||mutate==ActorFaceMutate);
''',
       ''' /* Callers grant the script command class only after choosing its source
  * and mutator. The existing row receipt and provider closure still decide
  * whether this transaction can edit before the selected clock runs. */
''')
    change(CORE,"(animationCommand||lookNodes)","(vmAnimationCommand||lookNodes)")
    change(CORE,"(animationCommand&&!ActorFaceFrameClosure(&stage))","(vmAnimationCommand&&!ActorFaceFrameClosure(&stage))")
    change(CORE,
      "owned?ActorControllerGenericSourceCurrent:current,owned?ActorControllerGenericSourceContext():ctx,mutate,user);",
      "owned?ActorControllerGenericSourceCurrent:current,owned?ActorControllerGenericSourceContext():ctx,mutate,user,user&&kind!=0);")
    change(PRONE,
      "if(!ActorGenericTransactionCore(&ref,v.q.runtime_identity,v.q.catalog_identity,now,borrowed,bytes,error,cap,ActorProneFence,m,ActorProneApply,&v))goto done;",
      '''/* ActorProneFrame uses the same mutator but belongs to the clock.
   * Only a script command can use the previous-row admission. */
  if(!ActorGenericTransactionCore(&ref,v.q.runtime_identity,v.q.catalog_identity,now,borrowed,bytes,error,cap,ActorProneFence,m,ActorProneApply,&v,!frame))goto done;''')
    change(AIM,"c->source,c->bytes,error,cap,ActorAimFence,m,ActorAimApply,m);\n }",
               "c->source,c->bytes,error,cap,ActorAimFence,m,ActorAimApply,m,0);\n }")
    change(IMMEDIATE,
      "ActorControllerGenericSourceCurrent,ActorControllerGenericSourceContext(),ActorGenericMutate,&q);",
      "ActorControllerGenericSourceCurrent,ActorControllerGenericSourceContext(),ActorGenericMutate,&q,1);")
    if observe:
        earlier=DOCS/"iteration-0329/build_voice_game.py"
        code=earlier.read_text(encoding="utf-8").split('\nsys.modules["proposal_sources"]',1)[0]
        voice={}
        exec(compile(code,str(earlier),"exec"),voice)
        common=voice["updates"]
        assert not set(selected)&set(common)
        selected.update(common)
        change(PRONE,
          '''  if(!ActorGenericTransactionCore(&ref,v.q.runtime_identity,v.q.catalog_identity,now,borrowed,bytes,error,cap,ActorProneFence,m,ActorProneApply,&v,!frame))goto done;''',
          '''  if(!ActorGenericTransactionCore(&ref,v.q.runtime_identity,v.q.catalog_identity,now,borrowed,bytes,error,cap,ActorProneFence,m,ActorProneApply,&v,!frame)){
   if(!frame&&v.update)G_Printf("[E0333 POSTURE_REJECT] owner=%u/%u host=%d tree=%d first=%u second=%u\\n",
    ref.slot,ref.generation,now,m->owner.graph.tick,v.q.animation[0].ordinal,v.q.animation[1].ordinal);
   goto done;
  }''')
        change(PRONE,
          "}ok=1;\n if(!frame&&g_debugMove",
          '''}ok=1;
 if(!frame&&v.update){
  const C1GARecord*r=cod1GenericActors+lease.actorIndex;
  G_Printf("[E0333 POSTURE_COMMIT] owner=%u/%u host=%d before=%d after=%d first=%u second=%u rev_before=%llu rev_after=%llu probe=%d prone_tick=%d\\n",
   ref.slot,ref.generation,now,m->owner.graph.tick,r->tick,v.q.animation[0].ordinal,v.q.animation[1].ordinal,
   (unsigned long long)m->owner.graph.revision,(unsigned long long)r->revision,query,
   cod1Actors[lease.actorIndex].nativeData.actor.proneTick);
 }
 if(!frame&&g_debugMove''')
    return selected


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--patch",type=Path)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--observer",action="store_true")
    args=parser.parse_args()
    selected=all_sources(args.observer)
    if args.patch:
        assert not args.observer and not args.output
        lines=[]
        for path,text in sorted(selected.items()):
            old=(ROOT/path).read_text(encoding="utf-8")
            lines+=difflib.unified_diff(old.splitlines(True),text.splitlines(True),fromfile="a/"+path,tofile="b/"+path)
        args.patch.write_text("".join(lines),encoding="utf-8",newline="\n")
    else:
        assert args.output is not None
        sys.argv=[sys.argv[0],"--output",str(args.output)]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")


if __name__=="__main__":
    main()
