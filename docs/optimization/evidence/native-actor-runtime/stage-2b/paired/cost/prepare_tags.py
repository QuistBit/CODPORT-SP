"""Add read-only tag observation after prepare_actor_audit.py on its private output."""
import argparse
import shutil
from pathlib import Path


def install(private):
    src = private / 'src/game'
    host = src / 'gsc_host'
    # A normal checkout cannot satisfy this sentinel.
    main = (src / 'g_main.c').read_bytes()
    if b'void C1AuditBegin(int now)' not in main:
        raise ValueError('expected private tree from prepare_actor_audit.py')
    shutil.copyfile(Path(__file__).with_name('tag-observer.inc'), host / 'tag-observer.inc')

    def replace(file, old, new):
        path = src / file
        data = path.read_bytes()
        before = old.encode()
        if data.count(before) != 1:
            raise ValueError(f'{file}: expected exactly one {old!r}')
        path.write_bytes(data.replace(before, new.encode()))

    face = 'gsc_host/g_cod1_actor_face_tags.inc'
    unmounted = 'gsc_host/g_cod1_actor_unmounted_tags.inc'
    mg = 'gsc_host/g_cod1_turret_actor_tags.inc'
    query = 'gsc_host/g_cod1_actor_dobj_query.inc'
    replace(face, '#include "../g_cod1_actor_face_tags.h"',
            '#include "../g_cod1_actor_face_tags.h"\n#include "tag-observer.inc"')
    def before(file, marker, expression):
        replace(file, marker, expression + marker)
    before(face, 'c=calloc(1,sizeof(*c));',
           'TagAuditEvent(actor,name,now,0,0);')
    before(unmounted, 'memset(&c,0,sizeof(c));c.serial=cod1UnmountedTagSerial;',
           'TagAuditEvent(actor,name,now,4,0);')
    before(mg, 'memset(&c,0,sizeof(c));c.serial=cod1TurretActorTagSerial;',
           'TagAuditEvent(actor,name,now,6,0);')
    # Record one successful deepest matrix call. World-angle wrappers and
    # unmounted-to-face forwarding live above this point.
    marker = 'memcpy(out,matrix,64);ok=1;'
    before(face, marker,
           'TagAuditResult(actor,name,now,c->lease.actorIndex,c->sourcePose?3:(c->scripted?2:1),'
           'bone,r->full,&pose,NULL,c->origin,c->angles,matrix,accum);')
    before(unmounted, marker,
           'TagAuditResult(actor,name,now,c.lease.actorIndex,cod1GenericActors[c.lease.actorIndex].detachedMG?5:4,'
           'bone,r->full,&pose,NULL,c.origin,c.angles,matrix,NULL);')
    before(mg, marker,
           'TagAuditResult(actor,name,now,c.lease.actorIndex,c.generic?6:7,bone,resource->full,'
           'c.generic?&body:NULL,c.generic?NULL:&frame,c.origin,c.angles,matrix,c.generic?accum:NULL);')
    before('gsc_host/g_cod1_actor_source_tags.inc','*bones=bank.bones;return 1;',
           'TagAuditSourceInput(&c->actor,c->now,&packet,&decoded);')
    before(query, 'int G_Cod1ActorQueryDObj(' if b'#ifdef C1_ACTOR_AUDIT_UNIT' not in (src / query).read_bytes()
           else 'static int ActorDObjQueryCurrent(',
           'void C1TagAuditBoneQuery(const GscEntityRef *,const char *,int);\n')
    before(query, 'status = trap_Cod1DObjQuery(&request, &result);',
           'if(phase==COD1_DOBJ_QUERY_BONE)C1TagAuditBoneQuery(&lease.entity,tag,level.time);\n    ')
    before('g_main.c', 'void C1AuditPrint(int now){',
           'extern void C1TagAuditFlush(void);\n')
    replace('g_main.c', 'void C1AuditPrint(int now){', 'void C1AuditPrint(int now){\n    C1TagAuditFlush();')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private', type=Path)
    install(parser.parse_args().private)
