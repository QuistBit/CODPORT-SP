from pathlib import Path
w=Path('build/native-game-runtime/iteration-0398')
game=w/'candidate-src/src/game'
def fragment(file,start,end):
    t=(game/file).read_bytes().decode('latin-1').replace('\r\n','\n')
    i=t.index(start)
    return t[i:t.index(end,i)]
def actor(name,start,end):
    return fragment('gsc_host/g_cod1_actor_'+name+'.inc',start,end)
def main(start,end):
    return fragment('g_main.c',start,end)
def host(start,end):
    return fragment('gsc_host/g_cod1_entity_host.c',start,end)
def native(start,end):
    return fragment('gsc_host/g_cod1_native_thread_frame.inc',start,end)
def test(start,end):
    return fragment('gsc_host/g_cod1_gsc_test.c',start,end)
pieces=[
    fragment('gsc_host/g_cod1_entity_links.inc','typedef struct {GscEntityRef owner,parent;', 'static int EntityLinkPrivate('),
    host('static uint32_t cod1EntityGeneration','static int WeaponClassnamePrivate'),
    host('uint64_t G_Cod1EntityMapEpoch( void ) {','int G_Cod1EntityCapture('),
    actor('registry','#include "../g_cod1_actor.h"','static int32_t cod1ActorCounter'),
    actor('registry','static int ActorRefEqual(','static int ActorArguments('),
    actor('registry','static int ActorMapAvailable(','static int ActorPickActor('),
    actor('registry','static int ActorLeaseRecordsValid(','#include "g_cod1_actor_observation.inc"'),
    actor('registry','static float ActorFloatFromBits(', '/* Exact 0x2004d710'),
    actor('registry','static int ActorQuantizeAngle(', 'int G_Cod1ActorInitializeNativeData('),
    main('enum { G_FRAME_CLOSED,','static int G_FrameSliceExpired(void){'),
    main('static int G_RunFrameSliceImpl(int levelTime,int budgetMs) {','    if (g_frameSliceStage == G_FRAME_ENTITIES) {')+'    return COD1_FRAME_DONE;\n}',
    main('static int G_OpenFrame(int levelTime) {','/* A slot and its parent placement'),
    test('enum { GSC_FRAME_BEGIN,','} gscFrameCursor;')+'} gscFrameCursor;',
    test('static uint64_t GscActorMethodFrame(void){','return gscFrameCursor.generation;}')+'return gscFrameCursor.generation;}',
    '#include "gsc_host/g_cod1_actor_methods_game.inc"',
    native('enum { NATIVE_BEGIN,','int G_Cod1GscActorReadPhase('),
    actor('generic_host','typedef struct {c1afl14State_t flags','#include "g_cod1_actor_pose_read.h"'),
    actor('notify_names','static const char actorGenericEmptyName','static int ActorGenericNamesEqual'),
    actor('generic_host','static C1GARecord cod1GenericActors','static c1ago14Prepared_t'),
    actor('generic_host','static c1agf14Topology_t cod1GenericTopology','static GscAnimationCatalogEntry'),
    actor('generic_host','static uint64_t cod1GenericEpoch','/* One map-owned bank'),
    actor('generic_host','struct C1ActorXAnimCommand;','#include "g_cod1_actor_xanim.inc"'),
    '#include "gsc_host/g_cod1_actor_xanim.inc"',
    actor('dobj','static int ActorDObjSummaryValid(','int G_Cod1ActorBuildDObj('),
    fragment('gsc_host/g_cod1_turret_animation_bank.inc','typedef struct {uintptr_t lo,hi;} TurretClipExtent;', 'TurretClipExtent;')+'TurretClipExtent;',
    actor('locomotion_resources','typedef struct {\n c1ar14Root_t *root;', 'static void ActorLocomotionFree('),
    actor('locomotion_resources','static int ActorLocomotionReady(','/* Original aim.gsc'),
    actor('face_frame','static void ActorXAnimFrameMirror','static int ActorXAnimFrameCommit'),
    actor('locomotion_resources','/* Only a bound DObj','static int ActorLocomotionKernel46('),
    actor('locomotion_resources','static const c1ar14Root_t*ActorLocomotionRoot(', 'static const c1ab14Clip_t*ActorLocomotionBody('),
    actor('locomotion_resources','#include "../../qcommon/cod1_actor_general_root_interval14.h"', 'static int MotionWireExitDistance(')]
(w/'frame_bodies.inc').write_bytes(('\n'.join(pieces)).encode('latin-1'))
