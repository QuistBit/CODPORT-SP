"""Prepare the E0403 contact reads over the exact E0402 layer."""
from pathlib import Path
import hashlib,json,shutil

w=Path('build/native-game-runtime/iteration-0401')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0400/candidate-src'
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
    assert aggregate(source)['sha256']=='a8d2a49bb15487845e72e10d30c7c51933d4f43e01a1201112f9f93016017fe1'
    if not stage.exists():shutil.copytree(base,stage)
    def host(name):
        return 'gsc_host/g_cod1_actor_'+name+'.inc'
    vm='cod1_gsc/'
    def impl(name):
        return (e/name).read_text(encoding="utf-8").strip()
    def before(anchor,name):
        return (anchor,impl(name)+'\n\n'+anchor)
    apply(host('registry'),[
        ('typedef struct { uint64_t serial;GscEntityRef owner; } Cod1ObservationTarget;', '''typedef struct { GscEntityRef ref;uint64_t actorSerial; } C1ContactOwner;
typedef struct { C1ContactOwner hit,ground; } C1ContactPair;
typedef struct { uint64_t serial;GscEntityRef owner; } Cod1ObservationTarget;'''),
        ('    Cod1ObservationTarget avoidance778;', '    Cod1ObservationTarget avoidance778;\n    C1ContactPair contacts;'),
        ('    memset( life, 0, sizeof( a->defaults.lifeWords ) );','    memset( life, 0, sizeof( a->defaults.lifeWords ) );\n    memset(&a->contacts,0,sizeof(a->contacts));')])
    apply('g_cod1_path_entity_host.h',[('int G_Cod1PathEntityRead(', 'int G_Cod1ContactFlags(const GscEntityRef *,uint32_t *);\nint G_Cod1PathEntityRead(')])
    apply('g_cod1_path_entity_registry.inc',[
        ('int G_Cod1PathEntityRead(const GscEntityRef*input,uint32_t*out){',
         'static int Cod1EntityFlagRead(const GscEntityRef*input,uint32_t*out,int contact){'),
        ('*out=actor.flags&0x3000u;', '*out=actor.flags&(contact?0x4000u:0x3000u);'),
        (' *out=r->flags;return 1;\n}', ''' *out=contact?(r->flags&0x4000u):r->flags;return 1;
}
int G_Cod1PathEntityRead(const GscEntityRef*input,uint32_t*out){
 return Cod1EntityFlagRead(input,out,0);
}
int G_Cod1ContactFlags(const GscEntityRef*input,uint32_t*out){
 return Cod1EntityFlagRead(input,out,1);
}''')])
    apply(host('reserve'),[
        ('    int unavailable,alive;', '    int unavailable,alive;\n    C1ContactPair contacts;'),
        ('        a->alive=f->alive;', '        a->alive=f->alive;\n        a->contacts=f->contacts;'),
        ('        f->alive=a->alive;', '        f->alive=a->alive;\n        f->contacts=a->contacts;'),
        ('    a->defaults.lifeWords[6]=(old.ground', '    memset(&a->contacts.ground,0,sizeof(a->contacts.ground));\n    a->defaults.lifeWords[6]=(old.ground'),
        before('/* The receiver can be in a death script.', 'contact.inc'),
        ('void *context,int *resume) {\n    C1GARecord *r,before;', 'void *context,GscActorMethodReply *reply) {\n    int *resume=reply?&reply->integer:NULL;\n    C1GARecord *r,before;'),
        ('    if(!resume || !q || !frame', '''    if(q && q->method>=GSC_ACTOR_GET_GROUND_TYPE && q->method<=GSC_ACTOR_IS_DEFLECTED)
        return ActorContactRead(q,frame,context,reply);
    if(!resume || !q || !frame''')])
    apply('g_cod1_actor_read_phase.h',[('const char *G_Cod1ActorPredictionInvoke(const struct GscActorMethodRequest *,uint64_t,void *,int *);',
        'struct GscActorMethodReply;\nconst char *G_Cod1ActorPredictionInvoke(const struct GscActorMethodRequest *,uint64_t,void *,struct GscActorMethodReply *);')])
    apply(host('methods_game'),[
        ('request->method == GSC_ACTOR_PREDICT_ORIGIN_ANGLES) {','request->method == GSC_ACTOR_PREDICT_ORIGIN_ANGLES ||\n        (request->method>=GSC_ACTOR_GET_GROUND_TYPE && request->method<=GSC_ACTOR_IS_DEFLECTED)) {'),
        ('''        why=G_Cod1ActorPredictionInvoke(request,frame,&call,&reply.integer);
        gscPredictionCall=NULL;
        reply.kind=request->method==GSC_ACTOR_PREDICT_ANIM ?
            GSC_ACTOR_METHOD_RESULT_INTEGER : GSC_ACTOR_METHOD_RESULT_VOID;''','''        reply.kind=request->method==GSC_ACTOR_PREDICT_ANIM ?
            GSC_ACTOR_METHOD_RESULT_INTEGER : GSC_ACTOR_METHOD_RESULT_VOID;
        why=G_Cod1ActorPredictionInvoke(request,frame,&call,&reply);
        gscPredictionCall=NULL;''')])
    apply(host('locomotion_resources'),[
        ('    C1APMovement move;\n    unsigned flags,ground;', '    C1APMovement move;\n    C1ContactPair contacts;\n    unsigned flags,ground;'),
        ('    if(c.world) {\n        if(ok && !next.move.result)ok=G_Cod1NavigationWorldCurrent(c.world);', '''    /* The trace validated this world's allocation set. Bind before
     * returning the receipt. Direct and slide modes preserve old ground. */
    if(ok){
        unsigned hit=C1APU(next.move.physics,0xf0);
        ok=(hit==2047 || c.world) && ActorContactBind(hit,&next.contacts.hit);
        if(next.motion.physics==3 || next.motion.physics==4)
            next.contacts.ground=c.fields.contacts.ground;
        else if(ok)ok=(next.ground==2046 || c.world) &&
            ActorContactBind(next.ground,&next.contacts.ground);
    }
    if(c.world) {
        if(ok && !next.move.result)ok=G_Cod1NavigationWorldCurrent(c.world);'''),
        ('       !ActorPredictionReadCurrent(&c))return 0;\n    *out=next;', '''       !ActorPredictionReadCurrent(&c) ||
       !ActorContactCurrent(C1APU(next.move.physics,0xf0),&next.contacts.hit) ||
       !ActorContactCurrent(next.ground,&next.contacts.ground))return 0;
    *out=next;'''),
        ('    memcpy(a->defaults.lifeWords,s->move.physics,C1AP_BYTES);','    a->contacts=s->contacts;\n    memcpy(a->defaults.lifeWords,s->move.physics,C1AP_BYTES);')])
    apply(vm+'gsc_fixture.h',[
        ('GSC_ACTOR_PREDICT_ORIGIN_ANGLES };','''GSC_ACTOR_PREDICT_ORIGIN_ANGLES,
       GSC_ACTOR_GET_GROUND_TYPE, GSC_ACTOR_GET_HIT_TYPE, GSC_ACTOR_GET_HIT_YAW, GSC_ACTOR_IS_DEFLECTED };
enum { GSC_CONTACT_NONE=1, GSC_CONTACT_WORLD, GSC_CONTACT_OBSTACLE };'''),
        ('GSC_ACTOR_METHOD_RESULT_INTEGER };','GSC_ACTOR_METHOD_RESULT_INTEGER, GSC_ACTOR_METHOD_RESULT_CONTACT, GSC_ACTOR_METHOD_RESULT_YAW };'),
        ('int kind, integer; float vector[3]; } GscActorMethodReply;', 'int kind, integer; union {float vector[3]; float yaw;}; } GscActorMethodReply;')])
    apply(vm+'gsc_fixture.c',[('actor_method_kind(descriptor)==GSC_ACTOR_PREDICT_ANIM;', '''actor_method_kind(descriptor)==GSC_ACTOR_PREDICT_ANIM ||
            (actor_method_kind(descriptor)>=GSC_ACTOR_GET_GROUND_TYPE &&
             actor_method_kind(descriptor)<=GSC_ACTOR_IS_DEFLECTED);'''),
        ('BASE + GSC_ACTOR_PREDICT_ORIGIN_ANGLES ?', 'BASE + GSC_ACTOR_IS_DEFLECTED ?'),
        ('"predictoriginandangles"};', '"predictoriginandangles",\n                                 "getgroundenttype", "gethitenttype", "gethityaw", "isdeflected"};')])
    apply(vm+'gsc_vm_actor_methods.inc',[('    if (request.method == GSC_ACTOR_TELEPORT) {',impl('vm_contact.inc')+'\n    if (request.method == GSC_ACTOR_TELEPORT) {')])
    for name in ['build_frame.cmd','extract.py','build_game.cmd']:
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
