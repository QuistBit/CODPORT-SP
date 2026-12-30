/* Actual entity visit. No controller tick, allocation or simulated render. */
#include "g_main.c"
void visitVisible(int slot){
    G_RunFrameEntity(slot,&g_entities[slot]);
}
