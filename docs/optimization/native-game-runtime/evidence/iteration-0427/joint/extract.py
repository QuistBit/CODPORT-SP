from pathlib import Path
w=Path('build/native-game-runtime/iteration-0427/joint')
h=w/'candidate-src/src/game/gsc_host'
prev=w.parent.parent/'iteration-0425/candidate-src/src/game/gsc_host'
def emit(name,data):
    if isinstance(data,list): data='\n'.join(data)
    raw=(data.rstrip()+'\n').encode()
    if __name__=='verify':assert (w/name).read_bytes()==raw,name
    else:(w/name).write_bytes(raw)
def cut(file,start,end='',old=False):
    a=((prev if old else h)/file).read_text(encoding="utf-8")
    n=a.index(start)
    return a[n:a.index(end,n) if end else a.index('\n}',n)+2].rstrip()
def a(name,start,end='',old=False):
    return cut('g_cod1_actor_'+name+'.inc',start,end,old)
def fil(name,start,end=''):return cut('g_cod1_'+name+'.inc',start,end)
def gh(start,end=''):return a('generic_host',start,end)
def lo(start,end=''):return a('locomotion_resources',start,end)
def tb(start,end=''):return fil('turret_animation_bank',start,end)
emit('base.inc',[
 gh('#define C1GA_COUNT','#include "g_cod1_actor_pose_read.h"'),
 gh('static c1agt14Definition_t cod1GenericDefinitions','static struct {unsigned entries[2][25];'),
 gh('static uint64_t cod1GenericEpoch','#include "g_cod1_actor_xanim.inc"'),
 tb('typedef struct {uintptr_t lo,hi;} TurretClipExtent;','static void TurretBankReset('),
 tb('static int TurretBodyRanges(','static int TurretBankData('),
 tb('static void *TurretCopyTrack(','static int TurretBankLoad('),
 gh('static TurretClipExtent cod1GenericClipExtent;','static int ActorGenericPrivate('),
 gh('static int ActorGenericLookLoad('),
 gh('static int ActorGenericMapMatches(','static int ActorGenericFresh('),
 gh('static unsigned ActorGenericOrdinal(','static int ActorGenericMGMap(')])
emit('banks.inc',[
 a('face_host','typedef struct {','static int ActorFaceDataPrivate('),
 a('face_host','static int ActorFaceReady('),
 a('face_host','int G_Cod1ActorFaceResourcesLoad('),
 a('face_frame','static int ActorFaceLeafIndex(unsigned ordinal){','\n'),
 a('scripted_resources','typedef struct {','#include "g_cod1_actor_jumper_resources.inc"'),
 a('scripted_resources','static void ActorScriptedReset(','static const c1ar14Root_t*ActorScriptedRoot('),
 a('scripted_resources','int G_Cod1ActorScriptedResourcesLoad('),
 a('face_host','static void ActorFaceReset('),
 a('jumper_resources','static int ActorJumperValid('),
 lo('#include "../../qcommon/cod1_actor_generic_clock14.h"','static int ActorLocomotionPrivate('),
 lo('static int ActorLocomotionReady(','static int ActorRestActive('),
 lo('static const struct {unsigned ordinal;const char*name;} cod1TraverseLeaves','static int ActorTraverseActive('),
 lo('static const struct {unsigned ordinal;const char*name;} cod1MovementLeaves','static int ActorMovementActive('),
 lo('static int ActorProneTarget(','static int ActorProneTreeActive('),
 lo('static int ActorAimLeaf(','static int ActorAimActive('),
 lo('static int ActorAimFaceLeaf(','static int ActorAimFaceActive('),
 lo('enum {C1LOCO_WEIGHT=1','static int ActorGeneralClockActiveView('),
 lo('static int ActorLocomotionBorrow(','static int ActorLocomotionTarget(')])
def early(start,end=''):return fil('early_program_handoff',start,end)
emit('routes.inc',[
 cut('g_cod1_gsc_test.c','static c1cp47Owner gscCampaignOwner47;','static void GscConfigString47('),
 early('static const unsigned gscEarlyKeys[]','static int GscTestEarlySelected('),
 early('static int GscTestEarlyOwner(','static int GscTestEarlyCapture('),
 early('static int GscTestEarlyConsume(','static int GscTestScriptRootsCurrent('),
 early('typedef struct {\n unsigned char early[','static int GscCampaignProgramSealed('),
 early('static int GscCampaignProgramSealed('),
 early('static int GscCampaignProgramCurrent('),
 a('placed_init','static int ActorPlacedBankCurrent(', 'int G_Cod1ActorPlacedInitReturn('),
 cut('g_cod1_gsc_test.c','static int GscMapActorBankReport('),
 cut('g_cod1_gsc_test.c','int G_Cod1GscPreparedBankLive(', '#include "g_cod1_native_thread_frame.inc"')])
here=Path('docs/optimization/native-game-runtime/evidence/iteration-0426')
def read(p):return p.read_text(encoding="utf-8-sig")
p=read(w.parent.parent/'iteration-0425/vm.c')
p=p[:p.index('extern uint64_t taskSequence')]+p[p.index('static int EntityValidate(void*u'):p.index('static int developerOff(')]
p=p.replace('void G_Printf(const char*fmt,...){(void)fmt;}','')
emit('vm.c',(p+'\n'+read(here/'compile.inc')).replace('../iteration-0418','../../iteration-0418'))
cmd=read(w.parent.parent/'iteration-0425/frame.cmd').replace('0425',r'0427\joint').replace('vm.c frame.c inspectB.c',r'vm.c bank.c %V%\gsc_fixture.c').replace('frame-','bank-').replace('test.exe','bank.exe')
emit('bank.cmd',cmd[:cmd.index('%K%\\bank.exe >')]+r'''set "PATH=%VCToolsInstallDir%bin\Hostx86\x86;%PATH%"
popd
python -B build/native-game-runtime/iteration-0427/joint/run.py %~1 "%~2" || exit /b 1''')
