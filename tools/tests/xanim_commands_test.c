#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "cod1_xanim_commands.h"
#include "cod1_xanim_scripted.h"
#include "cod1_actor_generic_flagged14.h"
#include "cod1_actor_aim_weight14.h"

enum { N = 10 };
static c1agt14Definition_t defs[N] = {
    {0,2,0}, {0,3,5}, {0,2,1}, {1,2,1}, {1,0,0},
    {1,0,0}, {2,0,0}, {2,0,0}, {3,0,0}, {3,0,0}
};
static c1agf14Topology_t topology;
static c1anm14Metadata_t notes;
static const c1anm14Metadata_t *meta[N];
static c1atl14Node_t server[N], client[N];
static c1afl14State_t flags[N];
static unsigned checks, iteration;

static void require(int ok, const char *condition, int line) {
    if (!ok) { fprintf(stderr,"case %u, line %d: %s\n",iteration,line,condition); exit(1); }
}
#define CHECK(x) require(!!(x),#x,__LINE__)

static void resources(unsigned reverse) {
    unsigned i, order[N];
    for (i=0;i<N;i++) { order[i] = reverse && i ? N-i : i; meta[i]=defs[i].children ? NULL : &notes; }
    CHECK(C1AGF14_Build(defs,N,order,&topology));
    notes.magic=C1ANM14_MAGIC; notes.count=4; notes.authoredCount=3; notes.frequency=2;
    for(i=0;i<4;i++) {
        notes.notes[i].token=(uint16_t)(i+1);
        notes.notes[i].phase=i<2 ? .25f : (i==2 ? .75f : 1.f);
        strcpy(notes.payload[i],i==3 ? "end" : "step");
    }
    CHECK(C1AGM14_Valid(&notes));
}

static void populate(c1XAnimTree_t *tree, unsigned variant) {
    unsigned i; c1XAnimTxn_t tx;
    CHECK(C1XAnimInit(tree,defs,&topology)); CHECK(C1XAnimStart(&tx,tree));
    for(i=0;i<N;i++) CHECK(C1XAnimEnsure(&tx,N-i-1,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
    for(i=0;i<N;i++) {
        c1XAnimRow_t *row=C1XAnimEdit(&tx,i);
        c1atl14Node_t n={0}; c1afl14State_t f={0};
        CHECK(row);
        n.phase=((i+variant)%5)*.25f; n.oldPhase=i*.0625f;
        n.cycle=17+i; n.oldCycle=16+i; n.rate=1;
        n.goalWeight=i ? ((2*i+variant)%5)*.25f : 1;
        n.currentWeight=i ? ((i+variant)%4)*.25f : 1;
        n.remaining=n.goalWeight==n.currentWeight ? 0 : .25f;
        server[i]=row->server=n;
        n.phase=1.f-n.phase; n.rate=.5f; n.cycle=48+i;
        client[i]=row->client=n;
        f.cursor=-1; f.clientType=(uint16_t)(i+34);
        if (!defs[i].children && (i+variant)%3==0) { f.token=(uint16_t)(90+i); f.cursor=2; }
        flags[i]=row->flag=f;
    }
    CHECK(C1XAnimCommit(&tx));
}

static int reference(const c1XAnimCommand_t *c) {
    unsigned i;
    if(c->kind==C1XANIM_KNOB_ALL)
        return C1AGFL14_Select(defs,server,flags,&topology,meta,c->target,c->stop,c->token,c->weight,c->blend,c->rate,c->restart);
    if(c->kind==C1XANIM_SET || c->kind==C1XANIM_KNOB)
        return C1AGFL14_Set(defs,server,flags,&topology,meta,c->target,c->token,c->weight,c->blend,c->rate,c->restart,c->kind==C1XANIM_KNOB);
    if(c->kind==C1XANIM_SET_WEIGHT) {
        flags[c->target].token=0; flags[c->target].cursor=-1; flags[c->target].descendant=0;
        /* The legacy aim oracle only writes clocks. Its callers use an unnamed
         * aim layer. For registered neighbouring leaves apply the separately
         * recovered ENGINE47E190 cursor rule on the affected sync paths. */
        unsigned sync=c->target,p;
        if (!C1AAW14_SetWeight(defs,server,N,c->target,c->weight,c->blend,c->rate)) return 0;
        while(sync && (!defs[sync].children || !(defs[sync].flags&4))) sync=defs[sync].parent;
        if(sync) {
            for(i=0;i<N;i++) if(i!=c->target && C1AGT14_Descendant(defs,i,c->target))
                if(!C1AGFL14_Cursor(defs,server,flags,meta,i)) return 0;
            for(p=c->target;p!=sync;p=defs[p].parent)
                if(!C1AGFL14_Cursor(defs,server,flags,meta,p)) return 0;
        }
        return C1AGFL14_Cursor(defs,server,flags,meta,c->target);
    }
    if(c->kind==C1XANIM_CLEAR) {
        if(!C1AGT14_Clear(defs,server,N,c->target,c->blend)) return 0;
    } else for(i=1;i<N;i++) if(defs[i].parent==c->target)
        if(!C1AGT14_Clear(defs,server,N,i,c->blend)) return 0;
    for(i=0;i<N;i++) if(C1AGT14_Descendant(defs,i,c->target) && (i!=c->target || c->kind==C1XANIM_CLEAR)) {
        flags[i].token=0; flags[i].cursor=-1;
    }
    return 1;
}

static void differential(void) {
    unsigned rev,kind,t,v,i,accepted=0,rejected=0;
    for(rev=0;rev<2;rev++) {
        resources(rev);
        for(kind=0;kind<=C1XANIM_CLEAR_CHILDREN;kind++) for(t=1;t<N;t++) for(v=0;v<12;v++) {
            c1XAnimTree_t tree={0}; c1XAnimTxn_t tx;
            c1XAnimCommand_t c={(c1XAnimCommandKind_t)kind,t,0,0,.5f,.5f,1.5f,0};
            const float weights[]={0,.0005f,.25f,.75f,1,1};
            int ok,want;
            ++iteration; populate(&tree,v); c.weight=weights[v%6];
            c.blend=v%3 ? .5f : 0;
            if(kind!=C1XANIM_SET_WEIGHT) { c.token=v%2 && c.weight>0 ? 19 : 0; c.restart=v%4==3; }
            if(kind==C1XANIM_KNOB_ALL && v%2 && defs[t].parent) c.stop=defs[t].parent;
            want=reference(&c);
            CHECK(C1XAnimStart(&tx,&tree));
            ok=C1XAnimCommandStage(&tx,&c,meta);
            if(want!=ok) fprintf(stderr,"direction %u command %u target %u variant %u want=%d got=%d\n",rev,kind,t,v,want,ok);
            CHECK(want==ok); CHECK(C1XAnimCommit(&tx)==ok);
            if(ok) {
                ++accepted;
                for(i=0;i<N;i++) {
                    const c1XAnimRow_t *r=C1XAnimGet(&tree,i);
                    CHECK(r); CHECK(!memcmp(&r->client,client+i,sizeof(*client)));
                    if(memcmp(&r->server,server+i,sizeof(*server)) || memcmp(&r->flag,flags+i,sizeof(*flags))) {
                        fprintf(stderr,"direction %u command %u target %u variant %u row %u: server phase %g/%g current %g/%g goal %g/%g remaining %g/%g rate %g/%g; flag desc %u/%u cursor %d/%d token %u/%u type %u/%u\n",
                            rev,kind,t,v,i,r->server.phase,server[i].phase,r->server.currentWeight,server[i].currentWeight,r->server.goalWeight,server[i].goalWeight,
                            r->server.remaining,server[i].remaining,r->server.rate,server[i].rate,r->flag.descendant,flags[i].descendant,r->flag.cursor,flags[i].cursor,
                            r->flag.token,flags[i].token,r->flag.clientType,flags[i].clientType); CHECK(0);
                    }
                    ++checks;
                }
            } else ++rejected;
            C1XAnimDestroy(&tree);
        }
    }
    printf("dense oracle: %u accepted, %u rejected, %u paired-clock and registration rows\n",accepted,rejected,checks);
}

static int apply(c1XAnimTree_t *tree,c1XAnimCommand_t c) {
    c1XAnimTxn_t tx; int ok; CHECK(C1XAnimStart(&tx,tree));
    ok=C1XAnimCommandStage(&tx,&c,meta); CHECK(C1XAnimCommit(&tx)==ok); return ok;
}

static void sparse(void) {
    unsigned rev;
    for(rev=0;rev<2;rev++) {
        c1XAnimTree_t tree={0}; c1XAnimTxn_t tx;
        c1XAnimCommand_t c={C1XANIM_SET_WEIGHT,8,0,0,0,.5f,2,0};
        c1XAnimRow_t before;
        const c1XAnimRow_t *row;
        resources(rev); CHECK(C1XAnimInit(&tree,defs,&topology));
        CHECK(apply(&tree,c)); CHECK(!C1XAnimGet(&tree,8)); CHECK(tree.live==3);
        CHECK(C1XAnimGet(&tree,0)->server.goalWeight==1);
        CHECK(C1XAnimGet(&tree,3)->server.rate==1 && C1XAnimGet(&tree,3)->server.goalWeight==0);
        c.kind=C1XANIM_SET; CHECK(apply(&tree,c));
        CHECK(tree.live==3 && !C1XAnimGet(&tree,8));
        CHECK(C1XAnimGet(&tree,3)->server.goalWeight==1 && C1XAnimGet(&tree,3)->server.remaining==.5f);
        c.kind=C1XANIM_SET; c.blend=0; c.weight=1;
        CHECK(apply(&tree,c)); c.target=9; CHECK(apply(&tree,c));
        c.target=3; c.token=22; CHECK(apply(&tree,c));
        row=C1XAnimGet(&tree,3); CHECK(row->flag.descendant==(rev?9:8) && row->flag.cursor==0);
        CHECK(C1XAnimStart(&tx,&tree)); C1XAnimEdit(&tx,1)->server.phase=.25f;
        C1XAnimEdit(&tx,1)->server.oldPhase=.125f; CHECK(C1XAnimCommit(&tx));
        CHECK(apply(&tree,c)); CHECK(C1XAnimGet(&tree,3)->flag.cursor==0);
        CHECK(C1XAnimStart(&tx,&tree)); C1XAnimEdit(&tx,1)->server.phase=1;
        CHECK(C1XAnimCommit(&tx)); CHECK(apply(&tree,c)); CHECK(C1XAnimGet(&tree,3)->flag.cursor==-1);
        c.kind=C1XANIM_CLEAR; c.target=3; c.blend=.25f; CHECK(apply(&tree,c));
        row=C1XAnimGet(&tree,3); CHECK(!row->flag.token && row->flag.descendant==(rev?9:8));
        before=*row;
        c.kind=C1XANIM_KNOB; c.target=2; c.token=99; c.blend=0;
        CHECK(!apply(&tree,c)); CHECK(!C1XAnimGet(&tree,2));
        CHECK(!memcmp(&before,C1XAnimGet(&tree,3),sizeof(before)));
        CHECK(C1XAnimStart(&tx,&tree));
        { c1XAnimRow_t *r=C1XAnimEnsure(&tx,4,C1XANIM_CLIENT,C1XANIM_ZERO_ANCESTORS); CHECK(r); r->client.currentWeight=.25f; r->client.goalWeight=0; r->client.remaining=1; }
        CHECK(C1XAnimCommit(&tx)); before=*C1XAnimGet(&tree,4);
        c.kind=C1XANIM_KNOB_ALL; c.target=8; c.stop=1; c.token=0; c.blend=.5f;
        CHECK(apply(&tree,c)); CHECK(!memcmp(&before.client,&C1XAnimGet(&tree,4)->client,sizeof(before.client)));
        C1XAnimDestroy(&tree);
    }
}

static unsigned float_bits(float x) { unsigned u; memcpy(&u,&x,sizeof(u)); return u; }

static void print_clock(const c1atl14Node_t *n) {
    printf(" %08x %08x %08x %08x %08x %08x %x %x",float_bits(n->phase),float_bits(n->oldPhase),
        float_bits(n->remaining),float_bits(n->goalWeight),float_bits(n->currentWeight),float_bits(n->rate),
        n->cycle,n->oldCycle);
}

/* stdin is generated by verify_retail_xanim_commands.py. Opcode 6 changes
 * the fixture clock between commands, as an intervening animation interval
 * would, and marks the other bank independently to catch unintended writes. */
static int stream(unsigned reverse) {
    c1XAnimTree_t tree={0}; unsigned kind,i;
    c1XAnimCommand_t c; int fields;
    resources(reverse); CHECK(C1XAnimInit(&tree,defs,&topology));
    while((fields=scanf("%u%u%u%u%f%f%f%d",&kind,&c.target,&c.stop,&c.token,&c.weight,&c.blend,&c.rate,&c.restart))==8) {
        if(kind==6) {
            c1XAnimTxn_t tx; c1XAnimRow_t *r;
            CHECK(C1XAnimStart(&tx,&tree)); r=C1XAnimEdit(&tx,c.target); CHECK(r);
            r->server.phase=c.weight; r->server.oldPhase=c.blend;
            r->server.cycle=31; r->server.oldCycle=30;
            r->client.phase=c.blend; r->client.oldPhase=c.weight;
            r->client.cycle=42; r->client.oldCycle=41; r->client.rate=c.rate;
            CHECK(C1XAnimCommit(&tx));
        } else { c.kind=(c1XAnimCommandKind_t)kind; CHECK(apply(&tree,c)); }
        printf("%u\n",tree.live);
        for(i=0;i<N;i++) {
            const c1XAnimRow_t *r=C1XAnimGet(&tree,i); if(!r) continue;
            printf("%x %x %x %x %x",i,r->flag.descendant,(unsigned)(uint16_t)r->flag.cursor,r->flag.token,r->flag.clientType);
            print_clock(&r->server); print_clock(&r->client); putchar('\n');
        }
    }
    CHECK(fields==EOF); C1XAnimDestroy(&tree); return 0;
}

static void scripted(void) {
    unsigned rev,v,i;
    for(rev=0;rev<2;rev++) {
        resources(rev);
        for(v=0;v<12;v++){
            c1XAnimTree_t tree={0}; c1XAnimTxn_t tx={0};
            c1XAnimCommand_t fade={C1XANIM_CLEAR_CHILDREN,1,0,0,0,.2f,0,0};
            c1XAnimCommand_t body={C1XANIM_SET,8,0,9,1,.2f,1,0};
            populate(&tree,v);
            CHECK(C1XAnimStart(&tx,&tree));
            CHECK(C1XAnimScriptedBodyStage(&tx,1,8,9,meta));
            CHECK(C1XAnimCommit(&tx));
            CHECK(reference(&fade)&&reference(&body));
            for(i=0;i<N;i++){
                const c1XAnimRow_t *row=C1XAnimGet(&tree,i);
                CHECK(row&&!memcmp(&row->server,&server[i],sizeof(server[i])));
                CHECK(!memcmp(&row->flag,&flags[i],sizeof(flags[i])));
                CHECK(!memcmp(&row->client,&client[i],sizeof(client[i])));
            }
            /* A cross-branch clip cannot erase the active body's name. */
            CHECK(C1XAnimStart(&tx,&tree));
            CHECK(!C1XAnimScriptedBodyStage(&tx,1,7,8,meta));
            CHECK(!C1XAnimCommit(&tx));
            CHECK(C1XAnimGet(&tree,8)->flag.token==9);
            C1XAnimDestroy(&tree);
        }
    }
}

int main(int argc,char **argv) {
    if(argc==3 && !strcmp(argv[1],"--stream")) return stream((unsigned)atoi(argv[2]));
    differential(); sparse(); scripted();
    puts("scripted body: 24 dense/sparse checks with cross-branch rollback");
    puts("sparse materialization, order ties, endpoint cursors, rollback and client fades passed");
    return 0;
}
