"""Round-trip the campaign player payload with the original SP weapon bank."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "q_shared.h"
#include "bg_public.h"
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "bg_cod1_inventory.h"
#include "g_cod1_ammo_inventory.h"

void QDECL Com_Error(int n,const char*fmt,...){abort();}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,n);}
@BANK@
@LAYOUT@
@RESET@
#include "gsc_host/g_cod1_campaign_player.inc"
static cod1AmmoRegistryReceipt_t registry;
static C1PlayerLayout layout;
static C1PlayerRestore dst;
static cod1CampaignPlayer_t body,saved;
static playerState_t p,spawn;
static void grant(int wp,int slot,int alt){
 int d=CW_WeaponRoot(wp);
 assert(d>=0&&CW_Get(d));
 p.weapons[wp/32]|=(int)(1u<<(wp%32));
 if(slot)p.cod1Slots[slot]=wp;
 if(alt){assert(CW_Get(d)->altIndex>=0);CW_SetMode(&p,wp,CW_Get(d)->altIndex);}
}
static int read_player(void){return C1PP_Decode(&dst,&layout,"NEXT",319,&spawn,&body);}
static int save_player(void){return C1PP_Encode(&body,&layout,"next",319,&p,67,1,-17);}
@PLAN@
#include "gsc_host/g_cod1_player_slot_weapon.inc"
static void exercise_slots(void){
 C1PlayerSlotChange change;
 char out[128];
 int accepted=0,refused=0;
 assert(PlayerStockBuild(&spawn,CW_RegistryRevision()));
 for(int i=1;i<=registry.weaponCount;i++){
  int wp=layout.port[i].wp;
  for(int slot=1;slot<CW_SLOT_COUNT;slot++){
   playerState_t before={0},after;
   const char *name=registry.weapons[i].name;
   const char *slotname[]={"","primary","PRIMARYB","pistol","grenade","smokegrenade"};
   before.stats[STAT_COD1_MODE]=1024|31;
   before.stats[STAT_HEALTH]=96;before.stats[STAT_MAX_HEALTH]=100;
   before.cod1Rechamber=63;
   before.weaponTime=19;before.ammo[6]=37;before.ammoclip[16]=9;
   int ok=PlayerSlotPlan(&before,slot,name,&change);
   assert(ok==(wp>0&&CW_SlotCompatible(slot,wp)));
   if(!ok){refused++;continue;}
   assert(change.grant==i&&PlayerSlotCurrent(&before,&change));
   after=before;
   PlayerSlotCommit(&after,&change);
   assert(!PlayerSlotCurrent(&after,&change));
   assert(PlayerNativeSlotWeapon(slotname[slot],&after,out,sizeof(out))&&!strcmp(name,out));
   before.weapons[wp/32]|=(int)(1u<<(wp%32));before.cod1Slots[slot]=wp;
   CW_SetMode(&before,wp,i-1);before.cod1Rechamber&=~CW_BoltBit(wp);
   assert(!memcmp(&before,&after,sizeof(before)));
   assert(PlayerSlotPlan(&after,slot,"NONE",&change)&&!change.grant);
   PlayerSlotCommit(&after,&change);
   before.weapons[wp/32]=0;before.cod1Slots[slot]=0;
   assert(!memcmp(&before,&after,sizeof(before))&&
          PlayerNativeSlotWeapon(slotname[slot],&after,out,sizeof(out))&&!strcmp(out,"none"));
   accepted++;
  }
 }
 assert(accepted+refused==48*5&&accepted>29);
 for(int active=1;active<=2;active++){
  memset(&p,0,sizeof(p));p.stats[STAT_MAX_HEALTH]=96;p.stats[STAT_HEALTH]=80;
  p.weapon=WP_KAR98K;grant(WP_KAR98K,active,0);grant(WP_GARAND,3-active,0);
  p.cod1Rechamber=CW_BoltBit(WP_KAR98K);p.stats[STAT_COD1_MODE]=1025;
  p.ammo[BG_PlayerAmmoIndex(&p,WP_THOMPSON)]=33;
  p.ammoclip[BG_FindClipForWeapon(WP_GARAND)]=4;
  assert(PlayerSlotPlan(&p,3-active,"THOMPSON",&change));
  p.cod1Slots[active]=0;assert(!PlayerSlotCurrent(&p,&change));p.cod1Slots[active]=WP_KAR98K;
  p.stats[STAT_COD1_MODE]--;assert(!PlayerSlotCurrent(&p,&change));p.stats[STAT_COD1_MODE]++;
  p.cod1Rechamber=0;assert(!PlayerSlotCurrent(&p,&change));p.cod1Rechamber=CW_BoltBit(WP_KAR98K);
  assert(PlayerSlotCurrent(&p,&change));
  PlayerSlotCommit(&p,&change);
  assert(p.weapon==WP_KAR98K&&p.cod1Slots[active]==WP_KAR98K&&p.cod1Slots[3-active]==WP_THOMPSON);
  assert(!C1PP_Has(&p,WP_GARAND)&&p.stats[STAT_COD1_MODE]==1024);
  assert(save_player()&&read_player());
  assert(dst.ps.weapon==WP_KAR98K&&dst.ps.cod1Rechamber==CW_BoltBit(WP_KAR98K));
  assert(dst.ps.cod1Slots[3-active]==WP_THOMPSON&&dst.ps.ammo[BG_PlayerAmmoIndex(&p,WP_THOMPSON)]==33&&
         dst.ps.ammoclip[BG_FindClipForWeapon(WP_GARAND)]==4);
  assert(PlayerSlotPlan(&p,active,"thompson",&change)&&!change.grant);
  assert(!change.after.slots[active]&&change.after.slots[3-active]==WP_THOMPSON);
 }
 memset(&p,0,sizeof(p));grant(WP_GRENADE_PINEAPPLE,CW_SLOT_GRENADE,0);grant(WP_RGD33,0,0);
 assert(PlayerSlotPlan(&p,CW_SLOT_GRENADE,"none",&change));
 PlayerSlotCommit(&p,&change);
 assert(p.cod1Slots[CW_SLOT_GRENADE]==WP_RGD33&&!C1PP_Has(&p,WP_GRENADE_PINEAPPLE));
 assert(!PlayerSlotPlan(&p,0,"thompson",&change)&&!PlayerSlotPlan(&p,6,"none",&change)&&
        !PlayerSlotPlan(&p,1,"",&change)&&!PlayerSlotPlan(&p,1,"unknown",&change));
 p.cod1Slots[1]=WP_RGD33;assert(!PlayerSlotPlan(&p,2,"thompson",&change));
 memset(&p,0,sizeof(p));
 printf("PASS %d slot grants and removals, %d incompatible pairs, stacked removal, primary transfers\n",accepted,refused);
}
static void exercise_bank(void){
 int count=0,alt=0,bolts=0;
 for(int i=1;i<=registry.weaponCount;i++){
  int wp=layout.port[i].wp;
  if(wp<1)continue;
  const cod1AmmoRegistryWeapon_t*w=registry.weapons+i;
  int ac=layout.port[i].ammoCell,cc=layout.port[i].clipCell;
  int other=w->familyRoot!=i-1;
  memset(&p,0,sizeof(p));p.stats[STAT_HEALTH]=48;p.stats[STAT_MAX_HEALTH]=100;
  grant(wp,CW_SlotKind(wp),other);p.weapon=wp;
  p.ammo[ac]=12;p.ammoclip[cc]=3;p.cod1Rechamber=CW_BoltBit(wp);
  assert(save_player()&&read_player());
  assert(dst.health==67&&dst.maximum==-17&&dst.known&&dst.ps.stats[STAT_HEALTH]==48);
  assert(!memcmp(p.weapons,dst.ps.weapons,sizeof(p.weapons))&&dst.registerWeapon[i]);
  assert(!memcmp(p.cod1Slots,dst.ps.cod1Slots,sizeof(p.cod1Slots)));
  assert(!memcmp(p.ammo,dst.ps.ammo,sizeof(p.ammo))&&!memcmp(p.ammoclip,dst.ps.ammoclip,sizeof(p.ammoclip)));
  assert(dst.ps.cod1Rechamber==p.cod1Rechamber&&dst.ps.weapon==wp);
  assert(C1PP_Selected(&layout,&dst.ps,wp)==i);
  assert(dst.ps.origin[0]==901&&dst.ps.persistant[PERS_SPAWN_COUNT]==12);
  assert(!dst.ps.weaponTime&&!dst.ps.weaponDelay&&!dst.ps.stats[STAT_COD1_ADS]);
  assert(dst.ps.stats[STAT_COD1_MODE]==(p.stats[STAT_COD1_MODE]|1024));
  ++count;alt+=other;bolts+=p.cod1Rechamber!=0;
 }
 assert(count==33&&alt==5&&bolts==7);
 /* Every stock handheld maps to a carrier. Stationary weapons stay outside this
  * inventory. Check the registry's pool identities against both sides of
  * the port projection without presuming the weapon table order. */
 for(int i=1;i<=registry.weaponCount;i++){
  const cwDef_t *d=CW_Get(i-1);int wp=layout.port[i].wp;
  assert(d);
  if(!Q_stricmp(CW_String(d,"weaponSlot"),"none")){
   assert(!Q_stricmp(CW_String(d,"weaponClass"),"turret")||
          !Q_stricmp(CW_String(d,"weaponClass"),"non-player"));
   assert(wp<0);
   continue;
  }
  assert(wp>0&&wp<WP_NUM_WEAPONS&&CW_WeaponRoot(wp)==CW_FamilyRoot(i-1));
  assert(CW_SlotKind(wp)>0);
  for(int j=1;j<=registry.weaponCount;j++){
   if(layout.port[j].wp<1)continue;
   const cwDef_t *other=CW_Get(j-1);
   assert((!Q_stricmp(CW_String(d,"ammoName"),CW_String(other,"ammoName")))==
          (layout.port[i].ammoCell==layout.port[j].ammoCell));
   assert((!Q_stricmp(CW_String(d,"clipName"),CW_String(other,"clipName")))==
          (layout.port[i].clipCell==layout.port[j].clipCell));
  }
 }
 {
  static const int pairs[][2]={{WP_KAR98K_PAVLOV,WP_KAR98K},{WP_M1CARBINE_MEDIC,WP_M1CARBINE},
                               {WP_STEN_ENGINEER,WP_STEN},{WP_BROWNING30CAL,WP_BAR}};
  for(unsigned i=0;i<sizeof(pairs)/sizeof(pairs[0]);i++){
   int a=pairs[i][0],b=pairs[i][1],ca=BG_FindClipForWeapon(a),aa=BG_PlayerAmmoIndex(&p,a);
   assert(ca==BG_FindClipForWeapon(b)&&aa==BG_PlayerAmmoIndex(&p,b)&&a!=aa&&a!=ca);
   assert(CW_WeaponRoot(a)!=CW_WeaponRoot(b));
   memset(&p,0,sizeof(p));p.stats[STAT_HEALTH]=48;p.stats[STAT_MAX_HEALTH]=100;
   grant(a,1,0);grant(b,2,0);p.weapon=a;p.ammoclip[ca]=2;p.ammo[aa]=25;
   p.cod1Rechamber=CW_BoltBit(a);
   assert(save_player()&&read_player());
   assert(dst.ps.weapon==a&&C1PP_Has(&dst.ps,a)&&C1PP_Has(&dst.ps,b));
   assert(dst.ps.cod1Slots[1]==a&&dst.ps.cod1Slots[2]==b);
   assert(dst.ps.ammoclip[ca]==2&&dst.ps.ammo[aa]==25&&!dst.ps.ammo[a]&&!dst.ps.ammoclip[a]);
   assert(dst.ps.cod1Rechamber==CW_BoltBit(a)&&!(dst.ps.cod1Rechamber&CW_BoltBit(b)));
  }
  assert((int)CW_Number(CW_WeaponDef(WP_KAR98K_PAVLOV),"fireTime")==1500);
  assert((int)CW_Number(CW_WeaponDef(WP_KAR98K),"fireTime")==330);
  assert((int)CW_Number(CW_WeaponDef(WP_KAR98K_PAVLOV),"damage")==180);
  assert(CW_BoltBit(WP_KAR98K_PAVLOV)==64);
  printf("PASS four separate inventory pairs, exact shared reserves and clips, independent bolt state\n");
 }
 printf("PASS %d mapped definitions, %d alternate modes, %d bolt weapons, 48 original definitions\n",count,alt,bolts);
}
int main(void){
 cwTableHost_t bank={NULL,WRCurrent,WRList,WRRead};
 assert(CW_LoadOriginalTable(&bank)==48&&CAR_Build(&registry)&&CAR_Current(&registry));
 spawn.ammoclip[23]=2;spawn.ammo[2]=15;spawn.weaponTime=77;spawn.weaponDelay=23;
 spawn.stats[STAT_COD1_ADS]=4;spawn.stats[STAT_COD1_MODE]=1024|3;
 spawn.origin[0]=901;spawn.persistant[PERS_SPAWN_COUNT]=12;
 assert(C1PP_Layout(&layout,&registry,&spawn));
 exercise_slots();
 p.stats[STAT_MAX_HEALTH]=96;p.stats[STAT_HEALTH]=96;
 assert(C1PP_Encode(&body,&layout,"next",319,&p,96,0,900));
 assert(body.bytes==117&&!memcmp(body.body,"next\0",5)&&body.body[64]==63&&body.body[65]==1&&body.body[68]==96);
 assert(read_player()&&!dst.known&&!dst.maximum&&dst.ps.weapon==0&&dst.ps.stats[STAT_MAX_HEALTH]==96);
 exercise_bank();
 memset(&p,0,sizeof(p));p.stats[STAT_MAX_HEALTH]=120;p.stats[STAT_HEALTH]=67;
 grant(WP_THOMPSON,CW_SLOT_PRIMARYB,1);grant(WP_SPRINGFIELD,CW_SLOT_PRIMARY,0);
 grant(WP_COLT,CW_SLOT_PISTOL,0);grant(WP_MK1,CW_SLOT_GRENADE,0);grant(WP_RGD33,0,0);
 p.weapon=WP_THOMPSON;p.cod1Rechamber=CW_BoltBit(WP_SPRINGFIELD);
 p.ammo[WP_THOMPSON]=120;p.ammoclip[BG_FindClipForWeapon(WP_THOMPSON)]=9;
 p.ammoclip[BG_FindClipForWeapon(WP_COLT)]=7;p.ammo[WP_KAR98K]=21;
 assert(save_player());saved=body;
 for(unsigned i=0;i<saved.bytes;i++){body.bytes=i;assert(!read_player());}
 body=saved;body.bytes++;assert(!read_player());
 body=saved;body.body[0]='x';assert(!read_player());
 body=saved;body.body[64]^=1;assert(!read_player());
 body=saved;body.body[92]=255;assert(!read_player());
 body=saved;body.body[93]=0;assert(!read_player());
 body=saved;body.body[93]='x';assert(!read_player());
 body=saved;body.body[93]='T';assert(read_player());
 assert(!memcmp(dst.ps.cod1Slots,p.cod1Slots,sizeof(p.cod1Slots))&&!memcmp(dst.ps.ammo,p.ammo,sizeof(p.ammo)));
 assert(C1PP_Has(&dst.ps,WP_RGD33)&&dst.ps.ammoclip[BG_FindClipForWeapon(WP_COLT)]==7);
 assert(C1PP_Encode(&body,&layout,"next",319,&dst.ps,dst.health,dst.known,dst.maximum));
 assert(!memcmp(&saved,&body,sizeof(body)));
 p.cod1Slots[1]=WP_THOMPSON;assert(!save_player());p.cod1Slots[1]=WP_SPRINGFIELD;
 p.cod1Slots[2]=WP_COLT;assert(!save_player());p.cod1Slots[2]=WP_THOMPSON;
 p.ammo[0]=1;assert(!save_player());p.ammo[0]=0;
 p.ammo[WP_KAR98K]=-1;assert(!save_player());p.ammo[WP_KAR98K]=21;
 p.cod1Rechamber|=128;assert(!save_player());p.cod1Rechamber=CW_BoltBit(WP_SPRINGFIELD);
 p.weapon=WP_MP40;assert(!save_player());p.weapon=WP_THOMPSON;
 registry.ammo[1].limit++;assert(!C1PP_Layout(&layout,&registry,&p));
 printf("PASS multi-weapon record %u bytes, all prefixes, map, ID, names, residual ammo, invalid states\n",saved.bytes);
 return 0;
}
"""


def bank(path, pak):
    with zipfile.ZipFile(pak) as archive:
        files = [f for f in archive.infolist() if f.filename.lower().startswith("weapons/sp/") and not f.is_dir()]
        assert len(files) == len({f.filename.lower() for f in files}) == 48
        (path / "weapons/sp").mkdir(parents=True)
        names = []
        for f in files:
            name = f.filename[11:].lower()
            assert re.fullmatch(r"[a-z0-9_-]+", name)
            (path / "weapons/sp" / name).write_bytes(archive.read(f))
            names.append(name.encode() + b"\0")
        (path / "weapons-list.bin").write_bytes(b"".join(names))


def fragment(p, begin, end):
    text = p.read_text(encoding="utf-8")
    a = text.index(begin)
    return text[a:text.index(end, a)]


def slot_plan():
    inventory = CAMPAIGN / "src/game/gsc_host/g_cod1_ammo_inventory.inc"
    return (fragment(ROOT / "src/game/q_shared.c", "qboolean COM_BitCheck(", "void COM_BitSet(")
            + fragment(inventory, "/* Map receiver of GAME 15570", "/* The original shared-cap pass"))


def source():
    host = CAMPAIGN / "src/game/gsc_host"
    return (CHECK.replace("@BANK@", fragment(ROOT / "tools/tests/weapon_registry_cost_test.c",
                                              "static int WRCurrent(", "static int WRMask("))
            .replace("@LAYOUT@", fragment(host / "g_cod1_ammo_inventory.inc",
                                         "static int AmmoInventoryMap(", "static int AmmoInventoryProject("))
            .replace("@PLAN@", slot_plan())
            .replace("@RESET@", fragment(host / "g_cod1_player_natives.inc",
                                        "static void PlayerNativeActionReset(", "static int PlayerNativeFallback(")))


def table_source(path):
    misc = (CAMPAIGN / "src/game/bg_misc.c").read_text(encoding="utf-8")
    table = misc[:misc.index("int bg_numItems =")]
    selectors = misc[misc.index("weapon_t BG_FindClipForWeapon("):misc.index("qboolean BG_AkimboFireSequence(")]
    (path / "table.c").write_text(table + selectors + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("pak0", type=Path)
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        bank(path, args.pak0)
        (path / "carry.c").write_text(source(), encoding="utf-8")
        table_source(path)
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/I", CAMPAIGN / "src/game",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "carry.c",
                        "table.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "carry.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
