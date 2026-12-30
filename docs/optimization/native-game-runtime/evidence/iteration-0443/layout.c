#include <stddef.h>
#include <stdio.h>
#include "g_local.h"
int main(void){
    printf("%u %u %u %u %u %u %u\n",(unsigned)sizeof(playerState_t),(unsigned)sizeof(gclient_t),
        (unsigned)offsetof(gclient_t,pers),(unsigned)offsetof(gclient_t,hook),(unsigned)offsetof(gclient_t,noclip),
        (unsigned)offsetof(playerState_t,cod1ViewHands),(unsigned)sizeof(usercmd_t));
    return 0;
}
