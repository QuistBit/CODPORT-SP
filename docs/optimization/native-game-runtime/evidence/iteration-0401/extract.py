from pathlib import Path
w=Path('build/native-game-runtime/iteration-0401')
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
    actor('path_contents','static int ActorPathOutputPrivate(', 'int G_Cod1ActorPathRetired('),
    fragment('g_cod1_path_entity_registry.inc','typedef struct {\n GscEntityRef entity;uint32_t flags,nativeContents;', 'static int Cod1PathProjectionActive('),
    '#define G_Cod1SpawnPointCurrent(...) 0',
    '#define Cod1PathEntityModelCurrent(...) 0',
    '#define Cod1HealthCurrent(...) 0',
    '#define Cod1PathProjectionRecord(...) 0',
    '#define Cod1PathProjectionActive(...) 0',
    fragment('g_cod1_path_entity_registry.inc','static int Cod1PathEntityOverlap(', '/* Original6B180'),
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

reg='g_cod1_node_registry.inc'
prep='g_cod1_node_prepare.inc'
stage='g_cod1_node_graph_stage.inc'
# Exercise the real publisher and its normal branch. Construction world,
# entity collection, optional counters and unrelated post-cohort are controlled.
graph=['#include "g_cod1_node_host.h"',
    '#include "g_cod1_dynamic_path_graph.h"',
    '#include "g_cod1_navigation_route.h"',
    'static int cod1EntityCollectionReentered;',
    host('static int EntityCollectionContext( uint64_t epoch, int entityCount ) {','#include "g_cod1_entity_number_host.inc"'),
    fragment(reg,'static uint64_t cod1NodeEpoch,','static int Cod1NodeError('),
    fragment(reg,'static int Cod1NodeOwner(','void G_Cod1NodeRegistryClear('),
    fragment(reg,'static int Cod1NodeScriptMapCurrent(','int G_Cod1NodeScriptDependencies('),
    fragment(prep,'void G_Cod1NodePreparedFree(','static int Cod1NodePreparedToken('),
    fragment(prep,'static int Cod1NodePreparedOwner(','static int Cod1NodePreparedActorCurrent('),
    fragment(stage,'static C1NPPrepared*cod1GraphPrepared;', 'static int Cod1RouteGraphPrivate('),
    fragment(stage,'static cod1NavigationResource_t cod1GraphResource;', 'int G_Cod1NodeGraphPostCohortPrivate('),
    fragment(stage,'static void Cod1GraphRelease(','static int Cod1OptPrepared('),
    'static struct {unsigned active,preparedMs,preparedCalls,acquireMs,acquireCalls;} cod1OptNav;',
    '#define Cod1OptNavNow() 0',
    '#define Cod1OptNavAdd(a,b) ((void)0)',
    '#define G_Cod1PathNodeWorldCurrent(x) ((x)==17)',
    '#define gsc_session_postcohort_graph_current(...) 0',
    '#define Cod1NodePreparedPostCohortCurrent(...) 0',
    '#define G_Cod1LateDisconnectCurrent(...) 0',
    fragment(stage,'static int Cod1OptPrepared(', 'static int Cod1NodePlaceTrace('),
    fragment(stage,'int G_Cod1NodeGraphPublish(', 'int G_Cod1NodeGraphPublishedCurrent(')]
(w/'graph_bodies.inc').write_bytes(('\n'.join(graph)).encode('latin-1'))
