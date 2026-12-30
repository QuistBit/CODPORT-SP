#!/usr/bin/env python3
"""Compare the commands sent by the local client and admitted by the SP server."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

C_COMMON = r"""
/* Opt-in harness for a fresh local campaign process. All paths are fixed
 * under the test process's scratch working directory. Never an executable
 * console command stream. No timestamps, server state or poses are replayed. */
#include <stdio.h>
#include <fcntl.h>
#include <io.h>
#include <share.h>
#include <sys/stat.h>
#include <math.h>

typedef struct {
    int magic, sequence, clock, seed;
    usercmd_t command;
    float view[3];
    char map[MAX_QPATH];
} C1RouteSample;
_Static_assert(sizeof(usercmd_t)==40 && MAX_QPATH==64 && sizeof(C1RouteSample)==132,
               "route requires the x86 campaign usercmd");

static FILE *C1RouteNew(const char *name){
    int fd=-1;
    FILE *f;
    if(_sopen_s(&fd,name,_O_WRONLY|_O_BINARY|_O_CREAT|_O_EXCL,_SH_DENYWR,
                _S_IREAD|_S_IWRITE))return NULL;
    f=_fdopen(fd,"wb");
    if(!f)_close(fd);
    return f;
}
static int C1RouteMode(void){
    return Cvar_VariableIntegerValue("ab_route");
}
static void C1RouteBegin(C1RouteSample *s,int sequence,int clock,const usercmd_t *cmd){
    const char *map=Cvar_VariableString("mapname");
    int mode=C1RouteMode();
    int seed=Cvar_VariableIntegerValue("ab_seed");
    if((mode!=1&&mode!=2)||!map||!*map||strlen(map)>=MAX_QPATH||seed<1||
       !Cvar_VariableIntegerValue("sv_running")||Cvar_VariableIntegerValue("fixedtime")!=25||
       Cvar_VariableIntegerValue("g_gametype")!=GT_SINGLE_PLAYER||
       Cvar_VariableIntegerValue("savegame_loading")||
       !Cvar_VariableIntegerValue("ab_profile")||sequence<1||sequence>100000){
        Com_Error(ERR_DROP,"[AB route] invalid local campaign recording context");return;
    }
    memset(s,0,sizeof(*s));
    s->magic=0x31524241;s->sequence=sequence;s->clock=clock;s->seed=seed;
    s->command=*cmd;
    /* The only padding byte lies between stance and cod1AimValid. */
    ((unsigned char*)&s->command)[27]=0;
    strcpy(s->map,map);
}
static void C1RouteAppend(FILE *f,const C1RouteSample *s){
    if(!f||fwrite(s,sizeof(*s),1,f)!=1||fflush(f))
        Com_Error(ERR_DROP,"[AB route] output failed at %d",s->sequence);
}
"""

C_CLIENT = r"""

static void C1RouteClient(usercmd_t *cmd){
    static int count;
    static FILE *tape,*out;
    C1RouteSample current,prior;
    int i,mode=C1RouteMode();
    if(!mode)return;
    if(clc.serverAddress.type!=NA_LOOPBACK||clc.demoplaying){
        Com_Error(ERR_DROP,"[AB route] local single player only");return;
    }
    C1RouteBegin(&current,++count,cl.snap.serverTime,cmd);
    if(count==1){
        out=C1RouteNew("ab-client.bin");
        if(mode==2)tape=fopen("ab-input.bin","rb");
        if(!out||(mode==2&&!tape)){
            Com_Error(ERR_DROP,"[AB route] fresh working directory and matching input required");return;
        }
        Com_Printf("[AB route] client mode=%d map=%s seed=%d step=25\n",mode,current.map,current.seed);
    }
    if(mode==2){
        if(fread(&prior,sizeof(prior),1,tape)!=1||prior.magic!=current.magic||
           prior.sequence!=count||prior.seed!=current.seed||
           memcmp(prior.map,current.map,sizeof(prior.map))||
           prior.clock!=current.clock||prior.command.serverTime!=cmd->serverTime){
            Com_Error(ERR_DROP,"[AB route] input or timing mismatch at %d snap=%d cmd=%d",
                      count,current.clock,cmd->serverTime);return;
        }
        for(i=0;i<3;i++){
            if(!isfinite(prior.view[i])||(i<2&&!isfinite(prior.command.cod1WeaponAngles[i]))){
                Com_Error(ERR_DROP,"[AB route] invalid angles at %d",count);return;
            }
        }
        *cmd=prior.command;
        current.command=*cmd;
        VectorCopy(prior.view,cl.viewangles);
    }
    VectorCopy(cl.viewangles,current.view);
    C1RouteAppend(out,&current);
}
"""

C_SERVER = r"""

static void C1RouteAccepted(client_t *client,const usercmd_t *cmd){
    static int count;
    static FILE *out;
    C1RouteSample current;
    if(!C1RouteMode())return;
    if(client!=svs.clients||client->netchan.remoteAddress.type!=NA_LOOPBACK){
        Com_Error(ERR_DROP,"[AB route] unexpected remote command");return;
    }
    C1RouteBegin(&current,++count,svs.time,cmd);
    if(count==1)out=C1RouteNew("ab-server.bin");
    C1RouteAppend(out,&current);
}
"""

C_SEED = r"""
    /* C1Perf_MapSeed is the only seed selector. Check its result after
     * the two diagnostic map selectors and before srand or game startup. */
    {
        int route=trap_Cvar_VariableIntegerValue("ab_route");
        if(route){
            if((route!=1&&route!=2)||!g_profileMapSeed||g_actorBenchmarkActive||g_renderTestSeed||
               (unsigned)randomSeed!=g_profileMapSeed||trap_Cvar_VariableIntegerValue("fixedtime")!=25){
                G_Error("[AB route] fresh local campaign profile required");return;
            }
            G_Printf("[AB route] game mode=%d map=%s seed=%u step=25\n",route,map,g_profileMapSeed);
        }
    }
"""


def stage(root, changes, original, active, once):
    """Apply only to explicitly requested instrumentation sources."""
    staged, pins = {}, {}

    def edit(path, replacements):
        if path not in changes:
            data = active(root, path).read_bytes()
            pins[path] = hashlib.sha256(data).hexdigest()
        else:
            data = changes[path]
        body = data.decode("utf-8").replace("\r\n", "\n")
        if "C1RouteSample" in body or "[AB route]" in body:
            raise ValueError(f"{path} already contains campaign route hooks")
        if path == "game/g_main.c" and body.count("g_profileMapSeed = C1Perf_MapSeed(") != 1:
            raise ValueError("the campaign route requires the existing map seed selector")
        for old, new in replacements:
            body = once(body, old, new)
        staged[path] = body.encode("utf-8")

    before = "void CL_CreateNewCommands( void ) {"
    cmd = "cmd = &cl.cmds[cmdNum];"
    edit("client/cl_input.c", [
        (before, C_COMMON + C_CLIENT + before),
        (cmd, cmd + "\n    C1RouteClient(cmd);"),
    ])
    before = "void SV_ClientThink( client_t *cl, usercmd_t *cmd ) {"
    think = "SV_Cod1GameClientThink( (int)(cl - svs.clients) );"
    edit("server/sv_client.c", [
        (before, C_COMMON + C_SERVER + before),
        (think, "C1RouteAccepted(cl,cmd);\n    " + think),
    ])
    seed = "if (g_renderTestSeed) randomSeed = (int)g_renderTestSeed;"
    edit("game/g_main.c", [
        (seed, seed + C_SEED),
    ])
    changes.update(staged)
    original.update(pins)
    return {"version": 1, "step": 25, "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


ROW = struct.Struct("<5i36s12s64s")


def check(directory):
    streams = {}
    identity = None
    for name in ("client", "server"):
        data = (Path(directory) / ("ab-" + name + ".bin")).read_bytes()
        if not data or len(data) % ROW.size:
            raise ValueError(f"{name} empty or incomplete")
        first = last = None
        for seq, row in enumerate(ROW.iter_unpack(data), 1):
            magic, index, clock, seed, when, payload, angles, raw = row
            mapname, sep, rest = raw.partition(b"\0")
            if not mapname or not sep or any(rest):
                raise ValueError("invalid map")
            current = (mapname.decode("ascii"), seed)
            if identity is None:
                identity = current
            if (magic != 0x31524241 or index != seq or identity != current or seed < 1 or
                    name == "server" and any(angles)):
                raise ValueError(f"{name} invalid record {seq}")
            if first is None:
                first = clock
            last = clock
        streams[name] = dict(rows=len(data) // ROW.size, first=first, last=last,
                             sha256=hashlib.sha256(data).hexdigest())
    return dict(map=identity[0], seed=identity[1], streams=streams)


def compare(before, after):
    a, b = check(before), check(after)
    if a != b:
        for name in ("client", "server"):
            path = "ab-" + name + ".bin"
            l = (Path(before) / path).read_bytes()
            r = (Path(after) / path).read_bytes()
            for off in range(0, max(len(l), len(r)), ROW.size):
                if l[off:off+ROW.size] != r[off:off+ROW.size]:
                    raise ValueError(f"{name} mismatch at row {off // ROW.size + 1}")
        raise ValueError("different recordings")
    return a


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path, nargs="?")
    args = parser.parse_args()
    facts = compare(args.first, args.second) if args.second else check(args.first)
    print(json.dumps(facts, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
