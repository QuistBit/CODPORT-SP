#define trap_Cod1NavigationResource observe_resource
#define G_Cod1SentientGraphReleased trace_release
#include "g_spawn.c"
#undef G_Cod1SentientGraphReleased
void G_Cod1SentientGraphReleased(uint64_t);
#include <assert.h>
#include <stdio.h>
extern int mode;
#include "pair.inc"
static unsigned currents;
void prepare_owner(uint64_t);
void perturb(int);
static uint64_t stamp;
unsigned peek_chain(void);
void late_owner(void);
void invalid_call(void);
void release_context(void);
void check_owner(int,uint64_t);
void bind_owner(void);
static C1DPGraphCandidate*read_rows(const char*name,unsigned nodes){
    C1DPGraphCandidate*g=calloc(1,sizeof(*g));
    FILE*f;char path[256];
    assert(g);
    snprintf(path,sizeof(path),"../iteration-0504/%s.sorted",name);
    f=fopen(path,"rb");assert(f);
    g->count=nodes;
    g->records=malloc(nodes*116);g->authoredToPhysical=malloc(nodes*2);
    assert(g->records&&g->authoredToPhysical);
    assert(fread(g->records,116,nodes,f)==nodes && fread(g->authoredToPhysical,2,nodes,f)==nodes);
    assert(fgetc(f)==EOF);fclose(f);
    return g;
}
void open_world(void){
    static const struct {const char*map;unsigned n,authored,physical,bits;} controls[]={
#include "cases.inc"
    };
    unsigned i;
    g_cod1MapEntities=qtrue;
    for(i=0;i<sizeof(controls)/sizeof(controls[0]);i++){
        C1DPGraphCandidate*g=read_rows(controls[i].map,controls[i].n);
        C1SentientNode value=Cod1ChainNodeAt(g,121,controls[i].authored);
        unsigned bits;
        memcpy(&bits,&value.radius,4);
        assert(value.receipt==121 && value.slot==controls[i].physical+1 && bits==controls[i].bits);
        assert(!Cod1ChainNodeAt(g,0,controls[i].authored).receipt);
        assert(!Cod1ChainNodeAt(g,121,g->count).receipt);
        C1DP_GraphDestroy(g);
    }
    printf("sorted=%u\n",i);
}
void bind_stage(GscSession*s,char*e,size_t c){
    GscSessionNodeScriptSelection sel={0};
    Cod1NodeRecord*x;
    assert(!cod1GraphPublished && !cod1GraphStaged);
    G_Cod1NodeRegistryClear();
    cod1NodeOwnerEpoch=77;++cod1NodeEpoch;cod1NodeCount=(mode==244||mode>=266)?1057:9;cod1NodeReady=1;
    cod1NodeCancelled=0;
    cod1NodeResource=(cod1NavigationResource_t){1,sizeof(cod1NodeResource),200+cod1NodeEpoch,1024,0};
    strcpy(cod1NodeArena+1,"targetname");strcpy(cod1NodeArena+13,"alpha");strcpy(cod1NodeArena+21,"beta");
    x=cod1Nodes+979;x->fields=1;x->key[0]=1;x->value[0]=13;
    x=cod1Nodes+939;x->fields=1;x->key[0]=1;x->value[0]=21;
    cod1NodeArenaUsed=26;
    sel.map_certificate=(GscMapExecutionCertificate){cod1NodeEpoch,Cod1NodeScriptMapCurrent};
    sel.scripts.count=1;strcpy(sel.scripts.names[0],"probe");
    bind_owner();
    assert(Cod1NodeAvailable());
    if(!gsc_session_select_r199_node_queries(s,G_Cod1NodeQueryHost(),e,c) ||
       !gsc_session_select_node_scripts(s,&sel,e,c)){
        fprintf(stderr,"nodes: %s\n",e);abort();
    }
}
int observe_resource(const cod1NavigationRequest_t*q,cod1NavigationResource_t*out,void*b,uint32_t n){
    assert(q->operation==COD1_NAV_CURRENT && !b && !n && cod1GraphBusy);
    assert(q->incarnation==cod1NodeResource.incarnation && q->length==cod1NodeResource.length);
    *out=cod1NodeResource;
    ++currents;
    if(currents==2){
        if(mode==255)++cod1GraphTopologyRevision;
        if(mode==256)G_Cod1NodeGraphStageClear();
        if(mode==257)level.time+=50;
        if(mode==259)++out->incarnation;
        perturb(mode);
    }
    return 1;
}
static C1DPGraphCandidate*geometry(void){
    C1DPGraphCandidate*g=calloc(1,sizeof(*g));
    unsigned i,k=0;PairSample trial=sample(mode);
    assert(g);g->count=9;
    g->records=calloc(9,116);
    g->nodes=calloc(9,sizeof(*g->nodes));
    g->links=calloc(8,sizeof(*g->links));
    assert(g->records && g->nodes && g->links);
    for(i=0;i<9;i++){
        C1DPNode*n=g->nodes+i;
        unsigned char*r=g->records+116*i;
        unsigned type=i>=1&&i<=3?1:0;
        n->origin[0]=i==1?0:i==2?240:i==3?-240.0f:3000.0f+i*50.0f;
        n->first=k;
        if(i<8){
            n->active=n->count=1;
            g->links[k++].target=(i+1)%9;
        }
        memcpy(r+0x24,&type,4);memcpy(r+0x38,n->origin,12);
        /* Deliberately stale link counts in the immutable input. */
        C1NP_Word(r+0x20,i==8?1:0);
    }
    g->linkCount=k;g->tree=C1NTreeBuild(g->records,9*116,9);
    assert(g->tree);
    if(trial.values[0]){
        C1NVisibility*v=g->visibility=calloc(1,sizeof(*v));
        int a=trial.self.outSlot-1,b=trial.target.outSlot-1;
        assert(v);v->count=9;v->bytes=C1NV_Size(9);v->bits=calloc(v->bytes,1);
        assert(v->bits);
        if(a>=0 && b>=0 && a!=b){
            if(a>b){int t=a;a=b;b=t;}
            C1NV_Set(v,trial.values[0]==2?a*9+b:(b-1)*9+a);
        }
        if(mode==265)v->bytes--;
    }
    return g;
}
void prepared(GscSession*s,uint64_t id,GscActorCatalogView v){
    C1NPPrepared*p=calloc(1,sizeof(*p));
    C1DPGraphCandidate*g=cod1NodeCount==9?geometry():read_rows("pathfinder",1057);
    GscNodeScriptRef ref=gsc_session_node_script_lookup(s,id,"probe");
    assert(ref.entry && ref.cache && p && v.instance && v.space);
    p->registryEpoch=cod1NodeEpoch;p->sessionId=id;p->count=g->count;
    p->scripts=calloc(p->count,sizeof(*p->scripts));assert(p->scripts);p->scripts[g->count==9?0:979]=ref;
    if(mode==267)C1NP_Word(g->records+3*116+0x50,0);
    stamp=++cod1GraphSerial;
    assert(gsc_session_node_graph_begin(s,id,stamp,Cod1GraphSessionRetire));
    cod1GraphStaged=g;cod1GraphPrepared=p;cod1GraphResource=cod1NodeResource;
    cod1GraphReceipt=stamp;cod1GraphPublished=1;cod1GraphTopologyRevision=1;cod1GraphCancelled=0;
    assert(gsc_session_node_graph_end(s,id,stamp,1));
    currents=0;invalid_call();prepare_owner(stamp);
}
void complete(int k){
    assert(k==mode);
    assert(!cod1GraphBusy&&!cod1NodeBusy);
    assert(currents==(k==0||k==247||k>=248&&k<=253||k==266?0:
        k==244||k==254||k>=262&&k<=265||k==267?1:2));
    assert(peek_chain()==(k==244?4:0));
    G_Cod1SentientGraphReleased(stamp);
    assert(peek_chain()==(k==244?4:0));
    check_owner(k,stamp);
    release_context();
}
void close_player(void);
void retired(void){
    assert(!cod1GraphStaged&&!cod1GraphPrepared&&!cod1GraphPublished);
    assert(!peek_chain());
    close_player();
}
