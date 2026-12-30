/* Load the paired module and ask its real vmMain exports about wire sizes. */
#include <windows.h>
#include <stdio.h>
#include "q_shared.h"
#include "g_public.h"
#include "cg_public.h"
#include "bg_cod1_actor_runtime.h"

typedef int (QDECL *gameMain_t)(int, int, int, int, int, int, int);
typedef int (QDECL *cgameMain_t)(int, int, int, int, int, int, int, int, int, int, int, int);
typedef void (QDECL *dllEntry_t)(int (QDECL *)(int, ...));
static int systemCalls;
static int QDECL observe(int command, ...) {
    ++systemCalls;
    return 0;
}

int main(int argc, char **argv) {
    HMODULE game, cgame;
    gameMain_t gm;
    cgameMain_t cm;
    dllEntry_t ge, ce;
    int player = sizeof(playerState_t), usercmd = sizeof(usercmd_t);
    int status = 1;

    if (argc != 3)
        return 2;
    game = LoadLibraryA(argv[1]);
    cgame = LoadLibraryA(argv[2]);
    if (game && cgame) {
        gm = (gameMain_t)GetProcAddress(game,"vmMain");
        cm = (cgameMain_t)GetProcAddress(cgame,"vmMain");
        ge = (dllEntry_t)GetProcAddress(game,"dllEntry");
        ce = (dllEntry_t)GetProcAddress(cgame,"dllEntry");
        if (gm && cm && ge && ce) {
            ge(observe);
            ce(observe);
            if (gm(GAME_COD1_STATE_ABI,player,usercmd,0,0,0,0) == 86 &&
                gm(GAME_COD1_STATE_ABI,player-4,usercmd,0,0,0,0) == -1 &&
                gm(GAME_COD1_STATE_ABI,1544,usercmd,0,0,0,0) == -1 &&
                gm(GAME_COD1_STATE_ABI,1560,usercmd,0,0,0,0) == -1 &&
                gm(GAME_COD1_STATE_ABI,player,usercmd-4,0,0,0,0) == -1 &&
                cm(CG_COD1_STATE_ABI,player,usercmd,0,0,0,0,0,0,0,0,0) == 61 &&
                cm(CG_COD1_STATE_ABI,player-4,usercmd,0,0,0,0,0,0,0,0,0) == -1 &&
                cm(CG_COD1_STATE_ABI,1544,usercmd,0,0,0,0,0,0,0,0,0) == -1 &&
                cm(CG_COD1_STATE_ABI,1560,usercmd,0,0,0,0,0,0,0,0,0) == -1 &&
                cm(CG_COD1_STATE_ABI,player,usercmd-4,0,0,0,0,0,0,0,0,0) == -1 &&
                player == 1568 && usercmd == 40 && !systemCalls) {
                printf("GAME=86 CGAME=61 player=%d usercmd=%d bad_sizes=8 syscalls=%d\n",player,usercmd,systemCalls);
                status = 0;
            }
        }
    }
    if (game) FreeLibrary(game);
    if (cgame) FreeLibrary(cgame);
    return status;
}
