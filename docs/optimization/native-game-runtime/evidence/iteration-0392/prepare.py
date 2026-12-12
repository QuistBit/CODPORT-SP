"""Prepare the E0394 Actor field journal over the exact E0393 layer."""
from pathlib import Path
import hashlib,json,shutil

w=Path('build/native-game-runtime/iteration-0392')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0391/candidate-src'
stage=w/'candidate-src'
game=Path('src/game')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def apply(name, changes):
    p=game/name
    data=(base/p).read_bytes()
    for before,after in changes:
        x=before.encode()
        if x not in data:
            x=x.replace(b'\n',b'\r\n')
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    (stage/p).write_bytes(data)
if __name__=='__main__':
    source=index(base)
    assert aggregate(source)['sha256']=='b68190e70768d2854289bee8f65709a1738a5a8e01d2a958164f4c3a8a60ae3c'
    if not stage.exists():shutil.copytree(base,stage)
    def host(name):
        return 'gsc_host/g_cod1_actor_'+name+'.inc'
    immediate=(base/game/host('immediate_host')).read_text()
    i=immediate.index('typedef struct {int known144,')
    projection=immediate[i:immediate.index('static GscActorAnimationHost',i)]
    apply(host('immediate_host'),[(projection,'')])
    apply('g_cod1_actor_scripted_controller.h',[
        ('int force250,currentSource,currentCategory,resumed4;',
         'int force250,currentSource,resumed4;\n uint32_t lastCategory258,requestedCategory260;'),
        ('unsigned char nativeClass268;', 'unsigned char nativeClass268,requestedClass269;')])
    category="""/* GAME 57230, 57550, 57580 -> 570D0. Work on the controller's
 * staged allocation. Keep the pending request until MAIN service returns. */
static void ActorSelectCategory(cod1ActorRecord_t *a,uint32_t category,
                                unsigned char kind,int keep) {
    cod1ActorScriptedController_t *m=&a->scriptedController;
    uint32_t previous=a->defaults.allocation.cell025c;
    m->requestedCategory260=keep?previous:(a->nativeMode264?a->nativeMode264:category);
    m->requestedClass269=keep?m->nativeClass268:kind;
    if(previous!=m->requestedCategory260) {
        a->defaults.allocation.cell025c=m->requestedCategory260;
        if(m->requestedCategory260==1) {
            memset(a->nativeData.orientation.history,0,sizeof(a->nativeData.orientation.history));
            a->nativeData.entity.nativeEntityFlags&=~UINT32_C(0xc);
        }
    }
    m->nativeClass268=m->requestedClass269;
}

static void ActorFinishCategory(cod1ActorRecord_t *a) {
    cod1ActorScriptedController_t *m=&a->scriptedController;
    m->lastCategory258=m->requestedCategory260;
    m->requestedCategory260=0;
}"""
    apply(host('registry'),[
        ('uint32_t orientAngles138[3];','uint32_t orientWord130,orientAngles138[3];'),
        ('} cod1ActorRecord_t;\n','} cod1ActorRecord_t;\n\n'+projection+'\n'+category+'\n')])
    apply('gsc_host/g_cod1_navigation_actor_input.inc',[
        ('a->scriptedController.currentCategory','(int)a->defaults.allocation.cell025c')])
    apply(host('may_move'),[('hit->scriptedController.currentCategory','(int)hit->defaults.allocation.cell025c')])
    apply(host('locomotion_select'),[
        ('critical?m->currentCategory:', 'critical?(int)a->defaults.allocation.cell025c:'),
        ('changed=m->currentSource!=source;','ActorSelectCategory(a,(uint32_t)category,1,critical);\n changed=m->currentSource!=source;'),
        ('m->nativeClass268=1;m->force250=0;', 'm->force250=0;'),
        ('m->currentCategory=a->nativeMode264?(int)a->nativeMode264:category;','ActorFinishCategory(a);')])
    apply(host('scripted_controller'),[
        ('m->currentCategory!=4','a->defaults.allocation.cell025c!=4'),
        ('changed=m->force250||m->currentSource!=4;','ActorSelectCategory(a,4,0,0);\n changed=m->force250||m->currentSource!=4;'),
        ('m->currentCategory=4;m->force250=0;','m->force250=0;'),
        ('}else if(!m->selectionSerial)goto done;\n ++m->revision;memset(&result,0,sizeof(result));',
         '}else if(!m->selectionSerial)goto done;\n ActorFinishCategory(a);\n ++m->revision;memset(&result,0,sizeof(result));')])
    fields=r"""/* Seven native transfer spans. The two bytes before lifeWords are
 * padding. No native pointers, overlay casts or float conversions.
 * Port-only projections are retained separately from the native bytes. */
typedef struct {
    unsigned char image[0x180];
    vec3_t origin,angles;
    int unavailable;
    int present,known144,knownAngle,tick;
    uint32_t cache138,cache13c,cache140;
} C1ActorReserveFields;

static int ActorReserveProjection(const C1GARecord *r) {
    const C1AIRecord *p=cod1ActorImmediate+r->lease.actorIndex;
    if(!p->runtime)return !p->catalog && !p->known144 && !p->knownAngle;
    return p->runtime==r->runtime && p->catalog==r->catalog &&
        !memcmp(&p->lease,&r->lease,sizeof(r->lease));
}

/* Both directions have the same compile-time checked field list. */
static void ActorReserveTransfer(C1ActorReserveFields *f,const C1GARecord *r,int restore) {
    cod1ActorRecord_t *a=cod1Actors+r->lease.actorIndex;
    cod1ActorOrientationDefaults_t *o=&a->nativeData.orientation;
    cod1ActorScriptedController_t *m=&a->scriptedController;
    C1AIRecord *p=cod1ActorImmediate+r->lease.actorIndex;
    gentity_t *ent=g_entities+r->lease.entity.slot;
#define C1_RESERVE_CELL(offset,bytes,cell) do { \
    (void)sizeof(char[sizeof(cell)==(bytes) && (offset)+(bytes)<=sizeof(f->image)?1:-1]); \
    if(restore)memcpy(&(cell),f->image+(offset),(bytes)); \
    else memcpy(f->image+(offset),&(cell),(bytes)); \
} while(0)
    C1_RESERVE_CELL(0,4,a->defaults.allocation.cell025c);
    C1_RESERVE_CELL(4,4,m->requestedCategory260);
    C1_RESERVE_CELL(8,4,a->nativeMode264);
    C1_RESERVE_CELL(12,1,m->nativeClass268);
    C1_RESERVE_CELL(13,1,m->requestedClass269);
    C1_RESERVE_CELL(0x10,264,a->defaults.lifeWords);
    C1_RESERVE_CELL(0x118,4,a->defaults.allocation.cell0134);
    C1_RESERVE_CELL(0x11c,12,a->orientAngles138);
    C1_RESERVE_CELL(0x128,4,p->cell0144);
    C1_RESERVE_CELL(0x12c,4,a->defaults.allocation.cell0120);
    C1_RESERVE_CELL(0x130,4,o->pitch);
    C1_RESERVE_CELL(0x134,4,o->yaw);
    C1_RESERVE_CELL(0x138,4,o->yawCopy);
    C1_RESERVE_CELL(0x13c,4,a->orientWord130);
    C1_RESERVE_CELL(0x140,4,a->desiredAngle148);
    C1_RESERVE_CELL(0x144,12,ent->r.currentOrigin);
    C1_RESERVE_CELL(0x150,12,ent->r.currentAngles);
    C1_RESERVE_CELL(0x15c,12,o->lookforward);
    C1_RESERVE_CELL(0x168,12,o->lookright);
    C1_RESERVE_CELL(0x174,12,o->lookup);
#undef C1_RESERVE_CELL
    if(restore) {
        memcpy(a->nativeData.entity.origin,f->origin,sizeof(f->origin));
        memcpy(a->nativeData.entity.angles,f->angles,sizeof(f->angles));
        a->desiredAngleUnavailable=f->unavailable;
        p->known144=f->known144;
        p->knownAngle=f->knownAngle;
        p->tick=f->tick;
        p->cell0138=f->cache138;
        p->cell013c=f->cache13c;
        p->cell0140=f->cache140;
        if(!f->present) {
            memset(&p->lease,0,sizeof(p->lease));
            p->runtime=p->catalog=0;
        }
    } else {
        memcpy(f->origin,a->nativeData.entity.origin,sizeof(f->origin));
        memcpy(f->angles,a->nativeData.entity.angles,sizeof(f->angles));
        f->unavailable=a->desiredAngleUnavailable;
        f->present=p->runtime!=0;
        f->known144=p->known144;
        f->knownAngle=p->knownAngle;
        f->tick=p->tick;
        f->cache138=p->cell0138;
        f->cache13c=p->cell013c;
        f->cache140=p->cell0140;
    }
}"""
    apply(host('reserve'),[
        ('typedef struct {\n    cod1ActorReadPhase_t phase;',
         fields+'\n\ntypedef struct {\n    C1ActorReserveFields fields;\n    cod1ActorReadPhase_t phase;'),
        ('if(!actor->nativeDataInitialized || actor->modelBusy',
         'if(!ActorReserveProjection(r) || !actor->nativeDataInitialized || actor->modelBusy'),
        ('&& topology==s->topology &&','&& topology==s->topology &&\n        (!s->fields.present || cod1ActorImmediate[r->lease.actorIndex].runtime) &&'),
        ('    s->record=r;', '    ActorReserveTransfer(&s->fields,r,0);\n    s->record=r;'),
        ('    if(!C1XAnimApply(&tx))goto fail;', '    if(!C1XAnimApply(&tx))goto fail;\n    ActorReserveTransfer(&s->fields,r,1);')])
    for name in ['frame_probe.c','session_probe.c','build_frame.cmd','extract.py','build_game.cmd']:
        path=e/name
        if path.exists() and path.resolve()!=(w/name).resolve():
            # PowerShell terminated the compiler fixtures with one CRLF.
            data=path.read_text().rstrip('\n').encode()+b'\r\n'
            dest=w/name
            if dest.exists():
                if dest.read_bytes()!=data:
                    raise RuntimeError(f'Preserving different local file {dest}')
            else:
                dest.write_bytes(data)
    candidate=index(stage)
    manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
              'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
    (w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
    print(len(manifest['changed']),manifest['source_hash_set'])
