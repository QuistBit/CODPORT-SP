/* GAME-only player fields. The projection is a copy of the exact committed
 * record. A callback retiring this spawn cannot write through its old token. */
int G_Cod1PlayerShockCommit(const cod1PlayerLifetime_t*input,int now,int index,int ms,cod1PlayerShock_t*out){
 cod1PlayerLifetime_t life;
 C1PlayerLife*r;
 if(!input||!out||index<0||index>=16||now<0||now!=level.time||ms<0||ms>60000||(!index&&ms)||
    G_Cod1PlayerLifetimePrivate(input,sizeof(*input))||G_Cod1PlayerLifetimePrivate(out,sizeof(*out))||
    G_Cod1EntityStorageProtected(out,sizeof(*out))||
    Cod1PlayerLifeOverlap(out,sizeof(*out),input,sizeof(*input))||
    Cod1PlayerLifeOverlap(out,sizeof(*out),g_entities,sizeof(gentity_t)*MAX_GENTITIES)||
    Cod1PlayerLifeOverlap(out,sizeof(*out),g_clients,sizeof(gclient_t)*MAX_CLIENTS)||
    Cod1PlayerLifeOverlap(out,sizeof(*out),&level,sizeof(level)))return 0;
 life=*input;
 if(!G_Cod1PlayerLifetimeSameCompleted(&life))return 0;
 r=cod1PlayerLife+life.entity.slot;
 r->shock.index=index;r->shock.start=index?now:0;r->shock.duration=ms;
 *out=r->shock;
 return 1;
}
