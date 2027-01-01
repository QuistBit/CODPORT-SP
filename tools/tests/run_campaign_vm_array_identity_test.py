"""Exercise campaign VM array validation and identity compaction on Win32."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import stage


TEST = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
static int rootPasses;
#include "gsc_fixture.c"
#include "eager.inc"
void G_Printf(const char*fmt,...) {(void)fmt;}

enum { N=128 };
static GscRuntime v;
static GscProgram program;
static StateField states[N];
static ResultsTask result;
static ArrayEntry saved[2*N];

static void reference(Value *p,unsigned id){
    p->kind=V_ARRAY;p->array=id;p->object_token=v.array_token;
}
static void reset(void){
    int i;
    rootPasses=0;
    memset(&v,0,sizeof(v));memset(states,0,sizeof(states));memset(&result,0,sizeof(result));
    v.program=&program;
    v.arrays_enabled=v.r238_array_value_cow_enabled=v.game_array_enabled=1;v.array_token=17;
    v.state_fields=states;v.state_field_capacity=N;
    v.array_count=N;v.array_entry_count=2*N;
    for(i=0;i<N;i++){
        v.arrays[i].count=2;v.arrays[i].numeric_count=2;
        v.array_entries[i].owner=v.array_entries[i+N].owner=i+1;
        v.array_entries[i].key.kind=v.array_entries[i+N].key.kind=V_NUMBER;
        v.array_entries[i+N].key.number=1;
        reference(&v.array_entries[i].value,i+1);
        v.array_entries[i+N].value.kind=V_NUMBER;v.array_entries[i+N].value.number=(float)(i+1);
    }
    array_index_rebuild55(&v);
}
/* Reuse one dirty private stage. Compare existing, duplicate, appended and
 * cloned stores, then alternate with full-stage array and two-key paths. */
static void check_single_store(void){
    static R238ArrayStage stage;
    static Expr root;
    int mode,i,index,entries,ok;
    memset(&stage,0x55,sizeof(stage));
    for(mode=0;mode<12;mode++){
        ArrayLvalue path={0};Value value={0};Task*t;
        reset();program.expr=&root;root.kind=E_VAR;strcpy(root.name,"game");
        v.r329_cow_scratch=&stage;v.r329_cow_scratch_bytes=sizeof(stage);
        v.task_count=1;t=v.tasks;t->status=TASK_READY;t->depth=1;
        reference(&v.game_array_root,N);path.base=v.game_array_root;path.count=1;
        path.keys[0].kind=V_NUMBER;path.keys[0].number=1;
        value.kind=V_NUMBER;value.number=901;
        for(i=0;i<N;i++){v.array_entries[i].value.kind=V_NUMBER;v.array_entries[i].value.number=42;}
        if(mode==1){
            path.keys[0].kind=V_STRING;strcpy(path.keys[0].string,"rounds");
            v.array_entries[N-1].key=v.array_entries[2*N-1].key=path.keys[0];
            v.arrays[N-1].numeric_count=0;
        }
        if(mode==2||mode==9)path.keys[0].number=2;
        if(mode==3)path.keys[0].number=5;
        if(mode==4||mode==5||mode==6){
            states[0].used=1;reference(&states[0].value,N);
            if(mode!=4)reference(&v.array_entries[N-1].value,mode==5?N-1:N);
        }
        if(mode==7)reference(&value,N-1);
        if(mode==8){
            path.count=2;path.keys[1]=path.keys[0];path.keys[0].number=0;
            reference(&v.array_entries[N-1].value,N-1);
        }
        if(mode==9||mode==10)while(v.array_entry_count<GSC_ARRAY_ENTRY_CAPACITY)
            v.array_entries[v.array_entry_count++].owner=1;
        if(mode==11)v.r329_cow_scratch_bytes--;
        array_index_rebuild55(&v);entries=v.array_entry_count;
        memcpy(saved,v.array_entries,sizeof(saved));
        ok=array_lvalue_commit(&v,t,t->frames,&path,&value,0,1);
        assert(!v.state_scratch&&!v.state_scratch_bytes);
        if(mode==3||mode==6||mode==9||mode==11){
            const char *why=mode==3?"sparse numeric":mode==6?"cycle refused":
                            mode==9?"entry capacity":"scratch ownership";
            assert(!ok&&strstr(v.error,why)&&v.game_array_root.array==N);
            assert(v.array_count==N&&v.array_entry_count==entries);
            assert(!memcmp(saved,v.array_entries,sizeof(saved)));
        }else{
            unsigned owner=v.game_array_root.array;
            assert(ok&&!v.error[0]);
            if(mode==4||mode==5){
                int extra=mode==5?2:1;
                assert(owner==N+1&&v.array_count==N+extra&&states[0].value.array==N);
                assert(v.array_entry_count==entries+2*extra&&!memcmp(saved,v.array_entries,sizeof(saved)));
                if(mode==5)assert(v.array_entries[entries].value.array==N+2);
            }else{
                assert(owner==N&&v.array_count==N&&v.array_entry_count==entries+(mode==2));
                if(mode==2)assert(v.arrays[N-1].count==3&&v.arrays[N-1].numeric_count==3);
                if(mode==1)assert(v.array_entries[2*N-1].value.number==N);
            }
            if(mode==8)owner=N-1;
            index=array_entry_find(&v,owner,path.keys+path.count-1);
            assert(index>=0&&index==array_entry_find_reference55(&v,owner,path.keys+path.count-1));
            if(mode==1)assert(index==N-1);
            assert(!memcmp(&v.array_entries[index].value,&value,sizeof(value)));
        }
    }
}
typedef struct { Frame *frame; int next; } LocalWalk;
static int compare_classic_slot(GscRuntime*r,uint32_t*id,const uint64_t*token,void*context){
    LocalWalk *w=context;Frame*f=w->frame;Value*cell;
    while(w->next<f->local_count&&f->classic->locals[w->next].value.kind!=V_ARRAY)w->next++;
    assert(r==&v&&w->next<f->local_count);
    cell=&f->classic->locals[w->next++].value;
    assert(id==&cell->array&&token==&cell->object_token);
    return 1;
}
static void compare_classic_roots(Task*t){
    Frame*f=t->frames;LocalWalk walk={f,0};
    assert(array_task_handles(&v,t,compare_classic_slot,&walk));
    while(walk.next<f->local_count)assert(f->classic->locals[walk.next++].value.kind!=V_ARRAY);
}
static void check_classic_roots(void){
    int i;Task*t;Frame*f;Value scalar={0},array={0};uint32_t random=7,known=0;
    reset();v.task_count=1;t=v.tasks;t->depth=1;t->status=TASK_SLEEP;f=t->frames;
    f->classic=GSC_RUNTIME_CALLOC(1,sizeof(*f->classic));assert(f->classic);
    f->local_count=MAX_LOCALS;scalar.kind=V_NUMBER;
    /* Unindexed slots fall back to reading their actual cells. */
    for(i=0;i<MAX_LOCALS;i++)reference(&f->classic->locals[i].value,1+i);
    assert(!f->classic_nonarrays);compare_classic_roots(t);
    for(i=0;i<4096;i++){
        int slot,write;uint32_t bit;
        random=random*1664525u+1013904223u;
        slot=(int)((random>>16)%MAX_LOCALS);write=(random>>31)!=0;bit=(uint32_t)1<<slot;
        reference(&array,1+random%N);
        assert(frame_local_store(&v,f,slot,write?&array:&scalar,1));
        known=write?(known&~bit):(known|bit);
        assert(f->classic_nonarrays==known);compare_classic_roots(t);
    }
    for(i=0;i<MAX_LOCALS;i++)assert(frame_local_store(&v,f,i,&scalar,1));
    assert(f->classic_nonarrays==UINT32_MAX);compare_classic_roots(t);
    /* A waiting task can be written by a different executing task. */
    t->status=TASK_EVENT;t->event_scope=EVENT_LEVEL;strcpy(t->event,"arrived");
    t->event_count=1;t->event_slots[0]=MAX_LOCALS-1;reference(&array,N);
    assert(payload_deliver(&v,NULL,"arrived",&array,1,1)==1&&t->status==TASK_READY);
    assert(f->classic_nonarrays==(UINT32_MAX>>1));compare_classic_roots(t);
    Value *live=&f->classic->locals[MAX_LOCALS-1].value;
    assert(live->array==N);live->object_token++;
    assert(!array_collect_safe_point(&v)&&strstr(v.error,"root invalid"));
    assert(v.array_count==N&&live->array==N);v.error[0]=0;live->object_token--;
    assert(array_collect_safe_point(&v)&&v.array_count==1&&live->array==1);
    compare_classic_roots(t);
    t->status=TASK_EVENT;
    assert(payload_deliver(&v,NULL,"arrived",NULL,0,1)==1);
    assert(live->kind==V_UNDEFINED&&f->classic_nonarrays==UINT32_MAX);
    compare_classic_roots(t);frame_release(f);
    assert(!f->classic&&!f->local_count&&!f->classic_nonarrays);
}
/* Compare all initialized directory bytes against an independent rebuild.
 * Discarded slots retain poison until the first relevant append. */
static void check_collection_extension(void){
    Value empty={0};ArrayEntry edge={0};
    int i,old;
    reset();
    for(i=0;i<N;i++){states[i].used=1;reference(&states[i].value,i+1);}
    memset(v.array_lookup_head+N,0xf3,sizeof(v.array_lookup_head)-N*sizeof(uint16_t));
    memset(v.array_lookup_tail+N,0xff,sizeof(v.array_lookup_tail)-N*sizeof(uint16_t));
    assert(array_collect_safe_point(&v)&&v.array_lookup_owners==N);
    edge.key.kind=V_NUMBER;edge.value.kind=V_NUMBER;
    for(i=1;i<=3;i++){
        assert(array_new(&v,1,&empty)&&empty.array==N+i);
        assert(array_entry_find(&v,empty.array,&edge.key)==-1);
        assert(v.array_lookup_owners==N&&v.array_lookup_tail[N+i-1]==0xffff);
    }
    old=v.array_entry_count;
    edge.owner=N+3;array_entry_append55(&v,&edge);
    assert(v.array_lookup_owners==N+3&&v.array_lookup_tail[N+3]==0xffff);
    assert(!v.array_lookup_head[N]&&!v.array_lookup_tail[N]);
    assert(!v.array_lookup_head[N+1]&&!v.array_lookup_tail[N+1]);
    assert(array_entry_find(&v,N+3,&edge.key)==old);
    edge.owner=N+1;array_entry_append55(&v,&edge);
    edge.owner=N+3;array_entry_append55(&v,&edge);
    assert(array_entry_find(&v,N+3,&edge.key)==old);
    assert(array_entry_find(&v,N+1,&edge.key)==old+1);
    assert(array_entry_find(&v,N+2,&edge.key)==-1);
    assert(v.array_lookup_next[old]==old+3);
    /* A sparse remap must rebuild the index, including discarded owners. */
    assert(array_collect_safe_point(&v)&&v.array_count==N&&v.array_entry_count==old);
    assert(v.array_lookup_owners==GSC_ARRAY_CONTAINER_STORAGE);
    assert(!v.array_lookup_head[N]&&!v.array_lookup_tail[N+2]);
    for(i=0;i<2;++i){
        v.array_lookup_owners=i?-1:GSC_ARRAY_CONTAINER_STORAGE+1;
        edge.owner=1;
        assert(array_entry_find(&v,1,&edge.key)==0);
        array_entry_append55(&v,&edge);
        assert(v.array_lookup_owners==GSC_ARRAY_CONTAINER_STORAGE);
        assert(array_entry_find(&v,1,&edge.key)==0);
    }
    puts("PASS ignored suffix, growth with holes, duplicate keys and rebuild");
}
static void check_collection_directory(void){
    static uint16_t heads[GSC_ARRAY_CONTAINER_STORAGE],tails[GSC_ARRAY_CONTAINER_STORAGE];
    static uint16_t links[GSC_ARRAY_ENTRY_CAPACITY];
    unsigned state=2003;
    int k,i;
    check_collection_extension();
    for(k=0;k<32;k++){
        reset();
        for(i=0;i<N;i++){states[i].used=1;reference(&states[i].value,i+1);}
        v.array_entry_count=k==0?0:k==1?1:k==2?GSC_ARRAY_ENTRY_CAPACITY:2*N;
        for(i=0;i<v.array_entry_count;i++){
            ArrayEntry*e=v.array_entries+i;
            state=state*1664525u+1013904223u;
            e->owner=k==2?1:(int)(state%N)+1;
            if(state&2)reference(&e->value,1+(state>>8)%N);
            else e->value.kind=V_UNDEFINED;
        }
        memset(v.array_lookup_next,0x93,sizeof(links));
        array_index_rebuild55(&v);
        memcpy(heads,v.array_lookup_head,sizeof(heads));
        memcpy(tails,v.array_lookup_tail,sizeof(tails));
        memcpy(links,v.array_lookup_next,sizeof(links));
        memset(v.array_lookup_head,0x5d,sizeof(heads));
        memset(v.array_lookup_tail,0xfa,sizeof(tails));
        memset(v.array_lookup_next,0x93,sizeof(links));
        v.array_lookup_entries=(k&1)?v.array_entry_count:-1;
        if(v.array_entry_count){
            Value *last=&v.array_entries[v.array_entry_count-1].value;
            Value saved=*last;
            int entries=v.array_lookup_entries,prefix=v.array_lookup_owners;
            reference(last,N);
            last->object_token++;
            assert(!array_collect_safe_point(&v)&&strstr(v.error,"root invalid"));
            assert(v.array_lookup_entries==entries&&v.array_lookup_owners==prefix);
            for(i=0;i<GSC_ARRAY_CONTAINER_STORAGE;i++){
                assert(v.array_lookup_head[i]==0x5d5d&&v.array_lookup_tail[i]==0xfafa);
            }
            for(i=0;i<GSC_ARRAY_ENTRY_CAPACITY;i++)assert(v.array_lookup_next[i]==0x9393);
            *last=saved;v.error[0]=0;
        }
        assert(array_collect_safe_point(&v)&&v.array_count==N);
        assert(v.array_lookup_entries==v.array_entry_count);
        assert(v.array_lookup_owners==N);
        assert(!memcmp(heads,v.array_lookup_head,N*sizeof(*heads)));
        assert(!memcmp(tails,v.array_lookup_tail,N*sizeof(*tails)));
        for(i=N;i<GSC_ARRAY_CONTAINER_STORAGE;i++){
            assert(v.array_lookup_head[i]==0x5d5d&&v.array_lookup_tail[i]==0xfafa);
        }
        assert(!memcmp(links,v.array_lookup_next,sizeof(links)));
    }
}
/* Alternate a full extended arena, a small reverse chain, an empty
 * edge set and a sparse graph with a hole before the retained ID. The
 * runner poisons the three scratch arrays before every collection. */
static void check_collection_capacity(void){
    static StateField seeds[GSC_ARRAY_CONTAINER_CAPACITY];
    for(int pass=0;pass<8;pass++){
        int kind=pass%4,roots=kind==0?GSC_ARRAY_CONTAINER_CAPACITY:kind==2?N:1;
        int n=kind==0?GSC_ARRAY_CONTAINER_STORAGE:kind==1?230:N;
        int entries=kind==0?GSC_ARRAY_ENTRY_CAPACITY:kind==2?0:n;
        reset();
        v.expand_map_tasks=v.lifetime_enabled=v.r237_frame_buckets_enabled=v.r243_thread_start_enabled=1;
        memset(v.arrays,0,sizeof(v.arrays));memset(v.array_entries,0,sizeof(v.array_entries));
        memset(seeds,0,sizeof(seeds));
        v.state_fields=seeds;v.state_field_capacity=roots;
        v.array_count=n;v.array_entry_count=entries;
        for(int i=0;i<roots;i++){
            seeds[i].used=1;reference(&seeds[i].value,kind==1||kind==3?n:i+1);
        }
        for(int i=0;i<entries;i++){
            ArrayEntry *a=v.array_entries+i;
            a->owner=i+1;a->key.kind=V_NUMBER;
            v.arrays[i].count=1;v.arrays[i].numeric_count=1;
            reference(&a->value,kind==0?i+1+roots:kind==1?(i?i:n):i+1);
        }
        memset(v.array_lookup_head,0xa7,sizeof(v.array_lookup_head));
        memset(v.array_lookup_tail,0x93,sizeof(v.array_lookup_tail));
        memset(v.array_lookup_next,0x6d,sizeof(v.array_lookup_next));
        if(kind!=2){
            Value *edge=&v.array_entries[entries-1].value;
            edge->object_token++;
            assert(!array_collect_safe_point(&v)&&strstr(v.error,"root invalid"));
            assert(v.array_lookup_head[0]==0xa7a7&&v.array_lookup_tail[n-1]==0x9393);
            edge->object_token--;v.error[0]=0;
        }
        assert(array_collect_safe_point(&v));
        if(kind==3){
            assert(v.array_count==1&&v.array_entry_count==1&&seeds[0].value.array==1);
            assert(v.array_entries[0].owner==1&&v.array_entries[0].value.array==1);
            n=entries=1;
        }else assert(v.array_count==n&&v.array_entry_count==entries);
        assert(v.array_lookup_entries==entries);
        assert(v.array_lookup_owners==(kind==3?GSC_ARRAY_CONTAINER_STORAGE:n));
        for(int i=0;i<GSC_ARRAY_CONTAINER_STORAGE;i++){
            const int expected=i<entries?i+1:0;
            if(i<v.array_lookup_owners)assert(v.array_lookup_head[i]==expected&&v.array_lookup_tail[i]==expected);
            else assert(v.array_lookup_head[i]==0xa7a7&&v.array_lookup_tail[i]==0x9393);
        }
        for(int i=0;i<entries;i++)assert(!v.array_lookup_next[i]);
        for(int i=entries;i<GSC_ARRAY_ENTRY_CAPACITY;i++)assert(v.array_lookup_next[i]==0x6d6d);
    }
    puts("PASS extended directory, reverse and sparse remap with dirty scratch");
}
static void check_identity(void){
    int i;
    check_single_store();check_classic_roots();check_collection_directory();check_collection_capacity();
    reset();
    reference(&v.game_array_root,1);
    for(i=0;i<N;i++)reference(&v.array_entries[i].value,1+(i+1)%N);
    memcpy(saved,v.array_entries,sizeof(saved));
    v.array_lookup_entries=0;v.array_lookup_head[0]=0;
    assert(array_collect_safe_point(&v));
    assert(rootPasses==1&&v.array_count==N&&v.array_entry_count==2*N);
    assert(v.array_lookup_entries==2*N&&v.array_lookup_head[0]==1);
    assert(!memcmp(saved,v.array_entries,sizeof(saved)));
    assert(array_collect_safe_point(&v)&&rootPasses==2);
}
static void check_tail(void){
    int i;
    reset();
    for(i=0;i<5;i++){states[i].used=1;reference(&states[i].value,i+1);}
    assert(array_collect_safe_point(&v));
    assert(rootPasses==1&&v.array_count==5&&v.array_entry_count==10);
    for(i=0;i<5;i++){
        assert(states[i].value.array==(unsigned)i+1);
        assert(v.array_entries[i].value.array==(unsigned)i+1);
        assert(v.array_entries[5+i].value.number==i+1);
        assert(v.array_lookup_head[i]==i+1&&v.array_lookup_tail[i]==i+6);
    }
    assert(!v.array_entries[10].owner&&!v.arrays[5].count);
    reset();assert(array_collect_safe_point(&v)&&rootPasses==1);
    assert(!v.array_count&&!v.array_entry_count&&!v.array_lookup_entries);
}
static void check_move(void){
    Task*t;
    reset();t=v.tasks;
    v.task_count=1;t->status=TASK_SLEEP;t->depth=1;t->results=&result;
    states[0].used=1;reference(&states[0].value,4);
    reference(&v.game_array_root,4);
    reference(&t->frames[0].self,9);
    result.active[0]=1;reference(&result.pending[0].args[0],N);
    reference(&v.array_entries[3].value,9);
    assert(array_collect_safe_point(&v));
    assert(rootPasses==1&&v.array_count==3&&v.array_entry_count==6);
    assert(v.game_array_root.array==1&&states[0].value.array==1);
    assert(t->frames[0].self.array==2&&result.pending[0].args[0].array==3);
    assert(v.array_entries[0].owner==1&&v.array_entries[0].value.array==2);
    assert(v.array_entries[5].owner==3&&v.array_entries[5].value.number==N);
}
static void check_invalid(void){
    int i;
    for(i=0;i<4;i++){
        reset();
        if(i!=3)reference(&v.game_array_root,1);
        if(i==0)v.game_array_root.object_token++;
        if(i==1)v.array_entries[0].value.object_token++;
        if(i>=2)v.array_entries[N-1].owner=N+1;
        memcpy(saved,v.array_entries,sizeof(saved));
        assert(!array_collect_safe_point(&v)&&v.error[0]);
        assert(strstr(v.error,i==3?"entry owner invalid":"root invalid"));
        assert(rootPasses==1&&v.array_count==N&&v.array_entry_count==2*N);
        assert(!memcmp(saved,v.array_entries,sizeof(saved)));
    }
    reset();v.task_count=1;v.tasks[0].host_entry_pins=1;
    assert(array_collect_safe_point(&v)&&!rootPasses&&v.array_count==N);
}
/* Scan each frame as the only active statement. Inactive stale cells must
 * remain invisible; activation must refuse them without a partial remap. */
static void check_pending(void){
    int i,other,counts[GSC_ARRAY_CONTAINER_STORAGE],expected[GSC_ARRAY_CONTAINER_STORAGE];
    for(i=0;i<MAX_FRAMES;i++){
        Task*t;ResultsPending*p,*stale;
        reset();v.array_entry_count=0;memset(v.arrays,0,sizeof(v.arrays));array_index_rebuild55(&v);
        v.task_count=1;t=v.tasks;t->status=TASK_SLEEP;t->depth=MAX_FRAMES;t->results=&result;
        other=(i+1)%MAX_FRAMES;result.active[i]=1;
        p=result.pending+i;stale=result.pending+other;
        reference(&stale->receiver,N);stale->receiver.object_token++;
        reference(&p->args[MAX_PARAMS-1],N);reference(&p->value,N);
        reference(&p->current,3);reference(&p->path.base,3);
        p->ancestors[47].kind=V_ARRAY;p->ancestors[47].array=5;
        p->ancestors[47].object_token=v.array_token;
        assert(r238_cow_references(&v,&p->path,counts,1));
        assert(r238_cow_references_reference(&v,&p->path,expected,1));
        assert(!memcmp(counts,expected,sizeof(counts)));
        assert(counts[N-1]==2&&!counts[2]&&!counts[4]);
        assert(r238_cow_references(&v,NULL,counts,1)&&counts[2]==2&&counts[4]==1);
        assert(array_collect_safe_point(&v)&&v.array_count==3);
        assert(p->current.array==1&&p->path.base.array==1&&p->ancestors[47].array==2);
        assert(p->args[MAX_PARAMS-1].array==3&&p->value.array==3&&stale->receiver.array==N);
        result.active[other]=1;stale->receiver.array=1;
        assert(!r238_cow_references(&v,NULL,counts,1)&&strstr(v.error,"live graph invalid"));
        v.error[0]=0;v.array_count=N;
        assert(!array_collect_safe_point(&v)&&strstr(v.error,"root invalid"));
        assert(v.array_count==N&&p->value.array==3&&stale->receiver.array==1);
    }
}
/* The last available slot and the first excess root must yield the
 * same full remap. A stale excess token still aborts before any writes. */
static void check_root_log(void){
    static StateField many[ARRAY_ROOT_LOG_CAPACITY+1];
    int n,mode;
    for(mode=0;mode<3;mode++){
        reset();v.state_fields=many;
        v.state_field_capacity=ARRAY_ROOT_LOG_CAPACITY+(mode!=0);
        for(n=0;n<v.state_field_capacity;n++){
            many[n].used=1;reference(&many[n].value,(n&1)?N:5);
        }
        if(mode==2){
            many[n-1].value.object_token++;
            assert(!array_collect_safe_point(&v)&&strstr(v.error,"root invalid"));
            assert(rootPasses==1&&v.array_count==N&&v.array_entry_count==2*N);
            for(n=0;n<v.state_field_capacity;n++)assert(many[n].value.array==((n&1)?N:5));
        }else{
            assert(array_collect_safe_point(&v));
            assert(rootPasses==mode+1&&v.array_count==2&&v.array_entry_count==4);
            for(n=0;n<v.state_field_capacity;n++)assert(many[n].value.array==1u+(n&1));
            assert(v.array_entries[0].value.array==1&&v.array_entries[1].value.array==2);
            assert(v.array_entries[2].value.number==5&&v.array_entries[3].value.number==N);
        }
    }
}
/* Interleaved owners, live prefix with remapped edges, deleted slots,
 * duplicate references and a fully cleared suffix on every pass. */
static void check_interleaved(void){
    int n,k,live,used,map[N+1];
    static ArrayEntry expected[2*N];
    for(k=2;k<=N;k++){
        reset();memset(expected,0,sizeof(expected));live=used=0;
        for(n=1;n<=N;n++){
            map[n]=(n%k)?++live:0;
            if(map[n]){states[n-1].used=1;reference(&states[n-1].value,n);}
        }
        for(n=1;n<=N;n++)if(map[n]){
            int target=(n*31+17)%N+1;
            if(!map[target])target=1;
            reference(&v.array_entries[n-1].value,target);
        }
        for(n=0;n<2*N;n++){
            ArrayEntry entry=v.array_entries[n];
            if(!(entry.owner=map[entry.owner]))continue;
            if(entry.value.kind==V_ARRAY)entry.value.array=(unsigned)map[entry.value.array];
            expected[used++]=entry;
        }
        assert(array_collect_safe_point(&v)&&v.array_count==live&&v.array_entry_count==used);
        assert(!memcmp(expected,v.array_entries,sizeof(expected)));
        for(n=1;n<=N;n++)if(map[n]){
            assert(states[n-1].value.array==(unsigned)map[n]);
            assert(v.array_lookup_head[map[n]-1]==map[n]);
            assert(v.array_lookup_tail[map[n]-1]==map[n]+live);
        }
    }
}
/* The only omitted task is a completed wait with no array anywhere.
 * Compare its ordered root log and COW counts with a forced full walk. */
static Task *wait_owner(int status){
    Task*t;
    reset();v.task_count=1;t=v.tasks;v.lifetime_tasks[0]=t;
    v.expand_map_tasks=v.lifetime_enabled=v.r237_frame_buckets_enabled=v.r243_thread_start_enabled=1;
    v.native_readonly_scan=v.map_actor_animations_enabled=1;
    t->serial=1;t->results=&result;t->depth=MAX_FRAMES;t->status=status;
    return t;
}
static void suspend_owner(Task *t,int empty){
    v.executing_task=t;array_task_suspend(&v,t);v.executing_task=NULL;
    assert(t->wait_without_arrays==(empty?t->status:0));
}
static void wait_compare(Task *t,int roots){
    ArrayCollection a={0},b={0};
    ArrayRootLog one={0},two={0};
    int before[GSC_ARRAY_CONTAINER_STORAGE],after[GSC_ARRAY_CONTAINER_STORAGE],saved=t->wait_without_arrays;
    const uint8_t groups=t->wait_result_arrays;
    a.record=&one;b.record=&two;
    array_collect_roots(&v,&a);
    assert(r238_cow_references(&v,NULL,after,1));
    t->wait_result_arrays=t->wait_without_arrays=0;
    array_collect_roots(&v,&b);
    assert(r238_cow_references_reference(&v,NULL,before,1));
    t->wait_result_arrays=groups;t->wait_without_arrays=(uint8_t)saved;
    assert(!v.error[0]&&one.count==roots&&two.count==roots);
    assert(!memcmp(one.slots,two.slots,(size_t)roots*sizeof(*one.slots)));
    assert(a.count==b.count&&!a.failed&&!b.failed&&!a.record&&!b.record);
    assert(!memcmp(a.marked,b.marked,sizeof(a.marked))&&!memcmp(a.queue,b.queue,sizeof(a.queue)));
    assert(!memcmp(before,after,sizeof(before)));
}
/* Mixed waiters keep real, mutable handles. Check all group combinations
 * against a forced full walk, including COW's excluded lvalue captures. */
static void check_wait_result_groups(void){
    int before[GSC_ARRAY_CONTAINER_STORAGE],after[GSC_ARRAY_CONTAINER_STORAGE];
    for(int status=TASK_SLEEP;status<=TASK_EVENT;status++)for(unsigned bits=0;bits<32;bits++){
        Task *t=wait_owner(status);
        ResultsPending *p=result.pending+MAX_FRAMES-1;
        ResultsNode *node=result.nodes+RESULTS_EXPR_CAPACITY-1;
        int roots=1;
        reference(&t->frames[0].self,N);
        result.active[0]=result.active[MAX_FRAMES-1]=1;result.node_count=RESULTS_EXPR_CAPACITY;
        if(bits&1){reference(&result.nodes[0].a,N-1);roots++;}
        if(bits&2){reference(&node->args[MAX_PARAMS-1],N-2);roots++;}
        if(bits&4){
            reference(&p->current,N-3);reference(&p->value,N-4);
            reference(&p->path.base,N-5);roots+=3;
        }
        if(bits&8){reference(&result.pending[0].args[MAX_PARAMS-1],N-6);roots++;}
        if(bits&16){
            p->ancestors[47].kind=V_ARRAY;p->ancestors[47].array=N-7;
            p->ancestors[47].object_token=v.array_token;roots++;
        }
        suspend_owner(t,0);
        assert(t->wait_result_arrays&&array_wait_result_groups(t)==bits*4);
        wait_compare(t,roots);
        assert(r238_cow_references(&v,&p->path,after,1));
        assert(r238_cow_references_reference(&v,&p->path,before,1));
        assert(!memcmp(before,after,sizeof(before)));
        if(bits&4)assert(after[N-4]==1&&after[N-5]==2&&after[N-6]==1);
        if(bits&16)assert(after[N-8]==1);
        assert(array_collect_safe_point(&v)&&v.array_count==roots);
        assert(t->frames[0].self.array==(unsigned)roots&&array_wait_result_groups(t)==bits*4);
        wait_compare(t,roots);
        t->status=status==TASK_SLEEP?TASK_EVENT:TASK_SLEEP;
        assert(array_wait_result_groups(t)==WAIT_RESULT_ARRAYS);
        reference(&result.nodes[1].receiver,1);wait_compare(t,roots+1);
        t->results=NULL;task_results_clear(t);assert(!t->wait_result_arrays);
    }
    {
        /* Too many aliases to log. The remap must revisit every occurrence. */
        ArrayCollection c={0};ArrayRootLog log={0};
        Task *t=wait_owner(TASK_EVENT);
        reference(&t->frames[0].self,N);
        result.node_count=RESULTS_EXPR_CAPACITY;
        for(int i=0;i<RESULTS_EXPR_CAPACITY;i++)
            for(int j=0;j<MAX_PARAMS;j++)reference(&result.nodes[i].args[j],N);
        for(int i=0;i<MAX_FRAMES;i++){
            result.active[i]=1;
            for(int j=0;j<MAX_PARAMS;j++)reference(&result.pending[i].args[j],N);
        }
        suspend_owner(t,0);
        assert(array_wait_result_groups(t)==(WAIT_NODE_ARGS|WAIT_PENDING_ARGS));
        c.record=&log;array_collect_roots(&v,&c);
        assert(!c.failed&&log.count==-1);
        assert(array_collect_safe_point(&v)&&v.array_count==1&&t->frames[0].self.array==1);
        for(int i=0;i<RESULTS_EXPR_CAPACITY;i++)
            for(int j=0;j<MAX_PARAMS;j++)assert(result.nodes[i].args[j].array==1);
        for(int i=0;i<MAX_FRAMES;i++)
            for(int j=0;j<MAX_PARAMS;j++)assert(result.pending[i].args[j].array==1);
    }
    for(int mode=0;mode<5;mode++){
        Task *t=wait_owner(mode==3?TASK_EVENT:TASK_SLEEP);
        Frame *f=t->frames;Value a={0};
        f->classic=GSC_RUNTIME_CALLOC(1,sizeof(*f->classic));assert(f->classic);
        f->local_count=1;f->classic_nonarrays=UINT32_MAX;
        reference(&f->self,N);reference(&a,N);
        suspend_owner(t,0);assert(t->wait_result_arrays&&!array_wait_result_groups(t));
        if(mode==0)array_task_ready(&v,t);
        else if(mode<3){
            v.executing_task=mode==1?t:t+1;
            assert(frame_local_store(&v,f,0,&a,1));v.executing_task=NULL;
        }else if(mode==3){
            t->event_scope=EVENT_LEVEL;strcpy(t->event,"arrived");
            t->event_count=1;t->event_slots[0]=0;t->event_frame=0;
            v.r237_next_insertion=1;t->blast_wait_serial=1;v.next_blast_wait_serial=2;
            assert(payload_deliver(&v,NULL,"arrived",&a,1,1)==1&&t->status==TASK_READY);
        }else{
            int budget=0;t->status=TASK_READY;
            assert(!run_task_results(&v,t,&budget));v.error[0]=0;
        }
        assert(!t->wait_result_arrays&&array_wait_result_groups(t)==WAIT_RESULT_ARRAYS);
        result.node_count=1;reference(&result.nodes[0].a,N);
        wait_compare(t,mode==0||mode==4?2:3);
        frame_release(f);
    }
    puts("PASS 64 suspended result masks, capture exclusions, overflow remap and invalidation");
}

static void check_wait_directory(void){
    int i,slot,n;
    Task *t;
    /* Exercise every bit, partial final words and unindexed overflow.
     * This cursor reads no task contents, even at the last masked bit. */
    reset();
    for(slot=0;slot<=NOTIFY_SLOTS;slot++){
        v.task_count=slot+1;
        memset(v.array_empty_wait,255,sizeof(v.array_empty_wait));
        if(slot<NOTIFY_SLOTS)v.array_empty_wait[slot>>5]&=~((uint32_t)1<<(slot&31));
        assert(array_task_next(&v,0)==slot&&array_task_next(&v,slot)==slot);
        assert(array_task_next(&v,slot+1)==slot+1);
        assert(array_task_next(&v,slot&~31)==slot);
    }
    v.task_count=NOTIFY_SLOTS+3;
    n=0;
    for(i=0;i<NOTIFY_SLOTS;i+=9)v.array_empty_wait[i>>5]&=~((uint32_t)1<<(i&31));
    for(i=array_task_next(&v,0);i<v.task_count;i=array_task_next(&v,i+1)){
        if(i<NOTIFY_SLOTS)assert(i==n*9);
        else assert(i==NOTIFY_SLOTS+n-(NOTIFY_SLOTS+8)/9);
        n++;
    }
    assert(n==(NOTIFY_SLOTS+8)/9+3);
    for(i=TASK_SLEEP;i<=TASK_EVENT;i++){
        /* A fabricated or absent physical slot cannot suppress a root. */
        t=wait_owner(i);t->notify_slot=2;suspend_owner(t,1);
        assert(array_task_next(&v,0)==0&&!v.array_empty_wait[0]);
        t->notify_slot=1;suspend_owner(t,1);
        assert(array_task_next(&v,0)==1&&v.array_empty_wait[0]==1);
        array_task_ready(&v,t);assert(!t->wait_without_arrays&&array_task_next(&v,0)==0);
        reference(&t->initial_self,N);wait_compare(t,1);
        memset(&t->initial_self,0,sizeof(t->initial_self));t->status=i;
        suspend_owner(t,1);t->status=TASK_DEAD;
        t->results=NULL;task_results_clear(t);
        assert(task_acquire(&v,1)==t&&t->notify_slot==1);
        assert(!v.array_empty_wait[0]&&array_task_next(&v,0)==0);
        reference(&t->initial_self,N);wait_compare(t,1);
    }
}
static void check_empty_wait(void){
    int i,k,n,depth=MAX_FRAMES-1;
    for(int status=TASK_SLEEP;status<=TASK_EVENT;status++){
        Task*t=wait_owner(status);
        ResultsPending *p=result.pending+depth;
        ResultsNode *node=result.nodes+RESULTS_EXPR_CAPACITY-1;
        Value *slots[16+MAX_PARAMS*2];
        n=0;slots[n++]=&t->initial_self;slots[n++]=&t->frames[depth].self;
        slots[n++]=&t->event_filters[GSC_EVENT_PAYLOAD_CAPACITY-1];
        slots[n++]=&node->a;slots[n++]=&node->b;slots[n++]=&node->receiver;
        slots[n++]=&p->owner;slots[n++]=&p->receiver;
        slots[n++]=&p->current;slots[n++]=&p->value;
        slots[n++]=&p->path.base;slots[n++]=&p->path.owner;
        for(k=0;k<MAX_PARAMS;k++){slots[n++]=p->args+k;slots[n++]=node->args+k;}
        t->event_filter_count=GSC_EVENT_PAYLOAD_CAPACITY;
        result.node_count=RESULTS_EXPR_CAPACITY;result.active[depth]=1;
        suspend_owner(t,1);wait_compare(t,0);
        for(i=0;i<n;i++){
            reference(slots[i],N);suspend_owner(t,0);wait_compare(t,1);
            slots[i]->object_token++;
            assert(!array_collect_safe_point(&v)&&strstr(v.error,"root invalid"));
            v.error[0]=0;assert(slots[i]->array==N&&v.array_count==N);
            memset(slots[i],0,sizeof(*slots[i]));
        }
        for(k=0;k<48;k++){
            p->ancestors[k].kind=V_ARRAY;p->ancestors[k].array=N;p->ancestors[k].object_token=v.array_token;
            suspend_owner(t,0);wait_compare(t,1);
            p->ancestors[k].kind=V_UNDEFINED;
        }
        suspend_owner(t,1);wait_compare(t,0);
        t->status=TASK_READY;reference(slots[0],N);
        wait_compare(t,1);
        t->status=status;memset(slots[0],0,sizeof(*slots[0]));
        result.active[depth]=0;reference(&p->args[MAX_PARAMS-1],N);
        suspend_owner(t,1);wait_compare(t,0);
        result.active[depth]=1;suspend_owner(t,0);wait_compare(t,1);
        t->results=NULL;task_results_clear(t);assert(!t->wait_without_arrays);
    }
    for(i=0;i<4;i++){
        Task*t=wait_owner(i==3?TASK_EVENT:TASK_SLEEP);Frame*f=t->frames+depth;
        Value a={0};
        f->classic=GSC_RUNTIME_CALLOC(1,sizeof(*f->classic));assert(f->classic);
        f->local_count=MAX_LOCALS;f->classic_nonarrays=UINT32_MAX;
        t->notify_slot=1;suspend_owner(t,1);reference(&a,N);
        assert(array_task_next(&v,0)==1);
        if(i==3){
            t->event_scope=EVENT_LEVEL;strcpy(t->event,"arrived");
            t->event_count=1;t->event_slots[0]=MAX_LOCALS-1;t->event_frame=depth;
            v.r237_next_insertion=1;t->blast_wait_serial=1;v.next_blast_wait_serial=2;
            assert(payload_deliver(&v,NULL,"arrived",&a,1,1)==1&&t->status==TASK_READY&&t->r237_enqueued);
        }else{
            v.executing_task=i==0?NULL:i==1?t:t+1;
            assert(frame_local_store(&v,f,MAX_LOCALS-1,&a,1));
            v.executing_task=NULL;
        }
        assert(!t->wait_without_arrays&&array_task_next(&v,0)==0);wait_compare(t,1);
        assert(array_collect_safe_point(&v)&&v.array_count==1);
        assert(f->classic->locals[MAX_LOCALS-1].value.array==1);
        frame_release(f);
    }
    {
        Task*t=wait_owner(TASK_SLEEP);int budget=0;
        v.native_readonly_scan=0;suspend_owner(t,0);
        v.native_readonly_scan=1;suspend_owner(t,1);
        t->status=TASK_READY;
        assert(!run_task_results(&v,t,&budget)&&!t->wait_without_arrays);
        v.error[0]=0;t->status=TASK_SLEEP;suspend_owner(t,1);
        t->results=NULL;task_results_clear(t);assert(!t->wait_without_arrays);
    }
    {
        Task*t=wait_owner(TASK_SLEEP);Frame*f=t->frames;
        f->compact=GSC_RUNTIME_CALLOC(1,sizeof(*f->compact)+sizeof(StackValue));
        assert(f->compact);f->local_count=1;
        suspend_owner(t,0);
        assert(!frame_local_store(&v,f,0,NULL,1)&&strstr(v.error,"cannot store compact local"));
        GSC_RUNTIME_FREE(f->compact);f->compact=NULL;f->local_count=0;v.error[0]=0;
    }
    puts("PASS sleeping and event roots, ordered logs, COW, resume, payload and foreign frame stores");
}
/* The longest valid path updates one old container and appends 47.
 * A late refusal and failed acquisition must publish no staged data. */
static void check_cow_boundaries(void){
    static R238ArrayStage scratch;
    static ArrayContainer before[GSC_ARRAY_CONTAINER_STORAGE];
    static Expr root;
    for(int mode=0;mode<6;mode++){
        ArrayLvalue path={0};Value value={0};Task*t;
        int ok;
        reset();program.expr=&root;root.kind=E_VAR;strcpy(root.name,"game");
        memset(&scratch,0x68,sizeof(scratch));
        v.r329_cow_scratch=&scratch;v.r329_cow_scratch_bytes=sizeof(scratch);
        v.task_count=1;t=v.tasks;t->status=TASK_READY;t->depth=1;
        reference(&v.game_array_root,N);path.base=v.game_array_root;path.count=48;
        for(int i=0;i<48;i++)path.keys[i].kind=V_NUMBER;
        path.keys[0].number=2;
        for(int i=0;i<N;i++)v.array_entries[i].value.kind=V_NUMBER;
        v.arrays[N-1].keybinding=19;
        value.kind=V_NUMBER;value.number=901;
        memcpy(before,v.arrays,sizeof(before));memcpy(saved,v.array_entries,sizeof(saved));
        if(mode==1)path.keys[47].number=9;
        if(mode==2){v.state_scratch=&scratch;v.state_scratch_bytes=sizeof(scratch);}
        if(mode==3)v.state_arena_busy=1;
        if(mode==4)v.entity_certificate_busy=1;
        if(mode==5)v.r329_cow_scratch_bytes--;
        ok=r238_array_cow_commit(&v,t,t->frames,&path,&value,-1,-1,1,1,0);
        if(mode){
            assert(!ok&&v.error[0]&&v.array_count==N&&v.array_entry_count==2*N);
            assert(!memcmp(before,v.arrays,sizeof(before))&&!memcmp(saved,v.array_entries,sizeof(saved)));
            if(mode==1)assert(strstr(v.error,"sparse numeric"));
        }else{
            assert(ok&&!v.error[0]&&v.array_count==N+47&&v.array_entry_count==2*N+48);
            assert(!memcmp(before,v.arrays,(N-1)*sizeof(*before)));
            assert(v.arrays[N-1].count==3&&v.arrays[N-1].numeric_count==3&&v.arrays[N-1].keybinding==19);
            for(int i=N;i<N+47;i++)assert(v.arrays[i].count==1&&v.arrays[i].numeric_count==1&&!v.arrays[i].keybinding);
            for(int i=0;i<48;i++){
                int index=array_entry_find(&v,N+i,path.keys+i);
                assert(index==2*N+i);
                if(i==47)assert(v.array_entries[index].value.number==901);
                else assert(v.array_entries[index].value.array==(uint32_t)(N+i+1));
            }
        }
        assert(v.game_array_root.array==N);
        if(mode==2)assert(v.state_scratch==&scratch&&v.state_scratch_bytes==sizeof(scratch));
        else assert(!v.state_scratch&&!v.state_scratch_bytes);
        assert(v.state_arena_busy==(mode==3)&&v.entity_certificate_busy==(mode==4));
    }
    puts("PASS COW 48-level path, late refusal and nested acquisition guards");
}
/* Repeatedly shrink and grow the extended arena. Exercise sparse owners,
 * duplicate references, cycles, empty graphs and garbage unreachable from
 * a root. The full walk must give the same result including inactive slots. */
static void check_cow_directory(void){
    static const int sizes[]={0,1,2,N,1,255,256,257,4096,4352,0};
    static int a[GSC_ARRAY_CONTAINER_STORAGE],b[GSC_ARRAY_CONTAINER_STORAGE];
    unsigned seed=2003,trial;
    int i,limit;
    check_cow_boundaries();
    reset();
    v.expand_map_tasks=v.lifetime_enabled=v.r237_frame_buckets_enabled=v.r243_thread_start_enabled=1;
    limit=array_container_limit(&v);
    assert(limit==GSC_ARRAY_CONTAINER_STORAGE);
    for(trial=0;trial<256;trial++){
        int used,rows;
        seed=1664525u*seed+1013904223u;
        used=trial<sizeof(sizes)/sizeof(sizes[0])?sizes[trial]:(int)(seed%(limit+1));
        assert(used<=limit);
        rows=!used?0:trial%4==0?GSC_ARRAY_ENTRY_CAPACITY:(int)((seed>>16)%(GSC_ARRAY_ENTRY_CAPACITY+1));
        memset(&v.game_array_root,0,sizeof(v.game_array_root));
        memset(states,0,sizeof(states));memset(v.arrays,0,sizeof(v.arrays));
        v.array_count=used;v.array_entry_count=rows;
        if(used){
            reference(&v.game_array_root,used);
            for(i=0;i<N;i++){
                states[i].used=1;
                seed=1664525u*seed+1013904223u;
                reference(&states[i].value,1+seed%used);
            }
        }
        for(i=0;i<rows;i++){
            ArrayEntry *e=v.array_entries+i;
            memset(e,0,sizeof(*e));
            seed=1664525u*seed+1013904223u;
            e->owner=i<2?used:1+(int)(seed%used);
            e->key.kind=V_NUMBER;e->key.number=v.arrays[e->owner-1].numeric_count++;
            v.arrays[e->owner-1].count++;
            if(seed%3)reference(&e->value,1+((seed>>9)%used));
        }
        array_index_rebuild55(&v);
        memset(a,0x55,sizeof(a));memset(b,0x66,sizeof(b));
        assert(r238_cow_references(&v,NULL,a,1));
        assert(r238_cow_references_reference(&v,NULL,b,1));
        assert(!memcmp(a,b,sizeof(a)));
        memset(a,0x55,sizeof(a));
        assert(r238_cow_references_bound(&v,NULL,a,1,1));
        assert(!memcmp(a,b,(size_t)used*sizeof(*a)));
        for(i=used;i<GSC_ARRAY_CONTAINER_STORAGE;i++)assert(a[i]==0x55555555);
        if(rows){
            v.array_entries[rows-1].owner=(trial&1)?used+1:0;
            assert(!r238_cow_references(&v,NULL,a,1)&&strstr(v.error,"entry owner invalid"));
            v.error[0]=0;
            v.array_entries[rows-1].owner=used;
            reference(&v.array_entries[0].value,used+1);
            assert(!r238_cow_references(&v,NULL,a,1)&&strstr(v.error,"live graph invalid"));
            v.error[0]=0;
            memset(a,0x55,sizeof(a));memset(b,0x66,sizeof(b));
            assert(!r238_cow_references_bound(&v,NULL,a,1,1)&&strstr(v.error,"live graph invalid"));
            v.error[0]=0;
            assert(!r238_cow_references_reference(&v,NULL,b,1)&&strstr(v.error,"live graph invalid"));
            assert(!memcmp(a,b,sizeof(a)));v.error[0]=0;
        }
    }
    puts("PASS 256 COW directory comparisons, including both arena boundaries");
}
/* The second copy of the real commit uses the eager full-stage walk.
 * Keep independent stale scratch patterns and compare the entire public
 * arena, including failed writes and all bytes not touched by the path. */
static void check_pair_store(void){
    static R238ArrayStage scratch[2];
    static ArrayEntry prior[GSC_ARRAY_ENTRY_CAPACITY];
    static ArrayContainer containers[GSC_ARRAY_CONTAINER_STORAGE];
    static Expr root;
    Value before;
    int mode,serial,valid=0,failed=0,prior_ok=0,count=0,rows=0;
    char why[sizeof(v.error)];
    for(serial=0;serial<384;serial++){
        for(mode=0;mode<2;mode++){
            ArrayLvalue path={0};Value value={0};Task*t;
            int k,i,ok;
            reset();program.expr=&root;root.kind=E_VAR;strcpy(root.name,"game");
            memset(scratch+mode,mode?0x53:0xa7,sizeof(*scratch));
            v.r329_cow_scratch=scratch+mode;v.r329_cow_scratch_bytes=sizeof(*scratch);
            v.task_count=1;t=v.tasks;t->status=TASK_READY;t->depth=1;
            reference(&v.game_array_root,N);path.base=v.game_array_root;path.count=2;
            path.keys[0].kind=path.keys[1].kind=V_NUMBER;
            path.keys[1].number=(serial/16)%4;
            value.kind=V_NUMBER;value.number=(float)(serial+35);
            for(i=0;i<N;i++){v.array_entries[i].value.kind=V_NUMBER;v.array_entries[i].value.number=891;}
            k=serial%16;
            if(k!=0)reference(&v.array_entries[N-1].value,N-1);
            if(k==1||k==5||k==12||k==13){states[0].used=1;reference(&states[0].value,N);}
            if(k==2||k==5||k==11){states[1].used=1;reference(&states[1].value,N-1);}
            if(k==3)memset(&v.array_entries[N-1].value,0,sizeof(Value));
            if(k==4||k==12)path.keys[0].number=2;
            if(k==6)path.keys[1].kind=V_STRING,strcpy(path.keys[1].string,"second");
            if(k==7){
                path.keys[1].kind=V_STRING;strcpy(path.keys[1].string,"dup");
                v.array_entries[N-2].key=v.array_entries[2*N-2].key=path.keys[1];
                v.arrays[N-2].numeric_count=0;
            }
            if(k==8)reference(&v.array_entries[N-1].value,N);
            if(k==9)reference(&v.array_entries[N-2].value,N);
            if(k==10)reference(&value,serial&16?N:N-2);
            if(k==11||k==13)reference(&v.array_entries[N-2].value,N-3);
            if(k==14)path.keys[0].kind=V_STRING,strcpy(path.keys[0].string,"absent");
            if(k==15){
                while(v.array_entry_count<GSC_ARRAY_ENTRY_CAPACITY)v.array_entries[v.array_entry_count++].owner=1;
            }
            if((serial/64)%3==1){
                ArrayEntry temp=v.array_entries[N-2];
                v.array_entries[N-2]=v.array_entries[0];v.array_entries[0]=temp;
            }else if((serial/64)%3==2){
                path.keys[0].kind=V_STRING;strcpy(path.keys[0].string,"held");
                v.array_entries[N-1].key=path.keys[0];v.arrays[N-1].numeric_count=1;
            }
            if(serial>=192){path.count=3;path.keys[2].kind=V_NUMBER;}
            array_index_rebuild55(&v);
            ok=(mode?r238_array_cow_commit:r238_eager_commit)(&v,t,t->frames,&path,&value,-1,-1,1,1,0);
            assert(!v.state_scratch&&!v.state_scratch_bytes);
            if(!mode){
                prior_ok=ok;count=v.array_count;rows=v.array_entry_count;before=v.game_array_root;
                memcpy(prior,v.array_entries,sizeof(prior));memcpy(containers,v.arrays,sizeof(containers));
                memcpy(why,v.error,sizeof(why));if(ok)valid++;else failed++;
            }else{
                assert(ok==prior_ok&&count==v.array_count&&rows==v.array_entry_count);
                assert(!memcmp(&before,&v.game_array_root,sizeof(before)));
                assert(!memcmp(why,v.error,sizeof(why))&&!memcmp(prior,v.array_entries,sizeof(prior)));
                assert(!memcmp(containers,v.arrays,sizeof(containers)));
            }
        }
    }
    assert(valid>=64&&failed>=64);
    printf("PASS eager/pair commit differential success=%d failure=%d\n",valid,failed);
}
static void check_field_bits(void){
    static int refs[GSC_ARRAY_CONTAINER_STORAGE],want[GSC_ARRAY_CONTAINER_STORAGE];
    unsigned seed=0x2003;
    int i,round,used=0;
    reset();
    v.state_fields=NULL;v.state_field_capacity=0;
    v.state_field_limit=GSC_STATE_FIELD_OWNED_LIMIT;
    assert(state_fields_reserve_free(&v,1,1)&&state_fields_scan_end(&v)==0);
    for(round=0;round<384;round++){
        int n,known,end;
        if(round==96)assert(state_fields_reserve_free(&v,GSC_STATE_FIELD_OWNED_LIMIT/2,1));
        for(i=0;i<8;i++){
            int slot;
            StateField item={0};
            seed=seed*1664525u+1013904223u;
            slot=(int)((seed>>7)%v.state_field_capacity);
            if(i==0)slot=v.state_field_capacity-1;
            if(i==1)slot=(round&3)*31;
            item.used=1;item.owner_kind=V_LEVEL;
            snprintf(item.name,sizeof(item.name),"field_%d",slot%111);
            if((seed&7u)<4u)reference(&item.value,1+(seed>>16)%N);
            else{item.value.kind=V_NUMBER;item.value.number=4;}
            if((seed>>13)%6==0)state_field_erase(&v,slot);
            else state_field_publish(&v,slot,&item);
        }
        assert(state_fields_indexed(&v));
        end=state_fields_scan_end(&v);known=0;
        for(n=0;n<v.state_field_capacity;n++)if(v.state_fields[n].used&&v.state_fields[n].value.kind==V_ARRAY){
            int found=state_array_field_next(&v,known,end);
            assert(found==n);known=n+1;used++;
        }
        assert(state_array_field_next(&v,known,end)==end);
        {
            ArrayCollection walk={0},baseline={0};
            ArrayRootLog log={0};
            walk.record=&log;
            array_collect_roots(&v,&walk);
            array_collect_roots(&v,&baseline);
            assert(!walk.failed&&!baseline.failed&&walk.count==baseline.count);
            assert(!memcmp(walk.queue,baseline.queue,sizeof(walk.queue)));
            assert(!memcmp(walk.marked,baseline.marked,sizeof(walk.marked)));
            if(log.count>=0){
                int j=0;
                for(n=0;n<v.state_field_capacity;n++)if(v.state_fields[n].used&&v.state_fields[n].value.kind==V_ARRAY){
                    assert(j<log.count&&log.slots[j].id==&v.state_fields[n].value.array);
                    j++;
                }
                assert(j==log.count);
            }
        }
        assert(r238_cow_references(&v,NULL,refs,1));
        assert(r238_cow_references_reference(&v,NULL,want,1));
        assert(!memcmp(refs,want,sizeof(refs)));
    }
    assert(used>50000);
    /* A foreign arena or inconsistent index metadata still walks every
     * used field, including an invalid handle in the last physical slot. */
    v.field_index_end_plus1=0;
    memset(v.field_array_bits,0,sizeof(v.field_array_bits));
    v.state_fields[v.state_field_capacity-1].used=1;
    reference(&v.state_fields[v.state_field_capacity-1].value,N+1);
    assert(!r238_cow_references(&v,NULL,refs,1)&&strstr(v.error,"live graph invalid"));
    v.error[0]=0;
    state_fields_release(&v);
    assert(state_fields_reserve_free(&v,1,1)&&state_fields_scan_end(&v)==0);
    {
        StateField item={0};
        item.used=1;item.owner_kind=V_LEVEL;strcpy(item.name,"new_field");
        memset(v.field_array_bits,0xff,sizeof(v.field_array_bits));
        state_field_publish(&v,5,&item);
        assert(state_fields_indexed(&v)&&state_array_field_next(&v,0,6)==6);
    }
    state_fields_release(&v);
    printf("PASS physical field roots, 384 indexed walks, %d live array checks\n",used);
}
/* A wait keeps its roots in the physical task. Compare the live handles,
 * COW counts and queue fields before and after recycling the expression
 * workspace, then give that workspace to another invocation. */
static void check_wait_workspace(void){
    static ResultsTask before,zero,occupied;
    static Task saved,other;
    unsigned passed=0,rejected=0;
    for(int status=TASK_SLEEP;status<=TASK_EVENT;status++){
        for(int variant=0;variant<4;variant++){
            Task *t=wait_owner(status);
            const int roots=variant&1;
            const int child=variant&2;
            uint64_t serial=t->serial;
            int n=(variant&2)?RESULTS_EXPR_CAPACITY:4;
            t->depth=(variant&2)?MAX_FRAMES:1;
            t->frame_sequence=t->depth;
            t->wake_ms=3800;t->r237_insertion=29;
            t->event_count=status==TASK_EVENT;
            t->event_slots[0]=23;
            strcpy(t->event,"wait_workspace");
            t->endon_count=1;
            strcpy(t->endon[0].event,"cancel");
            if(roots)reference(&t->frames[t->depth-1].self,N);
            result.written_frames=(unsigned char)t->depth;
            result.written_nodes=(unsigned char)n;
            for(int j=0;j<n;j++){
                ResultsNode *node=result.nodes+j;
                node->argument=j%(MAX_PARAMS+1);
                node->expression=15;
                reference(&node->receiver,N-1);
                for(int k=0;k<node->argument;k++)reference(node->args+k,N-2);
            }
            suspend_owner(t,!roots);
            v.executing_task=t;
            results_mark_suspension(&v,t);
            assert(result.suspended_frames==t->depth&&result.suspended_nodes==n);
            result.completed_wait=1;
            v.executing_task=NULL;
            wait_compare(t,roots);
            memcpy(&saved,t,sizeof(saved));
            memcpy(&before,&result,sizeof(result));
            memset(&other,0,sizeof(other));other.serial=serial+1;
            other.status=TASK_READY;
            if(child)v.executing_task=&other;
#define KEEP(change,undo) do{change;task_results_suspend(&v,t,serial);undo; \
    assert(!v.results_pool.count&&!memcmp(t,&saved,sizeof(saved))&&!memcmp(&before,&result,sizeof(result))); \
    ++rejected;}while(0)
            KEEP(t->host_entry_pins=1,t->host_entry_pins=0);
            KEEP(t->retained_owner_refs=1,t->retained_owner_refs=0);
            KEEP(t->retained_archive_refs=1,t->retained_archive_refs=0);
            KEEP(t->initial_thread_result=&other.initial_self,t->initial_thread_result=NULL);
            KEEP(t->delivery_next=&other,t->delivery_next=NULL);
            KEEP(t->context_retired=1,t->context_retired=0);
            KEEP(t->retired_depth=1,t->retired_depth=0);
            KEEP(t->status=TASK_READY,t->status=status);
            KEEP(t->status=TASK_DEAD,t->status=status);
            KEEP(v.error[0]='x',v.error[0]=0);
            KEEP(v.executing_task=t,v.executing_task=child?&other:NULL);
            KEEP(v.array_dispatch_root=t,v.array_dispatch_root=NULL);
            KEEP(v.map_model_start_root=t,v.map_model_start_root=NULL);
            KEEP(v.native_readonly_scan=0,v.native_readonly_scan=1);
            KEEP(v.map_actor_animations_enabled=0,v.map_actor_animations_enabled=1);
            KEEP(v.r237_frame_buckets_enabled=0,v.r237_frame_buckets_enabled=1);
            KEEP(v.expand_map_tasks=0,v.expand_map_tasks=1);
            KEEP(v.lifetime_enabled=0,v.lifetime_enabled=1);
            KEEP(result.active[0]=1,result.active[0]=0);
            KEEP(result.active[MAX_FRAMES-1]=1,result.active[MAX_FRAMES-1]=0);
            KEEP(result.node_count=1,result.node_count=0);
            KEEP(result.completed_wait=0,result.completed_wait=1);
            KEEP(result.suspended_nodes--,result.suspended_nodes++);
            KEEP(result.suspended_frames--,result.suspended_frames++);
            KEEP(t->frame_sequence--,t->frame_sequence++);
            KEEP(t->serial++,t->serial--);
            results_push_empty(&v,&occupied);
            task_results_suspend(&v,t,serial);
            assert(v.results_pool.count==1&&v.results_pool.empty[0]==&occupied&&!memcmp(t,&saved,sizeof(saved))&&!memcmp(&before,&result,sizeof(result)));
            ++rejected;
            assert(results_pop_empty(&v)==&occupied);
#undef KEEP
            task_results_suspend(&v,t,serial);
            assert(!t->results&&v.results_pool.count==1&&v.results_pool.empty[0]==&result&&!memcmp(&zero,&result,sizeof(result)));
            saved.results=NULL;
            assert(!memcmp(&saved,t,sizeof(saved)));
            assert(runtime_private_overlap(&v,(const char*)&result+sizeof(result)-1,1));
            assert(!gsc_runtime_r243_controller_storage_separate(&v,&result,1));
            v.executing_task=NULL;
            wait_compare(t,roots);
            results_take_spare(&v,&other);
            assert(!v.results_pool.count&&other.results==&result);
            other.results->nodes[0].expression=29;
            assert(!memcmp(&saved,t,sizeof(saved)));
            if(roots){
                assert(array_collect_safe_point(&v)&&v.array_count==1);
                assert(t->frames[t->depth-1].self.array==1);
            }
            ++passed;
        }
    }
    printf("PASS workspace transfers %u protected %u bytes %zu\n",passed,rejected,sizeof(result));
}
/* Only a genuine running invocation can extend the observed depth.
 * Alternate clean suspensions and normal completion. Partial tasks,
 * the first block beyond capacity and aliased host buffers stay private. */
static void check_results_depth(void){
    static const ResultsTask clean;
    static Task recipient;
    ResultsTask *blocks[R243_THREAD_DEPTH+2];
    int levels[]={0,1,2,7,R243_THREAD_DEPTH};
    unsigned i,k,moves=0;
    for(k=0;k<sizeof(levels)/sizeof(*levels);k++){
        const unsigned level=(unsigned)levels[k];
        Task *t=wait_owner(TASK_READY);
        t->results=NULL;t->depth=1;t->frame_sequence=1;
        v.r243_thread_start_depth=R243_THREAD_DEPTH+1;
        v.executing_task=t;
        results_note_depth(&v,t);assert(!v.results_pool.peak);
        v.r243_thread_start_depth=level;
        v.native_readonly_scan=0;
        results_note_depth(&v,t);assert(!v.results_pool.peak);
        v.native_readonly_scan=1;
        v.executing_task=NULL;
        results_note_depth(&v,t);assert(!v.results_pool.peak);
        v.executing_task=t;
        results_note_depth(&v,t);assert(v.results_pool.peak==level);
        v.r243_thread_start_depth=0;
        results_note_depth(&v,t);assert(v.results_pool.peak==level);
        v.executing_task=NULL;
        /* Finish releases every frame of the previous task. Each donor
         * here is a distinct invocation, including the overflow refusal. */
        for(i=0;i<level+2;i++){
            assert(!t->results);
            memset(t,0,sizeof(*t));
            t->serial=i+2;t->depth=1;t->frame_sequence=1;
            ResultsTask *s=GSC_RUNTIME_CALLOC(1,sizeof(*s));assert(s);blocks[i]=s;
            s->nodes[0].argument=MAX_PARAMS;
            s->nodes[0].args[MAX_PARAMS-1].kind=V_LEVEL;
            s->written_nodes=s->written_frames=1;t->results=s;
            if((i&1)&&i<=level){
                t->status=TASK_DEAD;
                task_results_finish(&v,t);
            }else{
                t->status=i?TASK_EVENT:TASK_SLEEP;
                v.executing_task=t;results_mark_suspension(&v,t);v.executing_task=NULL;
                assert(s->suspended_frames==1&&s->suspended_nodes==1);
                s->completed_wait=1;
                s->active[MAX_FRAMES-1]=1;task_results_suspend(&v,t,t->serial);
                assert(t->results==s&&s->nodes[0].args[MAX_PARAMS-1].kind==V_LEVEL);
                s->active[MAX_FRAMES-1]=0;
                task_results_suspend(&v,t,t->serial);
            }
            if(i<=level){
                assert(!t->results&&v.results_pool.count==i+1&&v.results_pool.empty[i]==s);
                assert(!memcmp(s,&clean,sizeof(*s)));
            }else{
                assert(t->results==s&&v.results_pool.count==level+1&&v.results_pool.empty[level]==blocks[level]);
                assert(s->nodes[0].args[MAX_PARAMS-1].kind==V_LEVEL&&!results_pool_room(&v));
                t->results=NULL;GSC_RUNTIME_FREE(s);
            }
        }
        for(i=0;i<=level;i++){
            const char *p=(const char*)blocks[i];
            assert(runtime_private_overlap(&v,p,1));
            assert(runtime_private_overlap(&v,p+sizeof(clean)-1,1));
            assert(!gsc_runtime_r243_controller_storage_separate(&v,p+sizeof(clean)-1,1));
        }
        assert(!runtime_private_overlap(&v,&clean,sizeof(clean)));
        for(i=level+1;i>0;i--){
            memset(&recipient,0,sizeof(recipient));
            recipient.serial=100+i;recipient.status=TASK_READY;
            results_take_spare(&v,&recipient);
            assert(recipient.results==blocks[i-1]&&!memcmp(recipient.results,&clean,sizeof(clean)));
            assert(!runtime_private_overlap(&v,recipient.results,sizeof(clean)));
            assert(v.results_pool.count==i-1);
            assert(!v.results_pool.empty[i-1]);
            task_results_clear(&recipient);++moves;
        }
        assert(!v.results_pool.count);
        for(i=0;i<=R243_THREAD_DEPTH;i++)assert(!v.results_pool.empty[i]);
        assert(!v.error[0]);
    }
    printf("PASS nesting up to %d, %u private Results workspaces, LIFO and overflow\n",R243_THREAD_DEPTH,moves);
}
static unsigned catalogCount;
static int catalogRead(void*ctx,const GscNodeQueryRequest*q,GscNodeRef*refs,size_t cap,size_t*count,
                       char*error,size_t bytes,int(*current)(void*),void*lease){
    unsigned n;
    assert(ctx==&v&&current(lease)&&q->kind==GSC_NODE_QUERY_ALL&&cap==GSC_NODE_QUERY_CAPACITY);
    assert(catalogCount<=cap);
    *count=catalogCount;
    for(n=0;n<*count;n++)refs[n]=(GscNodeRef){13,n,71};
    return 1;
}
static int catalogValid(void*ctx,const GscNodeRef*ref,int now,int*alive,char*error,size_t bytes,
                        int(*current)(void*),void*lease){
    assert(ctx==&v&&current(lease)&&now==v.now_ms&&ref->index<catalogCount);
    *alive=ref->epoch==13&&ref->generation==71;return 1;
}
/* At the first Stalingrad query 232 roots retain 2,016 arrays through
 * 1,784 links. Only four of 7,918 entries are unreachable. Build an
 * equivalent live count without depending on installed map assets. */
enum { CATALOG_ROOTS=232, CATALOG_ARRAYS=2016, CATALOG_ROUNDS=8 };
static StateField catalogFields[CATALOG_ROOTS+CATALOG_ROUNDS];
static void catalog_setup(int live,int dead,int mode){
    static const char *names[]={"nodes"};
    static const StackLocalLayout layout={names,1,1};
    static int budget;
    Task *parent,*child;
    Frame *f;
    reset();
    v.expand_map_tasks=v.lifetime_enabled=v.r237_frame_buckets_enabled=v.r243_thread_start_enabled=1;
    v.array_count=CATALOG_ARRAYS+dead/2;v.array_entry_count=live+dead;
    assert(v.array_entry_count<=GSC_ARRAY_ENTRY_CAPACITY&&!(dead%2));
    memset(v.arrays,0,sizeof(v.arrays));memset(v.array_entries,0,sizeof(v.array_entries));
    memset(catalogFields,0,sizeof(catalogFields));
    v.state_fields=catalogFields;v.state_field_capacity=CATALOG_ROOTS+CATALOG_ROUNDS;
    for(int i=0;i<CATALOG_ROOTS;i++){
        catalogFields[i].used=1;reference(&catalogFields[i].value,i+1);
    }
    for(int i=0;i<live+dead;i++){
        const int links=CATALOG_ARRAYS-CATALOG_ROOTS;
        int owner=i>=live?CATALOG_ARRAYS+(i-live)/2:i<links?i/4:(i-links)%CATALOG_ARRAYS;
        ArrayEntry *e=v.array_entries+i;
        e->owner=owner+1;e->key.kind=V_NUMBER;e->key.number=v.arrays[owner].count++;
        v.arrays[owner].numeric_count++;
        if(i<links)reference(&e->value,CATALOG_ROOTS+i+1);
        else{e->value.kind=V_NUMBER;e->value.number=(float)i;}
    }
    array_index_rebuild55(&v);
    v.task_count=2;parent=v.lifetime_tasks[0]=v.tasks;child=v.lifetime_tasks[1]=parent+1;
    parent->status=child->status=TASK_READY;parent->depth=child->depth=1;
    parent->host_entry_pins=child->host_entry_pins=1;
    budget=10;v.advancing=1;v.execution_budget=&budget;v.r243_thread_start_depth=1;
    v.array_dispatch_root=parent;v.executing_task=v.array_dispatch_child=child;
    v.state_enabled=v.node_queries_enabled=1;
    program.node_queries_selected=1;
    v.node_queries.user=&v;v.node_queries.query=catalogRead;v.node_queries.validate=catalogValid;
    f=child->frames;f->allocation=1;
    if(mode){
        f->compact=GSC_RUNTIME_CALLOC(1,stack_local_storage_bytes(&layout));assert(f->compact);
        stack_local_init_storage(f->compact,&layout,&v.stack_strings);
    }else{
        f->classic=GSC_RUNTIME_CALLOC(1,sizeof(*f->classic));assert(f->classic);
    }
    assert(stack_collect_if_needed(&v,child));
    assert(v.array_count==CATALOG_ARRAYS&&v.array_entry_count==live);
}
static void check_catalog_children(void){
    Value nodes={0},empty={0};
    Task *child;
    Frame *f;
    /* Retain a smaller node subset from each pass across later remaps. */
    catalogCount=785;catalog_setup(7914,4,0);
    child=v.array_dispatch_child;f=child->frames;
    for(int i=0;i<CATALOG_ROUNDS;i++){
        StateField *subset=catalogFields+CATALOG_ROOTS+i;
        ArrayEntry e={0};
        assert(node_query_call(&v,GSC_NODE_QUERY_ALL,NULL,0,1,&nodes));
        assert(assignment(&v,f,"nodes",nodes,1)&&stack_collect_if_needed(&v,child));
        assert(frame_local_read(&v,f,0,&nodes)&&v.arrays[nodes.array-1].count==785);
        assert(array_new(&v,1,&subset->value));subset->used=1;
        e.owner=subset->value.array;e.key.kind=V_NUMBER;
        e.value=v.array_entries[v.array_entry_count-1-i].value;
        assert(e.value.kind==V_NODE&&e.value.node.index==784-i);
        array_entry_append55(&v,&e);v.arrays[e.owner-1].count=v.arrays[e.owner-1].numeric_count=1;
        assert(assignment(&v,f,"nodes",empty,1)&&stack_collect_if_needed(&v,child));
    }
    assert(array_collect_at_boundary(&v,child));
    assert(v.array_count==CATALOG_ARRAYS+CATALOG_ROUNDS&&v.array_entry_count==7914+CATALOG_ROUNDS);
    for(int i=0;i<CATALOG_ROUNDS;i++){
        ArrayEntry *e=v.array_entries+7914+i;
        assert(catalogFields[CATALOG_ROOTS+i].value.array==e->owner&&e->value.node.index==784-i);
    }
    frame_release(f);
    /* Exactly one full catalog fits alongside the normal working set. */
    catalogCount=GSC_NODE_QUERY_CAPACITY;catalog_setup(GSC_ARRAY_WORKING_ENTRIES,0,0);
    child=v.array_dispatch_child;f=child->frames;
    assert(node_query_call(&v,GSC_NODE_QUERY_ALL,NULL,0,1,&nodes));
    assert(v.array_entry_count==GSC_ARRAY_ENTRY_CAPACITY&&v.array_entries[v.array_entry_count-1].value.node.index==catalogCount-1);
    assert(assignment(&v,f,"nodes",nodes,1)&&stack_collect_if_needed(&v,child));
    assert(assignment(&v,f,"nodes",empty,1)&&stack_collect_if_needed(&v,child));
    assert(v.array_entry_count==GSC_ARRAY_WORKING_ENTRIES);
    frame_release(f);
    /* Leave more than a normal rescan interval but less than one result.
     * Deleting the local requests a new graph walk at the next statement.
     * A retained field alias keeps every row live and a second result must
     * then fail atomically. Exercise both classic and compact local stores. */
    for(int mode=0;mode<3;mode++){
        const int live=GSC_ARRAY_ENTRY_CAPACITY-785-400;
        catalogCount=785;catalog_setup(live,0,mode);
        child=v.array_dispatch_child;f=child->frames;
        for(int retain=0;retain<=1;retain++){
            StackValue clear={0};
            assert(node_query_call(&v,GSC_NODE_QUERY_ALL,NULL,0,1,&nodes));
            assert(assignment(&v,f,"nodes",nodes,1)&&stack_collect_if_needed(&v,child));
            assert(frame_local_read(&v,f,0,&nodes)&&v.array_entry_count==live+785);
            if(retain){
                catalogFields[CATALOG_ROOTS].used=1;
                catalogFields[CATALOG_ROOTS].value=nodes;
            }
            if(mode==2)assert(stack_assign_cell(&v,f,0,&clear,1));
            else assert(assignment(&v,f,"nodes",empty,1));
            assert(stack_collect_if_needed(&v,child)&&v.array_entry_count==live+retain*785);
        }
        assert(!node_query_call(&v,GSC_NODE_QUERY_ALL,NULL,0,1,&empty));
        assert(strstr(v.error,"node query array arena limit")&&v.array_count==CATALOG_ARRAYS+1&&
               v.array_entry_count==live+785&&!empty.kind&&v.array_entries[live+784].value.node.index==784);
        frame_release(f);
    }
    program.node_queries_selected=0;
    puts("PASS 7914 live members and 8 node catalogs, full query, release, retained alias and atomic exhaustion");
}
static void check_statement_child_collection(void){
    int budget=5;
    Task *parent,*child;
    reset();v.task_count=2;parent=v.tasks;child=parent+1;
    parent->status=child->status=TASK_READY;
    parent->depth=child->depth=1;
    parent->host_entry_pins=child->host_entry_pins=1;
    v.advancing=1;v.execution_budget=&budget;v.r243_thread_start_depth=1;
    v.array_dispatch_root=parent;v.executing_task=child;
    reference(&parent->frames[0].self,4);
    reference(&child->frames[0].self,9);
    parent->results=&result;result.active[0]=1;reference(&result.pending[0].args[0],N);
    /* A pin by itself never authorizes relocation. An external return
     * buffer, another pin, or a deeper call also excludes the child. */
    assert(array_collect_at_boundary(&v,child)&&!rootPasses);
    v.array_dispatch_child=child;
    child->initial_thread_result=&result.pending[0].value;
    assert(array_collect_at_boundary(&v,child)&&!rootPasses);
    child->initial_thread_result=NULL;
    ++parent->host_entry_pins;
    assert(array_collect_at_boundary(&v,child)&&!rootPasses);
    --parent->host_entry_pins;
    ++v.r243_thread_start_depth;
    assert(array_collect_at_boundary(&v,child)&&!rootPasses);
    --v.r243_thread_start_depth;
    assert(array_collect_at_boundary(&v,child)&&rootPasses==1);
    assert(v.array_count==3&&v.array_entry_count==6);
    assert(parent->frames[0].self.array==1&&child->frames[0].self.array==2);
    assert(result.pending[0].args[0].array==3&&v.array_entries[5].value.number==N);
}
static void check_hud_and_binding_tokens(void){
    Value hud={0},alias,plain={0},localized={0},out={0};
    reset();
    hud.kind=V_HUDELEM;hud.hud.owner=v.array_token;hud.hud.epoch=4;hud.hud.index=5;hud.hud.generation=3;
    alias=hud;alias.hud.generation++;
    states[0].used=1;states[0].owner_kind=V_HUDELEM;
    strcpy(states[0].name,"blank");states[0].hud_owner=hud.hud;
    reference(&states[0].value,9);
    assert(state_field_index(&v,&hud,"blank")==0);
    assert(state_field_index(&v,&alias,"blank")==-1);
    state_fields_retire_hud(&v,&alias.hud);
    assert(states[0].used);
    state_fields_retire_hud(&v,&hud.hud);
    assert(!states[0].used);
    assert(array_collect_safe_point(&v));
    assert(!v.array_entry_count);
    v.objectives_enabled=1;plain.kind=V_STRING;localized.kind=V_LOCALIZED_STRING;
    strcpy(plain.str,"KEY_UNBOUND");strcpy(localized.str,plain.str);
    assert(localized_token_equal(&v,T_EQ,&plain,&localized,&out)&&out.kind==V_NUMBER&&out.integer&&out.number==1);
    assert(localized_token_equal(&v,T_NE,&localized,&plain,&out)&&out.number==0);
    strcpy(plain.str,"KEY_SPACE");
    assert(localized_token_equal(&v,T_NE,&plain,&localized,&out)&&out.number==1);
    assert(!localized_token_equal(&v,T_NE,&hud,&localized,&out));
    assert(!localized_token_equal(&v,'+',&plain,&localized,&out));
}
/* Several owners die before the first observer runs. Removing one
 * owner copies the other dead reference through an indexed assignment.
 * It remains an opaque old identity, even after the slot is reused. */
static int retiredMode;
static int check_entity(void*ctx,const GscEntityRef*ref){
    assert(ctx==&v);
    if(retiredMode==11)return 2;
    if(retiredMode==12)return -1;
    if(retiredMode==13){++((GscEntityRef*)ref)->generation;return 0;}
    return ref->epoch==43&&(ref->slot==7||ref->slot==8)&&
           (ref->generation==11||(!retiredMode&&ref->generation==10));
}
static void check_retained_entities(void){
    static R238ArrayStage scratch;
    static Expr root;
    for(int mode=0;mode<=18;mode++){
        ArrayLvalue path={0};
        Task*t;Frame*f;int slot,count,entries,ok;
        Value a={0},b,queue={0},value,copy,next,cmp,empty={0};
        GscNativeValue arg,native;
        reset();program.expr=&root;root.kind=E_VAR;strcpy(root.name,"queue");
        v.r329_cow_scratch=&scratch;v.r329_cow_scratch_bytes=sizeof(scratch);
        v.entities.user=&v;v.entities.validate=check_entity;
        v.entities_enabled=v.event_payloads_enabled=v.delete_transactions_enabled=1;
        v.sparse_numeric_arrays_enabled=v.owned_numeric_delete_enabled=1;
        v.array_count=1;v.array_entry_count=0;memset(v.arrays,0,sizeof(v.arrays));
        reference(&v.game_array_root,1);array_index_rebuild55(&v);
        v.task_count=1;t=v.tasks;t->status=TASK_READY;t->depth=1;f=t->frames;
        f->classic=GSC_RUNTIME_CALLOC(1,sizeof(*f->classic));assert(f->classic);
        a.kind=V_ENTITY;a.entity=(GscEntityRef){43,7,10};b=a;b.entity.slot=8;
        retiredMode=0;path.count=1;path.keys[0].kind=V_NUMBER;
        assert(array_lvalue_commit(&v,t,f,&path,&a,0,1)&&frame_local_read(&v,f,0,&queue));
        path.base=queue;path.keys[0].number=1;
        assert(array_lvalue_commit(&v,t,f,&path,&b,0,1));
        retiredMode=mode?mode:1;
        path.keys[0].number=0;
        assert(array_read_key(&v,queue.array,path.keys,1,&value));
        assert(object_reference_compare(&v,T_NE,&value,&b,1,&cmp)&&cmp.number==1);
        strcpy(root.name,"survivors");path.base=empty;
        switch(mode){
        case 1:++value.entity.epoch;break;
        case 2:++value.entity.slot;++value.entity.slot;break;
        case 3:--value.entity.generation;break;
        case 4:value.entity.generation=0;break;
        case 5:value.entity.epoch=0;break;
        case 6:value.entity.slot=GSC_MAP_ENTITY_SLOTS;v.array_entries[0].value=value;break;
        case 7:v.delete_transactions_enabled=0;break;
        case 8:strcpy(root.name,"game");path.base=v.game_array_root;break;
        case 9:assert(frame_local_store(&v,f,0,&empty,1));break;
        case 10:v.event_payloads_enabled=0;break;
        case 14:v.r238_array_value_cow_enabled=0;break;
        case 15:value.kind=V_STRUCT;break;
        case 16:value.kind=V_NODE;break;
        case 17:value.kind=V_VEHICLE_NODE;break;
        case 18:value.kind=V_HUDELEM;break;
        }
        count=v.array_count;entries=v.array_entry_count;
        memcpy(saved,v.array_entries,(size_t)entries*sizeof(*saved));
        ok=array_lvalue_commit(&v,t,f,&path,&value,0,1);
        if(mode){
            assert(!ok&&v.error[0]&&f->local_count==1&&!v.state_scratch);
            assert(v.array_count==count&&v.array_entry_count==entries);
            assert(!memcmp(saved,v.array_entries,(size_t)entries*sizeof(*saved)));
        }else{
            assert(ok&&!v.error[0]&&f->local_count==2);
            assert(frame_local_read(&v,f,1,&next)&&array_read_key(&v,next.array,path.keys,1,&copy));
            assert(copy.kind==V_ENTITY&&state_ref_equal(&copy.entity,&a.entity));
            assert(object_reference_compare(&v,T_EQ,&copy,&a,1,&cmp)&&cmp.number==1);
            ++a.entity.generation;
            assert(object_reference_compare(&v,T_EQ,&copy,&a,1,&cmp)&&!cmp.number);
            assert(bridge_export_value(&v,&copy,&arg,1)&&
                   bridge_isdefined_callback(&v,&arg,1,&native,NULL,0)&&!native.number);
            assert(bridge_export_value(&v,&a,&arg,1)&&
                   bridge_isdefined_callback(&v,&arg,1,&native,NULL,0)&&native.number==1);
            /* A second reference forces a real clone. Only its new
             * member may name the replacement allocation. */
            slot=frame_local_reserve(&v,f,"alias",1);
            assert(slot==2&&frame_local_store(&v,f,slot,&next,1));
            path.base=next;path.keys[0].number=1;
            assert(array_lvalue_commit(&v,t,f,&path,&a,0,1)&&frame_local_read(&v,f,1,&queue));
            assert(queue.array!=next.array&&array_read_key(&v,queue.array,path.keys,1,&value));
            assert(state_ref_equal(&value.entity,&a.entity));
            path.keys[0].number=0;
            assert(array_read_key(&v,queue.array,path.keys,1,&value)&&state_ref_equal(&value.entity,&copy.entity));
            v.state_enabled=1;
            assert(!state_field_receiver(&v,&copy,"origin",1)&&strstr(v.error,"stale"));
        }
        frame_release(f);
    }
    puts("PASS queued death observers, inert entity identity, reused slot and 18 refused stores");
}
int main(void){
    check_retained_entities();
    check_statement_child_collection();
    check_catalog_children();
    check_hud_and_binding_tokens();
    check_results_depth();check_wait_workspace();check_wait_result_groups();check_field_bits();check_pair_store();check_cow_directory();check_wait_directory();check_empty_wait();check_identity();check_tail();check_move();check_invalid();check_interleaved();check_root_log();check_pending();
    puts("PASS array roots identity tail compaction sparse remap validation pins");return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        # Observe actual root walks in this temporary test translation unit.
        unit = path / "src/game/cod1_gsc/gsc_vm_array_collect.inc"
        code = unit.read_text(encoding="utf-8")
        site = "static void array_collect_roots(GscRuntime *r,ArrayCollection *c) {"
        if code.count(site) != 1:
            raise RuntimeError("array root walker changed")
        # Make stale scratch visible even when the OS handed out zeroed pages.
        for anchor, fill in (
            ("    memset(c.marked,0,(size_t)r->array_count);", "memset(&c,0xa5,sizeof(c));"),
            ("    memset(head,0,active);memset(tail,0,active);",
             "memset(head,0x35,sizeof(head));memset(tail,0x72,sizeof(tail));memset(next,0x95,sizeof(next));"),
        ):
            assert code.count(anchor) == 1
            code = code.replace(anchor, "    " + fill + "\n" + anchor)
        unit.write_text(code.replace(site, site + "\n    ++rootPasses;"), encoding="utf-8")
        cow = (path / "src/game/cod1_gsc/gsc_vm_array_cow_r238.inc").read_text(encoding="utf-8")
        eager = cow[cow.index("static int r238_array_cow_commit("):]
        eager = eager[:eager.index("\n}") + 2].replace("r238_array_cow_commit(", "r238_eager_commit(")
        select = "shortStore=path->count<=2&&value->kind!=V_ARRAY;"
        # Reconstruct the eager container and member transaction as the oracle.
        for anchor, replacement in (
            (select, "shortStore=0;"),
            ("oldArrays=s->arrays;", "oldArrays=s->arrays;memcpy(s->containers,r->arrays,(size_t)s->arrays*sizeof(*s->containers));"),
            ("if(owner<=(uint32_t)oldArrays){", "if(0){"),
            ("if(!r238_cow_references_bound(r,path,refs,line,1))", "if(!r238_cow_references_reference(r,path,refs,line))"),
        ):
            assert eager.count(anchor) == 1, anchor
            eager = eager.replace(anchor, replacement)
        publish = eager.index(" for(n=0;n<changedCount;n++)")
        tail = eager.index(" /* Staged changes remain private", publish)
        eager = eager[:publish] + " memcpy(r->arrays,s->containers,(size_t)s->arrays*sizeof(*r->arrays));\n" + eager[tail:]
        (path / "eager.inc").write_text(eager, encoding="utf-8")
        (path / "arrays.c").write_text(TEST, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "arrays.c", "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "arrays.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
