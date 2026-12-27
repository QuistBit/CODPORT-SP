/* A producer of normal SP entities, not a second renderer. Compiled into
 * g_main.c only. A map restart destroys the catalog and all references. */
#include "bg_cod1_render_range.h"
#include "g_cod1_dropped_item.h"
#include "bg_cod1_script_entity.h"
#include "g_cod1_render_catalog.inc"
#include "g_cod1_render_actor.inc"
#include "g_cod1_render_rig.inc"

#define RT_FOLEY "character_foley|head_foley|gear_us_helmet_scrim|gear_us_foley|weapon_thompson@tag_weapon_right"
#define RT_ELDER "character_elder|head_elder|gear_us_helmet_net|gear_us_elder|weapon_m1carbine@tag_weapon_right"
#define RT_DRIVER "character_german_wehrmacta|basehead2_01"
#define RT_MOODY "character_moody|head_moody|gear_us_helmet|gear_us_moody"

typedef struct {
    char zone;
    const char *kind,*mode,*name,*anim;
    int x,y,z,yaw;
} RT_Case;
/* All positions are relative to the pad, +X forward, +Y left. Each table
 * entry is an independent test. A failed parent must not hide a sibling. */
static const RT_Case rtShow[] = {
    {'A',"xmodel","script_model","crate_misc1","",0,200,0,15},
    {'A',"xmodel","script_model","barrel_black1","",0,112,0,-12},
    {'A',"xmodel","script_model","chair_office","",0,0,0,160},
    {'A',"xmodel","script_model","sandbags_long","",0,-185,0,0},
    {'A',"inline","brush","*1","",0,-370,0,0},
    {'B',"xmodel","move","crate_misc1","",0,250,0,0},
    {'B',"xmodel","spin","chair_office","",0,110,0,120},
    {'B',"xmodel","toggle","barrel_black1","",0,0,0,0},
    {'B',"xmodel","spawn","sandbags_short","",0,-140,0,0},
    {'B',"inline","mover","*1","",0,-310,0,30},
    {'B',"xmodel","swap","chair_office","",0,-470,0,155},
    {'C',"xmodel","actor",RT_FOLEY,"stand_alert_1",0,175,0,185},
    {'C',"xmodel","actor",RT_ELDER,"combatrun_forward_1",0,92,0,185},
    {'C',"xmodel","actor",RT_DRIVER,"germantruck_driver_drive_loop",0,6,0,180},
    {'C',"xmodel","actor",RT_ELDER,"prone_crawl",0,-90,0,180},
    {'C',"xmodel","actor",RT_FOLEY,"death_stand_dropinplace",0,-186,0,150},
    {'C',"xmodel","actor",RT_MOODY,"kubelwagon_moody_sitidle",0,-275,0,165},
    {'D',"xmodel","weapon","weapon_m1garand","",0,150,44,90},
    {'D',"xmodel","weapon","viewmodel_m1garand","",0,90,44,90},
    {'D',"xmodel","weapon","mg42_bipod","",0,0,44,120},
    {'D',"xmodel","weapon","healthpack","",0,-82,28,0},
    {'D',"xmodel","weapon","ammo_panzerfaust_box1","",0,-155,28,0},
    {'D',"xmodel","actor",RT_FOLEY,"stand_alert_1",0,-230,0,140},
    {'D',"weapon","drop","mp40","",0,246,64,90},
    {'E',"xmodel","vehicle","vehicle_german_truck","",0,0,0,135},
    {'E',"xmodel","vehicle","vehicle_tank_t34","",0,390,0,-140},
    {'E',"xmodel","vehicle","vehicle_tank_tiger","",0,-406,0,138},
    {'E',"xmodel","vehicle","c47","",520,120,420,90},
    {'E',"xmodel","vehicle","vehicle_plane_stuka","",420,-650,240,170},
    {'E',"xmodel","rig","parachute_animrig","parachute_idlea",190,860,196,150},
    {'E',"xmodel","script_model","parachute_flat_a","",810,800,0,45},
    {'E',"xmodel","driver",RT_DRIVER,"germantruck_driver_drive_loop",0,0,0,0},
    {'F',"xmodel","actor",RT_FOLEY,"stand_alert_1+facial_alert01",0,128,0,170},
    {'F',"xmodel","actor",RT_ELDER,"prone_crawl",0,0,0,180},
    {'F',"xmodel","actor",RT_MOODY,"kubelwagon_moody_sitidle",0,-120,0,160},
    {'F',"xmodel","actor",RT_DRIVER,"germantruck_driver_drive_loop",0,-225,0,155},
    {'F',"xmodel","rig","parachute_animrig","parachute_idlea",180,-480,220,150},
    {'F',"xmodel","rider",RT_ELDER,"airborne_idleA",180,-480,220,150},
    {'G',"fx","effect","smoke/whitesmoke_em","",0,300,32,0},
    {'G',"fx","effect","smoke/whitesmoke_em","",0,-300,32,0},
    {'G',"fx","effect","explosions/em_exsmoke","",0,150,24,0},
    {'G',"fx","effect","explosions/em_exsmoke","",0,-150,24,0},
    {'G',"fx","effect","fire/em_fire2","",0,0,12,0},
    {'G',"fx","effect","impacts/metalhit_small","",0,435,16,0},
    {'G',"fx","effect","explosions/explosion1","",0,-435,36,0},
    {'H',"image","hud","gfx/hud/hud@compassface.tga","",0,0,0,0},
    {'H',"image","hud","gfx/hud/hud@compassback.tga","",0,0,0,0},
    {'H',"image","hud","gfx/reticle/center_cross.tga","",0,0,0,0},
    {'H',"image","hud","gfx/reticle/mg42_cross.tga","",0,0,0,0},
    {'H',"shader","hud","hudObjective","",0,0,0,0},
    {'H',"shader","hud","hintActivate","",0,0,0,0},
    {'H',"image","hud","gfx/hud/hud@health_bar.tga","",0,0,0,0},
    {'H',"shader","hud","hudStanceStand","",0,0,0,0},
    {'I',"xmodel","lod","crate_misc1","",-350,176,0,0},
    {'I',"xmodel","lod","crate_misc1","",-48,74,0,0},
    {'I',"xmodel","lod","crate_misc1","",240,-130,0,0},
    {'I',"xmodel","lod","crate_misc1","",710,-302,0,0},
    {'I',"xmodel","lod","tree_pine_mid","",660,550,0,0},
    {'I',"light","light","point","",0,100,94,0}
};

typedef struct {
    RT_Row spec;
    char model[RT_LABEL_MAX],anim[MAX_QPATH*2];
    GscEntityRef owner;
    vec3_t origin;
    int yaw,active,retired,reason,variant;
} RT_Object;
typedef struct {
    int zone,page,slot,solo,drop,reset,link,fxHeight,fxAxis;
    char anim[MAX_QPATH*2],pick[MAX_QPATH],view[RT_LABEL_MAX],vehicle[MAX_QPATH];
} RT_Choice;
typedef struct {
    RT_Catalog *db;
    RT_Choice choice;
    RT_Object objects[RT_MAX_ROWS];
    int total,serial,now,prev,seek,spin,angle,trace,lastTrace,staticPage,fog;
    uint64_t dropEpoch;
} RT_Run;
static RT_Run rt;
static int RT_LinkReset(void);
static void RT_VehiclePlan(int zone);
static int RT_VehicleLive(void);
static int RT_VehicleRetire(void);
static void RT_VehicleFail(const char *);
static void G_RenderTestVehicleScript(void);
static void G_RenderTestVehicleVisit(int slot);

static int RT_Get(const char *key,int low,int high,int def) {
    char text[48];
    trap_Cvar_VariableStringBuffer(key,text,sizeof(text));
    return RT_Decimal(text,low,high,def);
}
static void RT_ReadControl(RT_Choice *c) {
    char zone[8];
    memset(c,0,sizeof(*c));
    trap_Cvar_VariableStringBuffer("rt_zone",zone,sizeof(zone));
    c->zone=RT_Zone(*zone);
    if (c->zone<0) c->zone='E'-'A';
    c->page=RT_Get("rt_page",-1,RT_NUM_PAGES-1,-1);
    c->slot=RT_Get("rt_slot",-1,RT_SLOTS-1,-1);
    c->solo=RT_Get("rt_solo",0,1,0);
    c->drop=RT_Get("rt_drop",0,1,0);
    c->fxHeight=RT_Get("rt_fxheight",1,1400,16);
    c->fxAxis=RT_Get("rt_fxaxis",0,2,0);
    c->reset=RT_Get("rt_reset",0,99999999,0);
    trap_Cvar_VariableStringBuffer("rt_anim",c->anim,sizeof(c->anim));
    trap_Cvar_VariableStringBuffer("rt_pick",c->pick,sizeof(c->pick));
    if (!RT_SafeName(c->anim,sizeof(c->anim)-1)) *c->anim=0;
    if (!RT_SafeName(c->pick,sizeof(c->pick)-1)) *c->pick=0;
    if (c->zone=='E'-'A' && c->page==-1 && c->slot==-1 && !*c->pick && !*c->anim &&
        !rtBsp.active && !(RT_Get("rt_batch",0,1,0) && RT_Get("rt_static",0,1,0))) {
        c->link=RT_Get("rt_link",0,2,0);
        trap_Cvar_VariableStringBuffer("rt_vehicle",c->vehicle,sizeof(c->vehicle));
    }
    /* In solo mode the first-person selection owns the F slot. A mannequin
     * behind the gun would make the two poses hard to distinguish. */
    if (c->solo && c->zone=='F'-'A' && c->page==-1 && c->slot>=0 && !*c->pick) {
        trap_Cvar_VariableStringBuffer("rt_view",c->view,sizeof(c->view));
        if (!RT_BaseName(c->view)) *c->view=0;
    }
}

/* Deliberately use the real ET_ITEM, queue, model resource, world collision,
 * pickup and retirement. Only the release conditions are fixture data.
 * The diagnostic clock must never overwrite physics after the drop. */
static int RT_DropCurrent(void *user) {
    return user==&rt && rt.dropEpoch && g_renderTestActive &&
           !level.restarted && !level.spawning && G_Cod1EntityMapEpoch()==rt.dropEpoch;
}
static void RT_ReleaseDrops(void) {
    if (rt.dropEpoch && !G_Cod1DroppedItemsStop(rt.dropEpoch))
        G_Printf("[render_test] stage=drop reason=cleanup\n");
    rt.dropEpoch=0;
}
static int RT_WeaponDrop(RT_Object *o,int log) {
    int fresh=!o->active;
    gentity_t *e;
    if (o->retired) return 0;
    if (fresh) {
        cod1DroppedItemRequest_t q={0};
        const cwDef_t *def;
        char error[128]={0};
        int clip;
        /* G_RunFrame also runs during server startup, before client 0 has
         * a live body. The drop queue needs the real player's position. */
        if (!g_entities[0].inuse || !g_entities[0].client ||
            g_entities[0].client->pers.connected!=CON_CONNECTED) return 0;
        q.cwIndex=CW_Find(o->spec.name);
        def=q.cwIndex>=0?CW_Get(q.cwIndex):NULL;
        if (!def) {
            o->reason=!Q_stricmpn(o->spec.name,"mp/",3)?12:9;
            return 1;
        }
        if (!rt.dropEpoch) {
            rt.dropEpoch=G_Cod1EntityMapEpoch();
            if (!rt.dropEpoch || !G_Cod1DroppedItemsSelectWorld(rt.dropEpoch,RT_DropCurrent,&rt)) {
                rt.dropEpoch=0; o->reason=10; return 1;
            }
        }
        clip=(int)CW_Number(def,"clipSize");
        q.clip=clip>7?7:clip>0?clip:0;
        q.reserve=0;
        VectorCopy(o->origin,q.origin);
        VectorSet(q.velocity,46,0,45);
        VectorSet(q.angles,0,o->yaw,0);
        VectorSet(q.angularDelta,35,85,120);
        q.angular=1;
        if (!G_Cod1DroppedItemSpawn(&q,&o->owner,error,sizeof(error))) {
            int i,match=0,root=CW_FamilyRoot(q.cwIndex);
            for (i=1;root>=0 && i<WP_NUM_WEAPONS;i++)
                if (CW_WeaponRoot(i)==root) ++match;
            o->reason=match==1?11:13;
            G_Printf("[render_test] stage=drop name=%s reason=%s slots=%d detail=%s\n",
                     o->spec.name,match==1?"spawn":"inventory-slot",match,*error?error:"world-item");
            return 1;
        }
        o->active=1;
    }
    if (!G_Cod1EntitySameAllocation(&o->owner)) {
        o->active=0; o->retired=1;
        G_Printf("[render_test] stage=retired zone=%c page=%d slot=%d ent=%d name=%s\n",
                 'A'+o->spec.zone,o->spec.page,o->spec.slot,o->owner.slot,o->spec.name);
        return 1;
    }
    e=g_entities+o->owner.slot;
    if (fresh || log || e->s.pos.trType!=o->variant || (rt.trace==2 && e->s.pos.trType!=TR_STATIONARY)) {
        G_Printf("[render_test] stage=game zone=%c page=%d slot=%d ent=%d type=%d class=%s model=%d item=%d xyz=%.1f,%.1f,%.1f angles=%.1f,%.1f,%.1f parent=-1 tag=- anim=- time=%d visible=%d linked=%d name=%s trajectory=%d ground=%d clip=%d reserve=%d\n",
            'A'+o->spec.zone,o->spec.page,o->spec.slot,e->s.number,e->s.eType,
            e->classname && e->classname[0]?e->classname:"-",
            e->s.modelindex2,e->s.modelindex,e->r.currentOrigin[0],e->r.currentOrigin[1],e->r.currentOrigin[2],
            e->r.currentAngles[0],e->r.currentAngles[1],e->r.currentAngles[2],level.time,
            !(e->s.eFlags&EF_NODRAW),e->r.linked,o->spec.name,e->s.pos.trType,
            e->s.groundEntityNum,e->cod1DropClip,e->cod1DropReserve);
    }
    o->variant=e->s.pos.trType;
    return fresh;
}

static void RT_FreeObject(RT_Object *o) {
    if (o->active && G_Cod1EntitySameAllocation(&o->owner)) {
        gentity_t *e=g_entities+o->owner.slot;
        if (e->inuse && !e->client) G_FreeEntity(e);
    }
    o->active=0;
}
static void G_RenderTestEnd(void) {
    if (g_renderTestActive) trap_Cvar_Set("rt_serial","0");
    RT_LinkReset();
    RT_ReleaseDrops();
    G_RenderTestRigsReset();
    if (rt.db) { free(rt.db->links); free(rt.db->text); free(rt.db); }
    memset(&rt,0,sizeof(rt));
    g_renderTestActive=qfalse;
}
static void RT_LoadLinks(RT_Catalog *db) {
    fileHandle_t file;
    int length=trap_FS_FOpenFile("render_test.links",&file,FS_READ);
    char *text;
    int rows=0;
    if (length<0) {
        G_Printf("[render_test] stage=links reason=missing\n");
        return;
    }
    text=length>0 && length<=RT_TSV_LIMIT?(char *)malloc(length+1):NULL;
    if (text && trap_FS_ReadCount(text,length,file)==length) {
        text[length]=0;
        rows=RT_Associate(db,text,length);
    }
    trap_FS_FCloseFile(file);
    if (!rows) {
        free(text);
        G_Printf("[render_test] stage=links reason=invalid\n");
    } else G_Printf("[render_test] stage=links rows=%d\n",rows);
}
static void G_RenderTestBegin(void) {
    int length;
    fileHandle_t file;
    char *text;
    if (!g_renderTestActive) return;
    rt.prev=level.time;
    rt.seek=-1;
    trap_Cvar_Set("rt_serial","0");
    length=trap_FS_FOpenFile("render_test.tsv",&file,FS_READ);
    if (length<0) {
        G_Printf("[render_test] stage=catalog reason=missing file=render_test.tsv\n");
        return;
    }
    if (length>0 && length<=RT_TSV_LIMIT) {
        text=(char *)malloc(length);
        rt.db=(RT_Catalog *)calloc(1,sizeof(RT_Catalog));
        if (text && rt.db && trap_FS_ReadCount(text,length,file)==length &&
            RT_Directory(rt.db,text,length)) {
            G_Printf("[render_test] stage=catalog rows=%d\n",rt.db->count);
        } else {
            free(text); free(rt.db); rt.db=NULL;
        }
    }
    trap_FS_FCloseFile(file);
    if (!rt.db) G_Printf("[render_test] stage=catalog reason=invalid\n");
    else RT_LoadLinks(rt.db);
}

static void RT_Define(int zone,int slot,int page,const char *kind,const char *mode,
                      const char *name,const char *anim,int x,int y,int z,int yaw) {
    RT_Object *o;
    int chosen;
    size_t n;
    if (rt.total>=RT_MAX_ROWS) return;
    chosen=zone==rt.choice.zone && (rt.choice.slot<0 || slot==rt.choice.slot);
    if (rt.choice.solo && !chosen) return;
    o=rt.objects+rt.total++;
    o->spec.zone=(char)zone; o->spec.slot=(char)slot; o->spec.page=page;
    Q_strncpyz(o->spec.kind,kind,sizeof(o->spec.kind));
    Q_strncpyz(o->spec.mode,mode,sizeof(o->spec.mode));
    Q_strncpyz(o->model,name,sizeof(o->model));
    n=strcspn(name,"|");
    if (n>=sizeof(o->spec.name)) { o->reason=1; return; }
    memcpy(o->spec.name,name,n); o->spec.name[n]=0;
    Q_strncpyz(o->anim,(chosen&&*rt.choice.anim)?rt.choice.anim:anim,sizeof(o->anim));
    RT_Center(zone,o->origin);
    if (!rt.choice.solo || rt.choice.slot<0) {
        o->origin[0]+=x; o->origin[1]+=y;
    }
    o->origin[2]+=z; o->yaw=yaw;
}
static void RT_Plan(const RT_Choice *choice) {
    RT_Row row[RT_SLOTS];
    int i,n=0,slot[RT_ZONES]={0},zone=choice->zone,page=choice->page;
    rt.staticPage=RT_Get("rt_batch",0,1,0) && RT_Get("rt_static",0,1,0);
    RT_ReleaseDrops();
    for (i=0;i<rt.total;i++) RT_FreeObject(rt.objects+i);
    memset(rt.objects,0,sizeof(rt.objects));
    rt.total=0; rt.choice=*choice; rt.now=0; rt.seek=-1;
    if (*choice->vehicle) {
        RT_VehiclePlan(zone);
        goto publish_plan;
    }
    if (choice->link) {
        RT_Define(zone,0,-1,"xmodel","script_model","vehicle_german_truck","",0,0,0,0);
        RT_Define(zone,1,-1,"xmodel","script_model","crate_misc1","",0,0,94,0);
        goto publish_plan;
    }
    if (*choice->pick) {
        int p,s,which,found=0;
        for (i=0;rt.db && i<RT_ZONES && !found;i++) {
            which=(zone+i)%RT_ZONES;
            for (p=0;p<rt.db->pages[which] && !found;p++) {
                n=RT_ReadPage(rt.db,which,p,row);
                for (s=0;s<n;s++) if (!Q_stricmp(row[s].name,choice->pick)) {
                    zone=which; page=p; rt.choice.slot=s; rt.choice.solo=1; found=1;
                    trap_Cvar_Set("rt_zone",va("%c",'A'+zone));
                    trap_Cvar_Set("rt_slot",va("%d",s)); trap_Cvar_Set("rt_solo","1");
                    trap_Cvar_Set("rt_page",va("%d",page)); break;
                }
            }
        }
        trap_Cvar_Set("rt_pick","");
        /* RT_Choice is compared byte-for-byte on the following tick.
         * Clear the consumed request including its tail so the new
         * selection is not destroyed and spawned a second time. */
        memset(rt.choice.pick,0,sizeof(rt.choice.pick));
        if (!found) G_Printf("[render_test] stage=pick name=%s reason=not-in-inventory\n",choice->pick);
    }
    rt.choice.zone=zone; rt.choice.page=page;
    for (i=0;i<(int)(sizeof(rtShow)/sizeof(rtShow[0]));i++) {
        const RT_Case *a=rtShow+i;
        int pad=RT_Zone(a->zone);
        if (rt.staticPage || *choice->view || (pad==zone && page>=0)) continue;
        RT_Define(pad,slot[pad]++,-1,a->kind,a->mode,a->name,a->anim,a->x,a->y,a->z,a->yaw);
    }
    if (page>=0) {
        n=RT_ReadPage(rt.db,zone,page,row);
        if (!n) G_Printf("[render_test] stage=page zone=%c page=%d reason=no-page\n",'A'+zone,page);
        for (i=0;i<n;i++) {
            const RT_Row *r=row+i;
            RT_Link link;
            int y=(3-2*(i%4))*(zone==4?162:88);
            int z=!strcmp(r->kind,"fx")?choice->fxHeight:zone==3?42:0;
            const char *kind=r->kind,*name=r->name,*mode=r->mode,*anim="";
            if (rt.staticPage) {
                /* The world already owns this mesh. Keep its camera target and
                 * catalogue identity, without creating a second script_model. */
                if (!choice->solo || *choice->anim || choice->drop ||
                    strcmp(kind,"xmodel") || !((zone==0 && !strcmp(mode,"static")) ||
                    (zone==8 && !strcmp(mode,"lod")))) continue;
                mode="misc_model";
            } else if (choice->drop && !strcmp(r->kind,"weapon")) {
                mode="drop"; z=64;
            } else if (RT_FindLink(rt.db,r,&link) && strcmp(link.route,"unsupported")) {
                name=link.model; kind="xmodel"; mode=link.route;
                if (strcmp(link.clip,"-")) anim=link.clip;
                if (!strcmp(mode,"suggested_rig")) mode="rig";
                /* A viewmodel's reference frame is at eye level. Keeping
                 * its origin on the pad would clip the hands at z=0. */
                if (!strcmp(mode,"rig") && !Q_stricmpn(name,"viewmodel_",10)) z=80;
                if (choice->slot<0 || choice->slot==i || !choice->solo)
                    G_Printf("[render_test] stage=binding zone=%c page=%d slot=%d source=%s route=%s model=%s anim=%s\n",
                             'A'+zone,page,i,r->name,link.route,name,link.clip);
            }
            RT_Define(zone,i,page,kind,mode,name,anim,(i/4)*540-115,y,z,145);
        }
    }
publish_plan:
    trap_Cvar_Set("rt_pages",va("%d",rt.db?rt.db->pages[zone]:0));
    G_Printf("[render_test] stage=plan zone=%c page=%d slot=%d solo=%d rows=%d\n",
             'A'+zone,page,rt.choice.slot,rt.choice.solo,rt.total);
}

static int RT_Bind(RT_Object *o,gentity_t *e,const char *name) {
    char path[MAX_QPATH];
    const char *resolved=NULL;
    int index;
    if (!RT_SafeName(name,sizeof(path)-8)) return 0;
    Com_sprintf(path,sizeof(path),"xmodel/%s",name);
    index=G_Cod1ScriptModelResolve(path,&resolved);
    if (!index || !resolved || !G_Cod1EntitySameAllocation(&o->owner)) return 0;
    e->model=(char *)resolved;
    e->s.modelindex=index;
    return 1;
}
static int RT_Open(RT_Object *o) {
    gentity_t *e;
    const char *mode=o->spec.mode;
    int brush=!strcmp(mode,"brush")||!strcmp(mode,"mover");
    if (!brush && strcmp(o->spec.kind,"xmodel")) {
        /* FX, image and shader samples belong to the CGAME scene. */
        if (!strcmp(o->spec.kind,"fx") || !strcmp(o->spec.kind,"light") ||
            !strcmp(o->spec.kind,"image") || !strcmp(o->spec.kind,"shader")) return 0;
        o->reason=2; return 0;
    }
    e=G_Spawn();
    if (!e || !G_Cod1EntityCapture(e,&o->owner)) { o->reason=3; return 0; }
    o->active=1;
    e->s.groundEntityNum=ENTITYNUM_NONE;
    e->r.svFlags=SVF_USE_CURRENT_ORIGIN;
    e->r.contents=0;
    e->classname=brush?"script_brushmodel":"script_model";
    G_SetOrigin(e,o->origin);
    if (brush) {
        e->s.eType=ET_MOVER; e->moverState=MOVER_POS1;
        e->model="*1";
        trap_SetBrushModel(e,e->model);
        if (!G_Cod1EntitySameAllocation(&o->owner)) { o->reason=4; return 0; }
        e->r.contents=CONTENTS_SOLID;
    } else {
        if (!RT_Bind(o,e,o->spec.name)) { o->reason=5; RT_FreeObject(o); return 0; }
        e->s.eType=ET_GENERAL;
        e->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
        VectorSet(e->s.angles2,1,1,1);
        if (!strcmp(mode,"vehicle") && !*o->anim) {
            e->classname="script_vehicle";
            e->s.density=COD1_VEHICLE_NET_MARKER;
            e->s.effect1Time=(int)(o->owner.epoch>>32);
            e->s.effect2Time=(int)o->owner.generation;
            e->s.effect3Time=(int)o->owner.epoch;
        }
    }
    return 1;
}
static int RT_Mount(RT_Object *o,vec3_t xyz,vec3_t angles,int *parent,const char **tag) {
    int k,j,driver=!strcmp(o->spec.mode,"driver");
    *tag=driver?"tag_driver":"tag_player";
    for (j=0;j<rt.total;j++) {
        RT_Object *p=rt.objects+j;
        gentity_t *e;
        vec3_t pos,rot,basis[3],local[3],world[3];
        if (p->spec.zone!=o->spec.zone || p->spec.slot!=(driver?0:4) ||
            !p->active || !G_Cod1EntitySameAllocation(&p->owner)) continue;
        e=g_entities+p->owner.slot;
        if (!G_RenderTestRigTag(e,*tag,pos,rot) || !G_Cod1EntitySameAllocation(&o->owner)) return 0;
        AnglesToAxis(e->r.currentAngles,basis);
        AnglesToAxis(rot,local);
        MatrixMultiply(local,basis,world);
        AxisToAngles(world,angles);
        VectorCopy(e->r.currentOrigin,xyz);
        for (k=0;k<3;k++) VectorMA(xyz,pos[k],basis[k],xyz);
        *parent=e->s.number;
        return 1;
    }
    return 0;
}
static const char *RT_Reason(int n) {
    static const char *const text[]={"ok","invalid-name","requires-adapter","allocation",
        "owner-changed","model-registration","actor-pose","rig-pose","parent-tag",
        "weapon-definition","drop-owner","drop-spawn","multiplayer-definition","inventory-slot","entity-link","script-vehicle"};
    return n>=0 && n<(int)(sizeof(text)/sizeof(text[0]))?text[n]:"unknown";
}
static int RT_Update(RT_Object *o,int log) {
    const char *mode=o->spec.mode;
    const char *tag="-";
    int parent=-1,variant=(rt.now/2000)%2,newborn=!o->active;
    int actor=!strcmp(mode,"actor")||!strcmp(mode,"driver")||!strcmp(mode,"rider");
    int chosen=o->spec.zone==rt.choice.zone &&
               (rt.choice.slot<0 || rt.choice.slot==o->spec.slot);
    float rad=rt.now*.001f;
    gentity_t *e;
    vec3_t xyz,angles;
    if (o->reason) return 0;
    if (rt.staticPage && !strcmp(mode,"misc_model")) {
        if (log) G_Printf("[render_test] stage=static_plan zone=%c page=%d slot=%d xyz=%.0f,%.0f,%.0f yaw=%d name=%s\n",
            'A'+o->spec.zone,o->spec.page,o->spec.slot,o->origin[0],o->origin[1],o->origin[2],o->yaw,o->spec.name);
        return 0;
    }
    if (!strcmp(mode,"drop")) return RT_WeaponDrop(o,log);
    if (!strcmp(mode,"spawn") && variant) {
        RT_FreeObject(o);
        return !newborn;
    }
    if (newborn && !RT_Open(o)) return o->reason!=0;
    if (!G_Cod1EntitySameAllocation(&o->owner)) { o->reason=4; return 1; }
    e=g_entities+o->owner.slot;
    VectorCopy(o->origin,xyz);
    VectorSet(angles,0,o->yaw,0);
    if (chosen) angles[YAW]+=rt.angle+rt.spin*rad;
    if (!strcmp(mode,"move")) xyz[0]+=128*sinf(rad);
    if (!strcmp(mode,"spin")) angles[YAW]+=rad*52;
    if (!strcmp(mode,"mover")) { angles[YAW]+=rad*25; xyz[0]+=90*sinf(rad); }
    if (!strcmp(mode,"toggle")) {
        if (variant) e->s.eFlags|=EF_NODRAW;
        else e->s.eFlags&=~EF_NODRAW;
    }
    if (!strcmp(mode,"swap") && variant!=o->variant &&
        !RT_Bind(o,e,variant?"chair_office_d":o->spec.name)) o->reason=5;
    if (o->reason) { RT_FreeObject(o); return 1; }
    if (actor && strcmp(mode,"actor") && !RT_Mount(o,xyz,angles,&parent,&tag)) {
        o->reason=8; RT_FreeObject(o); return 1;
    }
    G_SetOrigin(e,xyz); G_SetAngle(e,angles);
    if (actor) {
        if (!G_RenderTestActor(e,o->model,o->anim,rt.now,newborn)) o->reason=6;
    } else if (*o->anim) {
        if (!G_RenderTestRig(e,o->model,o->anim,rt.now,newborn)) o->reason=7;
    } else if (e->s.density==COD1_VEHICLE_NET_MARKER) {
        e->s.pos.trType=e->s.apos.trType=TR_INTERPOLATE;
        if (chosen && RT_Get("rt_turret",0,1,0)) {
            e->s.cod1TurretAngles[1]=40*sinf(rad);
            e->s.cod1TurretAngles[0]=-6-6*cosf(rad);
        } else VectorClear(e->s.cod1TurretAngles);
    }
    if (o->reason) { RT_FreeObject(o); return 1; }
    if (!G_Cod1EntitySameAllocation(&o->owner)) { o->reason=4; return 1; }
    trap_LinkEntity(e);
    if (!G_Cod1EntitySameAllocation(&o->owner)) { o->reason=4; return 1; }
    if (log || newborn || variant!=o->variant) {
        G_Printf("[render_test] stage=game zone=%c page=%d slot=%d ent=%d type=%d class=%s model=%d xyz=%.1f,%.1f,%.1f angles=%.1f,%.1f,%.1f parent=%d tag=%s anim=%s time=%d visible=%d linked=%d name=%s\n",
                 'A'+o->spec.zone,o->spec.page,o->spec.slot,e->s.number,e->s.eType,e->classname,
                 e->s.modelindex,xyz[0],xyz[1],xyz[2],angles[0],angles[1],angles[2],
                 parent,tag,*o->anim?o->anim:"-",rt.now,!(e->s.eFlags&EF_NODRAW),e->r.linked,
                 e->model?e->model:o->spec.name);
    }
    o->variant=variant;
    return newborn;
}
static void RT_Publish(void) {
    int i;
    for (i=0;i<rt.total;i++) {
        char key[32],line[256];
        RT_Object *o=rt.objects+i;
        int slot=o->active&&!o->reason?o->owner.slot:-1;
        Com_sprintf(key,sizeof(key),"rt_row%d",i);
        Com_sprintf(line,sizeof(line),"%d %d %d %d %d %s %s %.0f %.0f %.0f %s",slot,
                    o->spec.zone,o->spec.page,o->spec.slot,o->reason,o->spec.kind,
                    o->spec.mode,o->origin[0],o->origin[1],o->origin[2],o->spec.name);
        trap_Cvar_Set(key,line);
        if (o->reason) G_Printf("[render_test] stage=game zone=%c page=%d slot=%d reason=%s kind=%s name=%s\n",
            'A'+o->spec.zone,o->spec.page,o->spec.slot,RT_Reason(o->reason),o->spec.kind,o->spec.name);
    }
    trap_Cvar_Set("rt_count",va("%d",rt.total));
    trap_Cvar_Set("rt_serial",va("%d",++rt.serial));
}
#include "g_cod1_render_link.inc"
#include "g_cod1_render_vehicle.inc"
#include "g_cod1_render_bsp.inc"

/* Exercise GAME's retained and live CoD fog routes. Only the diagnostic
 * arena owns this target. Mission BSP inspection keeps its own settings. */
static void RT_Fog(void) {
    int requested=RT_Get("rt_fog",0,1,0),ok=0;
    if (rt.fog==requested) return;
    rt.fog=requested;
#if defined(COD1_DIRECT_FOG_WIP) && COD1_DIRECT_FOG_WIP
    ok=requested?G_Cod1SetCullFog(0,480,0.10f,0.10f,0.13f,0):G_Cod1DirectFogClear(0);
#endif
    G_Printf("[render_test] stage=fog enabled=%d accepted=%d\n",requested,ok);
}

static void G_RenderTestFrame(void) {
    RT_Choice desired;
    int changed,i,log,seek,delta=level.time-rt.prev;
    rt.prev=level.time;
    RT_ReadControl(&desired);
    if (rtBsp.active) { RT_BspFrame(&desired); return; }
    RT_Fog();
    changed=!rt.serial || memcmp(&rt.choice,&desired,sizeof(desired))!=0;
    if (changed && !RT_LinkReset()) return;
    if (changed) RT_Plan(&desired);
    rt.spin=RT_Get("rt_spin",-360,360,0);
    rt.angle=RT_Get("rt_yaw",-360,360,0);
    rt.trace=RT_Get("rt_trace",0,2,0);
    seek=RT_Get("rt_time",-1,86400000,-1);
    if (seek>=0) rt.now=seek;
    else if (!changed && delta>0 && !RT_Get("rt_pause",0,1,0)) {
        rt.now=rt.now>=86400000-delta?0:rt.now+delta;
    }
    log=rt.trace && (changed || level.time>=rt.lastTrace+1000);
    if (log) rt.lastTrace=level.time;
    if (rt.choice.link || *rt.choice.vehicle) {
        rtLink.verbose=log || seek!=rt.seek;
        rt.seek=seek;
    } else {
        for (i=0;i<rt.total;i++) changed|=RT_Update(rt.objects+i,log);
        if (changed) RT_Publish();
    }
    trap_Cvar_Set("rt_clock",va("%d",rt.now));
}
