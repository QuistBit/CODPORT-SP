"""Add Stage 3 counters to private output from tools/tests/prepare_actor_audit.py."""
import argparse
from pathlib import Path
import sys


def install(private, checkout):
    src=private.resolve()/'src'
    if b'void C1AuditBegin(int now)' not in (src/'game/g_main.c').read_bytes():
        raise ValueError('expected an isolated actor-audit copy')
    sys.path.insert(0,str(checkout/'tools/tests'))
    from prepare_actor_audit import SCOPES,wrapper
    import re
    function='C1AST14_SampleBones'
    signature=re.compile(r'^(?P<scope>static +)(?P<typ>int) +(?P<name>'+function+
                         r')\((?P<params>[^;{}]*)\)\s*\{',re.M)
    path=src/'qcommon/cod1_actor_sample_bones14.h'
    source=path.read_bytes().decode('latin1')
    def invoke(m):
        return ('#ifdef C1_ACTOR_AUDIT_UNIT\nextern int C1AuditActive,C1AuditSwitch(int);\n'+
            wrapper(m,list(SCOPES).index('xanim'))+'\n#else\n'+m[0]+'\n#endif\n')
    source,n=signature.subn(invoke,source)
    if n!=1:raise ValueError('missing or ambiguous selected-XAnim numerical entry')
    path.write_bytes(source.encode('latin1'))

    def edit(file,before,after):
        path=src/file
        data=path.read_bytes().decode('latin1').replace('\r\n','\n')
        if data.count(before)!=1:raise ValueError(f'{file}: expected exactly one {before!r}')
        path.write_bytes(data.replace(before,after).encode('latin1'))
    decl='extern void C1BoneCost(int,unsigned,unsigned,unsigned,const char *);\n'
    # Counts are marked after the write that commits the result.
    def probe(file,marker,call):
        edit(file,marker,'\n#ifdef C1_ACTOR_AUDIT_UNIT\n'+decl+call+'\n#endif\n'+marker)
    query='qcommon/cod1_dobj_bone_query.h'
    probe(query,'*out=plan;', 'C1BoneCost(0,plan.count,cache->pose.bones,target,0);')
    probe(query,'memcpy(cache->ready,ready,sizeof(ready));','C1BoneCost(1,plan->count,pose->bones,plan->target,0);')
    probe(query,'memcpy(out,matrix,sizeof(matrix));','C1BoneCost(2,1,cache->pose.bones,bone,0);')
    probe(query,'cache->generation=generation;', 'C1BoneCost(3,1,resource->assembly->topology.boneCount,0,0);')
    full='qcommon/cod1_actor_dobj_pose14.h'
    probe(full,'memcpy(out,&pose,sizeof(pose));return 1;', 'C1BoneCost(4,n,n,0,0);')
    for file,provider in [('g_cod1_actor_face_tags.inc','c->sourcePose?3:c->scripted?2:1'),
                         ('g_cod1_actor_unmounted_tags.inc','cod1GenericActors[c.lease.actorIndex].detachedMG?5:4'),
                         ('g_cod1_turret_actor_tags.inc','c.generic?6:7')]:
        probe('game/gsc_host/'+file,'memcpy(out,matrix,64);ok=1;',
              'C1BoneCost(5,1,'+provider+',bone,name);')
    main=src/'game/g_main.c'
    edit('game/g_main.c','void C1AuditPrint(int now){',
         'extern void C1BoneFlush(void);\nvoid C1AuditPrint(int now){\n    C1BoneFlush();')
    with main.open('ab') as f:f.write(Path(__file__).with_name('cost-observer.inc').read_bytes())


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('private',type=Path);cli.add_argument('checkout',type=Path)
    a=cli.parse_args();install(a.private,a.checkout)
