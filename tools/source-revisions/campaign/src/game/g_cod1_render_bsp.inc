/* The installed map supplies its own reference frames. No range pads or
 * demo actors are mixed into a diagnostic view of a real BSP. */
#include "g_cod1_render_inline.inc"

static void RT_BspFrame(const RT_Choice *desired) {
    RT_Row rows[RT_SLOTS];
    RT_Object *o;
    RT_BspPose pose=rtBsp.start;
    int i,count,zone=desired->zone,page=desired->page,slot=desired->slot;
    int camera,angle,height,distance,serial,brush=0,autoDistance=0,clear=1;
    vec3_t eye,center,forward,angles;
    if (rt.serial && !memcmp(&rt.choice,desired,sizeof(*desired))) return;
    for (i=0;i<rt.total;i++) RT_FreeObject(rt.objects+i);
    memset(rt.objects,0,sizeof(rt.objects));
    rt.total=0; rt.choice=*desired;
    rt.now=RT_Get("rt_time",0,86400000,0);
    trap_Cvar_Set("rt_clock",va("%d",rt.now));
    if (page<0) {
        trap_Cvar_Set("rt_bspView","");
        RT_Publish();
        return;
    }
    count=RT_ReadPage(rt.db,zone,page,rows);
    if (!desired->solo || *desired->pick || *desired->anim || desired->drop ||
        slot<0 || slot>=count) { G_Error("render_test: invalid BSP plan"); return; }
    o=rt.objects;
    o->spec=rows[slot];
    if (zone==8) {
        if (strcmp(o->spec.kind,"bsp") || strcmp(o->spec.mode,"world") ||
            strcmp(o->spec.name,rtBsp.map)) { G_Error("render_test: wrong BSP world"); return; }
    } else {
        brush=RT_BspBrushSource(&o->spec);
        if (!brush) { G_Error("render_test: invalid BSP brush owner"); return; }
        pose=rtBsp.brush[brush];
    }
    rt.total=1;
    serial=rt.serial+1;
    G_Printf("[render_test] stage=plan zone=%c page=%d slot=%d solo=1 rows=1\n",'A'+zone,page,slot);
    VectorCopy(pose.origin,o->origin);
    VectorCopy(pose.origin,center);
    VectorCopy(pose.angles,angles);
    if (brush && !RT_BspBrush(o,brush,center,angles,&autoDistance)) {
        G_Error("render_test: BSP mover creation failed"); return;
    }
    camera=RT_Get("rt_cam",1,5,1);
    angle=RT_Get("rt_angle",-360,360,-361);
    height=RT_Get("rt_height",-800,1400,brush?0:42);
    distance=RT_Get("rt_distance",64,2800,autoDistance);
    if (angle!=-361) angles[YAW]=(float)angle;
    else angles[YAW]+=camera==2?90.0f:camera==3?180.0f:camera==4?-45.0f:0.0f;
    if (camera>=4) angles[PITCH]=camera==5?65.0f:22.0f;
    center[2]+=height;
    if (brush) {
        clear=RT_BspBrushEye(o,center,distance,camera==1 && angle==-361,angles,eye);
        if (clear<0) { G_Error("render_test: BSP mover owner changed"); return; }
    } else {
        AngleVectors(angles,forward,NULL,NULL);
        VectorMA(center,-(float)distance,forward,eye);
    }
    trap_Cvar_Set("rt_bspView",va("%d %.4f %.4f %.4f %.4f %.4f %.4f",serial,
        eye[0],eye[1],eye[2],angles[0],angles[1],angles[2]));
    G_Printf("[render_test] stage=bsp_plan zone=%c page=%d slot=%d serial=%d source=%d class=%s "
             "origin=%.9g,%.9g,%.9g angles=%.9g,%.9g,%.9g authored=%d eye=%.2f,%.2f,%.2f clear=%d name=%s\n",
             'A'+zone,page,slot,serial,pose.source,pose.classname,pose.origin[0],pose.origin[1],
             pose.origin[2],pose.angles[0],pose.angles[1],pose.angles[2],pose.hasOrigin,eye[0],eye[1],eye[2],clear,o->spec.name);
    RT_Publish();
}
