"""Check reliable server command delivery through startup bursts on Win32.

Compile the campaign server functions and client command path with the
real message codec and client ring. Optionally replay a local overflow log
through the codec. The client observation ends at CGAME command selection.
"""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from run_actor_eye_query_test import function

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = ROOT / "tools/source-revisions/campaign"
STUBS = r"""
#include <assert.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <limits.h>
#include "server.h"

server_t sv;
serverStatic_t svs;
static cvar_t maxcv;
cvar_t *sv_maxclients=&maxcv, *cl_shownet=NULL;
void QDECL Com_Printf(const char*fmt,...){(void)fmt;}
void QDECL Com_DPrintf(const char*fmt,...){(void)fmt;}
void QDECL Com_Error(int code,const char*fmt,...){fprintf(stderr,"error %d %s\n",code,fmt);exit(3);}
void Com_Memset(void*p,const int value,const size_t count){memset(p,value,count);}
void Com_Memcpy(void*p,const void*q,const size_t count){memcpy(p,q,count);}


static int disconnects, releases, drops;
static int failedSequence, failedAck;
static char *failedRover;
vm_t *gvm;
cvar_t *com_dedicated=&maxcv;
void SV_C1SP_Reset(void){}
static void SV_CloseDownload(client_t *c){
    assert(c==svs.clients && c->dropInProgress && c->state==CS_ACTIVE);
    failedSequence=c->reliableSequence;
    failedAck=c->reliableAcknowledge;
    failedRover=c->reliableCommands.rover;
    ++drops;
    SV_DropClient(c, "reentry");
    assert(!SV_Cod1TrySendServerCommand(0, "nested"));
}
int QDECL VM_Call(vm_t *vm, int call, ...){
    assert(vm==gvm && call==GAME_CLIENT_DISCONNECT && svs.clients->state==CS_ZOMBIE);
    ++disconnects;
    return 0;
}
void FS_FCloseFile(fileHandle_t f){(void)f;assert(0);}
void SV_BotFreeClient(int i){(void)i;assert(0);}
void SV_SetUserinfo(int i,const char *s){assert(!i && !*s);}
void SV_Heartbeat_f(void){}
void Z_Free(void *p){assert(p);++releases;}

static void setup(void) {
    static char arena[MAX_SERVER_COMMANDS*RELIABLE_COMMANDS_CHARS];
    static char *pointers[MAX_SERVER_COMMANDS];
    static int lengths[MAX_SERVER_COMMANDS];
    static client_t c;
    memset(arena,0,sizeof(arena));
    memset(pointers,0,sizeof(pointers));
    memset(lengths,0,sizeof(lengths));
    memset(&c,0,sizeof(c));
    svs.clients=&c;
    maxcv.integer=1;
    c.state=CS_ACTIVE;
    c.netchan.remoteAddress.type=NA_LOOPBACK;
    c.reliableCommands.buf=c.reliableCommands.rover=arena;
    c.reliableCommands.bufSize=sizeof(arena);
    c.reliableCommands.commands=pointers;
    c.reliableCommands.commandLengths=lengths;
}
"""

STARTUP = r"""
static char expected[MAX_SERVER_COMMANDS][MAX_TOKEN_CHARS];

static int deliver(client_t *c) {
    byte packet[MAX_MSGLEN+1024];
    msg_t m;
    int n, pass;
    MSG_Init(&m, packet, MAX_MSGLEN);
    MSG_WriteLong(&m, c->lastClientCommand);
    SV_UpdateServerCommandsToClient(c, &m);
    MSG_WriteByte(&m, svc_EOF);
    assert(!m.overflowed && m.cursize<=MAX_MSGLEN);
    for (pass=0; pass<2; ++pass) {
        MSG_BeginReading(&m);
        assert(MSG_ReadLong(&m)==c->lastClientCommand);
        for (n=c->reliableAcknowledge+1; n<=c->reliableSequence; ++n) {
            assert(MSG_ReadByte(&m)==svc_serverCommand);
            CL_ParseCommandString(&m);
            assert(clc.serverCommandSequence==(pass ? c->reliableSequence : n));
        }
        assert(MSG_ReadByte(&m)==svc_EOF);
    }
    for (n=c->reliableAcknowledge+1; n<=c->reliableSequence; ++n) {
        wanted=expected[n & (MAX_SERVER_COMMANDS-1)];
        assert(CL_GetServerCommand(n) && clc.lastExecutedServerCommand==n);
    }
    return m.cursize;
}

static void acknowledge(client_t *c, int seq) {
    int i, slot, before=c->reliableAcknowledge;
    c->reliableAcknowledge=seq;
    SV_FreeAcknowledgedReliableCommands(c);
    for (i=before; i<seq; ++i) {
        slot=i & (MAX_SERVER_COMMANDS-1);
        assert(!c->reliableCommands.commands[slot] && !c->reliableCommands.commandLengths[slot]);
    }
    slot=seq & (MAX_SERVER_COMMANDS-1);
    assert(!strcmp(c->reliableCommands.commands[slot], expected[slot]));
}

static void startup_test(void) {
    client_t *c;
    int n, bytes, got=0, seq, start=MAX_SERVER_COMMANDS-29;
    char *text, *prior;
    assert(MAX_SERVER_COMMANDS*RELIABLE_COMMANDS_CHARS==96*1024);
    assert(MAX_RELIABLE_COMMANDS==256 && MAX_MSGLEN==32768);
    setup();
    c=&svs.clients[0];
    sv.state=SS_GAME;
    for (n=1; n<=360; ++n) {
        text=expected[n];
        if (n<=255 && fgets(text, MAX_TOKEN_CHARS, stdin)) {
            text[strcspn(text, "\r\n")]=0;
            ++got;
        } else {
            snprintf(text, MAX_TOKEN_CHARS, "print \"startup command %04d with reliable delivery\"", n);
        }
        assert(SV_Cod1TrySendServerCommand(0,text) && c->reliableSequence==n);
    }
    assert(!got || got==255);
    bytes=deliver(c);
    acknowledge(c,180);
    acknowledge(c,360);

    setup();
    c=&svs.clients[0];
    sv.state=SS_GAME;
    seq=start;
    clc.serverCommandSequence=c->reliableSequence=c->reliableAcknowledge=start;
    prior=expected[start];
    strcpy(prior,"latest ack");
    assert(SV_AddReliableCommand(c,start,prior));
    for (n=1; n<MAX_SERVER_COMMANDS; ++n) {
        ++seq;
        text=expected[seq & (MAX_SERVER_COMMANDS-1)];
        snprintf(text, MAX_TOKEN_CHARS, "p %d", seq);
        assert(SV_Cod1TrySendServerCommand(0,text) && c->reliableSequence==seq);
    }
    assert(!SV_Cod1TrySendServerCommand(0,"over") && c->reliableSequence==seq);
    assert(!strcmp(SV_GetReliableCommand(c,start),prior));
    deliver(c);
    acknowledge(c,seq);
    ++seq;
    text=expected[seq & (MAX_SERVER_COMMANDS-1)];
    strcpy(text,"reused slot");
    assert(SV_Cod1TrySendServerCommand(0,text) && c->reliableSequence==seq);
    deliver(c);
    acknowledge(c,seq);
    printf("PASS SERVER_QUEUE startup=360 replay=%d encoded_bytes=%d wrap=%d ack_reuse=1 duplicate=1\n",
           got, bytes, MAX_SERVER_COMMANDS-1);
}

static void symbol_limit_test(void) {
    byte packet[MAX_MSGLEN+1024];
    msg_t probe;
    extern int oldsize;
    int high=0,limit,worst=1,widest=0;
    oldsize=123456;
    limit=SV_Cod1GuaranteedSymbols();
    assert(oldsize==123456 && limit>MAX_STRING_CHARS && limit<MAX_MSGLEN*8);
    for(int k=0;k<256;k++){
        MSG_Init(&probe,packet,MAX_MSGLEN);
        for(int i=0;i<32;i++){
            int before=probe.bit;
            MSG_WriteByte(&probe,k);
            int width=probe.bit-before;
            assert(width>0 && width*limit<(MAX_MSGLEN-4)*8);
            if(width>high)high=width;
            if(k>0 && k<=127 && width>widest){widest=width;worst=k;}
        }
    }
    assert(high*(limit+1)>=(MAX_MSGLEN-4)*8);
    for(int extra=-1;extra<=1;extra++)for(int fill=0;fill<3;fill++){
        char text[MAX_STRING_CHARS];
        int symbols=limit+extra-5,seq=0;
        client_t*c;
        setup();
        c=svs.clients;
        c->lastClientCommand=0x5a5a1234;
        while(symbols){
            int span=symbols>MAX_STRING_CHARS+5?MAX_STRING_CHARS+5:symbols;
            if(symbols>span && symbols-span<6)span=symbols-6;
            assert(span>=6);
            memset(text,fill==0?worst:fill==1?255:'0',span-6);
            text[span-6]=0;
            int stat=oldsize;
            assert(SV_Cod1TrySendServerCommand(0,text) && c->reliableSequence==++seq);
            assert(oldsize==stat);
            symbols-=span;
        }
        MSG_Init(&probe,packet,MAX_MSGLEN);
        MSG_WriteLong(&probe,c->lastClientCommand);
        SV_UpdateServerCommandsToClient(c,&probe);
        MSG_WriteByte(&probe,svc_EOF);
        assert(!probe.overflowed && probe.bit<=(limit+extra)*high);
        if(extra<=0)assert(probe.cursize<=MAX_MSGLEN-4);
    }
    printf("PASS GUARANTEED width=%d symbols=%d, all bytes, limit and adjacent payloads\n",high,limit);
}

static void refusal_test(void) {
    char text[1000], *before;
    unsigned raw;
    int n, accepted, bytes;
    client_t *c;
    setup();
    memset(&clc,0,sizeof(clc));
    c=&svs.clients[0];
    memset(text,'v',sizeof(text)-1);
    text[sizeof(text)-1]=0;
    for (n=1; n<MAX_SERVER_COMMANDS; ++n) {
        before=c->reliableCommands.rover;
        if (!SV_Cod1TrySendServerCommand(0,text)) break;
        strcpy(expected[n],text);
    }
    accepted=n-1;
    raw=(unsigned)(accepted+1)*sizeof(text);
    assert(accepted>0 && n<MAX_SERVER_COMMANDS-1 && raw<(unsigned)c->reliableCommands.bufSize);
    assert(c->reliableSequence==accepted && before==c->reliableCommands.rover);
    assert(!c->reliableCommands.commands[n] && !c->reliableCommands.commandLengths[n]);
    bytes=deliver(c);
    acknowledge(c,accepted);
    assert(SV_Cod1TrySendServerCommand(0,text));
    setup();
    c->reliableCommands.bufSize=10;
    assert(SV_Cod1TrySendServerCommand(0,"12345"));
    before=c->reliableCommands.rover;
    assert(!SV_Cod1TrySendServerCommand(0,"1234"));
    assert(c->reliableSequence==1 && before==c->reliableCommands.rover);
    assert(!strcmp(c->reliableCommands.commands[1],"12345"));
    assert(!c->reliableCommands.commands[2] && !c->reliableCommands.commandLengths[2]);
    assert(SV_Cod1TrySendServerCommand(0,"123"));
    c->reliableCommands.commands[2]=c->reliableCommands.commands[1]+2;
    before=c->reliableCommands.rover;
    assert(!SV_AddReliableCommand(c,3,"x"));
    assert(c->reliableSequence==2 && before==c->reliableCommands.rover);
    printf("PASS REFUSALS packet_commands=%d encoded_bytes=%d arena_limit=1 overlap=1\n",accepted,bytes);
}

/* Independent byte-map oracle. Sizes include the NUL even for empty strings. */
static void placement_test(void) {
    unsigned seed=13579;
    int iter,i,j,pass,slot,length,start,chosen,old;
    enum { CAP=769, SLOTS=91 };
    int where[SLOTS], size[SLOTS], used[CAP]={0};
    char gold[CAP]={0}, text[48];
    reliableCommands_t *r;
    setup();
    r=&svs.clients[0].reliableCommands;
    r->bufSize=CAP;
    for (i=0;i<SLOTS;i++) where[i]=-1;
    for (iter=0;iter<2400;iter++) {
        seed=1664525u*seed+1013904223u;
        slot=(seed>>16)%SLOTS;
        length=1+(int)((seed>>5)%sizeof(text));
        memset(text,'A'+(iter%26),length-1);
        text[length-1]=0;
        old=where[slot];
        chosen=-1;
        for (pass=0;pass<2 && chosen<0;pass++) {
            start=pass?0:(int)(r->rover-r->buf);
            for (i=start;i+length<=CAP;i++) {
                for (j=0;j<length;j++)
                    if (used[i+j] && used[i+j]!=slot+1) break;
                if (j==length) {chosen=i;break;}
            }
        }
        start=(int)(r->rover-r->buf);
        assert(SV_AddReliableCommand(svs.clients,slot*11,text)==(chosen>=0));
        if (chosen>=0) {
            if (old>=0) {
                for (j=0;j<size[slot];j++) used[old+j]=0;
                memset(gold+old,0,size[slot]);
            }
            where[slot]=chosen;
            size[slot]=length;
            memcpy(gold+chosen,text,length);
            for (j=0;j<length;j++) used[chosen+j]=slot+1;
            start=chosen+length;
        }
        assert(r->rover==r->buf+start && !memcmp(r->buf,gold,CAP));
        for (i=0;i<SLOTS;i++) {
            assert(r->commands[i*11]==(where[i]<0 ? NULL : r->buf+where[i]));
            assert(r->commandLengths[i*11]==(where[i]<0 ? 0 : size[i]-1));
        }
    }
    printf("PASS PLACEMENT attempts=%d\n",iter);
}

static void ordinary_test(void) {
    char text[MAX_STRING_CHARS+1], *prior, *rover;
    int i, start=MAX_SERVER_COMMANDS-19, seq;
    client_t *c;
    setup();
    c=svs.clients;
    prior=expected[start];
    strcpy(prior,"retain ack");
    assert(SV_AddReliableCommand(c,start,prior));
    clc.serverCommandSequence=c->reliableSequence=c->reliableAcknowledge=start;
    for (i=1; i<MAX_SERVER_COMMANDS; ++i) {
        seq=start+i;
        snprintf(expected[seq & (MAX_SERVER_COMMANDS-1)],MAX_TOKEN_CHARS,"cs %d",i);
        SV_SendServerCommand(c,"cs %d",i);
        assert(c->reliableSequence==seq && !drops);
    }
    deliver(c);
    assert(!strcmp(c->reliableCommands.commands[start],prior));
    rover=c->reliableCommands.rover;
    SV_SendServerCommand(c,"full");
    assert(failedSequence==seq && failedAck==start && failedRover==rover);
    assert(drops==1 && releases==3 && disconnects==1 && c->state==CS_ZOMBIE);
    assert(!c->reliableCommands.bufSize && !c->reliableCommands.commands &&
           !c->reliableCommands.commandLengths && !c->reliableCommands.rover && !c->reliableCommands.buf);
    SV_SendServerCommand(c,"closed");
    assert(drops==1 && c->reliableSequence==seq);

    setup();
    c->reliableCommands.bufSize=9;
    SV_SendServerCommand(c,"cs 1");
    assert(c->reliableSequence==1);
    rover=c->reliableCommands.rover;
    SV_SendServerCommand(c,"cs 2");
    assert(failedSequence==1 && !failedAck && failedRover==rover);
    assert(drops==2 && releases==6 && disconnects==2 && c->state==CS_ZOMBIE);

    setup();
    memset(text,'a',MAX_STRING_CHARS);
    text[MAX_STRING_CHARS]=0;
    SV_AddServerCommand(c,text);
    assert(!failedSequence && drops==3 && releases==9 && disconnects==3);
    setup();
    c->reliableCommands.bufSize=0;
    SV_AddServerCommand(c,"no channel");
    assert(c->reliableSequence==0 && drops==3);
    printf("PASS ORDINARY ordered=%d disconnects=%d reentry=1 closed=1\n",MAX_SERVER_COMMANDS-1,disconnects);
}
"""


def active(path):
    candidate = CAMPAIGN / path
    return candidate if candidate.is_file() else ROOT / path


def stage(folder):
    pending = [Path("src") / name for name in (
        "server/server.h", "qcommon/msg.c", "qcommon/huffman.c", "game/q_shared.c")]
    done = set()
    while pending:
        path = pending.pop()
        if path in done:
            continue
        done.add(path)
        data = active(path).read_bytes()
        dest = folder / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        for part in re.findall(rb'(?m)^\s*#\s*include\s+"([^"]+)"', data):
            inc = (ROOT / path.parent / part.decode("ascii")).resolve().relative_to(ROOT)
            if active(inc).is_file():
                pending.append(inc)


def source():
    def read(name):
        return active(Path("src") / name).read_text(encoding="latin1")

    def bodies(name, *signatures):
        contents = read(name)
        return "\n".join(function(contents, sig) for sig in signatures)

    init = read("server/sv_init.c")
    span = re.search(r"typedef struct [{][^{}]+[}] svReliableSpan_t;", init)[0]
    header = read("client/client.h")
    row = re.search(r"char\s+serverCommands\[MAX_SERVER_COMMANDS\]\[MAX_TOKEN_CHARS\];", header)
    assert row
    cg = read("client/cl_cgame.c")
    begin = cg.index("qboolean CL_GetServerCommand(")
    client_selection = cg[begin:cg.index("rescan:", begin)] + "(void)cmd; (void)bigConfigString; return !strcmp(s,wanted);\n}"
    actual = "\n".join([
        span,
        bodies("server/sv_init.c", "char *SV_GetReliableCommand(", "static int QDECL SV_ReliableSpanOrder(",
               "qboolean SV_AddReliableCommand(",
               "void SV_FreeAcknowledgedReliableCommands(", "void SV_FreeReliableCommandsForClient("),
        bodies("server/sv_client.c", "void SV_DropClient("),
        bodies("server/sv_main.c", "void SV_AddServerCommand(", "char    *SV_ExpandNewlines(",
               "void QDECL SV_SendServerCommand(", "static int SV_Cod1GuaranteedSymbols(",
               "static qboolean SV_Cod1QueueChecked(",
               "qboolean SV_Cod1TrySendServerCommand("),
        bodies("server/sv_snapshot.c", "void SV_UpdateServerCommandsToClient("),
        "static struct { int serverCommandSequence,lastExecutedServerCommand,demoplaying; "
        + row[0] + " } clc;\nstatic const char *wanted;",
        bodies("client/cl_parse.c", "void CL_ParseCommandString("),
        client_selection,
    ])
    return "\n".join([STUBS, actual, STARTUP, "int main(void){symbol_limit_test();startup_test();refusal_test();placement_test();ordinary_test();return 0;}"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--log", type=Path, help="Local overflow dump with a contiguous starting sequence")
    args = parser.parse_args()
    payload = b""
    if args.log:
        commands = re.findall(rb"(?m)^cmd\s+(\d+): (.*)", args.log.read_bytes())[:255]
        assert [int(i) for i, _ in commands] == list(range(1, 256))
        payload = b"".join(row.rstrip(b"\r") + b"\n" for _, row in commands)
    cc = Path(shutil.which("cl.exe"))
    with tempfile.TemporaryDirectory(prefix="server_queue_") as name:
        work = Path(name)
        stage(work)
        (work / "test.c").write_bytes(source().encode("latin1"))
        if args.asan:
            dll = "clang_rt.asan_dynamic-i386.dll"
            shutil.copyfile(cc.parent / dll, work / dll)
        cmd = [str(cc), "/nologo", "/W3", "/we4013", "/wd4505", "/O2", "/MT", "/Gy",
               "/Oy-", "/fp:strict", "/std:c11", "/DWIN32", "/D_CRT_SECURE_NO_WARNINGS",
               "/Isrc/server", *(["/fsanitize=address", "/Zi"] if args.asan else []),
               "test.c", "src/qcommon/msg.c", "src/qcommon/huffman.c", "src/game/q_shared.c",
               "/Fe:test.exe", "/link", "/OPT:REF", "/stack:8388608"]
        subprocess.run(cmd, check=True, cwd=work, timeout=120)
        result = subprocess.run([str(work / "test.exe")], cwd=work, input=payload, stdout=subprocess.PIPE,
                                check=True, timeout=120)
        assert all(line in result.stdout for line in (b"PASS GUARANTEED", b"PASS SERVER_QUEUE", b"PASS REFUSALS", b"PASS PLACEMENT", b"PASS ORDINARY"))
        print(result.stdout.decode("ascii").strip())


if __name__ == "__main__":
    main()
