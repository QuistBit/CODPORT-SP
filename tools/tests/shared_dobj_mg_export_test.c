/* Same 20 R232 weights/phases consumed by the original x86 pose oracle.
 * Deliberately different generic mirror values make misattribution visible. */
#include "cod1_shared_dobj_mg.h"
#include "cod1_actor_source_pose_profile14.h"
#include "cod1_actor_look_tree14.h"
#include <assert.h>
#include <stdio.h>
static c1agt14Definition_t defs[C1ASP14_CATALOG];
static c1agf14Topology_t topo;
static unsigned order[C1ASP14_CATALOG],map[2][25];
static c1atl14Node_t fallback[C1ASP14_CATALOG];
#include "shared_dobj_mg_host.inc"

static void layout(c1spMGLayout_t *p,c1XAnimTree_t *tree) {
    unsigned i,g,k;
    for(i=0;i<C1ASP14_CATALOG;++i) {
        defs[i].parent=c1asp14Definition[i].parent;defs[i].children=c1asp14Definition[i].children;
        order[i]=i ? C1ASP14_CATALOG-i : 0;
    }
    for(i=0;i<C1ALT14_NODES;++i) {
        const c1alt14Definition_t *d=c1alt14Definitions+i;const c1alt14Leaf_t *l;
        if(d->leaf<0)continue;l=c1alt14Leaves+d->leaf;if(l->mgGroup<0)continue;
        g=(unsigned)l->mgGroup;k=(unsigned)l->mgIndex;
        map[g][4+k]=d->ordinal;map[g][1+k/7]=c1alt14Definitions[d->parent].ordinal;
        map[g][0]=c1alt14Definitions[c1alt14Definitions[d->parent].parent].ordinal;
    }
    assert(C1AGF14_Build(defs,C1ASP14_CATALOG,order,&topo) && C1XAnimInit(tree,defs,&topo));
    assert(C1SP_MGLayout(p,tree,map));
}

int main(int argc,char **argv) {
    c1spMGLayout_t p;
    c1XAnimTree_t tree={0};
    c1spMGClocks_t mg={0};
    c1atl14Node_t groups[2][25],client[2][25];
    c1spRow_t out[98];
    unsigned h[7],n,frame,g,k,i,j,total=0,min=98,max=0;
    float freq[2][21]={0};
    FILE *f;
    assert(argc==2 && (f=fopen(argv[1],"rb")));
    assert(fread(h,sizeof(h),1,f)==1 && h[2]==98 && h[3]==82 && h[4]==118 && h[5]==20);
    layout(&p,&tree);mg.identity=10;
    for(g=0;g<2;++g) { mg.client[g]=client[g];mg.frequency[g]=freq[g];
        for(k=0;k<25;++k) mg.server[g][k]=groups[g]+k; }
    for(frame=0;frame<20;++frame) {
        float w[98],phase[2][21],presentW[98]={0},presentP[2][21]={{0}};
        c1XAnimTxn_t tx;
        assert(fread(w,sizeof(w),1,f)==1 && fread(phase,sizeof(phase),1,f)==1 &&
               !fseek(f,(long)h[6],SEEK_CUR));
        memset(groups,0,sizeof(groups));memset(client,0,sizeof(client));
        assert(C1XAnimStart(&tx,&tree));
        for(i=0;i<98;++i) {
            const c1alt14Definition_t *d=c1alt14Definitions+i;
            int c=p.cell[i];
            c1XAnimRow_t *physical;
            /* Materialize the actual generic contributor or its live ancestor. */
            if(c<0 && !w[i] && !C1XAnimGet(&tree,d->ordinal))continue;
            if(c>=0) {
                c1atl14Node_t *s=groups[c/25]+c%25;
                s->currentWeight=w[i];s->rate=1;client[c/25][c%25].rate=1;
                if(c%25>=4)s->phase=phase[c/25][c%25-4];
                if(!w[i])continue;
            }
            physical=C1XAnimEnsure(&tx,d->ordinal,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);assert(physical);
            physical->server.currentWeight=c<0?w[i]:.03125f;physical->server.rate=1;
        }
        assert(C1XAnimCommit(&tx));
        n=C1SP_MGRows(&p,&tree,&mg,fallback,0,out,98);assert(n && n<=98);
        if(n<min)min=n;if(n>max)max=n;total+=n;
        for(j=0;j<n;++j) {
            for(i=0;i<98 && c1alt14Definitions[i].ordinal!=out[j].ordinal;++i) {}
            assert(i<98);presentW[i]=out[j].server.currentWeight;
            assert(out[j].provider==(p.cell[i]>=0 ? C1SP_MG_MOUNTED : 0));
            if(p.cell[i]>=0 && p.cell[i]%25>=4)
                presentP[p.cell[i]/25][p.cell[i]%25-4]=out[j].server.phase;
        }
        assert(!memcmp(w,presentW,sizeof(w)) && !memcmp(phase,presentP,sizeof(phase)));
    }
    assert(fgetc(f)==EOF);fclose(f);
    {
        unsigned target=0,ordinal=0,found=0;
        c1XAnimTxn_t tx;c1XAnimRow_t *entry;c1atl14Node_t ref;
        for(i=1;i<98;++i)if(p.cell[i]<0 && c1alt14Definitions[i].leaf>=0){target=i;break;}
        assert(target);ordinal=c1alt14Definitions[target].ordinal;
        assert(C1XAnimStart(&tx,&tree));
        entry=C1XAnimEnsure(&tx,ordinal,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);assert(entry);
        entry->server.currentWeight=.25f;entry->server.goalWeight=.75f;entry->server.remaining=.125f;
        ref=entry->server;assert(C1XAnimCommit(&tx));
        assert(C1ATL14_AdvanceWeight(&ref,.0625f));
        {
            uint64_t revision=tree.revision;
            groups[1][10].phase=.78125f;
            n=C1SP_MGRows(&p,&tree,&mg,fallback,.0625f,out,98);
            for(i=0;i<n;++i) {
                if(out[i].ordinal==ordinal) {assert(out[i].server.currentWeight==ref.currentWeight);++found;}
                if(out[i].ordinal==map[1][10]) {assert(out[i].server.phase==.78125f);++found;}
            }
            assert(found==2 && tree.revision==revision && C1XAnimGet(&tree,ordinal)->server.currentWeight==.25f);
        }
    }
    checkHost(&tree,groups);
    {
        c1XAnimTxn_t tx;c1XAnimRow_t *foreign;
        for(i=1;i<C1ASP14_CATALOG && defs[i].children;++i) {}
        assert(i<C1ASP14_CATALOG && i<c1alt14Definitions[3].ordinal && C1XAnimStart(&tx,&tree));
        foreign=C1XAnimEnsure(&tx,i,C1XANIM_CLIENT,C1XANIM_ZERO_ANCESTORS);assert(foreign);
        foreign->client.currentWeight=.125f;assert(C1XAnimCommit(&tx));
        assert(!C1SP_MGRows(&p,&tree,&mg,fallback,0,out,98)); /* unsupported active client leaf */
    }
    C1XAnimDestroy(&tree);
    printf("PASS 20 R232 MG frames, 1960 weights and 840 phases, %u sparse rows (%u..%u); independent MG and projected generic weight\n",total,min,max);
    return 0;
}
