#include <assert.h>
#include <stdio.h>
#include <fcntl.h>
#include <io.h>
#include "normal.h"

static EntityScripted s;
static c1agt14Definition_t d[5]={{0,2},{0,2},{0,0},{1,0},{1,0}};
static c1ar14Root_t clips[5];
static c1anm14Metadata_t meta[5];
static const c1ar14Root_t *resources[5];
static const c1anm14Metadata_t *metadata[5];
static EntityCatalog c={d,5,20,resources,metadata};
static NormalStart request={0,0,0,{1,2,3},{0,0,0},{21,4,-7},{0,45,0}};
static c1agf14Topology_t topology;
static c1agc14Step_t step;
static FILE *out;
static void emit(const void *p,size_t n) {assert(fwrite(p,1,n,out)==n);}
static void reset(void) {
    unsigned i;
    memset(&s,0,sizeof(s));
    memset(&s.record,0x5a,sizeof(s.record));
    for (i=0;i<c.count;i++) s.flags[i].cursor=-1;
}
static void dump(void) {
    unsigned i;
    for (i=0;i<c.count;i++) {
        const c1atl14Node_t *n=s.nodes+i;
        uint16_t cycles[2]={(uint16_t)n->cycle,(uint16_t)n->oldCycle};
        emit(&s.flags[i].token,2); emit(&s.flags[i].cursor,2);
        emit(&n->phase,8); emit(cycles,4); emit(&n->remaining,16);
    }
}
static void start(unsigned i,unsigned name,unsigned branch,int seed) {
    c1atl14Node_t *n=s.nodes+i;
    if (seed) {
        n->phase=.625f; n->oldPhase=.5f; n->cycle=7; n->oldCycle=6;
    }
    request.clip=(20u<<16)+i; request.root=(20u<<16)+branch;
    request.angles[1]=branch?90.f:0.f;
    request.token=name;
    if (name) {
        assert(NormalConstruct(&c,&s,&request) && s.present==1);
        emit(&s.record,sizeof(s.record));
    } else assert(NormalStop(&c,&s) && !s.present);
    dump();
}
static void constructors(void) {
    unsigned i;
    EntityScripted saved;
    out=fopen("port.bin","wb"); assert(out);
    for (i=2;i<5;i++) {
        c1ar14Root_t *r=clips+i;
        resources[i]=r; metadata[i]=meta+i;
        r->magic=C1AR14_MAGIC; r->fps=30; r->bones=1;
        r->flags=i==2?0:i==3?3:2;
        r->serializedFrames=9; r->intervals=8; r->frames=9-(i==3);
        if (i!=2) {
            r->translationKeys=1; r->translation[0][0]=(float)i;
            r->translation[0][1]=-1; r->translation[0][2]=2;
        }
        r->noteCount=2; r->notes[0].frame=2; r->notes[1].frame=6;
        strcpy(r->notes[0].name,"a"); strcpy(r->notes[1].name,"b");
        assert(C1AGM14_Build(r,meta+i));
    }
    reset();
    start(4,42,0,0); start(4,43,0,1); start(3,44,0,0); start(3,45,0,1);
    /* Against a progressed looping leaf, force=1 changes the result. */
    saved=s;
    assert(C1AGT14_SetAnim(d,s.nodes,c.count,3,1,.2f,1,1));
    assert(saved.nodes[3].phase==.625f && s.nodes[3].phase==0);
    s=saved;
    start(2,46,0,0); start(4,47,1,0); start(4,0,0,1);
    saved=s;
    assert(NormalStop(&c,&s) && !memcmp(&s,&saved,sizeof(s)));
    start(3,48,0,1);
    saved=s;
    c.id++;
    assert(!NormalConstruct(&c,&s,&request) && !NormalStop(&c,&s)); c.id--;
    c.count=33; assert(!NormalConstruct(&c,&s,&request)); c.count=5;
    d[1].flags=4; assert(!NormalConstruct(&c,&s,&request)); d[1].flags=0;
    request.clip=(20u<<16)+4;
    resources[4]=NULL; assert(!NormalConstruct(&c,&s,&request)); resources[4]=clips+4;
    clips[4].magic=0; assert(!NormalConstruct(&c,&s,&request));
    assert(!memcmp(&s,&saved,sizeof(s)));
    assert(!fclose(out));
}
static void play(const char *file,int owner,int stop) {
    unsigned tick,attempt,events=0;
    float hz[2]={0,meta[1].frequency};
    out=fopen(file,"wb"); assert(out);
    reset(); start(1,42,0,0);
    for (tick=1;tick<=134;tick++) {
        unsigned i;
        for (i=0;i<2;i++) {
            s.nodes[i].oldPhase=s.nodes[i].phase;
            s.nodes[i].oldCycle=s.nodes[i].cycle;
            assert(C1ATL14_AdvanceWeight(s.nodes+i,.05f));
        }
        for (attempt=0;attempt<2;attempt++) {
            unsigned header[6]={tick,attempt,0,0,0,0};
            assert(C1AGC14_Advance(d,s.nodes,s.flags,&topology,metadata,hz,.05f,owner,1,&step));
            header[2]=step.resume; memcpy(header+3,&step.usedDt,4);
            assert(step.count<=1);
            if (step.count) {
                c1agc14Event_t *e=step.event;
                assert(e->node==1 && e->notify==42);
                if (e->leaf==1) {
                    assert(e->payload==1 || e->payload==2);
                    header[5]=62+e->payload;
                } else {
                    assert(!e->leaf && !e->payload);
                    header[5]=64; /* generic terminal event */
                }
                header[4]=e->notify;
                events++;
            }
            emit(header,sizeof(header)); dump();
            if (!step.resume) break;
            if (stop && events==1) assert(NormalStop(&c,&s));
        }
        assert(attempt<2);
    }
    assert(!fclose(out));
}
int main(void) {
    unsigned order[2]={0,1};
    unsigned char data[24756];
    c1ar14Root_t *clip=NULL;
    constructors();
    _setmode(_fileno(stdin),_O_BINARY);
    assert(fread(data,1,sizeof(data),stdin)==sizeof(data) && fgetc(stdin)==EOF);
    assert(C1AR14_Decode(data,sizeof(data),&clip));
    assert(C1AGM14_Build(clip,meta+1) && meta[1].count==2);
    assert(!strcmp(meta[1].payload[0],"detach player") && !strcmp(meta[1].payload[1],"end"));
    resources[1]=clip; metadata[1]=meta+1;
    c.count=2; d[0].children=1; d[1].children=0;
    assert(C1AGF14_Build(d,2,order,&topology));
    play("port-no-owner.bin",0,0);
    play("port-uninterrupted.bin",1,0);
    play("port-stop.bin",1,1);
    C1AR14_Free(clip);
    printf("OK\n");
    return 0;
}
