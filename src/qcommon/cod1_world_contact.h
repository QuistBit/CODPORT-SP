/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef COD1_WORLD_CONTACT_H
#define COD1_WORLD_CONTACT_H

/* V59 mesh sweeps subtract this from the contact parameter. The face
 * branch tests the new parameter before subtracting. Edge and vertex
 * branches test the previous best, so a first touch can lie in [-eps,0).
 * Keep the signed parameter and the actual end point together. */
#define C1_V59_MESH_EPSILON 0.00001f

static inline int C1WorldMeshInset(float fraction,const float normal[3]){
    return fraction<0 && fraction>=-C1_V59_MESH_EPSILON &&
           (normal[0]!=0 || normal[1]!=0 || normal[2]!=0);
}

#endif
