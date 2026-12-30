/* GAME 37DE0 / 37F30. One completed spawn owns the three fields.
 * The SP configstring only projects the committed values for existing clients. */
#include "../cod1_gsc/cod1_normal_health14.h"
static int GscPlayerShockCurrent(const GscTestShellshockScene*scene,const cod1PlayerLifetime_t*life,
 const GscPlayerNativeRequest*q,const GscPlayerNativeRequest*input,int now,int(*current)(void*),void*ctx){
 return current(ctx)==1&&gscTestShellshockBusy&&level.time==now&&!memcmp(input,q,sizeof(*q))&&
   scene->revision==gscTestShellshock.revision&&GscTestShellshockCurrent(scene)&&
   gsc_session_running_at(scene->session,scene->id,q->now_ms,now)&&G_Cod1PlayerLifetimeSameCompleted(life);
}
int G_Cod1PlayerShellshock(const GscPlayerNativeRequest *input,GscPlayerNativeResult *out,
    char *error,size_t cap,int (*current)(void *),void *ctx){
    GscPlayerNativeRequest q;
    GscTestShellshockScene scene;
    cod1PlayerLifetime_t life;
    cod1PlayerShock_t record;
    char actual[MAX_STRING_CHARS],packet[96],marker[55];
    int i,index=0,now=level.time,ok=0;
    int32_t ms=0;
    if(!input||!out||!current||gscTestShellshockBusy||
       G_Cod1PlayerLifetimePrivate(out,sizeof(*out))||G_Cod1PlayerLifetimePrivate(error,cap))return 0;
    memcpy(&q,input,sizeof(q));scene=gscTestShellshock;
    if(q.value||q.now_ms<0||!memchr(q.weapon,0,sizeof(q.weapon))||
       !G_Cod1PlayerLifetimeRead(&q.player,&life)||!scene.marker_ready||
       !GscTestShellshockMarkerText(&scene,marker))goto failed;
    gscTestShellshockBusy=1;
    if(!GscPlayerShockCurrent(&scene,&life,&q,input,now,current,ctx))goto done;
    memset(actual,0,sizeof(actual));
    trap_GetConfigstring(CS_COD1_SCRIPT_SHELLSHOCK,actual,sizeof(actual));
    if(!GscPlayerShockCurrent(&scene,&life,&q,input,now,current,ctx)||
       !memchr(actual,0,sizeof(actual))||strcmp(actual,marker))goto done;
    if(q.kind==GSC_PLAYER_SHELLSHOCK){
        for(i=1;i<MAX_COD1_SCRIPT_SHELLSHOCK;i++){
            memset(actual,0,sizeof(actual));
            trap_GetConfigstring(CS_COD1_SCRIPT_SHELLSHOCK+i,actual,sizeof(actual));
            if(!GscPlayerShockCurrent(&scene,&life,&q,input,now,current,ctx)||
               !memchr(actual,0,sizeof(actual))||strcmp(actual,scene.names[i]))goto done;
            if(actual[0]&&!Q_stricmp(actual,q.weapon)){index=i;break;}
        }
        if(!index){GscTestError(error,cap,"shellshock effect was not precached");goto done;}
        if(!Cod1RoundedProduct14(1000,q.number,&ms)||ms<0||ms>60000){
            GscTestError(error,cap,"shellshock duration outside 0..60000 milliseconds");goto done;
        }
    }else if(q.kind!=GSC_PLAYER_STOP_SHELLSHOCK||q.weapon[0]||q.number!=0.0f)goto done;
    if(!G_Cod1PlayerShockCommit(&life,now,index,ms,&record))goto done;
    if(record.index)Com_sprintf(packet,sizeof(packet),"%u %u %d %d %d",q.player.slot,q.player.generation,record.index,record.start,record.duration);
    else packet[0]=0;
    trap_SetConfigstring(CS_COD1_PLAYER_SHOCK,packet);
    if(!GscPlayerShockCurrent(&scene,&life,&q,input,now,current,ctx))goto done;
    memset(actual,0,sizeof(actual));trap_GetConfigstring(CS_COD1_PLAYER_SHOCK,actual,sizeof(actual));
    if(!memchr(actual,0,sizeof(actual))||strcmp(actual,packet))goto done;
    if(g_debugMove.integer>1)G_Printf("[shellshock GAME] player=%u effect=%d start=%d duration=%d\n",q.player.slot,record.index,record.start,record.duration);
    ok=GscPlayerShockCurrent(&scene,&life,&q,input,now,current,ctx);
done:
    gscTestShellshockBusy=0;
    if(ok){memset(out,0,sizeof(*out));return 1;}
failed:
    if(!error||!cap||!error[0])GscTestError(error,cap,"shellshock requires the current player and effect table");
    return 0;
}
