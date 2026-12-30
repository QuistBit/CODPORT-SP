/* Offline map declarations from the same spawn parser and CW parser as GAME.
 * No entity is allocated and no script runs. Raw spawn strings stay local. */
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "g_local.h"
#include "g_cod1_bsp_scripts.h"
#include "g_cod1_actor_module_name.h"
#include "gsc_node_script_types.h"
#include <stdio.h>
#include <stdlib.h>

level_locals_t level;
static char *position;
void QDECL Com_Printf(const char *fmt,...){(void)fmt;}
void QDECL Com_Error(int error,const char *fmt,...){(void)error;(void)fmt;exit(21);}
void QDECL G_Error(const char *fmt,...){(void)fmt;exit(22);}

qboolean trap_GetEntityToken(char *out,int size){
    const char *token=COM_Parse(&position);
    Q_strncpyz(out,token,size);
    return position||token[0]?qtrue:qfalse;
}
/* Built from campaign g_spawn.c without unrelated allocation or spawn code. */
#include "inventory_spawn.inc"

int inventory_bsp(char *text,uint32_t bytes){
    char *name,*value,module[128];
    int family;
    unsigned rows=0;
    if(!bytes||memchr(text,0,bytes-1))return 23;
    position=text;level.spawning=qtrue;
    if(!G_ParseSpawnVars()||!G_SpawnString("classname","",&name)||Q_stricmp(name,"worldspawn"))return 24;
    while(G_ParseSpawnVars()){
        ++rows;
        G_SpawnString("classname","",&name);
        if(!Q_stricmpn(name,"actor_",6)){
            if(!C1ActorModuleName(name,module,sizeof(module)))return 25;
            printf("actor\t%s\n",module);
        }else if((family=Cod1EarlyFamily(name))==1){
            G_SpawnString("animscript","",&value);
            if(value[0]&&!gsc_node_script_name_valid(value))return 26;
            printf("node\t%s\n",value);
        }else if(family==2){
            if(!G_SpawnString("weaponinfo","",&value)||!Cod1EarlyPath(value,63,0))return 27;
            printf("turret\t%s\n",value);
        }
    }
    printf("rows\t%u\n",rows);
    return 0;
}
int inventory_weapon(const char *name,const char *text,uint32_t bytes){
    char module[128];
    if(!Cod1EarlyWeaponScript(name,text,(int)bytes,module))return 28;
    printf("weapon\t%s\t%s\n",name,module);
    return 0;
}
