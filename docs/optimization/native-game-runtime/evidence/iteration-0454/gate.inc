/* The stack record survives one synchronous call only. It never crosses
 * the VM, a save record or a snapshot. PS mode alone cannot mint it. */
typedef struct {
    C1PlayerLinkRead life;
    cod1CommandEdge_t edge;
    int health,mode;
    pmove_t *move;
    playerState_t *ps;
} C1CommandRead;
static int Cod1CommandCurrent(void *opaque){
    const C1CommandRead *read=opaque;
    C1PlayerLife *r=Cod1LinkPlayerCurrent(&read->life);
    cod1CommandEdge_t live;
    if(!r || r->client->noclip || read->move->ps!=read->ps ||
       read->ps!=&r->client->ps || read->ps->clientNum!=(int)read->life.entity.slot ||
       read->ps->pm_type!=(read->health>0?PM_NORMAL:PM_DEAD) ||
       read->ps->stats[STAT_HEALTH]!=read->health || read->ps->cod1LinkMode!=read->mode ||
       !G_Cod1PlayerLinkEdge(&read->life.entity,&live))return 0;
    return Cod1PlayerLifeRefEqual(&live.parent,&read->edge.parent) &&
           live.binding==read->edge.binding && live.revision==read->edge.revision;
}
extern int PM_Cod1BoundRun(pmove_t *,int (*)(void *),void *);
int G_Cod1LinkCommand(pmove_t *move){
    C1CommandRead read;
    C1PlayerLife *r;
    int slot,status;
    if(!move || !move->ps || (slot=move->ps->clientNum)<0 ||
       slot>=MAX_CLIENTS || !level.clients || slot>=level.maxclients ||
       move->ps!=&level.clients[slot].ps)return -1;
    r=cod1PlayerLife+slot;
    if(!Cod1LinkPlayerRead(&r->born,&read.life) ||
       !G_Cod1PlayerLinkEdge(&read.life.entity,&read.edge))return -1;
    read.move=move;read.ps=move->ps;
    read.health=read.ps->stats[STAT_HEALTH];
    read.mode=Cod1LinkInputMode(0,0,read.health,1);
    if(!Cod1CommandCurrent(&read))return -1;
    status=PM_Cod1BoundRun(move,Cod1CommandCurrent,&read);
    return status==0 && !Cod1CommandCurrent(&read)?-3:status;
}
