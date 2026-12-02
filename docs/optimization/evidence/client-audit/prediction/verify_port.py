"""Compare the real port replay admission against the retail or historical result."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def function(source, name):
    match = re.search(r"^(?:static )?\w+\s+"+name+r"\s*\(", source, re.M)
    opening = source.index("{", match.start())
    level = 1
    for index in range(opening+1, len(source)):
        level += (source[index] == "{") - (source[index] == "}")
        if not level:
            return source[match.start():index+1]
    raise ValueError(name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[5])
    parser.add_argument("--revision", help="Read the three actual source files from a Git revision")
    parser.add_argument("--expect", choices=["retail", "legacy"], default="retail")
    args = parser.parse_args()

    def read(path):
        if args.revision:
            return subprocess.check_output(["git","show",args.revision+":"+path], cwd=args.source, text=True)
        return (args.source / path).read_text()

    client = read("src/client/cl_cgame.c")
    pred = read("src/cgame/cg_predict.c")
    abi = read("src/cgame/cg_public.h")
    start = pred.index("for ( cmdNum = current - CMD_BACKUP + 1")
    end = pred.index("// check for a prediction error", start)
    header = "\n".join(line for line in abi.splitlines() if line.startswith(("#define CMD_MASK", "#define CMD_BACKUP")))
    code = header + r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef int qboolean;
enum { qfalse, qtrue, ERR_DROP };
typedef struct { int serverTime, tag; } usercmd_t;
static struct { int cmdNumber; usercmd_t cmds[CMD_BACKUP]; } cl;
static struct { struct { int commandTime; } predictedPlayerState; } cg;
static struct { int pmove_fixed; void *ps; usercmd_t cmd, oldcmd; } cg_pmove;
static int angleCount;
#define Com_Error(...) abort()
#define PM_UpdateViewAngles(...) (++angleCount)
"""
    code += function(client,"CL_GetUserCmd")
    code += "\n#define trap_GetUserCmd CL_GetUserCmd\n"
    code += function(pred,"CG_ReadPredictionCommands")
    latest = pred.index("// get the latest command")
    latest_end = pred.index("// get the most recent information", latest)
    code += "\nstatic int seeded;\nstatic void check_latest(int current) { usercmd_t latestCmd;\n"
    code += pred[latest:latest_end] + "\nseeded=1;\n}\n"
    code += r"""
int main(void) {
    const int ns[] = {70,2};
    int i, fixed, current, cmdNum;
    cl.cmdNumber=0;
    check_latest(0);
    printf("empty latest advances to seed=%d\n",seeded);
    for(i=0;i<2;i++) for(fixed=0;fixed<=1;fixed++) {
        usercmd_t latestCmd, previousRawCmd;
        qboolean previousRawValid = qfalse;
        current=ns[i];
        cl.cmdNumber=current;
        memset(&cl.cmds,0,sizeof(cl.cmds));
        memset(&cg_pmove,0,sizeof(cg_pmove));
        cg_pmove.pmove_fixed=fixed;
        cg.predictedPlayerState.commandTime=1000;
        angleCount=0;
        for(cmdNum=(current==70?7:1);cmdNum<=current;++cmdNum) {
            usercmd_t *c=&cl.cmds[cmdNum & CMD_MASK];
            c->tag=cmdNum;
            switch(cmdNum) {
            case 1: case 7: c->serverTime=1001; break;
            case 2: c->serverTime=1008; break;
            case 8: case 9: c->serverTime=1004; break;
            case 10: c->serverTime=1060; break;
            case 68: case 69: c->serverTime=1016; break;
            case 70: c->serverTime=1024; break;
            default: c->serverTime=900;
            }
        }
        cg_pmove.oldcmd.tag=-999;
        if (!CL_GetUserCmd(current,&latestCmd)) return 3;
        printf("%d/%d",current,fixed);
"""
    code += pred[start:end]
    code += r"""
            printf(" %d:%d",cmdNum,cg_pmove.oldcmd.tag);
            cg.predictedPlayerState.commandTime=cg_pmove.cmd.serverTime;
        }
        printf(" angles=%d\n",angleCount);
    }
    return 0;
}
"""
    expected = [f"empty latest advances to seed={int(args.expect == 'legacy')}"]
    for n in [70,2]:
        for fixed in [0,1]:
            if args.expect == "retail":
                moves = "8:7 68:67 70:69" if n==70 else "2:1"
                angles = min(64,n)
            else:
                moves = "7:-999 8:7 68:67 70:69" if n==70 else "1:0 2:1"
                angles = 64
            expected.append(f"{n}/{fixed} {moves} angles={angles*fixed}")
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        (work/"admit.c").write_text(code, encoding="utf-8")
        if shutil.which("cl"):
            argv = ["cl","/nologo","/TC","/O2","admit.c","/Fe:probe.exe"]
        else:
            cc = shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
            if not cc:
                raise SystemExit("Open an MSVC developer shell or provide a C compiler on PATH")
            argv = [cc,"-std=c99","-O2","admit.c","-o","probe.exe"]
        subprocess.run(argv, cwd=work, check=True)
        log = subprocess.check_output([str(work/"probe.exe")], cwd=work, text=True).splitlines()
        print("\n".join(log))
        if log != expected:
            raise SystemExit(f"Expected {args.expect}: "+" | ".join(expected))


if __name__ == "__main__":
    main()
