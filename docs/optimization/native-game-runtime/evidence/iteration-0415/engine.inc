#include "bridge.h"
static cdTree_t *borrow(const Access *a,int now,cdScriptSpace_t *space){
    space->runtime=a->runtime; space->program=a->program;
    space->catalog=a->catalog; space->index=a->index;
    return CDP_Current(&a->key,a->topology,a->revision,a->definition,3,now,space);
}
int present(const Access *a,int now){
    cdScriptSpace_t space;
    return borrow(a,now,&space)!=NULL;
}
static c1agf14Topology_t topology;
static c1agc14Step_t out;
static unsigned prepares,advances;
static FILE *recording;
static unsigned take;
static void capture(const cdScriptNodes_t *stage,int now,int prepare){
    const c1agc14Event_t *e=out.event;
    unsigned i;
    unsigned header[6]={(unsigned)(now-17000)/50,!prepare,out.resume,0,out.count?42:0,
        out.count?(e->leaf?62+e->payload:64):0};
    memcpy(header+3,&out.usedDt,4);
    assert(fwrite(header,1,24,recording)==24);
    for(i=0;i<3;i+=2){
        const c1atl14Node_t *n=stage->nodes+i;
        uint16_t token=stage->flags[i].token?42:0;
        uint16_t cycles[2]={(uint16_t)n->cycle,(uint16_t)n->oldCycle};
        assert(fwrite(&token,1,2,recording)==2);
        assert(fwrite(&stage->flags[i].cursor,1,2,recording)==2);
        assert(fwrite(&n->phase,1,8,recording)==8);
        assert(fwrite(cycles,1,4,recording)==4);
        assert(fwrite(&n->remaining,1,16,recording)==16);
    }
}
int issue(const Access *a,const EntityCatalog *c,int now,Record *r,NormalStart *q,const char *name){
    cdScriptSpace_t space;
    cdTree_t *tree=borrow(a,now,&space);
    cdScriptNodes_t state;
    EntityScripted op={0};
    unsigned order[3]={0,1,2};
    Access bad=*a;
    if(!tree||c->count!=3||c->id!=a->index)return 0;
    CDP_Read(tree,&state);
    memcpy(op.nodes,state.nodes,sizeof(op.nodes));memcpy(op.flags,state.flags,sizeof(op.flags));
    op.record=r->value;op.present=r->present;
    if(q){
        assert(!tree->playback&&!r->present);
        assert(C1AGF14_Build(c->def,c->count,order,&topology));
        q->token=CDP_Token(tree,name);
        assert(q->token&&NormalConstruct(c,&op,q));
    }else assert(r->present&&tree->playback&&NormalStop(c,&op));
    memcpy(state.nodes,op.nodes,sizeof(op.nodes));memcpy(state.flags,op.flags,sizeof(op.flags));
    if(q){
        fail=1;
        assert(!CDP_Commit(tree,&space,&state,q->token,name)&&!tree->playback&&!fail);
        assert(!CDP_Commit(tree,&space,&state,0,NULL)&&!tree->playback);
    }
    assert(CDP_Commit(tree,&space,&state,q?q->token:0,name));
    r->value=op.record;r->present=op.present;
    bad.runtime++;assert(!present(&bad,now));
    bad=*a;bad.key.generation++;assert(!present(&bad,now));
    bad=*a;bad.revision++;assert(!present(&bad,now));
    assert(!present(a,now+1));
    if(q)assert(CDP_Token(tree,name)==q->token&&tree->playback->names[q->token-1]!=name);
    else assert(!tree->playback->names[0]);
    return 1;
}
int advance(const Access *a,const EntityCatalog *c,int now,int prepare,Step *result){
    cdScriptSpace_t space;
    cdTree_t *tree=borrow(a,now,&space);
    cdScriptNodes_t stage;
    unsigned i;
    float hz[3]={0,c->meta[1]->frequency,c->meta[2]->frequency};
    if(!tree||!tree->playback)return 0;
    assert(c->count==3&&c->id==a->index);
    CDP_Read(tree,&stage);
    if(prepare){
        ++prepares;
        for(i=0;i<3;i++){
            stage.nodes[i].oldPhase=stage.nodes[i].phase;
            stage.nodes[i].oldCycle=stage.nodes[i].cycle;
            assert(C1ATL14_AdvanceWeight(stage.nodes+i,.05f));
        }
    }
    ++advances;
    assert(C1AGC14_AdvanceDisposable(c->def,stage.nodes,stage.flags,&topology,c->meta,hz,.05f,1,1,&out));
    assert(out.count<=1&&CDP_Commit(tree,&space,&stage,0,NULL));
    if(recording)capture(&stage,now,prepare);
    memset(result,0,sizeof(*result));
    result->resume=out.resume;result->used=out.usedDt;
    if(out.count){
        c1agc14Event_t e=out.event[0];
        assert(e.node==2&&e.notify&&e.notify<=3&&tree->playback->names[e.notify-1]);
        strcpy(result->name,tree->playback->names[e.notify-1]);
        assert(!e.leaf||(e.leaf==2&&e.payload&&e.payload<=2));
        strcpy(result->payload,e.leaf?c->meta[2]->payload[e.payload-1]:"end");
    }
    return 1;
}
void lifecycle(int mode){
    cdTreeSlot_t *s=cdTrees+slot;
    unsigned i;
    if(mode%2){
        char file[64];sprintf(file,"trajectory%u.bin",take++);
        recording=fopen(file,"wb");assert(recording);
    }
    drops=unlinks=prepares=advances=0;
    before=svDObjWorkGeneration;
    assert(VM_Call(gvm,GAME_OPEN_FRAME,17000)==1);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_MORE);
    assert(s->owner&&s->owner->playback&&!s->client.tree);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_TAIL);
    assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
    assert(s->client.tree==s->owner&&s->owner->playback->names[0]);
    for(i=1;i<=(mode%2?134:99);++i){
        int now=17000+i*50;
        if(i==99){
            assert(VM_Call(gvm,GAME_OPEN_FRAME,now)==1);
            assert(execute(GAME_RUN_FRAME_SLICE,now,1)==COD1_FRAME_TAIL);
            if(mode%4==0){
                assert(!s->owner&&s->client.tree==cdRetired&&cdRetired);
                assert(!strcmp(cdRetired->playback->names[0],"scriptedanimdone"));
            }else if(mode%4==2)assert(s->owner&&!s->owner->playback->names[0]);
            if(mode%4==3){
                assert(s->owner&&s->owner==s->client.tree&&s->owner==s->server.tree);
                assert(s->server.bank!=s->client.bank&&s->server.model!=s->client.model);
                assert(!strcmp(s->owner->playback->names[0],"scriptedanimdone"));
            }
        }
        assert(execute(GAME_RUN_FRAME,now,0)==COD1_FRAME_DONE);
    }
    if(recording){assert(!fclose(recording));recording=NULL;}
    printf("clock prepare=%u step=%u\n",prepares,advances);
    if(mode%4==0){
        assert(!s->owner&&!s->client.tree&&!cdRetired&&drops==1);
        assert(!s->script&&!s->client.model&&s[1].script&&s[1].client.model);
    }
    assert(execute(GAME_RUN_FRAME,17000+i*50,0)==COD1_FRAME_DONE);
    assert(!s->script&&!cdRetired&&!s->owner&&!s->client.model&&made==gone);
}
