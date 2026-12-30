static struct {
 uint64_t epoch,session;
 int frame,previous,now;
} c141Start;
static void C141Started(int now){
 memset(&c141Start,0,sizeof c141Start);
 if(!gscTestSession||!gscTestId||gscTestCompleted||gscTestStopRequested||
    level.spawning||level.restarted||now!=level.time)return;
 c141Start.epoch=G_Cod1EntityMapEpoch();
 c141Start.session=gscTestId;c141Start.frame=level.framenum;
 c141Start.previous=level.previousTime;c141Start.now=level.time;
}
