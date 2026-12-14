#define trap_Cod1NavigationResource observe_resource
#include "g_spawn.c"
#include <assert.h>
#include <stdio.h>
extern int mode;
static unsigned currents;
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
    cod1NodeOwnerEpoch=77;++cod1NodeEpoch;cod1NodeCount=1057;cod1NodeReady=1;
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
    assert(peek_chain()==(currents?4:0));
    ++currents;
    if(mode==6)++cod1GraphTopologyRevision;
    if(mode==7)G_Cod1NodeGraphStageClear();
    if(mode==8)level.time+=50;
    if(mode==9)late_owner();
    if(mode==10)++out->incarnation;
    return 1;
}
void prepared(GscSession*s,uint64_t id,GscActorCatalogView v){
    C1NPPrepared*p=calloc(1,sizeof(*p));
    C1DPGraphCandidate*g=read_rows("pathfinder",1057);
    GscNodeScriptRef ref=gsc_session_node_script_lookup(s,id,"probe");
    assert(ref.entry && ref.cache && p && v.instance && v.space);
    p->registryEpoch=cod1NodeEpoch;p->sessionId=id;p->count=g->count;
    p->scripts=calloc(p->count,sizeof(*p->scripts));assert(p->scripts);p->scripts[979]=ref;
    if(mode==4)C1NP_Word(g->records+3*116+0x50,0);
    if(mode==5)C1NP_Word(g->authoredToPhysical+2*979,16);
    if(mode==11)p->scripts[979].entry++;
    stamp=++cod1GraphSerial;
    assert(gsc_session_node_graph_begin(s,id,stamp,Cod1GraphSessionRetire));
    cod1GraphStaged=g;cod1GraphPrepared=p;cod1GraphResource=cod1NodeResource;
    cod1GraphReceipt=stamp;cod1GraphPublished=1;cod1GraphTopologyRevision=1;cod1GraphCancelled=0;
    assert(gsc_session_node_graph_end(s,id,stamp,1));
    currents=0;invalid_call();
}
void complete(int k){
    assert(k==mode);
    assert(!cod1GraphBusy&&!cod1NodeBusy);
    assert(currents==(k<2?2:(k==2||k==3||k==11?0:1)));
    assert(peek_chain()==(k==0?4:k==1?17:0));
    G_Cod1SentientGraphReleased(stamp);
    assert(peek_chain()==(k==0?4:k==1?17:0));
    check_owner(k,stamp);
    release_context();
}
void close_player(void);
void retired(void){
    assert(!cod1GraphStaged&&!cod1GraphPrepared&&!cod1GraphPublished);
    assert(!peek_chain());
    close_player();
}
