"""Instrument only B01 range checks removed by the isolated FaceFrame candidate."""
import argparse
from pathlib import Path

def replace(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)

def prepare(base, root):
    directory = Path("src/game/gsc_host")
    overlay = root / directory
    overlay.mkdir(exist_ok=True, parents=True)
    outputs = {}
    def src(name):
        return (base / directory / name).read_text()
    def save(name, text):
        outputs[name] = text
        (overlay / name).write_text(text)
    def tag(call, path):
        name, rest = call.split("(", 1)
        return name + "Range(" + path + "," + rest
    def under(s, label, needle, target, path):
        start = s.index(label)
        stop = s.index(needle, start) + len(needle)
        return s[:start] + replace(s[start:stop], target, tag(target,path)) + s[stop:]
    f = "g_cod1_actor_face_frame.inc"
    s = src(f)
    read = "ActorFaceFrameRead(input,now,current,ctx)"
    for label, path in [("static C1FaceFrameCall *ActorFaceFrameEnter(", "FF_READ_OTHER"),
                        ("int G_Cod1ActorFaceClockSelect(", "FF_READ_SELECT"),
                        ("int G_Cod1ActorFaceFrameBegin(", "FF_READ_BEGIN")]:
        s = under(s, label, read, read, path)
    s = replace(s, "static C1FaceFrameCall *ActorFaceFrameRead(const", "static C1FaceFrameCall *ActorFaceFrameReadRange(int path,const")
    pattern = "!ActorGoalBuffers(input,sizeof(*input),NULL,0,NULL,0)||ActorGenericPrivate(input,sizeof(*input)))return NULL;"
    s = replace(s, "cod1GenericOperation.busy||\n    "+pattern,
        """cod1GenericOperation.busy)return NULL;
 /* Public Read retains its initial GoalBuffers. Public Step has already
  * checked input+resume, so its second GoalBuffers is also removed. */
 if(path==FF_READ_PUBLIC_STEP || path>=FF_READ_PREPARED){
  if(FF_RANGE(path,!ActorGoalBuffers(input,sizeof(*input),NULL,0,NULL,0)||ActorGenericPrivate(input,sizeof(*input))))return NULL;
 }else if(!ActorGoalBuffers(input,sizeof(*input),NULL,0,NULL,0)||
          FF_RANGE(path,ActorGenericPrivate(input,sizeof(*input))))return NULL;""")
    step = "G_Cod1ActorFaceFrameStep(const GscEntityRef*input,int now,uint64_t generation,int*resume,int(*current)(void*),void*ctx)"
    drain = "G_Cod1ActorFaceFrameDrain(const GscEntityRef*input,int now,uint64_t generation,int(*current)(void*),cod1ActorFaceNoteCallback deliver,void*ctx)"
    s = replace(s, "int "+step, "static int "+step.replace("Step(", "StepRange(int path,"))
    s = replace(s, "int "+drain, "static int "+drain.replace("Drain(", "DrainRange(int path,"))
    s = replace(s, "if(!resume||!ActorGoalBuffers(input,input?sizeof(*input):0,resume,sizeof(*resume),NULL,0)||ActorGenericPrivate(resume,sizeof(*resume))||ActorOverlap(input,input?sizeof(*input):0,resume,sizeof(*resume)))return 0;",
        """if(!resume)return 0;
 if(path==FF_READ_CTRL_STEP){
  if(FF_RANGE(FF_CTRL_STEP_BUFFERS,!ActorGoalBuffers(input,input?sizeof(*input):0,resume,sizeof(*resume),NULL,0)||ActorGenericPrivate(resume,sizeof(*resume))||ActorOverlap(input,input?sizeof(*input):0,resume,sizeof(*resume))))return 0;
 }else if(!ActorGoalBuffers(input,input?sizeof(*input):0,resume,sizeof(*resume),NULL,0)||
          FF_RANGE(FF_PUBLIC_STEP_RESUME,ActorGenericPrivate(resume,sizeof(*resume)))||
          ActorOverlap(input,input?sizeof(*input):0,resume,sizeof(*resume)))return 0;""")
    assert s.count(read)==2
    s = s.replace(read, tag(read, "path"))
    s += "\nint "+step+"{return G_Cod1ActorFaceFrameStepRange(FF_READ_PUBLIC_STEP,input,now,generation,resume,current,ctx);}\n"
    s += "int "+drain+"{return G_Cod1ActorFaceFrameDrainRange(FF_READ_PUBLIC_DRAIN,input,now,generation,current,deliver,ctx);}\n"
    save(f, (root/"ranges.inc").read_text() + "\n" + s)
    label = "g_cod1_actor_controller_animation.inc"
    s = src(label)
    for call, flag in [("ActorFaceFrameRead(&owner,o->now", "FF_READ_PREPARED"),
                       ("G_Cod1ActorFaceFrameStep(&owner,o->now","FF_READ_CTRL_STEP"),
                       ("G_Cod1ActorFaceFrameDrain(&owner,o->now", "FF_READ_CTRL_DRAIN")]:
        s = replace(s,call,tag(call,flag))
    save(label,s)
    label="g_cod1_actor_scripted_record.inc"
    call="ActorFaceFrameRead(&owner,now,ActorNormalUpdateCurrent,u)"
    save(label,replace(src(label),call,tag(call,"FF_READ_NORMAL")))
    label="g_cod1_actor_source_pose.inc"
    s=replace(src(label), read, tag(read,"FF_READ_SOURCE"))
    expr="!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),NULL,0)||ActorGenericPrivate(out,sizeof(*out))"
    save(label,replace(s,expr,"FF_RANGE(FF_SOURCE_BUFFERS,"+expr+")"))
    label="g_cod1_actor_scripted_frame.inc"
    s=src(label)
    s=under(s,"int G_Cod1ActorScriptedClockSelect(",read,read,"FF_READ_SCRIPTED_SELECT")
    save(label,under(s,"int G_Cod1ActorScriptedSampleFull(",read,read,"FF_READ_SCRIPTED_SAMPLE"))
    label="g_cod1_turret_host.inc"
    call="ActorFaceFrameRead(ref,now,current,ctx)"
    save(label,replace(src(label),call,tag(call,"FF_READ_INSPECT")))
    assert not any("ActorFaceFrameRead(" in value for value in outputs.values())

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("builder",type=Path,nargs="?")
    args=parser.parse_args()
    dest=Path(__file__).resolve().parent
    prepare(args.source,dest)
    if args.builder:
        s=args.builder.read_text()
        s=replace(s,"==5","==6")
        (dest/"build.py").write_text(s)
