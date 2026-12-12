/* E0415 component consumer. The playback state below is test-owned.
 * Its identity is checked against the real GAME row and ENGINE tree. */
#include "normal.h"
static unsigned starts,stops,entries,late,denials;
static EntityScripted stagedScript;
static GscEntityRef stagedOwner;
static GscEntityTreeRequest snapshot;
static const c1ar14Root_t *resources[3];
static c1anm14Metadata_t meta[3];
static const c1anm14Metadata_t *metadata[3];
static c1agt14Definition_t definition[3];
static EntityCatalog catalog={definition,0,0,resources,metadata};
static unsigned rowChecks;
extern int treeOwner(const cod1SpatialActorKey_t *,uint64_t,uint64_t,uint64_t,unsigned,int);
static void loadClip(unsigned index,const char *path){
    unsigned char data[32768];
    c1ar14Root_t *clip=NULL;
    FILE *f=fopen(path,"rb");size_t n;
    CHECK(f);n=fread(data,1,sizeof(data),f);CHECK(n&&feof(f));fclose(f);
    CHECK(C1AR14_Decode(data,n,&clip)&&C1AGM14_Build(clip,meta+index));
    resources[index]=clip;metadata[index]=meta+index;
}
static void restartFixture(const GscEntityRef *q){
    unsigned i;
    stagedOwner=*q;
    memset(&stagedScript,0,sizeof(stagedScript));
    for(i=0;i<3;i++)stagedScript.flags[i].cursor=-1;
}
static int normalProvider(void *user,const GscEntityTreeRequest *q,char *e,size_t cap,
                          GscEntityTreeCurrent current,void *ctx){
    GscSession *s=user;
    GscTreeModel *model,seal;
    int now=level.time,frame=level.framenum;
    GscEntityTreeRequest copy=*q;
    gentity_t *entity=g_entities+q->entity.slot;
    NormalStart a={0};
    unsigned index=q->clip&65535;
    ++entries;
    CHECK(s==gscTestSession&&gsc_session_running_at(s,gscTestId,q->now_ms,level.time));
    CHECK(q->runtime_identity&&q->program_identity&&q->catalog_identity);
    CHECK(G_Cod1ScriptFrameEntered()&&current(ctx,q)==1&&q->entity.slot==144);
    CHECK(!gsc_session_entity_tree_physical(s,&copy,current,ctx,now,1));
    CHECK(!gsc_session_entity_tree_physical(s,q,current,ctx,now+1,1));
    CHECK(!current(ctx,&copy));
    model=G_Cod1ScriptTreeAcquire(&q->entity);CHECK(model&&model->topology);
    seal=*model;
    CHECK(GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,0));
    CHECK(current(ctx,q)==1);
    CHECK(!gsc_session_entity_tree_node(s,&copy,current,ctx,now,0).present);
    CHECK(!gsc_session_entity_tree_node(s,q,current,ctx,now+1,0).present);
    CHECK(!gsc_session_entity_tree_node(s,q,current,ctx,now,q->compiled_count).present);
    if(q->method==GSC_ENTITY_NORMAL_START){
        unsigned i;
        CHECK(q->compiled_count==3);
        catalog.count=q->compiled_count;catalog.id=q->tree_index;
        for(i=0;i<catalog.count;i++){
            GscEntityTreeNode row=gsc_session_entity_tree_node(s,q,current,ctx,now,i);
            CHECK(row.present&&!row.parent&&!row.implicit_leaf);
            if(!i){
                CHECK(row.children==2&&row.first==1&&!row.declaration);
                CHECK(row.flags==(GSC_ANIMATION_NODE_BRANCH|GSC_ANIMATION_NODE_IMPLICIT_ROOT));
            }else{
                CHECK(!row.children&&!row.flags&&row.declaration==(i==1?6:3));
                CHECK(!_stricmp(row.name,i==1?"parachute_idleA":"player_landing_roll"));
                if(i==index)CHECK(!strcmp(row.name,q->animation));
            }
            definition[i].parent=row.parent;
            definition[i].children=row.children;
            ++rowChecks;
        }
    }
    if(scenario==3){
        ++level.framenum;
        late=!GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,1);
        --level.framenum;
        CHECK(late);return 0;
    }
    CHECK(GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,1));
    CHECK(!gsc_session_entity_tree_physical(s,q,current,ctx,now,1));
    CHECK(!gsc_session_entity_tree_node(s,q,current,ctx,now,0).present);
    if(memcmp(&stagedOwner,&q->entity,sizeof(stagedOwner)))restartFixture(&q->entity);
    if(q->method==GSC_ENTITY_NORMAL_START){
        unsigned expected=starts<2?2:1;
        CHECK(q->tree_index==(unsigned)(backend+1)&&q->declared_count==15&&q->compiled_count==3);
        CHECK(q->definition_identity&&q->root==(catalog.id<<16)&&q->clip==q->root+expected);
        CHECK(!strcmp(q->tree,"animation_rig_parachute"));
        CHECK(!_stricmp(q->animation,index==2?"player_landing_roll":"parachute_idleA"));
        CHECK(q->argc==(starts==1?5:starts==2?6:4));
        CHECK(!strcmp(q->notify,starts==0?"scriptedanimdone":starts==1?"again":"loop"));
        CHECK(treeOwner(&seal.key,seal.topology,seal.revision,q->definition_identity,q->compiled_count,now));
        CHECK(!treeOwner(&seal.key,seal.topology,seal.revision,q->definition_identity+1,q->compiled_count,now));
        CHECK(!treeOwner(&seal.key,seal.topology,seal.revision+1,q->definition_identity,q->compiled_count,now));
        if(starts){
            CHECK(snapshot.catalog_identity==q->catalog_identity&&snapshot.runtime_identity==q->runtime_identity);
            CHECK(snapshot.definition_identity==q->definition_identity&&!memcmp(&q->entity,&snapshot.entity,sizeof(q->entity)));
        }
        snapshot=*q;
        a.clip=q->clip;a.root=q->root;a.token=42+starts;
        memcpy(a.origin,q->origin_bits,12);memcpy(a.angles,q->angles_bits,12);
        memcpy(a.current,entity->r.currentOrigin,12);memcpy(a.facing,entity->r.currentAngles,12);
        CHECK(a.origin[0]==4&&a.origin[1]==5&&a.origin[2]==6&&a.angles[1]==90);
        CHECK(a.current[0]==1&&a.current[1]==2&&a.current[2]==3);
        if(starts==1||starts==3){
            CHECK(stagedScript.present&&stagedScript.nodes[index].currentWeight>0);
            stagedScript.nodes[index].phase=.625f;
            stagedScript.nodes[index].oldPhase=.5f;
        }
        CHECK(NormalConstruct(&catalog,&stagedScript,&a));
        CHECK(stagedScript.flags[index].token==a.token&&stagedScript.record.clip==q->clip);
        CHECK(stagedScript.nodes[index].phase==(starts==3?.625f:0.f));
        if(starts==2)CHECK(!stagedScript.flags[2].token);
        ++starts;
    }else{
        CHECK(q->method==GSC_ENTITY_NORMAL_STOP&&!q->tree_index&&!q->definition_identity&&!q->argc&&!q->clip);
        if(q->entity.generation==1){
            CHECK(treeOwner(&seal.key,seal.topology,seal.revision,snapshot.definition_identity,3,now));
            CHECK(stagedScript.present==(stops==0));
        }else{
            CHECK(q->entity.generation==2&&!stagedScript.present);
            CHECK(!G_Cod1EntitySameAllocation(&snapshot.entity));
        }
        CHECK(NormalStop(&catalog,&stagedScript)&&!stagedScript.present);
        if(q->entity.generation==1)CHECK(!stagedScript.flags[1].token&&stagedScript.nodes[1].phase==.625f);
        ++stops;
    }
    CHECK(GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,0));
    denials+=4;
    return 1;
}
