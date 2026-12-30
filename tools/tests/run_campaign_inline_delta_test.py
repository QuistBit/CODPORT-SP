"""Round-trip high BSP handles using the campaign entity delta and Huffman code."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
PROFILE = ROOT / "tools/source-revisions/campaign/src"


def source(name):
    candidate = PROFILE / name
    return candidate if candidate.is_file() else SRC / name


CHECK = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>
#include "q_shared.h"
#include "qcommon.h"
#include "bg_public.h"

/* Standalone Win32 host services. All message and compression operations
 * below come from the campaign engine translation units. */
static cvar_t off;
cvar_t *cl_shownet=&off;
short LittleShort(short s){return s;}
int LittleLong(int i){return i;}
void Q_strncpyz(char *d,const char *s,int size){
    if(size<1||strlen(s)>=(size_t)size)abort();
    strcpy(d,s);
}
void QDECL Com_Printf(const char *fmt,...){}
void QDECL Com_Error(int code,const char *fmt,...){
    va_list ap;va_start(ap,fmt);vfprintf(stderr,fmt,ap);va_end(ap);exit(2);
}
void Com_Memset(void *d,const int value,const size_t size){memset(d,value,size);}
void Com_Memcpy(void *d,const void *s,const size_t size){memcpy(d,s,size);}

static int messages;
static void roundTrip(entityState_t *base,entityState_t *next,const char *phase){
    byte bytes[MAX_MSGLEN];
    msg_t msg;
    entityState_t decoded={0},removed={0},saved=*base;
    removed.number=ENTITYNUM_NONE;
    const entityState_t expected=next?*next:removed;
    int number=next?next->number:base->number;

    MSG_Init(&msg,bytes,sizeof(bytes));
    MSG_Bitstream(&msg);
    MSG_WriteDeltaEntity(&msg,base,next,qtrue);
    int end=msg.bit;
    MSG_WriteBits(&msg,0x155,9);
    if(msg.overflowed||msg.cursize<=0||msg.cursize>=MAX_MSGLEN)goto fail;
    MSG_BeginReading(&msg);
    int received=MSG_ReadBits(&msg,GENTITYNUM_BITS);
    if(received!=number)goto fail;
    MSG_ReadDeltaEntity(&msg,base,&decoded,received);
    if(msg.bit!=end||MSG_ReadBits(&msg,9)!=0x155||
       memcmp(base,&saved,sizeof(saved))||memcmp(&expected,&decoded,sizeof(decoded)))goto fail;
    *base=decoded;
    ++messages;
    return;
fail:
    fprintf(stderr,"delta %s, slot %d, model %d -> %d, flags %x, received %d flags %x\n",
            phase,number,saved.modelindex,expected.modelindex,(unsigned)expected.eFlags,
            decoded.modelindex,(unsigned)decoded.eFlags);
    exit(1);
}

int main(void){
    if(MAX_INLINE_MODELS!=510||GENTITYNUM_BITS!=11||MAX_GENTITIES!=2048||
       ENTITYNUM_WORLD!=2046||ENTITYNUM_NONE!=2047)return 2;
    /* Every ordinary SP slot, including indices formerly interpreted
     * as the world or end of packet, must survive the real delta codec. */
    for(int slot=0;slot<ENTITYNUM_WORLD;++slot){
        entityState_t state={0},source={0};
        source.number=slot;
        source.otherEntityNum=ENTITYNUM_WORLD-1-slot;
        source.otherEntityNum2=ENTITYNUM_NONE;
        source.groundEntityNum=ENTITYNUM_WORLD;
        roundTrip(&state,&source,"all slots");
        source.otherEntityNum=slot;
        source.otherEntityNum2=1242;
        source.groundEntityNum=ENTITYNUM_NONE;
        roundTrip(&state,&source,"owner change");
        roundTrip(&state,NULL,"high removal");
    }
    for(int model=1;model<MAX_INLINE_MODELS;++model)for(int flag=0;flag<2;++flag){
        entityState_t state={0},source={0},clear={0};
        source.number=clear.number=752;
        source.eType=ET_MOVER;
        source.solid=SOLID_BMODEL;
        source.modelindex=model;
        source.eFlags=flag?EF_NONSOLID_BMODEL:0;
        source.pos.trType=source.apos.trType=TR_INTERPOLATE;
        source.pos.trBase[0]=-143.5625f;
        source.apos.trBase[1]=38.25f;
        roundTrip(&state,&source,"initial");
        entityState_t changed=source;
        changed.eFlags^=EF_NONSOLID_BMODEL;
        roundTrip(&state,&changed,"toggle");
        /* Prefer a transition differing only by bit 8 of the handle.
         * Neither the world nor a temporary hull is a valid alternate. */
        int alternate=model^256;
        changed.modelindex=alternate>0&&alternate<MAX_INLINE_MODELS?alternate:1;
        roundTrip(&state,&changed,"model");
        roundTrip(&state,&source,"restore");
        roundTrip(&state,&clear,"clear");
        roundTrip(&state,&source,"rebind");
        roundTrip(&state,NULL,"remove");
    }
    printf("PASS %d campaign MSG entity deltas, slots 0..2045, inline 1..509, both collision flags, clear/rebind/remove\n",messages);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
    includes = [base / name for base in (PROFILE, SRC)
                for name in ("game", "cgame", "server", "qcommon", "renderer", "")]
    units = [source(name) for name in ("game/q_math.c", "qcommon/msg.c", "qcommon/huffman.c")]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "check.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/Gy",
                        "/DWIN32", "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS",
                        *["/I" + str(p) for p in includes], "check.c", *map(str, units),
                        "/link", "/incremental:no", "/opt:ref"], check=True, cwd=path)
        subprocess.run([path / "check.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
