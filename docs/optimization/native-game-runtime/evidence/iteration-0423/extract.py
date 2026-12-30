from pathlib import Path
import hashlib,sys,zipfile
w=Path('build/native-game-runtime/iteration-0423')
s=w/'candidate-src/src/game/gsc_host'
base=w.parent/'iteration-0422/candidate-src/src/game/gsc_host'
def seg(name,start,end='',old=False):
    a=((base if old else s)/('g_cod1_actor_'+name+'.inc')).read_text(encoding="utf-8")
    n=a.index(start)
    return a[n:a.index(end,n) if end else a.index('\n}',n)+2].rstrip()
def common(name,start,end=''):
    z=seg(name,start,end)
    assert z==seg(name,start,end,True)
    return z
def emit(name,pieces):
    p=w/name
    raw=('\n'.join(pieces)+'\n').encode()
    if __name__=='verify':assert p.read_bytes()==raw
    else:p.write_bytes(raw)
emit('types.inc',[
 common('registry','#include "../g_cod1_actor.h"','} cod1ActorRecord_t;')+'\n} cod1ActorRecord_t;',
 common('generic_host','#define C1GA_COUNT','#include "g_cod1_actor_pose_read.h"'),
 common('current_root','typedef struct {','typedef struct {\n    GscEntityRef owner'),
 common('face_frame','typedef struct {','} C1FaceFrame;')+'\n} C1FaceFrame;',
 common('face_frame','typedef struct {\n GscEntityRef owner;cod1ActorLease_t lease;C1GARecord saved,stage;','} C1FaceFrameCall;')+'\n} C1FaceFrameCall;'])
emit('common.inc',[
 common('generic_host','static int ActorGenericBuild(void) {'),
 common('generic_host','static int ActorGenericBinding(const GscAnimationLengthRequest *a,uint64_t runtime) {'),
 common('current_root','static const c1ago14Prepared_t *ActorCurrentRootPrepared(void) {','/* Only the mounted'),
 common('notify_names','static const char actorGenericEmptyName','static int ActorGenericNamesEqual'),
 common('scripted_resources','static int ActorScriptedIndex(unsigned ordinal){','static int ActorScriptedSamplerBank(')])
emit('ops.inc',[
 common('registry','static float ActorFloatFromBits('),
 common('registry','static cod1ActorCriticalState_t ActorStateQueueKernel(','typedef struct {'),
 common('registry','static int ActorRefEqual(','static int ActorArguments('),
 common('face_frame','static int ActorFaceClockSelected(','static int ActorScriptedClockSelected('),
 common('scripted_prefix','static int FreshBindings('),
 common('named_notify','static void ActorGenericNamedCancelCell','static int ActorGenericNamedLeafStage('),
 common('notify_names','static int ActorGenericClearUnnamed(')])
emit('mutate.inc',[seg('scripted_frame','static int ActorScriptedMutate','static int ActorScriptedInvoke(')])
emit('frame.inc',[seg('face_frame','static int ActorFaceFrameFence(','int G_Cod1ActorFaceClockSelect(')])
emit('record.inc',[seg('scripted_record','#include "../g_cod1_actor_scripted_record.h"','static int ActorNormalUpdateScope(')])

emit('controller.inc',[
 (s/'g_cod1_entity_native_static.inc').read_text(encoding="utf-8").split('static cod1EntityNativeStaticRecord_t cod1EntityNativeStatic[')[0],
 seg('scripted_controller','#include "../g_cod1_actor_state_consumer_core.h"','static C1ControllerOperation cod1ControllerOperation;'),
 common('scripted_controller','static int ActorControllerFreshDomain('),
 common('scripted_controller','static void ActorControllerRouteEmptyEnter('),
 seg('scripted_controller','static int ActorControllerExitNine(','#include "g_cod1_actor_locomotion_select.inc"')])

emit('clock-source.inc',[seg('locomotion_select','static int ActorLocomotionSourceCurrent(','static int ActorLocomotionAnimationScope(')])
emit('sparse.inc',[
 common('xanim','#include "../../qcommon/cod1_xanim_instance.h"','static int cod1NativeAnimEnabled;'),
 common('xanim','static void ActorXAnimRetire(unsigned index) {'),
 common('xanim','typedef struct {\n    const c1XAnimTree_t *tree;','static uint64_t ActorXAnimReadRevision('),
 common('xanim','static C1ActorXAnim *ActorXAnimAcquire('),
 common('xanim','#include "../../qcommon/cod1_xanim_commands.h"','static int ActorReserveCommitCommand(')])
loco='locomotion_resources'
emit('loco.inc',[
 common(loco,'#include "../../qcommon/cod1_actor_generic_clock14.h"','static void ActorLocomotionFree('),
 common(loco,'static int ActorLocomotionReady(','/* Original aim.gsc'),
 common('named_notify','static int ActorGenericNamedPending('),
 seg(loco,'static int ActorGeneralClockActiveView(','/* ActorGenericReset'),
 seg(loco,'static int ActorLocomotionFourInactive(','/* Ordinary MAIN is selected'),
 seg(loco,'static int ActorRecordSet109(','#include "g_cod1_phase_profile46.h"')])

emit('decode.inc',[common(loco,'static int ActorLocomotionDecodeFrame(')])
