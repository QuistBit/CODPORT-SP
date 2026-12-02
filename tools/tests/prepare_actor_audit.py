"""Generate a private x86 GAME source tree for one-in-eight-tick actor wall-clock sampling.

The stock checkout and game assets are read only. Build the copy with the usual
Windows x86 flags. Sampled scopes use one QPC boundary at each category change;
peer categories partition the root interval even through nested callbacks.
"""
import argparse
import re
import shutil
from pathlib import Path

# Shared headers also build into the engine and CGAME. Only these six GAME
# translation units contribute probes to the diagnostic DLL.
AUDIT_UNITS = (
    'game/g_main.c', 'game/g_syscalls.c', 'game/gsc_host/g_cod1_entity_host.c',
    'game/gsc_host/g_cod1_gsc_test.c', 'game/cod1_gsc/gsc_fixture.c',
    'game/cod1_gsc/gsc_session.c',
)

SCOPES = {
    'other': '',
    'ai': 'TrainingControllerAtClosedFrame gsc_session_locomotion_main G_Cod1ActorLookFrame G_Cod1TurretMountFrame G_Cod1TurretFrame',
    'motion': 'G_Cod1ActorMotionFrame ActorLocomotionSelect ActorProneRun',
    'tree': 'GscTestCourseActorFrame G_Cod1ActorGenericFrame ActorSourcePoseSample G_Cod1ActorScriptedSampleFull ActorGenericTransactionCore',
    'xanim': 'C1AR14_SampleInner ActorLocomotionKernel46 C1AST14_Sample',
    'dobj_tags': 'G_Cod1ActorFaceTagWorld G_Cod1ActorFaceTagMatrix G_Cod1ActorUnmountedTagMatrix G_Cod1ActorUnmountedTagWorld G_Cod1ActorQueryDObj G_Cod1ActorCaptureDObj',
    'collision': ('MotionCourseSweep MotionFloor trap_Cod1SpatialCapsuleTrace trap_Cod1SpatialBoxTrace '
        'trap_Cod1SpatialPointTrace trap_Cod1SpatialActorContents trap_PointContents trap_EntitiesInBox trap_EntityContact'),
    'notes': 'G_Cod1ActorGenericNotifyDrain G_Cod1ActorFaceFrameDrain FoleySessionQueueFrameNote FoleyRunNoteBucket',
    'vm': 'run_task_stack',
    'natives': 'stack_global_value stack_method_values invoke_builtin_statement hud_method_invoke',
    'ownership': ('gsc_runtime_r243_controller_storage_separate ActorOrientationFence ActorFaceFrameFence '
        'ActorControllerScope ActorGenericPrivate ActorFaceTagPrivate ActorLocomotionPrivate ActorScriptedDataPrivate '
        'ActorScriptedPrivate ActorLookPrivate ActorNormalPrivate ActorFaceDataPrivate ActorGenericClipRanges '
        'ActorLeaseRecordsValid ActorUnmountedPublishFence ActorLookFence ActorFaceTreeValid ActorFaceFrameClosureInner '
        'ActorLocomotionClosure TurretBodyRanges TurretBankPrivate ActorMayMoveCurrent MoveDeltaBankPrivate '
        'G_Cod1EntitySameAllocation GscTestTurretCurrent session_script_roots_cache_current R242ExactATRBytesEqual'),
    'publish': 'G_Cod1ActorUnmountedPublish G_Cod1TurretMountedFrame',
    'log': '',
}

# Keep category IDs and old-tree scope assignments stable. For the sparse
# build the enclosing callbacks no longer run the old dense numerical kernel.
NATIVE_SCOPES = {
    'tree': ('ActorXAnimAcquire ActorXAnimFrameCommit ActorXAnimStageCommand '
             'ActorXAnimPublishCommand C1XAnimApply C1XAnimCollectPose MotionActiveRootNodes'),
    'xanim': 'C1XAnimBegin C1XAnimStep C1XAnimCommandStage',
    'notes': 'C1XAnimNotify',
    'ownership': ('ActorXAnimClosureView ActorFaceFrameClosureNative ActorFaceFrameClosureView '
                  'ActorLocomotionClosureView ActorLocomotionCommandClosure '
                  'ActorGeneralClockActiveView ActorControllerExpectedTree'),
}


def scopes_for(checkout):
    scopes = SCOPES.copy()
    host = checkout / 'src/game/gsc_host/g_cod1_actor_face_frame.inc'
    if 'static int ActorFaceFrameReadCurrent(' in host.read_text(encoding='latin1'):
        scopes['ownership'] += ' ActorFaceFrameReadCurrent'
    if (checkout / 'src/qcommon/cod1_xanim_instance.h').is_file():
        for category, entries in NATIVE_SCOPES.items():
            scopes[category] += ' ' + entries
    return scopes


DECL = 'extern int C1AuditActive,C1AuditSwitch(int);extern void C1AuditBegin(int),C1AuditEnd(void),C1AuditPrint(int);\n'
def wrapper(match, category):
    scope, typ, name, params = match.group('scope', 'typ', 'name', 'params')
    # Commas inside callback declarations separate callback parameters, not ours.
    clean = re.sub(r'/\*.*?\*/', '', params, flags=re.S).strip()
    args = []
    start = depth = 0
    for pos, char in enumerate(clean + ','):
        if char == '(':
            depth += 1
        elif char == ')':
            depth -= 1
        elif char == ',' and not depth:
            spec = clean[start:pos].strip()
            start = pos + 1
            if spec == 'void':
                continue
            pointer = re.search(r'\(\s*\*\s*(\w+)\s*\)', spec)
            plain = re.search(r'(\w+)\s*(?:\[[^\]]*\]\s*)*$', spec)
            if not (pointer or plain):
                raise ValueError(f'unrecognized parameter in {name}: {spec}')
            args.append((pointer or plain)[1])
    call = f'AuditBody_{name}({", ".join(args)})'
    return (
        f'static {typ} AuditBody_{name}({params});\n'
        f'{scope}{typ} {name}({params}){{\n'
        f' if (!C1AuditActive) return {call};\n int prior=C1AuditSwitch({category});\n'
        f' {typ} result={call};\n C1AuditSwitch(prior); return result;\n}}\n'
        f'static {typ} AuditBody_{name}({params}){{'
    )


def write_tree(checkout, dest):
    checkout, dest = checkout.resolve(), dest.resolve()
    if dest.is_relative_to(checkout):
        raise ValueError('create the private build tree outside the checkout')
    if dest.exists():
        raise ValueError(f'private output already exists: {dest}')
    for directory in ('src', 'tools', 'main', 'packaging'):
        shutil.copytree(checkout / directory, dest / directory,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    src = dest / 'src'
    scopes = scopes_for(checkout)
    goals = {name: i for i, group in enumerate(scopes.values()) for name in group.split()}
    names = '|'.join(sorted(goals, key=len, reverse=True))
    pattern = re.compile(
        r'^(?P<scope>(?:static\s+)?(?:C1AR14_NOINLINE\s+)?)'
        r'(?P<typ>int|unsigned|qboolean|C1ActorXAnim\s*\*)\s*(?P<name>' + names + r')'
        r'\s*\((?P<params>[^;{}]*?)\)\s*\{', re.M
    )
    seen = {}
    for folder in ('game', 'qcommon'):
        for path in (src / folder).rglob('*'):
            if path.suffix not in {'.h', '.inc', '.c'}:
                continue
            source = path.read_bytes().decode('latin1')
            if not pattern.search(source):
                continue

            def apply(match):
                name = match['name']
                seen.setdefault(name, []).append(str(path.relative_to(src)))
                return ('#ifdef C1_ACTOR_AUDIT_UNIT\n' + wrapper(match, goals[name]) +
                        '\n#else\n' + match[0] + '\n#endif\n')

            path.write_bytes((DECL + pattern.sub(apply, source)).encode('latin1'))
    missing = goals.keys() - seen.keys()
    if missing:
        raise ValueError(f'missing definitions {sorted(missing)}')
    for unit in AUDIT_UNITS:
        path = src / unit
        path.write_bytes(b'#define C1_ACTOR_AUDIT_UNIT 1\n' + path.read_bytes())

    host = src / 'game/gsc_host/g_cod1_gsc_test.c'
    source = host.read_bytes().decode('latin1')
    begin = 'result=GscTestTurretFrame(levelTime,'
    end = 'C1FP35_End(C1FP35_ACTORS,profilePart,result);'
    if source.count(begin) != 1 or source.count(end) != 1:
        raise ValueError('actor-stage call boundary has changed')
    source = source.replace(begin, 'C1AuditBegin(levelTime);' + begin)
    source = source.replace(end, 'C1AuditEnd();' + end + 'C1AuditPrint(levelTime);')
    host.write_bytes((DECL + source).encode('latin1'))

    # G_Printf is variadic, so bracket its existing body in place.
    main = src / 'game/g_main.c'
    source = main.read_bytes().decode('latin1')
    start = source.index('void QDECL G_Printf(')
    stop = source.index('void QDECL G_DPrintf(', start)
    body = source[start:stop]
    if body.count('trap_Printf( text );') != 1 or body.count('va_list argptr;') != 1:
        raise ValueError('G_Printf boundary has changed')
    log_index = list(SCOPES).index('log')
    body = body.replace('va_list argptr;', f'int prior=C1AuditActive?C1AuditSwitch({log_index}):-1;\n va_list argptr;')
    body = body.replace('trap_Printf( text );', 'trap_Printf( text );\n if(prior>=0)C1AuditSwitch(prior);')
    clock = CLOCK.replace('NBUCKETS', str(len(SCOPES)))
    main.write_bytes((DECL + source[:start] + body + source[stop:] + clock).encode('latin1'))
    return seen

CLOCK = r"""
#include <windows.h>
int C1AuditActive;
static int auditBucket,auditReady;
static long long auditElapsed[NBUCKETS],auditLast,auditStart,auditTotal,auditHz;
static unsigned auditChanges;
int C1AuditSwitch(int next){
    int prior=auditBucket;
    if(prior!=next){
        LARGE_INTEGER stamp;
        QueryPerformanceCounter(&stamp);
        auditElapsed[prior]+=stamp.QuadPart-auditLast;
        auditLast=stamp.QuadPart;
        auditBucket=next;
        ++auditChanges;
    }
    return prior;
}
void C1AuditBegin(int now){
    LARGE_INTEGER stamp;
    int gameTick=now/50;
    if(gameTick%8!=((gameTick/8)*5+3)%8)return;
    if(!auditHz){
        LARGE_INTEGER freq,a,b;
        QueryPerformanceFrequency(&freq);auditHz=freq.QuadPart;
        QueryPerformanceCounter(&a);
        for(int i=0;i<2048;i++){C1AuditSwitch(1);C1AuditSwitch(0);}
        QueryPerformanceCounter(&b);
        G_Printf("[ACTOR_AUDIT_CAL] hz=%lld transitions=4096 ticks=%lld\n",auditHz,b.QuadPart-a.QuadPart);
    }
    memset(auditElapsed,0,sizeof(auditElapsed));auditChanges=0;
    auditBucket=0;C1AuditActive=1;QueryPerformanceCounter(&stamp);
    auditStart=auditLast=stamp.QuadPart;
}
void C1AuditEnd(void){
    if(C1AuditActive){
        LARGE_INTEGER stamp;
        QueryPerformanceCounter(&stamp);
        auditElapsed[auditBucket]+=stamp.QuadPart-auditLast;
        auditTotal=stamp.QuadPart-auditStart;
        C1AuditActive=0;auditReady=1;
    }
}
void C1AuditPrint(int now){
    if(auditReady){
        char row[512];int offset=0;
        for(int i=0;i<NBUCKETS;i++)
            offset+=snprintf(row+offset,sizeof(row)-offset," %lld",auditElapsed[i]);
        G_Printf("[ACTOR_AUDIT] tick=%d hz=%lld total=%lld changes=%u closed=%d buckets%s\n",now,auditHz,auditTotal,auditChanges,auditBucket,row);
        auditReady=0;
    }
}
"""

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('checkout',type=Path)
    cli.add_argument('dest',type=Path)
    a=cli.parse_args()
    print(write_tree(a.checkout.resolve(),a.dest.resolve()))
