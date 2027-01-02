"""Exercise the local SP cinematic and the real pre-tick server frame gate."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def function(source, header):
    start = source.index(header)
    return source[start:source.index("\n}", start) + 2] + "\n"


def unit():
    client = (ROOT / "src/client/cl_cin.c").read_text(encoding="utf-8")
    game = (ROOT / "src/client/cl_cgame.c").read_text(encoding="utf-8")
    server = (ROOT / "tools/source-revisions/campaign/src/server/sv_main.c").read_text(encoding="utf-8")
    begin = server.index("void SV_FrameWithBudget( int msec,")
    end = server.index("sv.timeResidual += msec;", begin)
    return (SCENE + function(game, "int CL_LocalClockHost(void)") +
            function(client, "int CL_LocalClockCinematic(void)") +
            function(client, "static void RoQShutdown( void )") +
            function(client, "e_status CIN_RunCinematic( int handle )") +
            function(server, "static int SV_LocalMoviePending(void)") +
            function(server, "qboolean SV_CheckPaused( void )") +
            server[begin:end] + FRAME_END + CASES)


# Only the pre-tick portion of SV_FrameWithBudget is under test.
FRAME_END = r"""
 (void)sizeof(local);(void)sizeof(due);(void)sizeof(beforeDeadline);(void)sizeof(startTime);
 sv.timeResidual += msec;
}
"""

SCENE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef int qboolean;
typedef int e_status;
enum {qfalse=0,qtrue=1,MAX_VIDEO_HANDLES=4,CA_CHALLENGING=3,CA_ACTIVE=8,CA_CINEMATIC=9,
      NA_BOT=1,NA_LOOPBACK=2,NA_IP=4,FMV_PLAY=1,GT_SINGLE_PLAYER=2,
      SS_GAME=2,CS_CONNECTED=2,CS_ACTIVE=4,RELOAD_NEXTMAP=2,
      FMV_IDLE=0,FMV_EOF=2,FMV_LOOPED=3,EXEC_APPEND=2,CIN_STREAM=0,CA_DISCONNECTED=1};
typedef struct { int integer; } cvar_t;
#define CVAR(name,value) static cvar_t c_##name={value}, *name=&c_##name
CVAR(com_sv_running,1); CVAR(com_cl_running,1); CVAR(com_dedicated,0);
CVAR(sv_gametype,GT_SINGLE_PLAYER); CVAR(sv_maxclients,2); CVAR(sv_fps,20);
CVAR(cl_paused,0); CVAR(sv_paused,0); CVAR(sv_killserver,0);
typedef struct {int type;} netadr_t;
typedef struct {int state;struct {netadr_t remoteAddress;} netchan;} client_t;
static client_t peers[2]={{CS_ACTIVE,{{NA_LOOPBACK}}},{CS_ACTIVE,{{NA_BOT}}}};
static struct {client_t *clients;} svs={peers};
static struct {int state,restarting,timeResidual;} sv={SS_GAME,0,21};
static struct {int state;} cls={CA_CINEMATIC};
static struct {int demoplaying;netadr_t serverAddress;} clc={0,{NA_LOOPBACK}};
typedef struct {
 int iFile,status,alterGameState,shader,looping,holdAtEnd;
 int playonwalls,sound,lastTime,startTime,roqFPS,numQuads,tfps;
 const void *buf;char fileName[32];
} cin_cache;
static struct {int currentHandle;} cin={2};
static int CL_handle=2,currentHandle=2,s_rawend[1],s_soundtime;
static cin_cache cinTable[MAX_VIDEO_HANDLES];
static int reloading=RELOAD_NEXTMAP,bsp=1,pending=0,live=1,killed,clears;
static int svC1DrawAllowed,svFrameSliceDrainMsec;
static struct {int step;} svFrameSlice;
static int CM_HasV59(void){return bsp;}
static int Cvar_VariableIntegerValue(const char *s){assert(!strcmp(s,"g_reloading"));return reloading;}
static void SV_ClearFrameOffer(void){++clears;}
static uint64_t SV_TickEntry(void){return 1;}
static unsigned Sys_Milliseconds(void){return 100;}
static void SV_Shutdown(const char *s){assert(s&&sv_killserver->integer);killed=1;}
static char nextmap[32]="spmap titles";
static int closes,queued,reads;
static void Cvar_Set(const char*k,const char*v){
 if(!strcmp(k,"nextmap")){assert(queued==1&&!*v);*nextmap=0;return;}
 assert(!strcmp(k,"sv_killserver")&&!strcmp(v,"0"));sv_killserver->integer=0;
}
static const char*Cvar_VariableString(const char*k){
 assert(!strcmp(k,"nextmap"));return nextmap;
}
static void Sys_EndStreamedFile(int h){assert(h==12&&!closes);}
static void FS_FCloseFile(int h){assert(h==12&&!closes);closes++;}
static const char*va(const char*fmt,const char*s){
 static char command[64];assert(!strcmp(fmt,"%s\n"));
 snprintf(command,sizeof(command),fmt,s);return command;
}
static void Cbuf_ExecuteText(int mode,const char*command){
 assert(reloading==RELOAD_NEXTMAP&&mode==EXEC_APPEND&&!strcmp(command,"spmap titles\n"));
 assert(closes==1&&cls.state==CA_DISCONNECTED);queued++;
}
#define Com_DPrintf(...) ((void)0)
static int CL_ScaledMilliseconds(void){return 1000;}
static void RoQReset(void){assert(0);}
static void RoQInterrupt(void){
 assert(currentHandle==2&&cinTable[2].iFile==12&&!reads);
 ++reads;cinTable[2].status=FMV_EOF;
}
static int SV_FrameSlicePending(void){return pending;}
static int SV_LocalClockLive(void){return live;}
static int SV_FrameQuantum(void){return 50;}
"""

CASES = r"""
static void visit(int movie){
 const int before=sv.timeResidual,was=clears;
 svFrameSliceDrainMsec=17;
 assert(SV_LocalMoviePending()==movie);
 SV_FrameWithBudget(50,0,0);
 assert(clears==was+1&&!svFrameSliceDrainMsec);
 assert(sv.timeResidual==before+(movie&&!pending?0:50));
 assert(svC1DrawAllowed==(!movie||pending));
 assert(!cl_paused->integer&&!sv_paused->integer);
}
int main(void){
 cin_cache *m=cinTable+2;
 m->status=FMV_PLAY;m->iFile=12;m->alterGameState=1;
 for(int i=0;i<3000;i++)visit(1);
 assert(sv.timeResidual==21);
 /* A negotiated partial tick still finishes. No new ticks are
  * admitted once the loopback host has relinquished the frame. */
 pending=1;visit(1);pending=0;
 live=0;visit(1);live=1;
#define REJECT(field,bad) do{int saved=(field);(field)=(bad);visit(0);(field)=saved;}while(0)
 REJECT(CL_handle,-1);REJECT(CL_handle,MAX_VIDEO_HANDLES);REJECT(CL_handle,0);
 REJECT(cls.state,CA_ACTIVE);REJECT(com_cl_running->integer,0);
 REJECT(clc.demoplaying,1);REJECT(clc.serverAddress.type,NA_IP);
 REJECT(m->status,0);REJECT(m->iFile,0);REJECT(m->alterGameState,0);
 REJECT(m->shader,1);REJECT(m->looping,1);REJECT(m->holdAtEnd,1);
 REJECT(com_dedicated->integer,1);REJECT(sv.state,0);REJECT(sv.restarting,1);
 REJECT(sv_gametype->integer,0);REJECT(sv_maxclients->integer,0);
 REJECT(peers[0].state,CS_CONNECTED);REJECT(peers[0].netchan.remoteAddress.type,NA_IP);
 REJECT(peers[1].netchan.remoteAddress.type,NA_IP);REJECT(bsp,0);
 REJECT(reloading,0);REJECT(reloading,4);
#undef REJECT
 svs.clients=NULL;visit(0);svs.clients=peers;
 peers[1].state=0;peers[1].netchan.remoteAddress.type=NA_IP;visit(1);
 sv_killserver->integer=1;SV_FrameWithBudget(50,0,0);assert(killed&&!sv_killserver->integer);
 /* Complete one real client frame. The simulated decoder reports EOF.
  * The client must append the command exactly once before clearing it. */
 m->buf=m;m->roqFPS=30;memcpy(m->fileName,"finale.roq",sizeof("finale.roq"));
 assert(CIN_RunCinematic(CL_handle)==FMV_EOF);
 assert(!*nextmap&&queued==1&&closes==1&&reads==1&&!m->iFile&&!m->fileName[0]);
 assert(currentHandle==-1&&CL_handle==-1&&cls.state==CA_DISCONNECTED);
 assert(CIN_RunCinematic(CL_handle)==FMV_EOF&&closes==1&&queued==1);
 cls.state=CA_ACTIVE;visit(0);
 cl_paused->integer=1;
 int before=sv.timeResidual;SV_FrameWithBudget(50,0,0);
 assert(sv_paused->integer&&!svC1DrawAllowed&&before==sv.timeResidual);
 puts("PASS 150 s local cinematic, remote peers, frame drain, one map command at EOF and manual pause");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Zi", "/Od", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "movie.c").write_text(unit(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/W3", *flags, "movie.c"], cwd=path, check=True)
        subprocess.run([path / "movie.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
