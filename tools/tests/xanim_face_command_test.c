/* Original generic_human parents and clip notes drive the same FACE mutator
 * in both modes. Only GAME resource ownership and the outer callback are
 * supplied by this fixture. No original assets are redistributed. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "cod1_xanim_commands.h"
#include "cod1_xanim_clock.h"
#include "cod1_actor_flagged_knob14.h"
#include "cod1_actor_source_order14.h"
#include "cod1_actor_face_unmounted14_defs.h"
#include "../../src/game/cod1_gsc/gsc_fixture.h"

enum { C1GA_COUNT=2078, COD1_ACTOR_CAPACITY=1 };
typedef struct {unsigned actorIndex,generation;} cod1ActorLease_t;
typedef struct {
    c1afl14State_t flags[C1GA_COUNT];unsigned nameCount;
    uint64_t generation[C1GA_COUNT],pending[C1GA_COUNT],serial,ownerIdentity;
    int32_t pendingTick[C1GA_COUNT];
} C1GANotifyState;
typedef struct {unsigned ordinal;char text[64];} C1GANameEntry;
typedef struct {
    int used;cod1ActorLease_t lease;uint64_t revision;
    c1atl14Node_t *nodes;C1GANotifyState *notify;C1GANameEntry *names;
} C1GARecord;
static C1GARecord cod1GenericActors[1],legacy;
static c1agt14Definition_t cod1GenericDefinitions[C1GA_COUNT];
static c1agf14Topology_t cod1GenericTopology;
static GscAnimationCatalogEntry cod1GenericNames[C1GA_COUNT];
static uint64_t cod1EntityEpoch=1;
static struct {uint64_t revision;const c1anm14Metadata_t *byOrdinal[C1GA_COUNT];} cod1FaceResources;
static c1anm14Metadata_t clipData[5];
static unsigned targets[5];
static FILE *witness;
static int ActorOverlap(const void*a,size_t n,const void*b,size_t m){
    if(!a||!b||!n||!m)return 0;
    return (uintptr_t)a<=(uintptr_t)b?(uintptr_t)b-(uintptr_t)a<n:(uintptr_t)a-(uintptr_t)b<m;
}
static void G_Error(const char *msg){fprintf(stderr,"%s\n",msg);exit(1);}
#define Cod1ModelStringOverlap ActorOverlap
#define GSC_RUNTIME_CALLOC calloc
#define GSC_RUNTIME_FREE free
#define str_copy(out,n,text) snprintf((out),(n),"%s",(text))
#include "../../src/game/cod1_gsc/gsc_animation_catalog.inc"
#define R242ExactATRBytesEqual(a,b,n) (!memcmp(a,b,n))
#include "../../src/game/gsc_host/g_cod1_actor_notify_names.inc"
#include "../../src/game/gsc_host/g_cod1_actor_xanim.inc"
static struct { C1ActorXAnimCommand *command; } cod1GenericOperation;
static int ActorFaceReady(uint64_t epoch){return epoch==cod1EntityEpoch && cod1FaceResources.revision;}
#include "face-binding.inc"
#include "face-mutation.inc"

static void *Read(const char *file,size_t *length){
    FILE *f=fopen(file,"rb");long size;void *bytes;
    assert(f&&!fseek(f,0,SEEK_END));size=ftell(f);
    assert(size>0&&size<=C1AR14_CLIP_LIMIT&&!fseek(f,0,SEEK_SET));
    bytes=malloc((size_t)size);assert(bytes&&fread(bytes,1,(size_t)size,f)==(size_t)size);
    fclose(f);*length=(size_t)size;return bytes;
}
static void Assets(const char *atr,char **clips){
    size_t len;unsigned i,p,frontier;int first[C1GA_COUNT],next[C1GA_COUNT];
    unsigned order[C1GA_COUNT];char why[128];
    void *raw=Read(atr,&len);
    GscAnimationCatalog *catalog=gsc_animation_catalog_parse("generic_human",raw,len,why,sizeof(why));
    assert(catalog&&gsc_animation_catalog_count(catalog)==C1GA_COUNT-1);free(raw);
    for(i=1;i<C1GA_COUNT;i++){
        GscAnimationCatalogEntry *e=cod1GenericNames+i;
        assert(gsc_animation_catalog_entry(catalog,i-1,e)&&e->ordinal==i);
        cod1GenericDefinitions[i].parent=e->parent;
        cod1GenericDefinitions[i].flags=((e->flags&2)?8:0)|((e->flags&4)?1:0)|((e->flags&8)?2:0);
        cod1GenericDefinitions[e->parent].children++;
    }
    for(i=1;i<C1GA_COUNT;i++){
        unsigned mode=0;
        for(p=i;p;p=cod1GenericDefinitions[p].parent){
            unsigned value=cod1GenericNames[p].flags&12;
            if(value){assert(!mode);mode=value==4?1:2;}
        }
        if(cod1GenericDefinitions[i].flags&3)cod1GenericDefinitions[i].flags|=4;
        else if(cod1GenericDefinitions[i].children)cod1GenericDefinitions[i].flags|=mode;
    }
    assert(C1AGO14_Build(cod1GenericDefinitions,C1GA_COUNT,first,next,order,&frontier));
    assert(C1AGF14_Build(cod1GenericDefinitions,C1GA_COUNT,order,&cod1GenericTopology));
    gsc_animation_catalog_free(catalog);
    for(i=0;i<C1AFU14_NODES;i++){
        const c1afu14Definition_t *d=c1afu14Definitions+i;
        unsigned face; c1ar14Root_t *root=NULL;
        if(d->leaf<42)continue;
        face=d->leaf-42;targets[face]=d->ordinal;
        assert(!strcmp(cod1GenericNames[d->ordinal].name,C1AFU14_Name(d->leaf)));
        raw=Read(clips[face],&len);
        assert(C1AR14_Decode(raw,len,&root)&&C1ANM14_Build(root,clipData+face));
        free(raw);C1AR14_Free(root);cod1FaceResources.byOrdinal[d->ordinal]=clipData+face;
        printf("face %u notes=%u frequency=%.8g\n",d->ordinal,clipData[face].count,clipData[face].frequency);
    }
    cod1FaceResources.revision=7;
    if(witness){
        for(i=0;i<C1GA_COUNT;i++)
            fprintf(witness,"D %u %u %u %u\n",i,order[i],cod1GenericDefinitions[i].parent,cod1GenericDefinitions[i].flags);
        for(i=0;i<5;i++){
            fprintf(witness,"M %u %u",targets[i],clipData[i].count);
            for(p=0;p<clipData[i].count;p++)fprintf(witness," %.9g",clipData[i].notes[p].phase);
            fputc('\n',witness);
        }
    }
}
static void Init(C1GARecord *r){
    unsigned i;r->used=1;r->revision=1;r->lease.generation=2;
    r->nodes=calloc(C1GA_COUNT,sizeof(*r->nodes));r->notify=calloc(1,sizeof(*r->notify));
    r->names=calloc(C1GA_COUNT,sizeof(*r->names));assert(r->nodes&&r->notify&&r->names);
    for(i=0;i<C1GA_COUNT;i++){r->nodes[i].rate=1;r->notify->flags[i].cursor=-1;}
    r->nodes[0].currentWeight=r->nodes[0].goalWeight=1;r->notify->ownerIdentity=13;
}
static void Compare(void){
    const C1GARecord *r=cod1GenericActors;
    assert(!memcmp(r->nodes,legacy.nodes,C1GA_COUNT*sizeof(*r->nodes)));
    assert(!memcmp(r->notify,legacy.notify,sizeof(*r->notify)));
    assert(!memcmp(r->names,legacy.names,r->notify->nameCount*sizeof(*r->names)));
}
static GscActorAnimationRequest Request(unsigned target,int restart,float weight,float blend){
    GscActorAnimationRequest q={0};float numbers[3]={weight,blend,1.25f};
    q.runtime_identity=71;q.method=restart?GSC_ACTOR_ANIMATION_FLAGGED_RESTART:GSC_ACTOR_ANIMATION_FLAGGED_KNOB;
    q.animation[0].ordinal=target;q.animation[0].runtime_identity=q.runtime_identity;
    q.animation[0].flags=cod1GenericNames[target].flags;
    strcpy(q.animation[0].tree,"generic_human");strcpy(q.animation[0].name,cod1GenericNames[target].name);
    strcpy(q.notify,"animscript faceanim");memcpy(q.scalar_bits,numbers,sizeof(numbers));
    return q;
}
static void WriteClock(const c1atl14Node_t *n){
    uint32_t bits[6];memcpy(bits,n,sizeof(bits));
    fprintf(witness," %x %x %x %x %x %x %x %x",bits[0],bits[1],bits[2],bits[3],bits[4],bits[5],n->cycle,n->oldCycle);
}
static void WriteRows(const c1XAnimTree_t *tree){
    unsigned n;
    for(n=0;n<tree->count;n++){
        const c1XAnimRow_t *r=C1XAnimGet(tree,n);
        if(!r)continue;
        fprintf(witness,"R %x %x %x %x %x",n,r->flag.descendant,(unsigned)(uint16_t)r->flag.cursor,r->flag.token,r->flag.clientType);
        WriteClock(&r->server);WriteClock(&r->client);fputc('\n',witness);
    }
    fputs("END\n",witness);
}
/* Check the host's registration receipt separately from the ENGINE effect
 * below the native clamp. An absent target can still cancel a named sibling. */
static void TinyCommand(unsigned target,int restart,float weight,int allowed,int named){
    C1GARecord *r=cod1GenericActors;C1ActorXAnimCommand edit={0};
    GscActorAnimationRequest q=Request(target,restart,weight,.25f);
    uint64_t serial=r->notify->serial,revision=r->revision;
    const c1XAnimRow_t *before;unsigned oldToken;int accepted;
    C1ActorXAnim *owner=ActorXAnimAcquire(r);assert(owner);
    before=C1XAnimGet(&owner->tree,target);oldToken=before?before->flag.token:0;
    edit.source=edit.stage=r;edit.direct=edit.faceProvider=1;
    edit.owner=owner;
    assert(ActorFaceCommandCanStage(r,&q));
    cod1GenericOperation.command=&edit;accepted=ActorFaceMutate(r,&q);cod1GenericOperation.command=NULL;
    assert(accepted==allowed&&r->notify->serial==serial&&r->revision==revision);
    assert(ActorXAnimAcquire(r)==owner);
    before=C1XAnimGet(&owner->tree,target);assert((before?before->flag.token:0)==oldToken);
    if(accepted){
        assert(edit.named==named&&ActorFaceCommandCurrent(&edit));
        assert(ActorXAnimCommandPrivate(&edit,&edit.tx.changes[0].row.server,sizeof(c1atl14Node_t)));
        assert(ActorXAnimPublishCommand(&edit));
        assert(r->notify->serial==serial+(unsigned)named);
        if(named)assert(r->notify->generation[target]==r->notify->serial);
        else assert(!r->notify->generation[target]&&!ActorGenericName(r,target)[0]&&!C1XAnimGet(&owner->tree,target));
        if(witness){
            fprintf(witness,"K %u %u %.9g %.9g %.9g %d\n",target,target+1,weight,.25,1.25,restart);
            WriteRows(&owner->tree);
        }
    }
    C1XAnimDiscard(&edit.tx);
}
static void TinyWeights(int restart){
    C1GARecord *r=cod1GenericActors;
    ActorXAnimRetire(0);
    free(r->nodes);free(r->notify);free(r->names);memset(r,0,sizeof(*r));Init(r);
    if(witness)fputs("NEW\n",witness);
    TinyCommand(targets[0],restart,1,1,1);
    TinyCommand(targets[1],restart,.0005f,1,0);
    assert(!r->notify->flags[targets[0]].token&&!ActorGenericName(r,targets[0])[0]);
    TinyCommand(targets[0],restart,.0005f,1,1);
    assert(!r->nodes[targets[0]].goalWeight&&r->notify->flags[targets[0]].token==targets[0]+1);
    r->notify->serial=UINT64_MAX;
    TinyCommand(targets[0],restart,.0005f,0,0);
    TinyCommand(targets[1],restart,.0005f,1,0);
    TinyCommand(targets[0],restart,0,0,0);
    TinyCommand(targets[1],restart,0,0,0);
}
static void Apply(unsigned face,int restart,float weight,float blend,int cancel){
    C1GARecord *r=cod1GenericActors;
    GscActorAnimationRequest q=Request(targets[face],restart,weight,blend);
    C1ActorXAnimCommand edit={0};uint64_t revision=r->revision;
    edit.source=edit.stage=r;edit.direct=edit.faceProvider=1;
    edit.owner=ActorXAnimAcquire(r);assert(edit.owner);
    assert(ActorFaceCommandCanStage(r,&q));cod1GenericOperation.command=&edit;
    assert(ActorFaceMutate(r,&q));cod1GenericOperation.command=NULL;
    /* An external current callback observes the old receipt and old rows.
     * A reload at that point revokes the private command. */
    Compare();assert(r->revision==revision&&ActorFaceCommandCurrent(&edit));
    if(cancel){
        cod1FaceResources.revision++;assert(!ActorFaceCommandCurrent(&edit));
    }else{
        assert(ActorFaceMutate(&legacy,&q));
        assert(ActorXAnimPublishCommand(&edit));
        if(witness){
            fprintf(witness,"K %u %u %.9g %.9g %.9g %d\n",targets[face],targets[face]+1,weight,blend,1.25,restart);
            WriteRows(&edit.owner->tree);
        }
    }
    C1XAnimDiscard(&edit.tx);Compare();
}
/* An already bound tree can be staged without acquiring or importing it.
 * The owner retains both revisions until the caller explicitly publishes. */
static void BoundTree(void){
    C1GARecord *r=cod1GenericActors;
    C1ActorXAnim *owner=ActorXAnimAcquire(r),other;
    C1ActorXAnimCommand edit={0};
    GscActorAnimationRequest q=Request(targets[3],1,1,.1f);
    float rate=1;
    uint64_t treeRevision,recordRevision,serial;
    const c1XAnimRow_t *row;
    assert(owner&&targets[3]==1616);
    other=*owner;
    treeRevision=owner->tree.revision;recordRevision=r->revision;serial=r->notify->serial;
    memcpy(q.scalar_bits+2,&rate,sizeof(rate));
    edit.stage=r;edit.source=r;edit.faceProvider=edit.direct=1;
    cod1NativeAnimEnabled=0;
    assert(!ActorXAnimAcquire(r));
    edit.owner=&other;assert(!ActorFaceStageOwned(&edit,&q));
    edit.owner=owner;
    ++owner->lease.generation;
    assert(!ActorFaceStageOwned(&edit,&q));
    --owner->lease.generation;
    ++owner->identity;
    assert(!ActorFaceStageOwned(&edit,&q));
    --owner->identity;
    q.notify[0]=0;
    assert(!ActorFaceStageOwned(&edit,&q));
    strcpy(q.notify,"animscript faceanim");
    assert(!edit.tx.tree&&ActorFaceStageOwned(&edit,&q));
    assert(!ActorFaceStageOwned(&edit,&q));
    row=C1XAnimRead(&edit.tx,targets[3]);
    assert(row&&row->flag.token==targets[3]+1&&row->registrationGeneration==serial+1);
    assert(edit.named&&!strcmp(edit.name,q.notify)&&ActorFaceCommandCurrent(&edit));
    ++cod1FaceResources.revision;
    assert(!ActorFaceCommandCurrent(&edit));
    C1XAnimDiscard(&edit.tx);
    assert(owner->tree.revision==treeRevision&&r->revision==recordRevision&&r->notify->serial==serial);
    cod1NativeAnimEnabled=1;
    Compare();
    puts("bound face tree: restart staged, stale resource discarded, 5 refusals");
}
/* Start from a fresh sparse instance, with no imported compatibility rows.
 * Stop at the first event packet. VM callbacks belong to the caller. */
static void BoundClock(unsigned face,unsigned expectedTick){
    C1GARecord *r=cod1GenericActors;
    C1ActorXAnim *owner=cod1ActorXAnim;
    C1ActorXAnimCommand edit={0};
    GscActorAnimationRequest q=Request(targets[face],1,1,.1f);
    c1agc14Step_t packet;
    unsigned n=q.animation[0].ordinal,tick;
    const c1anm14Metadata_t *m=cod1FaceResources.byOrdinal[n];
    float frequency[C1GA_COUNT]={0},rate=1;
    assert(m&&m->count==1&&!strcmp(m->payload[0],"end"));
    frequency[n]=m->frequency;
    memcpy(q.scalar_bits+2,&rate,sizeof(rate));
    ActorXAnimRetire(0);
    free(r->nodes);free(r->notify);free(r->names);memset(r,0,sizeof(*r));Init(r);
    cod1NativeAnimEnabled=0;
    assert(C1XAnimInit(&owner->tree,cod1GenericDefinitions,&cod1GenericTopology));
    owner->lease=r->lease;owner->identity=r->notify->ownerIdentity;
    edit.owner=owner;edit.source=edit.stage=r;edit.faceProvider=edit.direct=1;
    cod1GenericOperation.command=&edit;
    assert(ActorFaceMutate(r,&q)&&ActorFaceCommandCurrent(&edit));
    cod1GenericOperation.command=NULL;
    assert(edit.named&&!strcmp(edit.name,q.notify));
    {
        uint64_t revision=r->revision,serial=r->notify->serial;
        const c1XAnimRow_t *row;
        assert(C1XAnimApply(&edit.tx));
        assert(r->revision==revision&&r->notify->serial==serial);
        assert(ActorXAnimPublishRows(&edit));
        row=C1XAnimGet(&owner->tree,n);
        assert(row&&row->registrationGeneration==serial+1&&row->flag.token==n+1);
        assert(r->revision==revision+1&&r->notify->serial==serial+1);
        assert(r->notify->generation[n]==row->registrationGeneration);
        assert(!memcmp(&row->server,r->nodes+n,sizeof(row->server)));
        assert(!memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag)));
        assert(ActorXAnimCommandNamesCurrent(r)&&!strcmp(ActorGenericName(r,n),q.notify));
        C1XAnimDiscard(&edit.tx);
    }
    for(tick=1;tick<=expectedTick;++tick){
        c1XAnimTxn_t tx={0};
        assert(C1XAnimStart(&tx,&owner->tree)&&C1XAnimBegin(&tx,.05f));
        assert(C1XAnimApply(&tx));C1XAnimDiscard(&tx);
        assert(C1XAnimStart(&tx,&owner->tree));
        assert(C1XAnimStep(&tx,cod1FaceResources.byOrdinal,frequency,.05f,1,1,&packet));
        assert(C1XAnimApply(&tx));C1XAnimDiscard(&tx);
        if(packet.count)break;
        assert(!packet.resume);
    }
    assert(tick==expectedTick&&packet.count==1&&packet.event[0].node==n&&packet.event[0].notify==n+1);
    assert(packet.event[0].leaf==n&&packet.event[0].payload==m->notes[0].token);
    printf("bound clock: first end tick=%u ordinal=%u token=%u\n",tick,n,packet.event[0].notify);
}
int main(int argc,char **argv){
    unsigned i;C1GARecord *r=cod1GenericActors;
    assert(argc==7||argc==8);if(argc==8){witness=fopen(argv[7],"w");assert(witness);}
    Assets(argv[1],argv+2);Init(r);Init(&legacy);cod1NativeAnimEnabled=1;
    for(i=0;i<5;i++){
        unsigned node=targets[i],parent=cod1GenericDefinitions[node].parent;
        GscActorAnimationRequest q=Request(node,0,1,0);
        Apply(i,1,1,0,0);
        /* Seed a real mid-cycle or completed phase in both controls before
         * asking the ordinary and forced restarts to choose a new cursor. */
        r->nodes[node].phase=legacy.nodes[node].phase=i%2?.5f:1.f;
        r->nodes[node].oldPhase=legacy.nodes[node].oldPhase=.25f;
        r->nodes[node].cycle=legacy.nodes[node].cycle=2;
        r->nodes[node].oldCycle=legacy.nodes[node].oldCycle=1;
        if(witness)fprintf(witness,"P %u %.9g\n",node,r->nodes[node].phase);
        r->revision++;assert(ActorXAnimAcquire(r));
        Apply(i,0,.75f,.24f,0);Apply(i,1,1,.14f,0);
        Apply((i+1)%5,1,.6f,.2f,1);
        cod1GenericDefinitions[parent].flags|=4;
        assert(!ActorFaceCommandCanStage(r,&q));
        cod1GenericDefinitions[parent].flags&=~4u;
    }
    assert(r->notify->serial==15);
    BoundTree();
    printf("stock face leaves: 15 committed commands, 5 discarded resource revisions, 5 sync admission boundaries\n");
    TinyWeights(0);TinyWeights(1);
    puts("tiny positive: 8 accepted calls; 2 receipt-overflow refusals and 4 exact-zero refusals");
    /* 149 and 125 intervals at 30 Hz, sampled on the 20 Hz server. */
    BoundClock(2,100);
    BoundClock(3,84);
    ActorXAnimRetire(0);
    if(witness)assert(!fclose(witness));
    free(r->nodes);free(r->notify);free(r->names);free(legacy.nodes);free(legacy.notify);free(legacy.names);
    return 0;
}
