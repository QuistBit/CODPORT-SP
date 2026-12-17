"""M07. Exact-input observation overlay. No writes to the input tree."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).parent
PINS=json.loads((HERE/'pins.json').read_bytes())
HOST='src/game/gsc_host/g_cod1_actor_'
GOAL=HOST+'goal.inc'
SELECT=HOST+'scripted_controller.inc'
IMPL=HOST+'placed_init.inc'
VM='src/game/cod1_gsc/gsc_vm_actor_goal.inc'
FILES=(GOAL,SELECT,IMPL,VM)

def sha(b):return hashlib.sha256(b).hexdigest()

# Each word is copied immediately. No borrowed pointers in a saved sample.
GROUPS={
 'I':dict(t='level.time',game='level.framenum',clock='f->frame',tick='f->tick',
          opened='f->open',done='f->done',epoch='l->entity.epoch',slot='l->entity.slot',
          birth='l->entity.generation',lease='l->serial',actor='i',sent='l->sentientIndex',
          assigned='a->goal.assigned',assignment='a->goal.assignment',changed='a->goal.changed',
          ne='a->goal.node.epoch',ng='a->goal.node.generation',node='a->goal.node.index',
          stationary='a->stationaryGoal',runtime='m->runtime',init='m->initTask'),
 'P':{**{k+axis:'@'+v+'['+str(j)+']' for k,v in (
          ('world','g_entities[l->entity.slot].r.currentOrigin'),('native','a->nativeData.entity.origin'),
          ('goal','a->goal.position'),('raw','s->rawGoal.position')) for j,axis in enumerate('XYZ')},
      'yaw':'@s->defaults.cell0020','radius':'@s->defaults.goalradius','square':'@s->defaults.goalradiusSquared',
      'path':'a->defaults.pathWords[(0x6f4-0x374)/4]','cursor':'a->defaults.pathWords[(0x6f8-0x374)/4]>>16',
      'claim':'s->rawGoal.node0040','chain':'s->node0044','destination':'s->rawGoal.node004c',
      'inRange':'a->rawGoalCell078f','active':'a->motion.active','moving':'a->motion.moving',
      'arrived':'a->motion.arrived','blocked':'a->motion.blocked','adopted':'a->motion.assignment',
      'notified':'a->motion.notified','route':'a->motion.route.phase','length':'a->motion.route.length',
      'next':'a->motion.route.cursor'},
 'A':dict(source='m->currentSource',selection='m->selectionSerial',selectedFrame='m->lastSelectionFrame',
          depth='a->critical.top',queue='a->critical.command_count',record='owned',clip='owned?p->value.clip:0',
          end='owned?p->endOrdinal:0',queued='queued',tree='f->identity',leaseMatch='matched',
          bound='owned?p->mapIdentity:0',boundReg='owned?p->mapRegistration:0',
          boundGen='owned?p->mapSlot:0',leaf='leaf',present='row!=NULL',
          row='row?row->slot:0',generation='row?row->generation:0',reg='row?row->registrationGeneration:0',
          phase='@row->server.phase',weight='@row->server.currentWeight',target='@row->server.goalWeight',
          flags='a->nativeData.entity.nativeEntityFlags',mode='a->nativeMode264')
}
VM_FIELDS=dict(logical='r->now_ms',clock='r->r237_frame_generation',runtime='r->array_token',
    epoch='q.entity.epoch',slot='q.entity.slot',birth='q.entity.generation',ne='q.node.epoch',
    ng='q.node.generation',node='q.node.index',line='line',task='r->executing_task?r->executing_task->serial:0',
    main='m07Main?m07Main->task_serial:0',receipt='m07Main?m07Main->receipt:0',
    selection='m07Main?m07Main->selection:0',lease='m07Main?m07Main->actor_serial:0')
FIELDS={k:v for group in GROUPS.values() for k,v in group.items()}

def emit(tag,fields,host=True):
    fmt='[M07 '+tag+']'+(' id=%u stage=%u' if host else '')
    args=['id','stage'] if host else []
    worst=len(fmt)+20
    for name,expr in fields.items():
        fp=expr.startswith('@')
        fmt+=' '+name+('=%08x' if fp else '=%llu')
        value='v->v_'+name if host else expr
        args.append(('(unsigned)' if fp else '(unsigned long long)')+'('+value+')')
        worst+=len(name)+2+(8 if fp else 20)
    if worst>980:raise ValueError('oversize '+tag)
    return ' G_Printf("'+fmt+'\\n",\n  '+',\n  '.join(args)+');'

DECL="""
typedef struct {
 unsigned long long """+', '.join('v_'+k for k in FIELDS)+""";
} M07Sample;
typedef struct { uint64_t epoch,serial; unsigned slot,birth,id; } M07Watch;
static M07Watch m07Watch[COD1_ACTOR_CAPACITY];
static unsigned m07Count;
static uint64_t m07Epoch;
static void M07Read(const cod1ActorLease_t*,M07Sample*);
static void M07Print(unsigned,unsigned,const M07Sample*);
static void M07Next(const cod1ActorLease_t*);
"""
BEFORE="""
    {
        M07Sample prior07;
        unsigned id07=0;
        if(!placed.status && cod1Actors[lease.actorIndex].scriptedController.entered){
            if(m07Epoch!=lease.entity.epoch){m07Epoch=lease.entity.epoch;m07Count=0;}
            if(m07Count<16){
                id07=++m07Count;
                M07Read(&lease,&prior07);
            }
        }
"""
AFTER="""
        M07Watch *watch07=m07Watch+lease.actorIndex;
        watch07->id=0;
        if(id07){
            M07Sample final07;
            M07Read(&lease,&final07);
            watch07->epoch=lease.entity.epoch;watch07->serial=lease.serial;
            watch07->slot=lease.entity.slot;watch07->birth=lease.entity.generation;watch07->id=id07;
            M07Print(id07,0,&prior07);
            M07Print(id07,1,&final07);
            if(id07==16)G_Printf("[M07 LIMIT] host\\n");
        }
    }
"""
ENTRY="""
 if(kind==C1CTRL_SELECT)M07Next(&o->lease);
"""
IMPL_HEAD="""
static unsigned M07Bits(const float *p){unsigned u;memcpy(&u,p,4);return u;}
static void M07Read(const cod1ActorLease_t*l,M07Sample*v){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const C1NormalRecord*p=cod1NormalRecords[i];
 const C1MapQueued*cq=&cod1MapTrees.projection[i].queued;
 const c1XAnimTree_t*tree=&cod1ActorXAnim[i].tree;
 const c1XAnimRow_t*row=NULL;
 const unsigned matched=f->selected&&!memcmp(&f->lease,l,sizeof(*l));
 const unsigned owned=p&&p->present&&!memcmp(&p->lease,l,sizeof(*l));
 const unsigned queued=matched&&cq->lease==l->serial&&cq->identity==f->identity&&cq->selection?cq->ordinal:0;
 const unsigned leaf=owned?(p->value.clip?p->value.clip:p->endOrdinal):queued;
 if(matched&&f->identity&&f->identity==cod1ActorXAnim[i].identity&&leaf&&leaf<tree->count&&
    tree->slots&&tree->rows&&tree->slots[leaf]&&tree->slots[leaf]<=tree->capacity){
    const c1XAnimRow_t *candidate=tree->rows+tree->slots[leaf];
    if(candidate->ordinal==leaf&&candidate->slot==tree->slots[leaf])row=candidate;
 }
"""
IMPL_TAIL="""
}
static void M07Next(const cod1ActorLease_t*l){
 M07Watch*w=m07Watch+l->actorIndex;
 if(w->id){
    const unsigned id=w->id;
    w->id=0;
    if(w->epoch==l->entity.epoch&&w->serial==l->serial&&w->birth==l->entity.generation&&w->slot==l->entity.slot){
        M07Sample v;
        M07Read(l,&v);M07Print(id,2,&v);
    }
 }
}
"""
def implementation():
    statements=[]
    for name,expr in FIELDS.items():
        if expr.startswith('@'):
            raw='M07Bits(&'+expr[1:]+')'
            expr='row?'+raw+':0' if expr.startswith('@row') else raw
        statements.append(' v->v_'+name+'=(unsigned long long)('+expr+');')
    return (IMPL_HEAD+'\n'.join(statements)+'\n}\nstatic void M07Print(unsigned id,unsigned stage,const M07Sample*v){\n'
            +'\n'.join(emit(k,v) for k,v in GROUPS.items())+IMPL_TAIL)
VM_CODE="""
    if(!q.positional && r->map_actor_animations_enabled){
        static uint64_t m07Runtime;
        static unsigned m07Calls;
        if(m07Runtime!=r->array_token){m07Runtime=r->array_token;m07Calls=0;}
        if(m07Calls<32){
            unsigned j07;
            const R243ControllerMainOwner*m07Main=NULL;
            for(j07=0;j07<sizeof(r->r243_controller_main)/sizeof(r->r243_controller_main[0]);++j07){
                const R243ControllerMainOwner*x07=r->r243_controller_main+j07;
                if(x07->used&&x07->runtime==r->array_token&&x07->entity.slot==q.entity.slot&&
                   x07->entity.epoch==q.entity.epoch&&x07->entity.generation==q.entity.generation){
                    m07Main=x07;break;
                }
            }
"""+emit('V',VM_FIELDS,False)+"""
            if(++m07Calls==32)G_Printf("[M07 LIMIT] vm\\n");
        }
    }
"""

def anchors():
    return {
      GOAL:[('static int ActorGoalInvoke(',False,DECL),
            ('cod1Sentients[lease.sentientIndex].defaults.cell0020=placed.status==1?',False,BEFORE),
            ('cod1Actors[lease.actorIndex].goal=goal;',True,AFTER)],
      SELECT:[('if(!C1ObserveInit("ActorGoalLease(ref,&o->lease)"',True,ENTRY)],
      IMPL:[('#include "g_cod1_actor_map_update.inc"',True,implementation())],
      VM:[('if(finished<0){r->entity_method_busy=0;return finished==-2;}',True,VM_CODE)]}

def plan(root,version='E0640'):
    """Return insertions without invoking compiler or modifying any input."""
    pins=PINS[version]
    files={name:(Path(root)/name).read_bytes() for name in pins}
    for path,data in files.items():
        if sha(data)!=pins[path]:raise ValueError('input mismatch '+path)
    out={}
    for path,rows in anchors().items():
        src=files[path]
        lines=src.splitlines(keepends=True)
        actions=[]
        for prefix,after,block in rows:
            found=[i for i,line in enumerate(lines) if line.lstrip().startswith(prefix.encode())]
            if len(found)!=1:raise ValueError('unexpected anchor '+path+' '+prefix)
            i=found[0]
            nl='\r\n' if lines[i].endswith(b'\r\n') else '\n'
            off=sum(map(len,lines[:i+int(after)]))
            actions.append(dict(offset=off,line=i+1,after=after,insert=block.replace('\n',nl)))
        result=apply(src,pins[path],actions)
        out[path]=dict(before=pins[path],after=sha(result),actions=actions)
    return out

def apply(data,expected,actions):
    if sha(data)!=expected:raise ValueError('overlay input changed')
    for action in sorted(actions,key=lambda a:a['offset'],reverse=True):
        i=action['offset']
        if not 0<i<=len(data) or data[i-1]!=10:raise ValueError('non-line insertion')
        data=data[:i]+action['insert'].encode('ascii')+data[i:]
    return data

def parse(line):
    """Decode one M07 line. Reject broken or ambiguous numeric fields."""
    import re,struct
    if '[M07 ' not in line:return None
    tail=line.split('[M07 ',1)[1].strip()
    if tail in ('LIMIT] vm','LIMIT] host'):return dict(limit=tail.split()[-1])
    tag,sep,payload=tail.partition('] ')
    if not sep or tag not in (*GROUPS,'V'):raise ValueError('record type')
    spec=VM_FIELDS if tag=='V' else {'id':'','stage':'',**GROUPS[tag]}
    tokens=payload.split()
    if len(tokens)!=len(spec):raise ValueError('record length')
    record=dict(tag=tag)
    for (field,expr),token in zip(spec.items(),tokens):
        key,eq,raw=token.partition('=')
        if key!=field or not eq:raise ValueError('field '+field)
        if expr.startswith('@'):
            if not re.fullmatch('[0-9a-fA-F]{8}',raw):raise ValueError('float bits')
            record[field]=dict(bits=raw.lower(),value=struct.unpack('>f',bytes.fromhex(raw))[0])
        else:
            if not re.fullmatch('[0-9]{1,20}',raw) or int(raw)>=2**64:raise ValueError('integer')
            record[field]=int(raw)
    if tag!='V' and (not 1<=record['id']<=16 or record['stage']>2):raise ValueError('stage')
    return record

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('input',type=Path)
    parser.add_argument('--version',choices=tuple(PINS),default='E0640')
    parser.add_argument('--parse',action='store_true')
    opt=parser.parse_args()
    if opt.parse:
        with opt.input.open(encoding='utf-8',errors='replace') as f:
            for n,line in enumerate(f,1):
                found=parse(line)
                if found:print(json.dumps(dict(logline=n,**found),allow_nan=False))
    else:print(json.dumps(plan(opt.input,opt.version)))
