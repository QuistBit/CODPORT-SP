"""M79. Use the same M75 extraction, then add unmodified E0662/E0336 cursor bodies."""
from pathlib import Path
import contextlib, io, runpy, json, hashlib, sys

if not __debug__:
    raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):
    prior=runpy.run_path(str(here.parent/'motion-m75'/'prepare.py'))
out=prior['out']
p=prior['prior']
body=p['body']
runtime,course,selector=p['runtime'],p['course'],p['selector']
fragments=prior['pins']
def emit(name,data):
    if isinstance(data,str):
        data=data.encode()
    (out/name).write_bytes(data)
    fragments[name]=hashlib.sha256(data).hexdigest()

def extract(s,signatures):
    return '\n'.join(body(s,k+'(') for k in signatures.split('|'))

emit('actor.inc',extract(prior['unit']('actor_goal'),'static int ActorGoalLease'))
emit('clock.inc',course[course.index('typedef struct {\n int active,now,previousTime,gameFrame;'):course.index('static int ActorClockContinuationCurrent(')])
emit('step.inc',extract(course,'static int ActorClockContinuationCurrent|static int ActorClockContinuationSave|static int FoleyDispatchFrameSliceCore|static int FoleyDispatchFrameSlice'))
emit('cursor.inc',course[course.index('typedef struct {\n unsigned next,count,stage;'):course.index('static int CourseClockRunner(')]+
     extract(course,'static int CourseClockRunner|static int TrainingCourseClockStepsCore|static int TrainingCourseClockSteps|int TrainingCourseClocksBeforeVmSlice'))
emit('entry.inc',extract(selector,'static int GscTestResolveInstructor')+'\n'+extract(runtime,'static int FoleyPrivateBeforeVm|static int GscTestNativeFrameError'))
emit('phases.inc',runtime[runtime.index('enum { NATIVE_BEGIN'):runtime.index('#include "../g_cod1_actor_read_phase.h"')])
outer=prior['read']('src/game/gsc_host/g_cod1_gsc_test.c').decode()
session=prior['read']('src/game/cod1_gsc/gsc_session_r237_frame_buckets.inc').decode()
emit('frame.inc',outer[outer.index('enum { GSC_FRAME_BEGIN'):outer.index('static void GscTestDrop( void ) {',outer.index('enum { GSC_FRAME_BEGIN'))])
emit('resume.inc',extract(session,'static int session_r237_frame_resources_current|int gsc_session_resume_game_frame')+
    extract(outer,'static int GscTestResumeFrame')+
    extract(prior['unit']('training_carbine_host'),'static int GscTestCarbineCurrent')+
    body(selector,'static int GscTestTurretCurrent(void*unused)'))
emit('advance.inc',extract(runtime,'static int GscTestNativeFrameAdvance'))
emit('policy.h',prior['read']('src/game/g_cod1_native_thread_frame_policy.h'))
fixture=(out/'fixture.c').read_text(encoding='utf8')
emit('early.inc',fixture[:fixture.index('static void failure(int which)')])
emit('m79.c',(here/'m79.c').read_bytes())
(out/'m79.json').write_text(json.dumps(dict(parent=p['parent'],inputs=p['inputs'],fragments=fragments),sort_keys=True,indent=2),encoding='utf8')
print(json.dumps(fragments,sort_keys=True))
