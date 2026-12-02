"""Extend a separate, already V1-instrumented Stage 5 tree with packet and tick receipts."""
from pathlib import Path
import argparse
from prepare_slice_observer import replace_once

def upgrade(root):
    common=root/'src/qcommon/common.c';ticks=root/'src/server/sv_tick_profile.inc';rec=root/'src/win32/actor_owner_observer.c'
    read=lambda path:path.read_bytes().decode('latin1').replace('\r\n','\n')
    c,t,r=map(read,[common,ticks,rec])
    needle='SV_PacketEvent( *evFrom, buf );'
    c=replace_once(c,needle,'ActorTrace(26, com_frameNumber);\n    '+needle+'\n    ActorTrace(27, com_frameNumber);')
    t=replace_once(t,'    total=svTickProbe.carried+end-svTickProbe.start;',
                   '    ActorTrace(28, svTickProbe.time);\n    total=svTickProbe.carried+end-svTickProbe.start;')
    r=replace_once(r,'trace->version=1;','trace->version=2;')
    for p,text in zip([common,ticks,rec],[c,t,r]):p.write_bytes(text.encode('latin1'))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('v1_source',type=Path)
    upgrade(cli.parse_args().v1_source)
