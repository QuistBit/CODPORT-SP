/* SPDX-License-Identifier: GPL-3.0-or-later
 * Actual ENGINE classification/publication/VM source path; authored outer state. */
#include "retained_context_fixture.inc"
int main(void){GscTurretFactoryLease l;c1neRequest_t q;c1nfQuery_t n;c1nfSource_t v,poison;vmInvocation_t before,after;uint64_t revision;int groups=0;
 assert(retained_context_main()==0);memset(&poison,0xa5,sizeof(poison));
 source_setup(&l,&q,&n);assert(source_read(&n,&v)&&v.kind==C1NF_NATIVE&&C1NF_SourceValid(&n,&v));revision=v.publication_revision;++groups;
 source_setup(&l,&q,&n);n.entity++;cl.parseEntities[9].number=(int)n.entity;readCalls=0;assert(VM_Cod1InvocationRead(cgvm,&before)&&source_read(&n,&v)&&v.kind==C1NF_UNOWNED&&C1NF_SourceValid(&n,&v)&&!readCalls&&VM_Cod1InvocationRead(cgvm,&after)&&after.serial==before.serial);++groups;
 source_setup(&l,&q,&n);assert(source_read(&n,&v));revision=v.publication_revision;game_call_context(100);q.operation=C1NE_RETIRE;assert(trap_Cod1NativeSoundEntity(&q)==1&&c1neJournal==revision+1);client_call_context();assert(source_read(&n,&v)&&v.kind==C1NF_UNOWNED&&v.publication_revision==revision+1);++groups;
 game_call_context(100);q.operation=C1NE_PUBLISH;q.serial++;q.generation++;nativeEntities[q.entity].s=q.state;assert(trap_Cod1NativeSoundEntity(&q)==1&&c1neJournal==revision+2);client_call_context();assert(source_read(&n,&v)&&v.kind==C1NF_NATIVE&&v.owner.serial==q.serial&&v.publication_revision==revision+2);++groups;
 source_setup(&l,&q,&n);cl.snap.serverTime=cl.snapshots[5].serverTime=n.server_time=150;v=poison;assert(!source_read(&n,&v)&&!memcmp(&v,&poison,sizeof(v)));++groups;
 source_setup(&l,&q,&n);readMode=1;v=poison;assert(!source_read(&n,&v)&&!memcmp(&v,&poison,sizeof(v)));++groups;
 source_setup(&l,&q,&n);sourceMode=99;v=poison;assert(!source_read(&n,&v)&&!memcmp(&v,&poison,sizeof(v)));++groups;
 source_setup(&l,&q,&n);n.entity++;cl.parseEntities[9].number=(int)n.entity;assert(source_read(&n,&v)&&v.kind==C1NF_UNOWNED);v.owner.generation=1;assert(!C1NF_SourceValid(&n,&v));v.owner.generation=0;v.state.time=1;assert(!C1NF_SourceValid(&n,&v));++groups;
 source_setup(&l,&q,&n);assert(source_read(&n,&v));v.kind=0;assert(!C1NF_SourceValid(&n,&v));v.kind=C1NF_NATIVE;v.publication_revision=0;assert(!C1NF_SourceValid(&n,&v));++groups;
 source_setup(&l,&q,&n);n.version=1;v=poison;assert(!source_read(&n,&v)&&!memcmp(&v,&poison,sizeof(v)));++groups;
 source_setup(&l,&q,&n);revision=c1neJournal;c1neJournal=UINT64_MAX-1;game_call_context(100);assert(trap_Cod1NativeSoundEntity(&q)==0&&c1neJournal==UINT64_MAX-1);C1NE_Clear();assert(c1neJournal==UINT64_MAX);client_call_context();v=poison;assert(!source_read(&n,&v)&&!memcmp(&v,&poison,sizeof(v)));c1neJournal=revision;fresh(&l);++groups;
 printf("PASS %d classified native-source groups; result=%u; ordinary installation pending\n",groups,(unsigned)sizeof(c1nfSource_t));return 0;
}
