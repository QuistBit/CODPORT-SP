"""Instrument a separate Stage 6 source tree to record the actual server entries."""
import argparse
from pathlib import Path
import subprocess


def replace_once(text, needle, replacement):
    if text.count(needle) != 1:
        raise ValueError(f"expected one {needle!r}, found {text.count(needle)}")
    return text.replace(needle, replacement)


def wrap(text, name, params, args, begin, end, value):
    declaration = f"void {name}({params})"
    # A wrapper records all returns, including an unspent offer or a closed barrier.
    body = f"static void Measured{name}({params})"
    replacement = (body + ";\n" + declaration + " {\n"
                   f"    ActorTrace({begin}, {value});\n"
                   f"    Measured{name}({args});\n"
                   f"    ActorTrace({end}, {value});\n"
                   "}\n" + body + " {")
    return replace_once(text, declaration+" {", replacement)


def prepare(source, legacy_patch, check=False):
    common = Path('src/qcommon/common.c')
    server = Path('src/server/sv_main.c')
    work = Path('src/server/sv_cod1_frame_work.inc')
    ticks = Path('src/server/sv_tick_profile.inc')
    record = Path('src/win32/actor_owner_observer.c')
    read = lambda p: (source/p).read_bytes().decode('latin1').replace('\r\n','\n')
    c, s, w = read(common), read(server), read(work)
    declaration = '\nextern void ActorTrace(int type, int arg);'
    c = replace_once(c, '#include "../game/q_shared.h"', '#include "../game/q_shared.h"'+declaration)
    s = replace_once(s, '#include "server.h"', '#include "server.h"'+declaration)
    c = wrap(c, 'Com_PaceLocalDraw', 'void', '', 17,18,'com_frameNumber')
    for needle, code in [('CL_R241TraceMark(CT241_CAP_EXIT);',7),('CL_R241TraceFrameEnd();',10)]:
        c = replace_once(c, needle, needle+f'\n    ActorTrace({code}, com_frameNumber);')
    wait = 'Com_WaitForLocalDraw(comDrawPace.previousEnd, comDrawPace.delay + clientWork);'
    c = replace_once(c, wait, 'ActorTrace(8, com_frameNumber);\n    '+wait+'\n    ActorTrace(9, com_frameNumber);')
    packet='SV_PacketEvent( *evFrom, buf );'
    c=replace_once(c,packet,'ActorTrace(26, com_frameNumber);\n    '+packet+'\n    ActorTrace(27, com_frameNumber);')
    tick=replace_once(read(ticks),'    span=end-svTickProbe.start;',
                      '    ActorTrace(28, svTickProbe.time);\n    span=end-svTickProbe.start;')
    s = wrap(s, 'SV_FrameWithBudget',' int msec, int sliceBudgetMsec, qboolean allowPartial ',
             'msec, sliceBudgetMsec, allowPartial',2,3,'svs.time')
    w = wrap(w, 'SV_RunClientFrameSlice','void','',13,14,'svs.time')
    w = wrap(w, 'SV_FinishFrameSlice','void','',15,16,'svs.time')
    # Explicit, typed GAME call pairs allow a barrier that runs no GAME to be
    # counted separately. Actual server logical time is attached to both ends.
    open_call = 'VM_Call(gvm, GAME_OPEN_FRAME, svFrameSlice.target)'
    w = replace_once(w,'if ('+open_call+' != 1)',
        'ActorTrace(19, svFrameSlice.target);\n    int receipt = '+open_call+';\n    ActorTrace(20, svFrameSlice.target);\n    if (receipt != 1)')
    run_slice = 'result = VM_Call(gvm, GAME_RUN_FRAME_SLICE, svFrameSlice.target, budget);'
    w = replace_once(w,run_slice,'ActorTrace(21, svFrameSlice.target);\n    '+run_slice+
                     '\n    ActorTrace(22, svFrameSlice.target);\n    ActorTrace(25, result);')
    for clock in ['svs.time','svFrameSlice.target']:
        run_full=f'VM_Call(gvm, GAME_RUN_FRAME, {clock});'
        w = replace_once(w,run_full,f'ActorTrace(23, {clock});\n        '+run_full+f'\n        ActorTrace(24, {clock});')
    patch = legacy_patch.read_bytes().decode('utf8').replace('\r\n','\n')
    context = ' #include "server.h"\n+extern void ActorTrace(int type, int arg);\n'
    patch = patch.replace(context,context+' #include "sv_cod1_shared_api.h"\n')
    patch = replace_once(patch, 'trace->version=1;', 'trace->version=2;')
    changes = [Path('src/server/sv_init.c'),Path('src/win32/win_glimp.c'),record]
    if (source/'tools/windows-x86.json').exists():
        changes.append(Path('tools/windows-x86.json'))
    args=['git','apply','--recount',*['--include='+p.as_posix() for p in changes]]
    subprocess.run(args+['--check','-'],input=patch.encode(),cwd=source,check=True)
    if not check:
        subprocess.run(args+['-'],input=patch.encode(),cwd=source,check=True)
        for path,text in [(common,c),(server,s),(work,w),(ticks,tick)]:
            (source/path).write_bytes(text.encode('latin1'))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('checkout',type=Path)
    cli.add_argument('--legacy-patch',type=Path,default=Path(__file__).with_name('observer.patch'))
    cli.add_argument('--check',action='store_true')
    args=cli.parse_args()
    prepare(args.checkout.resolve(),args.legacy_patch.resolve(),args.check)
