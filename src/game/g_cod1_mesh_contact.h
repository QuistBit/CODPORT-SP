/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef G_COD1_MESH_CONTACT_H
#define G_COD1_MESH_CONTACT_H
#include "../qcommon/cod1_world_contact.h"

/* SV admits signed entity fractions only from a vertical V59 capsule on
 * an inline mesh. Check its live owner again before consuming the contact.
 * The entity keeps its own slot even where the world shares the edge. */
static inline int G_Cod1InlineMeshContact(const trace_t *tr,unsigned mask){
    const gentity_t *ent;
    if(!(tr->fraction<0) || tr->entityNum<MAX_CLIENTS || tr->entityNum>=ENTITYNUM_WORLD ||
       tr->allsolid || !(tr->contents&mask) || !C1WorldMeshInset(tr->fraction,tr->plane.normal))return 0;
    ent=g_entities+tr->entityNum;
    return ent->inuse && ent->s.number==tr->entityNum && ent->r.linked && ent->r.bmodel &&
        ent->s.modelindex>0 && ent->s.modelindex<MAX_INLINE_MODELS && (ent->r.contents&mask) &&
        !ent->r.currentAngles[0] && !ent->r.currentAngles[2];
}
#endif
