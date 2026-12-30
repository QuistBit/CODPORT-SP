static struct {
 int previous,now,frame;
 unsigned char visited[MAX_GENTITIES];
} c141Clock;
static const C141Seal*c141Live;
static int c141Taken;
static void C141Open(void){
 memset(&c141Clock,0,sizeof c141Clock);
 c141Clock.previous=level.previousTime;
 c141Clock.now=level.time;
 c141Clock.frame=level.framenum;
}
static int C141At(const gentity_t*e){
 return e&&g_frameSliceStage==G_FRAME_ENTITIES&&g_frameSliceEntity>=MAX_CLIENTS&&
  g_frameSliceEntity<MAX_GENTITIES&&e==g_entities+g_frameSliceEntity&&
  e->s.number==g_frameSliceEntity&&e->inuse&&!e->think&&!e->nextthink&&
  !level.spawning&&!level.restarted&&level.framenum==c141Clock.frame&&
  level.time==g_frameSliceTime&&level.time==c141Clock.now&&
  level.previousTime==c141Clock.previous&&level.previousTime>=0&&
  level.time<=0xffffff&&level.time>=50&&level.time-level.previousTime==50;
}
static int C141Reserve(gentity_t*e,C141Seal*p){
 if(c141Live||!C141At(e)||c141Clock.visited[g_frameSliceEntity])return 0;
 c141Clock.visited[g_frameSliceEntity]=1;
 memset(p,0,sizeof *p);
 p->now=c141Clock.now;p->previous=c141Clock.previous;p->gameFrame=c141Clock.frame;
 if(!G_Cod1EntityCapture(e,&p->ref)||p->ref.slot!=(unsigned)g_frameSliceEntity||!C141Read(p))return 0;
 c141Live=p;c141Taken=0;
 return 1;
}
int C141Held(const C141Seal*p,int take){
 C141Seal q;
 if(!p||p!=c141Live||p->ref.slot>=MAX_GENTITIES||!C141At(g_entities+p->ref.slot)||
    !G_Cod1EntitySameAllocation(&p->ref)||p->previous!=level.previousTime||
    p->now!=level.time||p->gameFrame!=level.framenum)return 0;
 q=*p;
 if(!C141Read(&q)||memcmp(&q,p,sizeof q))return 0;
 if(take==1&&!c141Taken){c141Taken=1;return 1;}
 return !take&&c141Taken;
}
static void C141End(const C141Seal*p){
 if(p&&c141Live==p){
  if(C141Held(p,1))C141Dispatch(p);
  c141Live=NULL;c141Taken=0;
 }
}
