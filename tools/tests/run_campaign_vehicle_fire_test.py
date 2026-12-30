"""Check vehicle fire geometry and recoil using the current v14 readers."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_player_link_test import ROOT, GAME

DRIVER = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "bg_cod1_weapondef.h"
#include "bg_cod1_vehicle14.h"
#include "bg_cod1_vehicle_frame14.h"
#include "bg_cod1_vehicle_fire14.h"
#include "cod1_actor_world14.h"
#include "cod1_vehicle_bone14.h"

@FLASH_VALID@
static unsigned paths,bullets,rockets,cycles;

typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {uint64_t frame;float matrix[4][3];}cod1ScriptTagResult_t;
typedef struct {
 GscEntityRef owner,driver;
 uint64_t serial,program;
 int weaponItem,deleteAttempted;
 unsigned weaponHash;
 C1V14Record record;
} GscVehicleRow;
static struct {int time,framenum,spawning,restarted;} level;
static struct {unsigned count;C1V14Definition definitions[2];}gscVehicleBank;
static GscVehicleRow row;
static const char*const gscVehicleTagName[C1VT14_COUNT]={"","","","","","b","a","a1","c","c2"};
static uint64_t gscVehicleBankEpoch=44;
static int gscVehicleBusy,gscVehicleCancelled,health;
static int fault,readTags,delivered,published;
static int tagOrder[8];
static uint64_t G_Cod1EntityMapEpoch(void){return 44;}
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*b));}
static GscVehicleRow*GscVehicleFind(const GscEntityRef*a){return GscVehicleRef(a,&row.owner)?&row:NULL;}
static int GscVehicleWeaponReady(const GscVehicleRow*r){return r->weaponItem==1;}
static int GscVehiclePrepared(const GscVehicleRow*r){return r==&row&&r->serial==1;}
static int GscVehicleHealth(const GscVehicleRow*r){return health;}
static int GscVehiclePreparedAtHealth(const GscVehicleRow*r,int h){return GscVehiclePrepared(r)&&h==health;}
static int GscVehicleCommitted(GscVehicleRow*r,const GscEntityRef*a,uint64_t serial){
 return GscVehicleFind(a)==r&&r->serial==serial;
}
static void GscTestError(char*error,size_t n,const char*reason){if(n)snprintf(error,n,"%s",reason);}
static int GscVehicleDObjTag(const GscVehicleRow*r,const char*name,int index,cod1ScriptTagResult_t*out){
 assert(index>=5&&index<=9&&readTags<8&&name==gscVehicleTagName[index]);
 *out=(cod1ScriptTagResult_t){17,{{1,0,0},{0,1,0},{0,0,1},{(float)index,0,0}}};
 tagOrder[readTags++]=index;
 if(fault==1&&readTags==3)out->frame++;
 if(fault==2&&readTags==1)row.owner.generation++;
 return !(fault==3&&readTags==3);
}
static int GscVehicleSeatProof(const GscVehicleRow*r,uint64_t*a,uint64_t*b){
 return !r->driver.epoch&&!a&&!b;
}
#include "gsc_host/g_cod1_vehicle_fire.inc"
static GscVehicleShotHost adapter;
static int live(void*u){return fault!=4;}
static int issue(void*u,int item,const C1VFire14Muzzle*m,int(*f)(void*),void*c){
 assert(item==1&&f(c)&&delivered<published*2+2);
 assert(m->origin[0]==tagOrder[readTags-1]&&m->axis[0][0]==1);
 if(fault==5)return 0;
 if(fault==6)health--;
 if(fault==7)((C1VFire14Muzzle*)m)->origin[0]++;
 if(fault==8)level.time++;
 if(fault==9)assert(!GscVehicleDischarge(&row.owner,22,&adapter,NULL,0));
 if(fault==10)gscVehicleBank.definitions[0].quadBarrel=0;
 delivered++;return 1;
}
static int publish(void*u,int item,int event,const C1VFire14Muzzle*m,int n,int(*f)(void*),void*c){
 assert(item==1&&f(c));
 assert(event==(n==1?159:169+row.record.barrelPair));
 assert(delivered==n*(published+1));
 if(fault==11)return 0;
 if(fault==12)((C1VFire14Muzzle*)m)->axis[2][2]=3;
 if(fault==13)row.record.tags[7]=-1;
 if(fault==14)row.serial++;
 published++;return 1;
}
static void volley(int bad,int quad){
 char text[320],err[120]={0};
 int n=snprintf(text,sizeof(text),"WEAPONFILE\\weaponType\\%s\\fireTime\\%s\\damage\\120",
                bad==17?"grenade":quad?"bullet":"projectile",quad?"0.1":"4");
 CW_ResetRegistry();cwCount=1;
 assert(CW_Parse(cwDefs,"test",text,n));
 memset(&row,0,sizeof(row));row.serial=1;row.program=22;row.owner=(GscEntityRef){44,67,13};
 row.weaponItem=1;row.weaponHash=cwDefs->hash;row.record.fireTime=23;
 for(int k=0;k<C1VT14_COUNT;k++)row.record.tags[k]=k;
 gscVehicleBank.definitions[0].quadBarrel=quad;gscVehicleBank.definitions[0].maxBodyPitch=3;
 gscVehicleBank.count=1;adapter=(GscVehicleShotHost){NULL,live,issue,publish};
 fault=bad;readTags=delivered=published=0;health=bad==15?0:100;
 if(bad==16)row.weaponItem=0;
 if(bad==18)row.record.tags[C1VT14_BARREL]=-1;
 if(bad==19)row.record.tags[C1VT14_FLASH_11]=-1;
 if(bad==20)row.weaponHash++;
 GscEntityRef owner=row.owner;
 assert(!GscVehicleDischarge(&owner,23,&adapter,err,sizeof(err))&&!readTags);
 if(!bad){
  for(int shot=0;shot<2;shot++){
   /* Script calls can fire even before the previous driver timer expired. */
   assert(GscVehicleDischarge(&owner,22,&adapter,err,sizeof(err))&&!gscVehicleShot);
   assert(row.record.barrelPair==!shot&&row.record.fireTime==(quad?100:4000));
   assert(row.record.jolt.pitch==-3&&row.record.jolt.gain==1);
  }
  assert(published==2&&delivered==(quad?4:2)&&readTags==(quad?6:4));
  int a[]={5,6,7,5,8,9},b[]={5,6,5,6};
  assert(!memcmp(tagOrder,quad?a:b,readTags*sizeof(int)));
 }else{
  assert(!GscVehicleDischarge(&owner,22,&adapter,err,sizeof(err))&&!gscVehicleShot);
  assert(!row.record.barrelPair&&row.record.fireTime==23&&!row.record.jolt.gain);
  if(bad==1||bad==3||bad==19)assert(delivered==1&&!published);
  if(bad==11)assert(delivered==2&&!published);
  if(bad>=15&&bad!=19)assert(!delivered&&!published);
 }
}
static void check(void){
 C1V14Record r={0};
 C1V14Definition d={0};C1VFire14Plan plan;
 float local[4][3]={{1,0,0},{0,1,0},{0,0,1},{5,0,6}};
 C1VFire14Muzzle m,old;C1V14Jolt j;
 C1VFire14Rocket a;uint32_t seed=1;
 d.maxBodyPitch=3;d.maxBodyRoll=10;r.origin[0]=100000;r.angles[1]=90;
 r.origin[2]=30;r.tags[C1VT14_BARREL]=1;
 for(int i=0;i<8;i++){
  r.barrelPair=i&1;d.quadBarrel=i>>2;
  assert(C1VFire14_Plan(&d,&r,&plan));
  assert(plan.count==1+d.quadBarrel);
  assert(plan.first==C1VT14_FLASH+(d.quadBarrel&&r.barrelPair?2:0));
  assert(plan.event==(d.quadBarrel?169+r.barrelPair:159));
 }
 assert(C1VFire14_Recoil(&d,&r,local,&j)&&j.pitch==-3&&j.roll==0);
 assert(j.phase==0&&j.gain==1&&!j.speed&&!j.decel);
 assert(C1VFire14_Muzzle(&r,local,0,1,&m));
 assert(m.origin[0]==100000&&m.origin[1]==5&&m.origin[2]==36);
 assert(fabs(m.axis[0][0])<1.e-6&&m.axis[0][1]==1&&m.axis[0][2]==0);
 assert(C1VFire14_Launch(&m,0,10000,&seed,&a)&&seed==3357800067u);
 assert(a.baseTime==-50&&a.due==30000&&a.velocity[1]==10000&&a.angles[1]==90);
 assert(!memcmp(a.origin,m.origin,12));
 r.aimCorrection=1;r.barrelLength=3;
 assert(C1VFire14_Muzzle(&r,local,1,1,&m)&&m.origin[1]==2);
 C1VFire14Muzzle flash;
 assert(C1VFire14_Resolve(&r,local,1,1,&m,&flash)&&m.origin[1]==2&&flash.origin[1]==5);
 assert(!C1VFire14_Resolve(&r,local,1,1,&m,&m));
 r.aimCorrection=0;r.values190[0]=100025;r.values190[1]=30;r.values190[2]=40;
 assert(C1VFire14_Muzzle(&r,local,1,1,&m));
 assert(fabs(atan2(m.axis[0][1],m.axis[0][0])*57.29577951308232-80)<.00001);
 assert(fabs(m.axis[0][2]-4./sqrt(1266.))<1.e-6);
 assert(C1VFire14_Muzzle(&r,local,1,2,&m)&&m.axis[0][1]==1);
 old=m;local[1][2]=NAN;
 assert(!C1VFire14_Muzzle(&r,local,0,2,&m)&&!memcmp(&m,&old,sizeof(old)));
 seed=1;m.origin[0]=INFINITY;assert(!C1VFire14_Launch(&m,0,10000,&seed,&a)&&seed==1);
 m=old;assert(!C1VFire14_Launch(&m,INT_MAX-1,10000,&seed,&a)&&seed==1);
 d.quadBarrel=2;assert(!C1VFire14_Plan(&d,&r,&plan));
 d.quadBarrel=0;r.tags[C1VT14_BARREL]=-1;assert(!C1VFire14_Plan(&d,&r,&plan));
 for(int i=-180;i<=180;i+=9)for(int k=-90;k<=90;k+=6)for(int h=-1;h<=1;h++){
  float f[3],l[3],u[3],p[3]={(float)k,(float)i,(float)(h*34)};
  r.angles[0]=(float)h*18;r.angles[1]=(float)k;r.angles[2]=(float)i;
  C1VF14_Basis(p,f,l,u);
  memcpy(local[0],f,12);memcpy(local[1],l,12);memcpy(local[2],u,12);
  assert(C1VFire14_Muzzle(&r,local,0,1,&m)&&C1VO14_FlashValid(&m));
  assert(C1VFire14_Recoil(&d,&r,local,&j));
  if(fabs(k)<89){
   assert(fabs(j.pitch+3*cos(i*.017453292519943295))<1.e-5);
   assert(fabs(j.roll-10*sin(i*.017453292519943295))<1.e-5);
  }
  assert(C1VFire14_Launch(&m,750,10000,&seed,&a));
  for(int n=0;n<3;n++)assert(fabs(a.velocity[n]*.0001-m.axis[0][n])<1.e-6);
  paths++;
 }
}
static size_t readpart(const char*path,void*data,size_t cap){
 FILE*f=fopen(path,"rb");assert(f);
 size_t n=fread(data,1,cap,f);
 assert(n>0&&n<cap&&feof(f));fclose(f);return n;
}
static void load(const char*vehicle,const char*gun,const char*parts){
 unsigned char bytes[65536];size_t n;
 C1V14Record r={0};C1V14Definition d;cwDef_t w;
 C1VFire14Plan plan;c1aw14Skeleton_t*s=NULL;
 c1ab14Accumulator_t local[128]={0};c1aw14Pose_t pose;
 static const char *names[]={"tag_turret","tag_barrel","tag_flash","tag_flash_11","tag_flash_2","tag_flash_22"};
 n=readpart(vehicle,bytes,sizeof(bytes));assert(C1V14_Parse("test",(const char*)bytes,n,&d));
 n=readpart(gun,bytes,sizeof(bytes));assert(CW_Parse(&w,d.turretWeapon,(const char*)bytes,(int)n));
 n=readpart(parts,bytes,sizeof(bytes));assert(C1AW14_Decode(bytes,n,&s));
 assert(CW_Number(&w,"damage")>0&&CW_Number(&w,"fireTime")>0);
 for(int i=0;i<6;i++){
  int *index=&r.tags[C1VT14_TURRET+i];
  *index=-1;
  for(unsigned k=0;k<s->source.boneCount;k++)if(!_stricmp(names[i],s->source.boneName[k]))*index=(int)k;
  if(i<3||d.quadBarrel)assert(*index>=0);
 }
 uint32_t seed=1;
 for(int i=0;i<40;i++){
  C1V14Jolt j;
  float angle[3]={(float)(i%7-3)*3,(float)(i-20)*7,0};
  float matrix[4][3];
  r.angles[1]=(float)i*9;
  assert(C1VB14_Turret(angle,local+r.tags[C1VT14_TURRET]));
  assert(C1VB14_Barrel(angle,local+r.tags[C1VT14_BARREL]));
  assert(C1AW14_Build(s,local,s->source.boneCount,&pose));
  assert(C1VFire14_Plan(&d,&r,&plan));
  for(int m=0;m<plan.count;m++){
   C1VFire14Muzzle flash;
   int t=r.tags[plan.first+m];
   for(int k=0;k<4;k++)memcpy(matrix[k],pose.matrix[t]+4*k,12);
   assert(C1VFire14_Muzzle(&r,matrix,0,plan.count,&flash)&&C1VO14_FlashValid(&flash));
   if(!strcmp(CW_String(&w,"weaponType"),"bullet")){
    float end[3];
    assert(C1TB_EndPoint(flash.axis[0],flash.axis[1],flash.axis[2],flash.origin,0,&seed,end));
    for(int k=0;k<3;k++)assert(fabs(end[k]-flash.origin[k]-8192.*flash.axis[0][k])<.001);
    bullets++;
   }else{
    C1VFire14Rocket a;
    assert(!strcmp(CW_String(&w,"weaponType"),"projectile"));
    assert(C1VFire14_Launch(&flash,i*50,(int)CW_Number(&w,"projectileSpeed"),&seed,&a));
    assert(!memcmp(a.origin,flash.origin,12)&&a.due-a.baseTime==30050);
    rockets++;
   }
  }
  for(int k=0;k<4;k++)memcpy(matrix[k],pose.matrix[r.tags[C1VT14_BARREL]]+4*k,12);
  assert(C1VFire14_Recoil(&d,&r,matrix,&j));
  assert(C1VF14_JoltValid(&j));cycles++;
  r.barrelPair=!r.barrelPair;
 }
 C1AW14_Free(s);
}
int main(int argc,char**argv){
 assert((argc-1)%3==0);
 check();
 volley(0,0);
 for(int bad=0;bad<=20;bad++)volley(bad,1);
 for(int i=1;i<argc;i+=3)load(argv[i],argv[i+1],argv[i+2]);
 printf("PASS %u trajectories, %u model cycles, %u bullets, %u projectiles, pairs, recoil, 20 shot refusals\n",
        paths,cycles,bullets,rockets);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--parts", type=Path, help="matching .vehicle, .weapon and .parts files")
    args = parser.parse_args()
    files = sorted(args.parts.resolve().glob("*.parts")) if args.parts else []
    if args.parts and not files:
        parser.error("no .parts files")
    files = [x for f in files for x in (f.with_suffix(".vehicle"), f.with_suffix(".weapon"), f)]
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        header = (ROOT / "src/game/bg_cod1_vehicle_flash.h").read_text(encoding="utf-8")
        valid = header[header.index("static int C1VO14_FlashValid("):header.index("static int C1VO14_WriteFlash(")]
        (path / "test.c").write_text(DRIVER.replace("@FLASH_VALID@", valid), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", GAME, "/I", ROOT / "src/game",
                        "/I", ROOT / "src/qcommon", "test.c", "/link", "/incremental:no",
                        "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe", *files], cwd=path, check=True)


if __name__ == "__main__":
    main()
