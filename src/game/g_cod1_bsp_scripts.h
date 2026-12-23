/* Map prepass and offline census share the exact same declarations. */
#ifndef G_COD1_BSP_SCRIPTS_H
#define G_COD1_BSP_SCRIPTS_H
#include "bg_cod1_weapondef.h"
#include <string.h>

/* GAME 2FA30. The weapon name is a single VFS leaf with its original
 * spelling. A script, when supplied, names a canonical animation module. */
static int Cod1EarlyFamily(const char *name){
    if(!name)return 0;
    if(!Q_stricmp(name,"node_negotiation_begin"))return 1;
    return (!Q_stricmp(name,"misc_mg42")||!Q_stricmp(name,"misc_turret"))?2:0;
}
static int Cod1EarlyPath(const char *s,size_t max,int script){
    size_t n;
    if(!s||!s[0])return 0;
    for(n=0;s[n];++n){
        unsigned char c=(unsigned char)s[n];
        if(n>=max)return 0;
        if((c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='_')continue;
        if(!script&&((c>='A'&&c<='Z')||c=='-'))continue;
        if(script&&c=='/'&&n&&s[n-1]!='/'&&s[n+1])continue;
        return 0;
    }
    return 1;
}
static int Cod1EarlyWeaponScript(const char *name,const char *bytes,int size,char module[128]){
    static const char prefix[]="animscripts/";
    cwDef_t def;
    const char *script;
    if(!module||!Cod1EarlyPath(name,63,0)||!bytes||size<=0||size>=CW_TEXT_SIZE||
       CW_Parse(&def,name,bytes,size)!=1||strcmp(CW_String(&def,"weaponClass"),"turret"))return 0;
    script=CW_String(&def,"script");
    if(!script[0]){module[0]=0;return 1;}
    if(!Cod1EarlyPath(script,128-sizeof(prefix),1))return 0;
    memcpy(module,prefix,sizeof(prefix)-1);
    memcpy(module+sizeof(prefix)-1,script,strlen(script)+1);
    return 1;
}
#endif
