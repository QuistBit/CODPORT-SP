from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0463')
prev=w.parent/'iteration-0462'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0462/BUILD_INPUTS.json').read_bytes())
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1926
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def new(name,file):
    put(root/name,(read(w/file).rstrip()+'\n').encode())
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
def add(marker,after):return marker,marker+'\n'+after
def before_line(marker,pre):return marker,pre+'\n'+marker
new(v+'gsc_vm_event_order.inc','order.inc')
edit(v+'gsc_fixture.c',
     ('typedef struct { int status, depth, retired_depth, wake_ms,cadence_event_resume; uint64_t serial,frame_sequence;',
      'typedef struct GscEventTask { int status, depth, retired_depth, wake_ms,cadence_event_resume; struct GscEventTask *delivery_next; uint64_t serial,frame_sequence;'))
edit(v+'gsc_vm_endon.inc',
    (''' * the task's current sleep or payload wait. A notification first retires every
 * matching task, then delivers values only to the remaining ordinary waiters.''',
     ''' * the task's current sleep or payload wait. An executing R237 source
 * consumes its subscription without retiring a nonexistent parked stack.'''),
    ('static int endon_matches_owner(const GscRuntime *r,const Task *task,',
     'static int endon_position(const GscRuntime *r,const Task *task,'),
    ('int k;if(!r->endon_enabled||task->status==TASK_DEAD)return 0;',
     'int k;if(!r->endon_enabled||task->status==TASK_DEAD)return -1;'),
    ('''(!owner||entity_ref_equal(&s->owner,owner)))return 1;
    }
    return 0;
}
static int endon_matches(''',
'''(!owner||entity_ref_equal(&s->owner,owner)))return k;
    }
    return -1;
}
static int endon_matches_owner(const GscRuntime *r,const Task *task,
                         const GscEntityRef *owner,const char *event,uint32_t object) {
    return endon_position(r,task,owner,event,object)>=0;
}
static int endon_matches('''),
    ('        if(endon_matches_owner(r,task,owner,event,object)) {',
'''        int pos=endon_position(r,task,owner,event,object);
        if(pos>=0) {
            /* The live interpreter has no archived continuation to kill.
             * Keep the frame and unrelated subscriptions. Queued READY
             * tasks already have a saved continuation and still cancel. */
            if(r->r237_frame_buckets_enabled&&r->advancing&&r->executing_task==task&&
               task->status==TASK_READY&&task->depth>0&&!task->r237_enqueued&&
               !task->wait_archive&&!task->context_retired){
                int remain=--task->endon_count-pos;
                if(remain)memmove(task->endon+pos,task->endon+pos+1,(size_t)remain*sizeof(task->endon[0]));
                memset(task->endon+task->endon_count,0,sizeof(task->endon[0]));
                continue;
            }'''))
registration=[('if(r->blast_enabled&&r->next_blast_wait_serial==UINT64_MAX)',
               'if((r->blast_enabled||r->r237_frame_buckets_enabled)&&r->next_blast_wait_serial==UINT64_MAX)'),
              ('blast wait registration serial exhausted','event registration serial exhausted'),
              ('if(r->blast_enabled)task->blast_wait_serial=r->next_blast_wait_serial++;',
               'if(r->blast_enabled||r->r237_frame_buckets_enabled)task->blast_wait_serial=r->next_blast_wait_serial++;')]
edit(v+'gsc_vm_waittillmatch.inc',*registration)
edit(v+'gsc_vm_event_payloads.inc',*registration,
    before_line('static int payload_deliver_owner(GscRuntime *r,const GscEntityRef *owner,const char *event,',
                '#include "gsc_vm_event_order.inc"'),
    add('    int n,k,awakened=0,queued=0,compact_count=0;', '    Task *batch=NULL;int unordered=0;'),
    before_line('        if(r->r237_frame_buckets_enabled){if(task->r237_enqueued){rfail(r,line,"R237 waiter already queued");return -1;}queued++;}',
'''        if(r->r237_frame_buckets_enabled&&(!task->blast_wait_serial||task->delivery_next)){
            rfail(r,line,"missing wait identity or active payload link");return -1;
        }'''),
    ('''    for(n=0;n<r->task_count;n++) {
        Task *task=task_at(r,n);Frame *frame;
        if(!payload_matches_owner(task,owner,event,object)||!blast_waiter_selected(task,selected))continue;
        if(!waittillmatch_matches(task,values,count))continue;''',
'''    if(queued>1){
        for(n=0;n<r->task_count;n++){
            Task *t=task_at(r,n);
            if(!payload_matches_owner(t,owner,event,object)||!blast_waiter_selected(t,selected)||
               !waittillmatch_matches(t,values,count))continue;
            if(batch&&batch->blast_wait_serial>t->blast_wait_serial)unordered=1;
            t->delivery_next=batch;batch=t;
        }
        if(unordered)batch=payload_descending(batch);
    }
    n=0;
    while(queued>1?batch!=NULL:n<r->task_count){
        Task *task;Frame *frame;
        if(queued>1)task=payload_pop(&batch);
        else {
            task=task_at(r,n++);
            if(!payload_matches_owner(task,owner,event,object)||!blast_waiter_selected(task,selected))continue;
            if(!waittillmatch_matches(task,values,count))continue;
        }'''),
    add('release_payload:', '    while(batch)payload_pop(&batch);'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1927 and len(changes)==5,len(changes)
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
