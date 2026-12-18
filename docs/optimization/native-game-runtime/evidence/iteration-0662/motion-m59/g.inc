/* The busy callback reads GAME only. Its argument must be the current transaction. */
static int M59Held(void *ctx){
    M58Txn *t=(M58Txn*)ctx;
    const gentity_t *e;
    M47Turn turn;
    M58Native n;
    int ok;
    if(m59Checking){m58Nested=1;return 0;}
    if(!M58Own(t)||t->phase!=M58_EMPTY||t->turn.phase!=2||t->shadow||t->legacy||
       t->original.present!=1||t->original.due!=t->turn.id.now||t->original.handler!=2||
       t->aim.valid!=1||t->aim.status!=7||t->turn.id.subject.slot!=X42_SLOT||
       t->turn.id.outer.slot!=X42_SLOT||!e0659Bound||e0659Miss||e0659Checking||
       !x42.active||x42.taken!=1||x42.observed!=1||x42.slot!=X42_SLOT||
       x42.outer!=X42_SLOT||x42Visits!=1||
       memcmp(x42.row,&t->seal,sizeof(t->seal))||
       memcmp(x42.row+1,&t->seal,sizeof(t->seal)))return 0;
    memcpy(&turn,&t->turn,sizeof(turn));turn.phase=0;
    e=g_entities+X42_SLOT;
    if(memcmp(&turn,&m47,sizeof(turn))||memcmp(&turn,e0659Bound,sizeof(turn))||
       e->scriptStatus.scriptEventIndex!=-1||e->scriptStatusCurrent.scriptEventIndex!=-1||
       !e->inuse||e->think||e->nextthink||g_cod1AI.integer!=1)return 0;
    m59Checking=1;
    ok=M47Check(e);
    if(ok){
        n=M58ReadNative(turn.id,turn.stamp);
        ok=n.present==1&&n.due==t->original.due&&n.handler==2;
    }
    m59Checking=0;
    return ok&&M58Own(t)&&!e0659Miss&&!memcmp(&turn,&m47,sizeof(turn));
}
static int M59Outer(M58Txn*t,const C141Seal*p){
    return M59Held(t)&&M58Current(t,g_entities+X42_SLOT,M58_EMPTY)&&
           E0659Current(p)&&M59Held(t);
}
#if defined(COD1_M59_X52) && COD1_M59_X52
extern int X52GameRead(const C141Seal*,int(*)(void*),void*);
#endif
