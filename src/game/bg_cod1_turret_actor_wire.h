#ifndef BG_COD1_TURRET_ACTOR_WIRE_H
#define BG_COD1_TURRET_ACTOR_WIRE_H
#include <string.h>
#include "../renderer/cod1_turret_actor_state.h"
#define COD1_TURRET_ACTOR_WIRE_VERSION 1
#define COD1_TURRET_ACTOR_WIRE_GENERIC_VERSION 2
#define COD1_TURRET_ACTOR_WIRE_FIELDS 99
#define COD1_TURRET_ACTOR_WIRE_GENERIC_FIELDS 197
#define CS_COD1_TURRET_ACTORS 1750
/* Model combinations are immutable for the map epoch, including retired owners. */
#define MAX_COD1_TURRET_ACTORS 16
/* The first sixteen compositions keep their original wire IDs. A second
 * block below the shader table is independent of the jumper, ally HUD,
 * hints and localized strings. Never recycle a live map's composition:
 * an older snapshot may still refer to it. */
#define CS_COD1_ACTOR_EXTRA 1407
#define MAX_COD1_ACTOR_EXTRA 112
/* Large vehicle missions keep introducing new uniforms and equipment
 * after all 128 original slots have been used. Append another 128 in
 * the free range below them, keeping every existing wire ID stable. */
#define MAX_COD1_ACTOR_ORIGINAL (MAX_COD1_TURRET_ACTORS + MAX_COD1_ACTOR_EXTRA)
#define MAX_COD1_ACTOR_RESERVE 128
#define CS_COD1_ACTOR_RESERVE (CS_COD1_ACTOR_EXTRA - MAX_COD1_ACTOR_RESERVE)
/* Reinforcements can introduce more than 256 distinct compositions in
 * one map. Append the remaining gap above the legacy tag connections.
 * Neither a retired actor nor a map-local respawn frees a snapshot ID. */
#define CS_COD1_ACTOR_TAIL 1168
#define MAX_COD1_ACTOR_TAIL (CS_COD1_ACTOR_RESERVE - CS_COD1_ACTOR_TAIL)
#define MAX_COD1_ACTOR_LEGACY (MAX_COD1_ACTOR_ORIGINAL + MAX_COD1_ACTOR_RESERVE + MAX_COD1_ACTOR_TAIL)
#ifdef CS_COD1_ACTOR_OVERFLOW
#define MAX_COD1_ACTOR_CONFIGS (MAX_COD1_ACTOR_LEGACY + MAX_COD1_ACTOR_OVERFLOW)
#else
#define MAX_COD1_ACTOR_CONFIGS MAX_COD1_ACTOR_LEGACY
#endif
#if CS_COD1_ACTOR_TAIL < CS_MAX || MAX_COD1_ACTOR_TAIL <= 0 || CS_COD1_ACTOR_EXTRA + MAX_COD1_ACTOR_EXTRA > CS_COD1_SHADERS
#error CoD1 actor configurations overlap legacy or shader storage
#endif
static int C1TAW_ConfigIndex(unsigned slot){
 if(slot>=MAX_COD1_ACTOR_CONFIGS)return -1;
#ifdef CS_COD1_ACTOR_OVERFLOW
 if(slot>=MAX_COD1_ACTOR_LEGACY)return CS_COD1_ACTOR_OVERFLOW+(int)(slot-MAX_COD1_ACTOR_LEGACY);
#endif
 if(slot>=MAX_COD1_ACTOR_ORIGINAL+MAX_COD1_ACTOR_RESERVE)
  return CS_COD1_ACTOR_TAIL+(int)(slot-MAX_COD1_ACTOR_ORIGINAL-MAX_COD1_ACTOR_RESERVE);
 if(slot>=MAX_COD1_ACTOR_ORIGINAL)return CS_COD1_ACTOR_RESERVE+(int)(slot-MAX_COD1_ACTOR_ORIGINAL);
 return slot<MAX_COD1_TURRET_ACTORS?CS_COD1_TURRET_ACTORS+(int)slot:
     CS_COD1_ACTOR_EXTRA+(int)(slot-MAX_COD1_TURRET_ACTORS);
}
static int C1TAW_ConfigSlot(int index){
 if(index>=CS_COD1_TURRET_ACTORS&&index<CS_COD1_TURRET_ACTORS+MAX_COD1_TURRET_ACTORS)
  return index-CS_COD1_TURRET_ACTORS;
 if(index>=CS_COD1_ACTOR_EXTRA&&index<CS_COD1_ACTOR_EXTRA+MAX_COD1_ACTOR_EXTRA)
  return MAX_COD1_TURRET_ACTORS+(index-CS_COD1_ACTOR_EXTRA);
 if(index>=CS_COD1_ACTOR_RESERVE&&index<CS_COD1_ACTOR_EXTRA)
  return MAX_COD1_ACTOR_ORIGINAL+(index-CS_COD1_ACTOR_RESERVE);
 if(index>=CS_COD1_ACTOR_TAIL&&index<CS_COD1_ACTOR_RESERVE)
  return MAX_COD1_ACTOR_ORIGINAL+MAX_COD1_ACTOR_RESERVE+(index-CS_COD1_ACTOR_TAIL);
#ifdef CS_COD1_ACTOR_OVERFLOW
 if(index>=CS_COD1_ACTOR_OVERFLOW&&index<CS_COD1_ACTOR_OVERFLOW+MAX_COD1_ACTOR_OVERFLOW)
  return MAX_COD1_ACTOR_LEGACY+(index-CS_COD1_ACTOR_OVERFLOW);
#endif
 return -1;
}
static int C1TAW_ConfigValid(int index){
 return C1TAW_ConfigSlot(index)>=0;
}
#define CS_COD1_JUMPER (CS_COD1_TURRET_ACTORS + MAX_COD1_TURRET_ACTORS)
#define CS_COD1_ALLY_INFO (CS_COD1_JUMPER+1)
#define COD1_ALLY_INFO_COUNT (CS_COD1_SCRIPT_HINTS-CS_COD1_ALLY_INFO)
#define COD1_ALLY_PRESENT 256
#define COD1_ALLY_COMPASS 128
#define COD1_ALLY_INFO_MASK 63
#if COD1_ALLY_INFO_COUNT > COD1_ALLY_INFO_MASK || COD1_ALLY_INFO_COUNT < 1
#error Invalid ally HUD config range
#endif
#if CS_COD1_TURRET_ACTORS + MAX_COD1_TURRET_ACTORS >= CS_COD1_SCRIPT_HINTS
#error CoD1 actor configurations overlap script hints
#endif
/* 7 integers +50 CURRENT node weights +42 explicit current leaf phases.
 * Epoch uses the existing typed turret epoch pair. No interpolated input. */
static int C1TAW_Valid(const entityState_t*s,int snapshotTime){unsigned g,i;int active=0;
 if(!s||(s->cod1TurretActorVersion!=COD1_TURRET_ACTOR_WIRE_VERSION&&s->cod1TurretActorVersion!=COD1_TURRET_ACTOR_WIRE_GENERIC_VERSION)||s->number<0||s->number>=MAX_GENTITIES||s->eType!=ET_GENERAL||s->pos.trType!=TR_STATIONARY||s->apos.trType!=TR_STATIONARY||
    !(s->cod1TurretEpochLo|s->cod1TurretEpochHi)||!s->cod1TurretActorGeneration||s->cod1TurretActorGun<0||s->cod1TurretActorGun>=MAX_GENTITIES||s->cod1TurretActorGun==s->number||!s->cod1TurretActorGunGeneration||
    s->cod1TurretActorTick<0||s->cod1TurretActorTick>snapshotTime||!C1TAW_ConfigValid(s->cod1TurretActorConfig)||s->cod1TurretActorFlags!=1)return 0;
 for(i=0;i<3;i++)if(!(s->pos.trBase[i]>=-1000000&&s->pos.trBase[i]<=1000000)||!(s->apos.trBase[i]>=-3600&&s->apos.trBase[i]<=3600))return 0;
 for(g=0;g<2;g++){
  for(i=0;i<25;i++)if(!(s->cod1TurretActorCurrent[g][i]>=0&&s->cod1TurretActorCurrent[g][i]<=1))return 0;
  for(i=0;i<21;i++)if(!(s->cod1TurretActorPhases[g][i]>=0&&s->cod1TurretActorPhases[g][i]<=1))return 0;
  if(s->cod1TurretActorCurrent[g][0]>0){unsigned r,c;int path=0;for(r=0;r<3;r++)if(s->cod1TurretActorCurrent[g][1+r]>0)for(c=0;c<7;c++)if(s->cod1TurretActorCurrent[g][4+r*7+c]>0)path=1;if(!path)return 0;active=1;}
 }
 if(s->cod1TurretActorVersion==COD1_TURRET_ACTOR_WIRE_GENERIC_VERSION){
  for(i=0;i<98;i++)if(!(s->cod1TurretActorGenericCurrent[i]>=0&&s->cod1TurretActorGenericCurrent[i]<=1))return 0;
  /* Full sparse hierarchy: exact paths/resource coverage are validated by the
   * typed CG producer against its immutable original catalog closure. */
  if(s->cod1TurretActorGenericCurrent[0]!=1)return 0;
  for(g=0;g<2;g++)for(i=0;i<25;i++)if(s->cod1TurretActorCurrent[g][i]!=0)return 0;
  return 1;
 }
 for(i=0;i<98;i++)if(s->cod1TurretActorGenericCurrent[i]!=0)return 0;
 return active;
}
static int C1TAW_Name(const char*s){size_t i,n;if(!s||!memchr(s,0,64)||!(n=strlen(s))||n>=64||strstr(s,".."))return 0;for(i=0;i<n;i++)if((unsigned char)s[i]<32||strchr("/\\:@|",s[i]))return 0;return 1;}
/* Map-owned canonical composition. Parse atomically; no fixed Avery variant. */
static int C1TAW_Composition(const char*text,cod1TurretActorResourceState_t*out){cod1TurretActorResourceState_t v;size_t at=6,n=0,i=0,j;if(!text||!out||strncmp(text,"c1ta1|",6))return 0;while(n<1024&&text[n])n++;if(n>=1024)return 0;memset(&v,0,sizeof(v));v.version=COD1_TURRET_ACTOR_RESOURCE_VERSION;v.size=sizeof(v);
 while(at<n){if(i>=8)return 0;j=0;while(at<n&&text[at]!='@'){if(text[at]=='|'||j>=63)return 0;v.model[i][j++]=text[at++];}if(at>=n||text[at++]!='@'||!C1TAW_Name(v.model[i]))return 0;j=0;while(at<n&&text[at]!='|'){if(j>=63)return 0;v.tag[i][j++]=text[at++];}if(v.tag[i][0]&&(strncmp(v.tag[i],"tag_",4)||!C1TAW_Name(v.tag[i])))return 0;i++;if(at<n){at++;if(at==n)return 0;}}
 if(!i||v.tag[0][0])return 0;v.partCount=i;*out=v;return 1;
}
#endif
