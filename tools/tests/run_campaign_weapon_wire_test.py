"""MSVC x86. Verify owned SP variants, slots and shared counters on actual player deltas."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools/source-revisions/campaign/src"
SRC = ROOT / "src"


def active(name):
    f = PROFILE / name
    return f if f.exists() else SRC / name


TEST = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "q_shared.h"
#include "qcommon.h"
#include "bg_public.h"
#include "bg_cod1_inventory.h"

static cvar_t off;
cvar_t *cl_shownet=&off;
short LittleShort(short s){return s;}
int LittleLong(int i){return i;}
void Q_strncpyz(char *dst,const char *src,int size){assert(strlen(src)<(size_t)size);strcpy(dst,src);}
void QDECL Com_Printf(const char *fmt,...){}
void QDECL Com_Error(int code,const char *fmt,...){fprintf(stderr,"unexpected MSG error %d\n",code);abort();}
void Com_Memset(void *dst,const int val,const size_t count){memset(dst,val,count);}
void Com_Memcpy(void *dst,const void *src,const size_t count){memcpy(dst,src,count);}

static void transmit(playerState_t *base,playerState_t *live){
    byte storage[MAX_MSGLEN];
    msg_t msg;
    playerState_t received;
    memset(&received,0,sizeof(received));
    MSG_Init(&msg,storage,sizeof(storage));
    MSG_Bitstream(&msg);
    MSG_WriteDeltaPlayerstate(&msg,base,live);
    MSG_WriteBits(&msg,0x1a75,13);
    assert(!msg.overflowed&&msg.cursize>0&&msg.cursize<MAX_MSGLEN);
    MSG_BeginReading(&msg);
    MSG_ReadDeltaPlayerstate(&msg,base,&received);
    assert(MSG_ReadBits(&msg,13)==0x1a75);
    assert(received.weapon==live->weapon);
    assert(received.cod1Rechamber==live->cod1Rechamber);
    assert(!memcmp(received.weapons,live->weapons,sizeof(live->weapons)));
    assert(!memcmp(received.cod1Slots,live->cod1Slots,sizeof(live->cod1Slots)));
    assert(!memcmp(received.ammo,live->ammo,sizeof(live->ammo)));
    assert(!memcmp(received.ammoclip,live->ammoclip,sizeof(live->ammoclip)));
}

int main(void){
    static const int pairs[][2]={{WP_KAR98K_PAVLOV,WP_KAR98K},{WP_M1CARBINE_MEDIC,WP_M1CARBINE},
                                {WP_STEN_ENGINEER,WP_STEN},{WP_BROWNING30CAL,WP_BAR}};
    playerState_t previous={0},current={0};
    unsigned i,j;
    _Static_assert(WP_NUM_WEAPONS<=64 && WP_STALINGRAD_AMMO==45, "wire and earlier IDs");
    assert(CW_BoltBit(WP_KAR98K_PAVLOV)==64);
    for(i=0;i<4;i++){
        int id=pairs[i][0],pool=pairs[i][1];
        for(j=0;j<128;j++){
            memset(&current,0,sizeof(current));
            current.weapon=id;
            current.weapons[id/32]|=1u<<(id%32);
            current.weapons[pool/32]|=1u<<(pool%32);
            current.cod1Slots[1]=id;
            current.cod1Slots[2]=pool;
            current.ammo[pool]=j+100;
            current.ammoclip[pool]=j%5+1;
            current.cod1Rechamber=j;
            transmit(NULL,&current);
            transmit(&previous,&current);
            previous=current;
        }
    }
    puts("PASS 1024 full and delta player updates including every 7-bit bolt state");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        where = Path(temp)
        (where/"check.c").write_text(TEST, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        includes = [base/d for base in (PROFILE, SRC)
                    for d in ("game", "cgame", "server", "qcommon", "renderer", "")]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/Gy", "/DWIN32",
                        "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS", *["/I"+str(d) for d in includes],
                        "check.c", active("qcommon/msg.c"), active("qcommon/huffman.c"),
                        "/link", "/incremental:no", "/opt:ref"], cwd=where, check=True)
        subprocess.run([where/"check.exe"], cwd=where, check=True)


if __name__ == "__main__":
    main()
