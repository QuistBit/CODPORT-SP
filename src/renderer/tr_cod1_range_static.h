/* Front-end diagnostics for the private static range. The existing world
 * loader owns parsing, LOD choice, material registration, baking and culling. */
#include "tr_cod1_range_trace.h"

typedef struct {
    int zone, page, source, first, count, serial;
    byte decision[XM14_SURFS];
} rtStaticRow_t;

static struct {
    cvar_t *serial;
    rtStaticRow_t rows[8];
} rtStatic;

static void R_RenderTestStaticBegin(void) {
    memset(&rtStatic,0,sizeof(rtStatic));
    if (!Q_stricmp(s_worldData.name,"maps/render_test.bsp") &&
        r_renderTestTrace && r_renderTestTrace->integer &&
        ri.Cvar_Get("rt_batch","0",CVAR_TEMP)->integer==1 &&
        ri.Cvar_Get("rt_static","0",CVAR_TEMP)->integer==1)
        rtStatic.serial=ri.Cvar_Get("rt_serial","0",CVAR_TEMP);
}

static void R_RenderTestStaticLoad(const cod1StaticEntity *e,int first,int count,
                                  shader_t **skins,const char *reason) {
    const char *tag=e->rangeTag;
    int i,slot,page=0,defaults=0;
    rtStaticRow_t *row;
    if ((tag[0]!='A' && tag[0]!='I') || tag[5]!=':' || tag[6]<'0' || tag[6]>'7') return;
    for (i=1;i<=4;i++) {
        if (tag[i]<'0' || tag[i]>'9') return;
        page=page*10+tag[i]-'0';
    }
    if (page>=4096 || count<0 || count>XM14_SURFS) return;
    slot=tag[6]-'0';
    for (i=0;i<count;i++) if (skins[i]->defaultShader) defaults++;
    ri.Printf(PRINT_ALL,
        "[render_test] stage=static_load zone=%c page=%d slot=%d source=%d xyz=%.0f,%.0f,%.0f "
        "yaw=%.0f lod=0 surfaces=%d defaults=%d%s%s name=%s\n",
        tag[0],page,slot,e->sourceIndex,e->origin[0],e->origin[1],e->origin[2],e->angles[1],
        count,defaults,reason?" reason=":"",reason?reason:"",e->model+7);
    if (!count) return;
    /* Models are sorted by name and the surface array is relocated after
     * baking. Save indices, never pointers into temporary allocations. */
    row=rtStatic.rows+slot;
    row->zone=tag[0]; row->page=page; row->source=e->sourceIndex;
    row->first=first; row->count=count;
}

void R_RenderTestStaticWorld(int firstDrawSurf) {
    int serial,slot,i,j,end=tr.refdef.numDrawSurfs;
    if (!rtStatic.serial || tr.world!=&s_worldData || firstDrawSurf<0 ||
        end<firstDrawSurf || end-firstDrawSurf>MAX_DRAWSURFS) return;
    serial=rtStatic.serial->integer;
    if (serial<=0) return;
    for (slot=0;slot<8;slot++) {
        rtStaticRow_t *row=rtStatic.rows+slot;
        if (!row->count || row->first<0 || row->first>tr.world->numsurfaces-row->count) continue;
        if (row->serial!=serial) {
            row->serial=serial;
            memset(row->decision,0,sizeof(row->decision));
        }
        for (i=0;i<row->count;i++) {
            msurface_t *s=tr.world->surfaces+row->first+i;
            int state=1;
            /* R_AddWorldSurface stamps each visited surface before culling.
             * Check the actual world queue span, before any brush entities. */
            if (s->viewCount==tr.viewCount) {
                state=2;
                for (j=firstDrawSurf;j<end;j++)
                    if (tr.refdef.drawSurfs[j & DRAWSURF_MASK].surface==s->data) { state=3; break; }
            }
            if (row->decision[i]==state) continue;
            row->decision[i]=(byte)state;
            ri.Printf(PRINT_ALL,
                "[render_test] stage=static_draw serial=%d zone=%c page=%d slot=%d source=%d "
                "surface=%d lod=0 route=%s material=%d shader=%s\n",serial,row->zone,row->page,
                slot,row->source,i,state==3?"submitted":state==2?"culled":"not-visited",
                s->shader->index,s->shader->name);
        }
    }
}
