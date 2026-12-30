/* E0540 isolated probe. Internal observations only. Do not retain. */
static struct {
    int line,slot,row;
    unsigned graphStage,graphIndex;
    const char *phase;
} c1first540;
static int C1D540Mark(const char *phase,int line,int slot,int row) {
    if(!c1first540.line){
        c1first540.phase=phase;c1first540.line=line;
        c1first540.slot=slot;c1first540.row=row;
    }
    return 0;
}
static void C1D540Record(void){
    /* Snapshot the data before any diagnostic print. Only stable primitive
     * fields, no new authority calls, no acquisition or trace, no retry. */
    typedef struct {
        unsigned n,birth,present,kind,spawn,contents,native,flags;
        int linked,brush,projected,tag;
        char classname[48];
    } Row;
    static Row saved[MAX_GENTITIES];
    int i,j,n=0,live=0,slot=c1first540.slot;
    int total=level.num_entities;
    memset(saved,0,sizeof(saved));
    if(total>=0&&total<=MAX_GENTITIES)for(i=0;i<total;i++)if(g_entities[i].inuse){
        const gentity_t*e=g_entities+i;
        const C1PathEntityRecord*r=cod1PathEntities+i;
        Row v;
        memset(&v,0,sizeof(v));++live;
        v.birth=r->birth;v.present=r->present;v.kind=r->kind;
        v.spawn=(unsigned)e->spawnflags;v.contents=(unsigned)e->r.contents;
        v.native=r->nativeContents;v.flags=r->flags;
        v.linked=e->r.linked;v.brush=e->r.bmodel;v.projected=r->projected;
        v.tag=(i==slot);
        const char*name=e->classname?e->classname:"none";
        if(!strncmp(name,"actor_",6))name="actor";
        if(!strncmp(name,"weapon_",7))name="pickup";
        for(j=0;j<47&&name[j];++j){
            char c=name[j];
            v.classname[j]=((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='_')?c:'_';
        }
        if(!v.classname[0])strcpy(v.classname,"empty");
        for(j=0;j<n;++j)if(!memcmp(&saved[j].birth,&v.birth,sizeof(v)-sizeof(v.n)))break;
        if(j==n)saved[n++]=v;
        ++saved[j].n;
    }
    G_Printf("[E0540] fail phase=%s line=%d slot=%d row=%d graph=%u index=%u entities=%d active=%d groups=%d\n",
        c1first540.phase?c1first540.phase:"none",c1first540.line,slot,c1first540.row,
        c1first540.graphStage,c1first540.graphIndex,total,live,n);
    for(i=0;i<n;++i){
        const Row*r=saved+i;
        G_Printf("[E0540] class=%s n=%u birth=%u present=%u kind=%u spawn=%u flags=%u contents=%u native=%u linked=%d brush=%d projection=%d first=%d\n",
        r->classname,r->n,r->birth,r->present,r->kind,r->spawn,r->flags,r->contents,r->native,r->linked,r->brush,r->projected,r->tag);
    }
}
