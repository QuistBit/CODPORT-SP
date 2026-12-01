import argparse
from pathlib import Path
import subprocess
import tempfile

def run(repo,baseline,candidate):
    here=Path(__file__).resolve().parent
    face=(candidate/'src/game/gsc_host/g_cod1_actor_face_frame.inc').read_text()
    fixture=(repo/'tools/tests/opt_r45d_face_callback_test.c').read_text()
    key='static int ActorGoalBuffers(';start=fixture.index(key);idx=fixture.index('{',start)+1
    fixture=fixture[:start]+'static unsigned bufferChecks;\n'+fixture[start:idx]+'++bufferChecks;'+fixture[idx:]
    alias='static int ActorGenericPrivate(const void*p,size_t n){'
    fixture=fixture.replace(alias,'static const void *forcedPrivate;\n'+alias+'\n if(n&&p==forcedPrivate)return 1;')
    # These production links make the aggregate boundary complete for both
    # external spans. If a provider disappears, require the tests to be revisited.
    host=baseline/'src/game/gsc_host'
    for file,anchors in {
        'g_cod1_actor_goal.inc':['!ActorGoalPrivate(p,n)&&!ActorGoalPrivate(out,bytes)','G_Cod1EntityStorageProtected(p,n)'],
        'g_cod1_entity_host.c':['TurretStoragePrivate(pointer,size)'],
        'g_cod1_turret_host.inc':['ActorGenericPrivate(p,n)']
    }.items():
        text=(host/file).read_text(encoding='latin1')
        for anchor in anchors:assert anchor in text,(file,anchor)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        (root/'face-fixture.c').write_text(fixture)
        (root/'face_core.inc').write_text(face[face.index('static int ActorFaceFrameFence('):face.index('int G_Cod1ActorFaceClockSelect(')])
        (root/'face_drain.inc').write_text(face[face.index('static void ActorFaceFramePoison('):])
        step=face.index('int G_Cod1ActorFaceFrameStep(')
        (root/'step-entry.inc').write_text(face[step:face.index('\n}',step)+2])
        subprocess.run(['cl','/nologo','/std:c11','/O2','/DAUTHORITATIVE_TREE','/I'+tmp,
                        '/I'+str(baseline/'src/game/gsc_host'),str(here/'boundary.c'),'/Fe:'+str(root/'test.exe')],cwd=root,check=True)
        subprocess.run([str(root/'test.exe')],cwd=root,check=True)
        folder=Path('src/game/gsc_host/g_cod1_actor_source_pose.inc')
        for base,name,probe in [(baseline,'old-pose.inc','OldPose'),(candidate,'new-pose.inc','NewPose')]:
            data=(base/folder).read_text()
            start=data.index(' ActorSourcePoseSample(')
            start=data.rindex('\n',0,start)+1
            end=data.index('\n}',start)+2
            (root/name).write_text(data[start:end].replace(' ActorSourcePoseSample(',' '+probe+'(',1))
        subprocess.run(['cl','/nologo','/std:c11','/O2','/I'+tmp,str(here/'pose.c'),'/Fe:'+str(root/'pose.exe')],cwd=root,check=True)
        subprocess.run([str(root/'pose.exe')],cwd=root,check=True)
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build and run the FaceFrame callback and pose regression tests.")
    parser.add_argument("baseline", type=Path, help="source checkout at 9ef4cbc")
    parser.add_argument("--candidate", type=Path, help="checkout with the measured FaceFrame change applied")
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[6]
    baseline = args.baseline.resolve()
    if args.candidate:
        run(repo, baseline, args.candidate.resolve())
    else:
        import json
        import shutil
        evidence = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory)
            for relative in json.loads((evidence / "sources.json").read_bytes())["changed"]:
                output = copy / relative
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_bytes((baseline / relative).read_bytes().replace(b"\r\n", b"\n"))
            subprocess.run(["git", "apply", "--whitespace=nowarn", str(evidence / "candidate.patch")],
                           cwd=copy, check=True)
            run(repo, baseline, copy)
