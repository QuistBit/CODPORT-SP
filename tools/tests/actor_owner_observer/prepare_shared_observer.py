"""Apply the archived QPC observer to a separate Stage 4 source checkout."""
import argparse
from pathlib import Path
import subprocess


def apply(source, check_only):
    patch=Path(__file__).with_name('observer.patch').read_text(encoding='utf8')
    context=' #include "server.h"\n+extern void ActorTrace(int type, int arg);\n'
    extension='#include "sv_cod1_shared_api.h"'
    if patch.count(context)!=2 or not all(
        extension in (source/'src/server'/file).read_text(encoding='latin1')
        for file in ('sv_main.c','sv_init.c')
    ):
        raise ValueError('expected the Stage 4 server header context')
    # The two context hunks each gained a neighboring ABI declaration include.
    patch=patch.replace(context,context+' '+extension+'\n').encode('utf8')
    command=['git','apply','--recount']
    subprocess.run(command+['--check','-'],input=patch,cwd=source,check=True)
    if not check_only:
        subprocess.run(command+['-'],input=patch,cwd=source,check=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,help='separate source checkout to instrument')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    apply(args.source.resolve(),args.check)
