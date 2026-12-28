/*
===========================================================================

Return to Castle Wolfenstein single player GPL Source Code
Copyright (C) 1999-2010 id Software LLC, a ZeniMax Media company. 

This file is part of the Return to Castle Wolfenstein single player GPL Source Code (RTCW SP Source Code).  

RTCW SP Source Code is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

RTCW SP Source Code is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with RTCW SP Source Code.  If not, see <http://www.gnu.org/licenses/>.

In addition, the RTCW SP Source Code is also subject to certain additional terms. You should have received a copy of these additional terms immediately following the terms and conditions of the GNU General Public License which accompanied the RTCW SP Source Code.  If not, please request a copy in writing from id Software at the address below.

If you have questions concerning this license or the applicable additional terms, you may contact in writing id Software LLC, c/o ZeniMax Media Inc., Suite 120, Rockville, Maryland 20850 USA.

===========================================================================
*/

#include "tr_local.h"
#include "tr_cod1_range_trace.h"
extern qboolean R_Cod1FarPlane( cplane_t *plane );

/* Implemented by the BSP59 loader; only queried while a CoD1 world is active. */
int R_Cod1ViewCell( const mnode_t *leaf );
const cod1SurfaceMaterial_t *R_Cod1InlineMaterial( const msurface_t *surface, int *soup,
                                                  const char **name );


/*
=================
R_CullTriSurf

Returns true if the grid is completely culled away.
Also sets the clipped hint bit in tess
=================
*/
static qboolean R_CullTriSurf( srfTriangles_t *cv ) {
	int boxCull;

	boxCull = R_CullLocalBox( cv->bounds );

	if ( boxCull == CULL_OUT ) {
		return qtrue;
	}
	return qfalse;
}

/*
=================
R_CullGrid

Returns true if the grid is completely culled away.
Also sets the clipped hint bit in tess
=================
*/
static qboolean R_CullGrid( srfGridMesh_t *cv ) {
	int boxCull;
	int sphereCull;

	if ( r_nocurves->integer ) {
		return qtrue;
	}

	if ( tr.currentEntityNum != ENTITYNUM_WORLD ) {
		sphereCull = R_CullLocalPointAndRadius( cv->localOrigin, cv->meshRadius );
	} else {
		sphereCull = R_CullPointAndRadius( cv->localOrigin, cv->meshRadius );
	}
	boxCull = CULL_OUT;

	// check for trivial reject
	if ( sphereCull == CULL_OUT ) {
		tr.pc.c_sphere_cull_patch_out++;
		return qtrue;
	}
	// check bounding box if necessary
	else if ( sphereCull == CULL_CLIP ) {
		tr.pc.c_sphere_cull_patch_clip++;

		boxCull = R_CullLocalBox( cv->meshBounds );

		if ( boxCull == CULL_OUT ) {
			tr.pc.c_box_cull_patch_out++;
			return qtrue;
		} else if ( boxCull == CULL_IN )   {
			tr.pc.c_box_cull_patch_in++;
		} else
		{
			tr.pc.c_box_cull_patch_clip++;
		}
	} else
	{
		tr.pc.c_sphere_cull_patch_in++;
	}

	return qfalse;
}


/*
================
R_CullSurface

Tries to back face cull surfaces before they are lighted or
added to the sorting list.

This will also allow mirrors on both sides of a model without recursion.
================
*/
static qboolean R_CullSurface( surfaceType_t *surface, shader_t *shader ) {
	srfSurfaceFace_t *sface;
	float d;

	if ( r_nocull->integer ) {
		return qfalse;
	}

	if ( *surface == SF_GRID ) {
		return R_CullGrid( (srfGridMesh_t *)surface );
	}

	if ( *surface == SF_TRIANGLES ) {
		return R_CullTriSurf( (srfTriangles_t *)surface );
	}

	if ( *surface != SF_FACE ) {
		return qfalse;
	}

	if ( shader->cullType == CT_TWO_SIDED ) {
		return qfalse;
	}

	// face culling
	if ( !r_facePlaneCull->integer ) {
		return qfalse;
	}

	sface = ( srfSurfaceFace_t * ) surface;
	d = DotProduct( tr.or.viewOrigin, sface->plane.normal );

	// don't cull exactly on the plane, because there are levels of rounding
	// through the BSP, ICD, and hardware that may cause pixel gaps if an
	// epsilon isn't allowed here
	if ( shader->cullType == CT_FRONT_SIDED ) {
		if ( d < sface->plane.dist - 8 ) {
			return qtrue;
		}
	} else {
		if ( d > sface->plane.dist + 8 ) {
			return qtrue;
		}
	}

	return qfalse;
}


static int R_DlightFace( srfSurfaceFace_t *face, int dlightBits ) {
	float d;
	int i;
	dlight_t    *dl;

	for ( i = 0 ; i < tr.refdef.num_dlights ; i++ ) {
		if ( !( dlightBits & ( 1u << i ) ) ) {
			continue;
		}
		dl = &tr.refdef.dlights[i];
		d = DotProduct( dl->origin, face->plane.normal ) - face->plane.dist;
		if ( d < -dl->radius || d > dl->radius ) {
			// dlight doesn't reach the plane
			dlightBits &= ~( 1u << i );
		}
	}

	if ( !dlightBits ) {
		tr.pc.c_dlightSurfacesCulled++;
	}

	face->dlightBits[ tr.smpFrame ] = dlightBits;
	return dlightBits;
}

static int R_DlightGrid( srfGridMesh_t *grid, int dlightBits ) {
	int i;
	dlight_t    *dl;

	for ( i = 0 ; i < tr.refdef.num_dlights ; i++ ) {
		if ( !( dlightBits & ( 1u << i ) ) ) {
			continue;
		}
		dl = &tr.refdef.dlights[i];
		if ( dl->origin[0] - dl->radius > grid->meshBounds[1][0]
			 || dl->origin[0] + dl->radius < grid->meshBounds[0][0]
											 || dl->origin[1] - dl->radius > grid->meshBounds[1][1]
			 || dl->origin[1] + dl->radius < grid->meshBounds[0][1]
											 || dl->origin[2] - dl->radius > grid->meshBounds[1][2]
			 || dl->origin[2] + dl->radius < grid->meshBounds[0][2] ) {
			// dlight doesn't reach the bounds
			dlightBits &= ~( 1u << i );
		}
	}

	if ( !dlightBits ) {
		tr.pc.c_dlightSurfacesCulled++;
	}

	grid->dlightBits[ tr.smpFrame ] = dlightBits;
	return dlightBits;
}


static int R_DlightTrisurf( srfTriangles_t *surf, int dlightBits ) {
	// FIXME: more dlight culling to trisurfs...
	surf->dlightBits[ tr.smpFrame ] = dlightBits;
	return dlightBits;
#if 0
	int i;
	dlight_t    *dl;

	for ( i = 0 ; i < tr.refdef.num_dlights ; i++ ) {
		if ( !( dlightBits & ( 1 << i ) ) ) {
			continue;
		}
		dl = &tr.refdef.dlights[i];
		if ( dl->origin[0] - dl->radius > grid->meshBounds[1][0]
			 || dl->origin[0] + dl->radius < grid->meshBounds[0][0]
											 || dl->origin[1] - dl->radius > grid->meshBounds[1][1]
			 || dl->origin[1] + dl->radius < grid->meshBounds[0][1]
											 || dl->origin[2] - dl->radius > grid->meshBounds[1][2]
			 || dl->origin[2] + dl->radius < grid->meshBounds[0][2] ) {
			// dlight doesn't reach the bounds
			dlightBits &= ~( 1 << i );
		}
	}

	if ( !dlightBits ) {
		tr.pc.c_dlightSurfacesCulled++;
	}

	grid->dlightBits[ tr.smpFrame ] = dlightBits;
	return dlightBits;
#endif
}

/*
====================
R_DlightSurface

The given surface is going to be drawn, and it touches a leaf
that is touched by one or more dlights, so try to throw out
more dlights if possible.
====================
*/
static int R_DlightSurface( msurface_t *surf, int dlightBits ) {
	if ( *surf->data == SF_FACE ) {
		dlightBits = R_DlightFace( (srfSurfaceFace_t *)surf->data, dlightBits );
	} else if ( *surf->data == SF_GRID ) {
		dlightBits = R_DlightGrid( (srfGridMesh_t *)surf->data, dlightBits );
	} else if ( *surf->data == SF_TRIANGLES ) {
		dlightBits = R_DlightTrisurf( (srfTriangles_t *)surf->data, dlightBits );
	} else {
		dlightBits = 0;
	}

	if ( dlightBits ) {
		tr.pc.c_dlightSurfaces++;
	}

	return dlightBits;
}



/*
======================
R_AddWorldSurface
======================
*/
static void R_AddWorldSurface( msurface_t *surf, int dlightBits ) {
	if ( surf->viewCount == tr.viewCount ) {
		return;     // already in this view
	}

	surf->viewCount = tr.viewCount;
	/* CoD flag skips share one inert sentinel. Keep the visit stamp but
	 * never manufacture a default-shader draw for an empty backend op. */
	if ( surf->data && *surf->data == SF_SKIP && tr.world && tr.world->isCod1 ) return;
	// FIXME: bmodel fog?

	// try to cull before dlighting or adding
	if ( R_CullSurface( surf->data, surf->shader ) ) {
		return;
	}

	// check for dlighting
	if ( dlightBits ) {
		dlightBits = R_DlightSurface( surf, dlightBits );
		dlightBits = ( dlightBits != 0 );
	}

// GR - not tessellated
	R_AddDrawSurf( surf->data, surf->shader, surf->fogIndex, dlightBits, ATI_TESS_NONE );
}

/*
=============================================================

	BRUSH MODELS

=============================================================
*/

//----(SA) added

/*
=================
R_BmodelFogNum

See if a sprite is inside a fog volume
Return positive with /any part/ of the brush falling within a fog volume
=================
*/
int R_BmodelFogNum( trRefEntity_t *re, bmodel_t *bmodel ) {
	int i, j;
	fog_t           *fog;

	for ( i = 1 ; i < tr.world->numfogs ; i++ ) {
		fog = &tr.world->fogs[i];
		for ( j = 0 ; j < 3 ; j++ ) {
			if ( re->e.origin[j] + bmodel->bounds[0][j] > fog->bounds[1][j] ) {
				break;
			}
			if ( re->e.origin[j] + bmodel->bounds[0][j] < fog->bounds[0][j] ) {
				break;
			}
		}
		if ( j == 3 ) {
			return i;
		}
		for ( j = 0 ; j < 3 ; j++ ) {
			if ( re->e.origin[j] + bmodel->bounds[1][j] > fog->bounds[1][j] ) {
				break;
			}
			if ( bmodel->bounds[1][j] < fog->bounds[0][j] ) {
				break;
			}
		}
		if ( j == 3 ) {
			return i;
		}
	}

	return 0;
}

//----(SA) done


/*
=================
R_AddBrushModelSurfaces
=================
*/
static const char *R_RenderTestBrushEmpty(const bmodel_t *bm) {
    int i;
    if (!bm->numSurfaces) return "no-surfaces";
    if (!tr.world || !tr.world->isCod1) return "brush-culled";
    for (i=0;i<bm->numSurfaces;i++) {
        const surfaceType_t *data=bm->firstSurface[i].data;
        if (!data || *data!=SF_SKIP) return "brush-culled";
    }
    return "brush-skip";
}

static void R_RenderTestInline(int first,const trRefEntity_t *ent,const model_t *model) {
    static int lastSerial,lastRevision,lastEntity,lastHandle,lastCount;
    static char lastMap[MAX_QPATH];
    static vec3_t lastOrigin,lastForward;
    int serial,i,j,end=tr.refdef.numDrawSurfs;
    const bmodel_t *bm=model->bmodel;
    cvar_t *owner,*capture;
    if (!tr.world || !tr.world->isCod1 || tr.viewParms.isPortal || first>end ||
        first<0 || end-first>MAX_DRAWSURFS || ent->e.entityNum<=0 || model->name[0]!='*') return;
    owner=ri.Cvar_Get("sv_rtMap","",CVAR_ROM|CVAR_TEMP);
    if (!*owner->string || Q_stricmp(owner->string,tr.world->baseName)) return;
    capture=ri.Cvar_Get("rt_serial","0",CVAR_TEMP);
    serial=capture->integer;
    if (serial<=0 || (lastSerial==serial && lastEntity==ent->e.entityNum &&
        lastRevision==capture->modificationCount && !strcmp(lastMap,tr.world->name) &&
        lastHandle==ent->e.hModel && lastCount==end-first &&
        VectorCompare(lastOrigin,ent->e.origin) && VectorCompare(lastForward,ent->e.axis[0]))) return;
    lastSerial=serial; lastEntity=ent->e.entityNum; lastHandle=ent->e.hModel; lastCount=end-first;
    lastRevision=capture->modificationCount;
    Q_strncpyz(lastMap,tr.world->name,sizeof(lastMap));
    VectorCopy(ent->e.origin,lastOrigin);
    VectorCopy(ent->e.axis[0],lastForward);
    /* Each accepted surface is queued once, in source order. The shared
     * SF_SKIP sentinel has no geometry or registered material of its own.
     * Identify skipped soups by their msurface, never by that sentinel. */
    for (i=0,j=first;i<bm->numSurfaces;i++) {
        const msurface_t *s=bm->firstSurface+i;
        const cod1SurfaceMaterial_t *source;
        const shader_t *shader;
        const char *name,*reason="queued";
        int soup,skipped=s->data && *s->data==SF_SKIP;
        if (!skipped) {
            if (j>=end || tr.refdef.drawSurfs[j & DRAWSURF_MASK].surface!=s->data) continue;
            j++;
        }
        source=R_Cod1InlineMaterial(s,&soup,&name);
        shader=skipped?NULL:s->shader;
        if (skipped) {
            reason="unclassified";
            if (source && source->status==COD1_SURFACE_FLAG_SKIP && source->resolvedShaderIndex==-1) {
                if (source->surfaceFlags&SURF_NODRAW) reason="nodraw";
                else if (source->surfaceFlags&SURF_SKIP) reason="skip";
            } else if (source && source->status==COD1_SURFACE_SKY_SKIP && (source->surfaceFlags&SURF_SKY)) {
                reason="sky-skip";
            }
        }
        ri.Printf(PRINT_ALL,
            "[render_test] stage=%s serial=%d map=%s ent=%d handle=%d model=%s "
            "surface=%d xyz=%.3f,%.3f,%.3f forward=%.4f,%.4f,%.4f material=%d shader=%s "
            "default=%d reason=%s surfaceCount=%d soup=%d bspMaterial=%d flags=%08x contents=%08x bspName=%s\n",
            skipped?"brush_skip":"brush_draw",serial,tr.world->name,lastEntity,lastHandle,model->name,i,
            lastOrigin[0],lastOrigin[1],lastOrigin[2],lastForward[0],lastForward[1],lastForward[2],
            shader?shader->index:-1,shader?shader->name:"-",
            shader?(shader==tr.defaultShader || shader->defaultShader):-1,reason,bm->numSurfaces,soup,
            source?source->materialIndex:-1,source?source->surfaceFlags:0u,source?source->contentFlags:0u,name);
    }
}

void R_AddBrushModelSurfaces( trRefEntity_t *ent ) {
	bmodel_t    *bmodel;
	int clip;
	model_t     *pModel;
	int i;
	int fognum,first;

	pModel = R_GetModelByHandle( ent->e.hModel );

	bmodel = pModel->bmodel;

	clip = R_CullLocalBox( bmodel->bounds );
	if ( clip == CULL_OUT ) {
		if (r_renderTestTrace && r_renderTestTrace->integer) R_RenderTestModel(ent,0,-1,"frustum");
		return;
	}

	R_DlightBmodel( bmodel );

//----(SA) modified
	// determine if in fog
	fognum = R_BmodelFogNum( ent, bmodel );
	first = tr.refdef.numDrawSurfs;

	for ( i = 0 ; i < bmodel->numSurfaces ; i++ ) {
		( bmodel->firstSurface + i )->fogIndex = fognum;
		R_AddWorldSurface( bmodel->firstSurface + i, tr.currentEntity->needDlights );
	}
	if (r_renderTestTrace && r_renderTestTrace->integer) {
		/* Read only this brush's queued range. The first face in the
		 * lump may have been culled or replaced with a different shader. */
		int end=tr.refdef.numDrawSurfs;
		if (first==end) R_RenderTestModel(ent,0,-1,R_RenderTestBrushEmpty(bmodel));
		else if (first<0 || end<first || end-first>MAX_DRAWSURFS) R_RenderTestModel(ent,0,-1,"draw-overflow");
		else for (i=first;i<end;i++) {
			int owner,fog,dl,tess;
			shader_t *sh;
			R_DecomposeSort(tr.refdef.drawSurfs[i&DRAWSURF_MASK].sort,&owner,&sh,&fog,&dl,&tess);
			R_RenderTestModel(ent,0,sh?sh->index:-1,"brush");
		}
		R_RenderTestInline(first,ent,pModel);
	}
//----(SA) end
}


/*
=============================================================

	WORLD MODEL

=============================================================
*/


/*
================
R_RecursiveWorldNode
================
*/
static void R_RecursiveWorldNode( mnode_t *node, int planeBits, int dlightBits, cplane_t *farPlane ) {

	do {
		int newDlights[2];

		// if the node wasn't marked as potentially visible, exit
		if ( node->visframe != tr.visCount ) {
			return;
		}

		// if the bounding volume is outside the frustum, nothing
		// inside can be visible OPTIMIZE: don't do this all the way to leafs?

		if ( !r_nocull->integer ) {
			int r;

			if ( farPlane ) {
				r = BoxOnPlaneSide( node->mins, node->maxs, farPlane );
				if ( r == 2 ) return;
				if ( r == 1 ) farPlane = NULL;
			}
			if ( planeBits & 1 ) {
				r = BoxOnPlaneSide( node->mins, node->maxs, &tr.viewParms.frustum[0] );
				if ( r == 2 ) {
					return;                     // culled
				}
				if ( r == 1 ) {
					planeBits &= ~1;            // all descendants will also be in front
				}
			}

			if ( planeBits & 2 ) {
				r = BoxOnPlaneSide( node->mins, node->maxs, &tr.viewParms.frustum[1] );
				if ( r == 2 ) {
					return;                     // culled
				}
				if ( r == 1 ) {
					planeBits &= ~2;            // all descendants will also be in front
				}
			}

			if ( planeBits & 4 ) {
				r = BoxOnPlaneSide( node->mins, node->maxs, &tr.viewParms.frustum[2] );
				if ( r == 2 ) {
					return;                     // culled
				}
				if ( r == 1 ) {
					planeBits &= ~4;            // all descendants will also be in front
				}
			}

			if ( planeBits & 8 ) {
				r = BoxOnPlaneSide( node->mins, node->maxs, &tr.viewParms.frustum[3] );
				if ( r == 2 ) {
					return;                     // culled
				}
				if ( r == 1 ) {
					planeBits &= ~8;            // all descendants will also be in front
				}
			}

		}

		if ( node->contents != -1 ) {
			break;
		}

		// node is just a decision point, so go down both sides
		// since we don't care about sort orders, just go positive to negative
		// determine which dlights are needed
		newDlights[0] = 0;
		newDlights[1] = 0;
/*
//		if ( dlightBits )
		{
			int	i;

			for ( i = 0 ; i < tr.refdef.num_dlights ; i++ ) {
				dlight_t	*dl;
				float		dist;

//				if ( dlightBits & ( 1 << i ) ) {
					dl = &tr.refdef.dlights[i];
					dist = DotProduct( dl->origin, node->plane->normal ) - node->plane->dist;

					if ( dist > -dl->radius ) {
						newDlights[0] |= ( 1 << i );
					}
					if ( dist < dl->radius ) {
						newDlights[1] |= ( 1 << i );
					}
//				}
			}
		}
*/
		// recurse down the children, front side first
		R_RecursiveWorldNode( node->children[0], planeBits, newDlights[0], farPlane );

		// tail recurse
		node = node->children[1];
		dlightBits = newDlights[1];
	} while ( 1 );

	{
		// leaf node, so add mark surfaces
		int c;
		msurface_t  *surf, **mark;

		// RF, hack, dlight elimination above is unreliable
		dlightBits = 0xffffffff;

		tr.pc.c_leafs++;

		// add to z buffer bounds
		if ( node->mins[0] < tr.viewParms.visBounds[0][0] ) {
			tr.viewParms.visBounds[0][0] = node->mins[0];
		}
		if ( node->mins[1] < tr.viewParms.visBounds[0][1] ) {
			tr.viewParms.visBounds[0][1] = node->mins[1];
		}
		if ( node->mins[2] < tr.viewParms.visBounds[0][2] ) {
			tr.viewParms.visBounds[0][2] = node->mins[2];
		}

		if ( node->maxs[0] > tr.viewParms.visBounds[1][0] ) {
			tr.viewParms.visBounds[1][0] = node->maxs[0];
		}
		if ( node->maxs[1] > tr.viewParms.visBounds[1][1] ) {
			tr.viewParms.visBounds[1][1] = node->maxs[1];
		}
		if ( node->maxs[2] > tr.viewParms.visBounds[1][2] ) {
			tr.viewParms.visBounds[1][2] = node->maxs[2];
		}

		// add the individual surfaces
		mark = node->firstmarksurface;
		c = node->nummarksurfaces;
		while ( c-- ) {
			// the surface may have already been added if it
			// spans multiple leafs
			surf = *mark;
			R_AddWorldSurface( surf, dlightBits );
			mark++;
		}
	}

}


/*
===============
R_PointInLeaf
===============
*/
static mnode_t *R_PointInLeaf( vec3_t p ) {
	mnode_t     *node;
	float d;
	cplane_t    *plane;

	if ( !tr.world ) {
		ri.Error( ERR_DROP, "R_PointInLeaf: bad model" );
	}

	node = tr.world->nodes;
	while ( 1 ) {
		if ( node->contents != -1 ) {
			break;
		}
		plane = node->plane;
		d = DotProduct( p,plane->normal ) - plane->dist;
		if ( d > 0 ) {
			node = node->children[0];
		} else {
			node = node->children[1];
		}
	}

	return node;
}

/*
==============
R_ClusterPVS
==============
*/
static const byte *R_ClusterPVS( int cluster ) {
	if ( !tr.world || !tr.world->vis || cluster < 0 || cluster >= tr.world->numClusters ) {
		return tr.world->novis;
	}

	return tr.world->vis + cluster * tr.world->clusterBytes;
}



/*
===============
R_MarkLeaves

Mark the leaves and nodes that are in the PVS for the current
cluster
===============
*/
static void R_MarkLeaves( void ) {
	const byte  *vis;
	mnode_t *leaf, *parent;
	int i;
	int cluster;

	// lockpvs lets designers walk around to determine the
	// extent of the current pvs
	if ( r_lockpvs->integer ) {
		return;
	}

	// current viewcluster
	leaf = R_PointInLeaf( tr.viewParms.pvsOrigin );
	cluster = leaf->cluster;

	// if the cluster is the same and the area visibility matrix
	// hasn't changed, we don't need to mark everything again

	// if r_showcluster was just turned on, remark everything
	if ( tr.viewCluster == cluster && !tr.refdef.areamaskModified
		 && !r_showcluster->modified ) {
		return;
	}

	if ( r_showcluster->modified || r_showcluster->integer ) {
		r_showcluster->modified = qfalse;
		if ( r_showcluster->integer ) {
			ri.Printf( PRINT_ALL, "cluster:%i  area:%i\n", cluster, leaf->area );
		}
	}

	tr.visCount++;
	tr.viewCluster = cluster;

	if ( r_novis->integer || tr.viewCluster == -1 ) {
		for ( i = 0 ; i < tr.world->numnodes ; i++ ) {
			if ( tr.world->nodes[i].contents != CONTENTS_SOLID ) {
				tr.world->nodes[i].visframe = tr.visCount;
			}
		}
		return;
	}

	vis = R_ClusterPVS( tr.viewCluster );

	/* BSP59 decision nodes have cluster == -1 (R_LoadCod1SpatialWorld).
	 * Only leaves can seed PVS marking; their parent walk still marks nodes.
	 * Keep the legacy RTCW scan: its loader does not assign node clusters. */
	i = tr.world->isCod1 ? tr.world->numDecisionNodes : 0;
	for ( leaf = tr.world->nodes + i ; i < tr.world->numnodes ; i++, leaf++ ) {
		cluster = leaf->cluster;
		if ( cluster < 0 || cluster >= tr.world->numClusters ) {
			continue;
		}

		// check general pvs
		if ( !( vis[cluster >> 3] & ( 1 << ( cluster & 7 ) ) ) ) {
			continue;
		}

		// check for door connection
		if ( ( tr.refdef.areamask[leaf->area >> 3] & ( 1 << ( leaf->area & 7 ) ) ) ) {
			continue;       // not visible
		}

		parent = leaf;
		do {
			if ( parent->visframe == tr.visCount ) {
				break;
			}
			parent->visframe = tr.visCount;
			parent = parent->parent;
		} while ( parent );
	}
}


/*
=============
R_AddWorldSurfaces
=============
*/
static void R_RenderTestBspView(int first) {
    static int lastSerial;
    int serial;
    cvar_t *owner=ri.Cvar_Get("sv_rtMap","",CVAR_ROM|CVAR_TEMP);
    mnode_t *leaf;
    vec3_t eye;
    if (!*owner->string || Q_stricmp(owner->string,tr.world->baseName)) return;
    if (sscanf(ri.Cvar_Get("rt_bspView","",CVAR_TEMP)->string,"%d %f %f %f",&serial,
               &eye[0],&eye[1],&eye[2])!=4 || serial<=0 || serial==lastSerial ||
        serial!=ri.Cvar_Get("rt_serial","0",CVAR_TEMP)->integer ||
        DistanceSquared(eye,tr.viewParms.pvsOrigin)>.01f) return;
    lastSerial=serial;
    leaf=R_PointInLeaf(tr.viewParms.pvsOrigin);
    ri.Printf(PRINT_ALL,"[render_test] stage=bsp_draw serial=%d map=%s surfaces=%d cluster=%d cell=%d "
              "eye=%.2f,%.2f,%.2f\n",serial,tr.world->name,tr.refdef.numDrawSurfs-first,
              leaf->cluster,R_Cod1ViewCell(leaf),eye[0],eye[1],eye[2]);
}

void R_AddWorldSurfaces( void ) {
	cplane_t farPlane;
	int firstDrawSurfs;
	if ( !r_drawworld->integer ) {
		return;
	}

	if ( tr.refdef.rdflags & RDF_NOWORLDMODEL ) {
		return;
	}

	tr.currentEntityNum = ENTITYNUM_WORLD;
	tr.shiftedEntityNum = tr.currentEntityNum << QSORT_ENTITYNUM_SHIFT;

	// determine which leaves are in the PVS / areamask
	R_MarkLeaves();

	// clear out the visible min/max
	ClearBounds( tr.viewParms.visBounds[0], tr.viewParms.visBounds[1] );

	// perform frustum culling and add all the potentially visible surfaces
	if ( tr.refdef.num_dlights > 32 ) {
		tr.refdef.num_dlights = 32 ;
	}
	firstDrawSurfs = tr.refdef.numDrawSurfs;
	R_RecursiveWorldNode( tr.world->nodes, 15,
		tr.refdef.num_dlights == 32 ? ~0u : ( 1u << tr.refdef.num_dlights ) - 1u,
		R_Cod1FarPlane( &farPlane ) ? &farPlane : NULL );

	if ( r_renderTestTrace && r_renderTestTrace->integer && tr.world->isCod1 && !tr.viewParms.isPortal ) {
		R_RenderTestStaticWorld( firstDrawSurfs );
		R_RenderTestBspView( firstDrawSurfs );
	}

	/* One compact line per second while enabled. Count draw references after
	 * RTCW frustum/PVS culling, then report the native BSP59 camera cell. */
	if ( tr.world->isCod1 && !tr.viewParms.isPortal ) {
		static cvar_t *cod1Diag;
		static unsigned lastReport;
		static qboolean wasEnabled;
		unsigned now;
		mnode_t *viewLeaf;
		int i, markedLeaves = 0;
		if ( !cod1Diag ) cod1Diag = ri.Cvar_Get( "r_cod1Diag", "0", 0 );
		if ( !cod1Diag->integer ) {
			wasEnabled = qfalse;
			return;
		}
		now = (unsigned)ri.Milliseconds();
		if ( wasEnabled && (unsigned)( now - lastReport ) < 1000u ) return;
		wasEnabled = qtrue;
		lastReport = now;
		viewLeaf = R_PointInLeaf( tr.viewParms.pvsOrigin );
		for ( i = tr.world->numDecisionNodes; i < tr.world->numnodes; i++ ) {
			mnode_t *leaf = &tr.world->nodes[i];
			if ( leaf->contents != CONTENTS_SOLID && leaf->visframe == tr.visCount ) {
				markedLeaves++;
			}
		}
		ri.Printf( PRINT_ALL,
			"[BSP59 R4 renderer] map=%s pvsOrigin=%.1f,%.1f,%.1f cell=%d cluster=%d area=%d pvs=%s markedLeaves=%d worldDrawRefs=%d\n",
			tr.world->baseName, tr.viewParms.pvsOrigin[0], tr.viewParms.pvsOrigin[1],
			tr.viewParms.pvsOrigin[2], R_Cod1ViewCell( viewLeaf ),
			viewLeaf->cluster, viewLeaf->area,
			r_novis->integer ? "forced_all" : ( tr.world->vis ? "map" : "absent" ),
			markedLeaves, tr.refdef.numDrawSurfs - firstDrawSurfs );
	}
}
