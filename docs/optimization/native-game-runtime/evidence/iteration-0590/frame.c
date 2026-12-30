/* Synchronous tail inside a physical GAME entry. */
#include "g_main.c"
void beginTail(GscEntityRef child,int mode){
 g_linkReadPhysical=51+level.framenum;g_linkSliceRunning=(mode!=3);
 g_linkTailClient=mode==10?-1:0;g_linkTailOwner=child;
 g_frameSliceEntity=-1;g_scriptSliceEntered=0;
 g_frameSliceStage=G_FRAME_TAIL;g_frameSliceTime=level.time;
}
