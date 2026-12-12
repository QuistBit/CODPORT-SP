/* E0414 isolated proposal. The caller must own the live Entity/tree, the
 * complete pinned native-order definition and the actual VM string references.
 * No side effects on the VM. Tokens here represent already interned names. */
#include "cod1_actor_generic_clock14.h"
#include "cod1_actor_current_root14.h"
#include "cod1_actor_scripted_record14.h"

typedef struct {
    c1atl14Node_t nodes[32];
    c1afl14State_t flags[32];
    c1asr14Record_t record;
    unsigned present;
} EntityScripted;
typedef struct {
    const c1agt14Definition_t *def;
    unsigned count, id;
    const c1ar14Root_t *const *clips;
    const c1anm14Metadata_t *const *meta;
} EntityCatalog;
typedef struct {
    unsigned clip, root, token;
    float origin[3], angles[3], current[3], facing[3];
} NormalStart;

static void Cancel(c1afl14State_t *f) {
    f->token=0; f->cursor=-1; f->descendant=0;
}
static int ValidTree(const EntityCatalog *c, const EntityScripted *s) {
    unsigned i;
    if (!c || !s || !c->id || c->id>65535 || c->count<2 || c->count>32 ||
        !c->clips || !c->meta || s->present>1 ||
        !C1AGT14_Valid(c->def,s->nodes,c->count)) return 0;
    for (i=0;i<c->count;i++) {
        const c1afl14State_t *f=s->flags+i;
        if (c->def[i].flags || (i && c->def[i].parent>=i) || f->descendant ||
            f->cursor< -1 || (!f->token && f->cursor!=-1)) return 0;
        if (f->token && (c->def[i].children || !C1AGM14_Valid(c->meta[i]) ||
                         f->cursor>=(int)c->meta[i]->count)) return 0;
    }
    return 1;
}
static int SelectLeaf(const EntityCatalog *c, EntityScripted *s, unsigned i,
                      unsigned token, int restart) {
    const c1anm14Metadata_t *m=c->meta[i];
    unsigned p,cursor;
    if (!C1AGM14_Valid(m) || !c->clips[i] || m->loop!=(c->clips[i]->flags&1u)) return 0;
    for (p=i;p;) {
        p=c->def[p].parent;
        if (s->nodes[p].goalWeight==0) Cancel(s->flags+p);
    }
    if (!C1AGT14_SetAnim(c->def,s->nodes,c->count,i,1,.2f,1,restart)) return 0;
    Cancel(s->flags+i);
    if (!token) return 1;
    cursor=C1ANC14_Cursor(m->notes,m->count,s->nodes[i].phase);
    if (cursor>=m->count) return 0;
    s->flags[i].token=(uint16_t)token;
    if (s->nodes[i].phase!=1) s->flags[i].cursor=(int16_t)cursor;
    return 1;
}
static int NormalConstruct(const EntityCatalog *c, EntityScripted *s, const NormalStart *a) {
    EntityScripted next;
    unsigned i,leaf,root;
    c1arc14Node_t node={0};
    c1arc14Result_t sample;
    if (!a || !a->token || a->token>65535 || !ValidTree(c,s) ||
        a->clip>>16!=c->id || a->root>>16!=c->id) return 0;
    leaf=a->clip&65535; root=a->root&65535;
    if (!leaf || leaf>=c->count || root>=c->count || c->def[leaf].children ||
        !c->def[root].children || !C1AGT14_Descendant(c->def,leaf,root) ||
        !c->clips[leaf]) return 0;
    next=*s;
    if (!C1ASR14_NormalBasis(&next.record,a->clip,a->root,a->origin,a->angles)) return 0;
    /* Native parent before child. Independent siblings have no shared
     * descendant in the validated hierarchy. Keep the requested root. */
    for (i=root+1;i<c->count;i++) if (C1AGT14_Descendant(c->def,i,root)) {
        if (!C1ATL14_ClearGoal(next.nodes+i,.2f,C1AGT14_Active(c->def,next.nodes,c->count,i))) return 0;
        Cancel(next.flags+i);
    }
    if (!SelectLeaf(c,&next,leaf,a->token,!(c->clips[leaf]->flags&1))) return 0;
    node.ordinal=leaf; node.parent=-1; node.runtime_present=1;
    node.goalWeight=next.nodes[leaf].goalWeight;
    node.currentWeight=next.nodes[leaf].currentWeight;
    node.phase=next.nodes[leaf].phase;
    if (!C1ARC14_Current(c->clips+leaf,1,&node,1,0,&sample) ||
        !C1ASR14_StartCorrection(&next.record,sample.q2,sample.translation,a->current,a->facing)) return 0;
    next.present=1;
    *s=next;
    return 1;
}
static int NormalStop(const EntityCatalog *c, EntityScripted *s) {
    EntityScripted next;
    unsigned leaf;
    if (!ValidTree(c,s)) return 0;
    if (!s->present) return 1;
    leaf=s->record.clip&65535;
    if (s->record.clip>>16!=c->id || !leaf || leaf>=c->count || c->def[leaf].children) return 0;
    next=*s;
    if (!SelectLeaf(c,&next,leaf,0,0)) return 0;
    next.present=0;
    *s=next;
    return 1;
}
