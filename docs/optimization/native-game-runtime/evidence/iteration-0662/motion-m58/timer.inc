/* Entire lifetime is one M49Think invocation. Only the stack image is consumed.
 * The current production identity must continue to contain the original due. */
enum { M58_NEW,M58_SCRIPT,M58_CHECKED,M58_TAKING,M58_EMPTY,M58_NO_HANDLER,M58_CANCELLED };
typedef struct {
    M47Turn turn;
    C141Seal seal;
    M58Native original;
    int legacy,phase;
    int32_t shadow;
} M58Txn;
static uintptr_t m58Active;
static int m58Nested;
static int M58Own(const M58Txn *t){return t&&!m58Nested&&m58Active==(uintptr_t)t;}

static int M58Due(int32_t due,int now,uint32_t handler){
    return due>0&&due<=now&&handler==2;
}
static int M58ReadSeal(const gentity_t *e,const M47Turn *turn,C141Seal *s){
    const M47Identity *id=&turn->id;
    if(id->subject.slot>=MAX_GENTITIES||e!=g_entities+id->subject.slot||
       memcmp(&id->outer,&id->subject,sizeof(id->subject))||
       !turn->stamp||turn->stamp!=g_linkReadPhysical||
       turn->aiHandle<0||turn->aiHandle!=g_cod1AI.handle||
       turn->aiMod!=g_cod1AI.modificationCount||g_cod1AI.integer!=1||
       id->frame<=0||id->previous<0||id->now<50||id->now-id->previous!=50||
       !e->inuse||e->think||e->nextthink||
       e->scriptStatus.scriptEventIndex!=-1||e->scriptStatusCurrent.scriptEventIndex!=-1||
       !G_Cod1MapEntities()||!M47Check(e))return 0;
    memset(s,0,sizeof(*s));s->ref=id->subject;
    s->previous=id->previous;s->now=id->now;s->gameFrame=id->frame;
    if(C141Read(s)!=1||!s->session||!s->early||
       s->program!=id->program||s->runtime!=id->runtime||s->catalog!=id->catalog||
       s->actor!=id->serial||s->identity!=id->identity||s->controller!=id->revision||
       s->init!=id->task||s->tree!=id->tree||s->record!=id->row||
       memcmp(&s->ref,&id->subject,sizeof(s->ref))||
       s->previous!=id->previous||s->now!=id->now||s->gameFrame!=id->frame)return 0;
    return !memcmp(turn,&m47,sizeof(m47))&&M47Check(e);
}
static void M58Arm(M58Txn *t,const gentity_t *e,const M47Turn *before){
    if(!M58Own(t)||t->phase!=M58_NEW||before->phase!=2||
       before->id.outer.slot!=before->id.subject.slot)return;
    memcpy(&t->turn,before,sizeof(*before));t->legacy=e->nextthink;
    if(!M58ReadSeal(e,&t->turn,&t->seal))return;
    t->original=M58ReadNative(t->turn.id,t->turn.stamp);
    if(!M58Own(t)||t->phase!=M58_NEW||!t->original.present||
       !M58Due(t->original.due,t->turn.id.now,t->original.handler)||
       t->original.due!=t->turn.id.now)return;
    t->shadow=t->original.due;t->phase=M58_SCRIPT;
}
static int M58Current(M58Txn *t,const gentity_t *e,int phase){
    C141Seal live;
    M47Turn turn;
    M58Native n;
    if(!M58Own(t)||t->phase!=phase||t->turn.phase!=2||
       e->scriptStatus.scriptEventIndex!=-1||t->legacy||e->nextthink!=t->legacy||
       (phase==M58_EMPTY?t->shadow!=0:t->shadow!=t->original.due))return 0;
    memcpy(&turn,&t->turn,sizeof(turn));
    if(phase==M58_TAKING||phase==M58_EMPTY)turn.phase=0;
    if(!M58ReadSeal(e,&turn,&live)||memcmp(&live,&t->seal,sizeof(live)))return 0;
    n=M58ReadNative(turn.id,turn.stamp);
    return M58Own(t)&&t->phase==phase&&n.present==1&&n.due==t->original.due&&
           n.handler==t->original.handler&&M58Due(n.due,turn.id.now,n.handler)&&
           !memcmp(&turn,&m47,sizeof(turn))&&e->scriptStatus.scriptEventIndex==-1;
}
static void M58ScriptDone(M58Txn *t,const gentity_t *e,int checked,int passed){
    if(!M58Own(t)||t->phase!=M58_SCRIPT)return;
    t->phase=checked&&passed==1&&M58Current(t,e,M58_SCRIPT)?M58_CHECKED:M58_CANCELLED;
}
static void M58Take(M58Txn *t,const gentity_t *e,int role){
    if(!M58Own(t)||t->phase!=M58_CHECKED)return;
    t->phase=M58_TAKING;
    if(role!=1||!M58Current(t,e,M58_TAKING)){t->phase=M58_CANCELLED;return;}
    t->shadow=0;
    t->phase=M58_EMPTY;
    if(!M58Current(t,e,M58_EMPTY)){t->phase=M58_CANCELLED;return;}
    /* The real handler would have to own this entire prefix and tail.
     * There is no provider here. Do not select, publish, schedule or succeed. */
    t->phase=M58_NO_HANDLER;
}
