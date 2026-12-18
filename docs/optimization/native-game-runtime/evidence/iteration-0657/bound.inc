/* Synchronous measurements at the terminal call, after ScriptRun and
 * the orientation preview. No grant survives this stack frame. */
static const M47Turn *e0659Bound;
static int e0659Miss,e0659Checks,e0659Checking;
extern int E0659Observe(const C141Seal*);

int E0659Current(const C141Seal *p){
    C141Seal n;
    int status=0;
    if(!e0659Bound || p!=x42.row+1 || e0659Miss)return 0;
    if(e0659Checking){e0659Miss=-1;return 0;}
    memset(&n,0,sizeof(n));
    ++e0659Checks;
    e0659Checking=1;
    if(!x42.active || x42.observed!=1 || x42.taken!=1 || !x42.terminal || x42.record || x42.motion ||
       x42.link!=1 || x42.rc[0]!=1 || x42.rc[1]!=1 || x42.event[1]!=-1 ||
       !x42.check[0] || !x42.check[1] || !x42.passed || x42Visits!=1 ||
       x42.slot!=X42_SLOT || x42.outer!=X42_SLOT || m47.phase ||
       memcmp(x42.row,p,sizeof(*p)) || memcmp(e0659Bound,&m47,sizeof(m47)) ||
       !M47Check(g_entities+X42_SLOT))e0659Miss=-2;
    else if(!G_Cod1EntityCapture(g_entities+X42_SLOT,&n.ref) ||
            g_entities[X42_SLOT].scriptStatus.scriptEventIndex!=-1 ||
            g_frameSliceEntity!=X42_SLOT || g_frameSliceCursor!=X42_SLOT ||
            n.ref.slot!=X42_SLOT || p->actor!=m47.id.serial ||
            p->identity!=m47.id.identity || p->init!=m47.id.task)e0659Miss=-3;
    else {
        n.previous=level.previousTime;n.now=level.time;n.gameFrame=level.framenum;
        status=C141Read(&n);
        if(status!=1)e0659Miss=status<0?status-1000:-4;
        else if(memcmp(&n,p,sizeof(n)))e0659Miss=-5;
    }
    e0659Checking=0;
    return !e0659Miss;
}
static void E0659Visit(void){
    M47Turn turn;
    const C141Seal *p=x42.row+1;
    int start,rc=0,after;
    if(e0659Bound){e0659Miss=-6;return;}
    if(!x42.active || x42.observed)return;
    x42.observed=1;
    memcpy(&turn,&m47,sizeof(turn));
    e0659Checks=e0659Checking=e0659Miss=0;
    e0659Bound=&turn;
    start=E0659Current(p);
    if(start)rc=E0659Observe(p);
    after=E0659Current(p);
    e0659Bound=NULL;
    G_Printf("[E0659] held h=%d f=%d slot=%d start=%d rc=%d after=%d checks=%d miss=%d grant=0\n",
             level.time,level.framenum,x42.slot,start,rc,after,e0659Checks,e0659Miss);
}
