"""E0659 fixed capture and M67 text only. No engine execution."""
import hashlib
import json
import math
from pathlib import Path
import struct
import sys


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(path, digest):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, path.name)
    return data.decode('utf-8-sig', 'replace')


def ordered(text, *tokens):
    i = 0
    for token in tokens:
        i = text.index(token, i) + len(token)


def sources(game, stage, receipt):
    old = json.loads(read(game.parents[2] / 'game-inputs.json',
        '7af02f7734958cf89547afde99399f0cd263f2f94cab7623e1ec13e6085c236f'))
    new = json.loads(read(receipt,
        '8120e6d9289319b599e722a7cd21696deecba7d320f6814dba43e21cdde3b628'))['overlay']
    def actor(name):
        p = 'gsc_host/g_cod1_actor_' + name + '.inc'
        return read(game / p, old['src/game/' + p]['sha256'])
    def overlay(p):
        return read(stage / p, new[p])
    inc = actor('spawn_sight')
    ext = overlay('gsc_host/g_cod1_entity_host.c')
    for s in (inc, ext):
        ordered(s, 'cod1NativeAnimEnabled||cod1NativeDObjEnabled', '!a->dobj.present',
                '!ActorMapLookModel(l,a)', 'c->sourcePose==2', 'o->cache=cod1ActorEyes[i]',
                'eye=o->cache;', '!eye.valid||eye.tick!=o->now||memcmp(&eye.lease,l',
                'ActorFaceTagMatrixRead(&ref,"BIP01 HEAD"', 'ActorEyeHeading(matrix,eye.forward)',
                'if(!eye.direction||!ActorSightCurrent(o))', 'required&&first&&first->entry',
                'entry would require an ENGINE trace', 'ActorSightQuery(o,&eye,end',
                'next.eye=eye;', '*out=next;ok=1;goto done;', 'cod1ActorEyes[i]=eye;',
                '!!cod1ActorEyes[l->actorIndex].valid', 'ok=ActorSightSample(')
    require('TAG_EYE' not in inc.upper(), 'unexpected sight tag')
    ordered(actor('placed_init'), 'ActorMapLookModel(', 'ActorDObjSummaryValid(', 'assignedModel.topology')
    ordered(actor('face_tags'), 'c->sourcePose=ActorSightTagOwned', 'C1AT14_Find(',
            'if(cod1NativeDObjEnabled)', 'ActorSourceTagSample(c,r,', 'C1AD14_Build(', 'C1AW584_TagMatrix(')
    ordered(actor('source_tags'), 'ActorSourcePoseCollect(', 'ActorSightClip(c,source)')
    ordered(actor('look_host'), 'hit=cache->valid&&cache->tick==c.now', 'if(hit)memcpy(reply.vector',
            '"BIP01 HEAD"', 'if(!hit){memset(&next', 'next.direction=ActorEyeHeading', '*cache=next',
            'ActorLookTagWorld(&c,"TAG_EYE"')
    ordered(actor('aim_at_pos'), 'ActorLookTagWorld(c,"TAG_EYE"')
    ordered(actor('action'), 'if(!eye){', '"BIP01 HEAD"', 'memset(&s->eye,0,', 's->eye.valid=1',
            'memcpy(s->eye.origin,check,12)', 'cod1ActorEyes[c->lease.actorIndex]=s.eye;')
    ordered(ext, 'memcmp(cod1ActorEyes+x->id.actor,&y->eye,sizeof(y->eye)))x->effects|=1',
            'y->issued)x->effects|=8', '!y->eye.direction', '!memcmp(&o->cache,cod1ActorEyes+i,')
    ordered(overlay('g_main.c'), 'if(!M59Outer(tx,p)', 'X52GameRead(p,M59Held,tx)',
            'end=M59Outer(tx,p)', 'fx=%x')


def f(value):
    return struct.unpack('f', struct.pack('f', value))[0]


def vec(words):
    return [struct.unpack('>f', bytes.fromhex(w))[0] for w in words.split(',')]


def gate(eye, forward, end, limit, fog, cosine):
    x, y, z = [a-b for a, b in zip(end, eye, strict=True)]
    x, y = f(x), f(y)
    sq = f(z*f(z) + y*y + x*x)
    dot = (f(z)*forward[2] + y*forward[1]) + x*forward[0]
    if limit and (sq > limit or sq > fog):
        verdict = 'range'
    elif cosine and (dot < 0 or sq*cosine*cosine > dot*dot):
        verdict = 'angle'
    else:
        verdict = 'trace_refused_at_entry'
    return verdict, sq, dot


def cache(valid, tick_matches, lease_matches, direction):
    if not (valid and tick_matches and lease_matches):
        return 'needs_head'
    return 'reuse' if direction else 'refused'


def controls():
    require([cache(*a) for a in ((0,1,1,0),(1,0,1,0),(1,1,0,0),(1,1,1,0),(1,1,1,1))]
            == ['needs_head']*3 + ['refused','reuse'], 'cache')
    for x, y, limit, fog, cosine, expected in [
            (-1,0,1,1,.01,'angle'), (1,0,1,1,.01,'trace_refused_at_entry'),
            (1,0,1,0,.01,'range'), (-1,0,0,0,0,'trace_refused_at_entry'),
            (1,0,0,0,1,'trace_refused_at_entry'), (0,1,0,0,.01,'angle')]:
        require(gate([0]*3,[1,0,0],[x,y,0],limit,fog,cosine)[0] == expected, 'gate')


def inspect(log):
    text = read(log, 'c68d69e5fb476f79817c6450be17bfded2c9c114fa089c489bd4213ce7309bf5')
    rows = [line.split() for line in text.splitlines() if line.startswith('[E0659] ')]
    require([a[1] for a in rows] == ['actor','plan','input','result','held'], 'visit')
    a,p,i,r,h = [dict(t.split('=') for t in row[2:]) for row in rows]
    require(all(t['grant']=='0' and t['h']=='1150' for t in (a,p,i,r,h)) and
            a['slot']==h['slot']=='178' and h['start']==h['rc']==h['after']=='1' and
            p['cached']==p['enemy']==p['favorite']=='0' and vec(i['lean'])==[0.] and
            i['target']==i['ps'] and r['issued']==r['visible']==r['observed']=='0', 'visit fields')
    eye, forward, end = map(vec, (r['eye'],r['forward'],r['end']))
    target = vec(i['target'])
    target[2] = f(target[2]+vec(i['height'])[0])
    require(target==end and forward[2]==0 and abs(math.hypot(*forward)-1)<1e-6,'endpoint or axis')
    verdict, sq, dot = gate(eye,forward,end,vec(i['limit'])[0],vec(r['fog'])[0],vec(i['fov'])[0])
    require(verdict=='angle' and dot<0,'FOV')
    return dict(preview=verdict,sq=sq,dot=dot,plane_distance=-dot/math.hypot(*forward),
                head_minus_body=[x-y for x,y in zip(eye,vec(i['body']))],
                yaw_delta_deg=math.degrees(math.atan2(forward[1],forward[0]))-vec(i['angles'])[1],
                player_motion=None,engine_trace=False)


if __name__ == '__main__':
    game, log, stage, receipt = map(Path, sys.argv[1:])
    sources(game,stage,receipt)
    controls()
    print(json.dumps(inspect(log)))
